from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Activity, ActivityRegistration, Club, Membership, Profile


class DatabaseConstraintTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='alice', email='alice@example.com', password='StrongPassword123!')
        self.club = Club.objects.create(name='Coding Club', category='Technical', description='Learn code')
        self.activity = Activity.objects.create(
            club=self.club,
            title='Hackathon',
            description='24h coding event',
            date=timezone.now() + timedelta(days=5),
            venue='Auditorium',
            capacity=2,
        )

    def test_profile_created_automatically_via_signal(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_activity_capacity_check_constraint(self):
        with self.assertRaises(IntegrityError):
            Activity.objects.create(
                club=self.club,
                title='Invalid Event',
                description='Zero capacity',
                date=timezone.now() + timedelta(days=2),
                venue='Room 101',
                capacity=0,
            )

    def test_unique_membership_constraint(self):
        Membership.objects.create(student=self.user, club=self.club, reason='Interested', agreed_to_rules=True)
        with self.assertRaises(IntegrityError):
            Membership.objects.create(student=self.user, club=self.club, reason='Again', agreed_to_rules=True)

    def test_unique_activity_registration_constraint(self):
        ActivityRegistration.objects.create(student=self.user, activity=self.activity)
        with self.assertRaises(IntegrityError):
            ActivityRegistration.objects.create(student=self.user, activity=self.activity)


class RoleAccessAndCrudTests(TestCase):
    def setUp(self):
        self.student_group, _ = Group.objects.get_or_create(name='Student')
        self.admin_group, _ = Group.objects.get_or_create(name='Admin')

        self.student = User.objects.create_user(username='student1', email='s1@example.com', password='StrongPassword123!')
        self.student.groups.add(self.student_group)

        self.admin = User.objects.create_user(username='admin1', email='a1@example.com', password='StrongPassword123!')
        self.admin.groups.add(self.admin_group)

        self.club = Club.objects.create(name='Debate Club', category='Literary', description='Public speaking')

    def test_student_cannot_access_admin_views(self):
        self.client.login(username='student1', password='StrongPassword123!')

        for url_name in ['add_club', 'add_activity', 'upload_document', 'all_activity_registrations']:
            response = self.client.get(reverse(url_name))
            expected_url = f"{reverse('home')}?next={reverse(url_name)}"
            self.assertRedirects(response, expected_url, fetch_redirect_response=False)

    def test_admin_club_and_activity_crud(self):
        self.client.login(username='admin1', password='StrongPassword123!')

        # Create club
        response = self.client.post(
            reverse('add_club'),
            {'name': 'Music Club', 'category': 'Cultural', 'description': 'Singing and instruments', 'image': ''},
        )
        self.assertRedirects(response, reverse('clubs'))
        music_club = Club.objects.get(name='Music Club')

        # Edit club
        response = self.client.post(
            reverse('edit_club', args=[music_club.id]),
            {'name': 'Music Club', 'category': 'Arts', 'description': 'Updated desc', 'image': ''},
        )
        self.assertRedirects(response, reverse('clubs'))
        music_club.refresh_from_db()
        self.assertEqual(music_club.category, 'Arts')

        # Create activity
        event_time = (timezone.now() + timedelta(days=7)).strftime('%Y-%m-%dT%H:%M')
        response = self.client.post(
            reverse('add_activity'),
            {
                'club': music_club.id,
                'title': 'Open Mic',
                'description': 'Evening jam',
                'date': event_time,
                'venue': 'Main Hall',
                'capacity': 10,
            },
        )
        self.assertRedirects(response, reverse('clubs'))
        activity = Activity.objects.get(title='Open Mic')

        # Edit activity
        response = self.client.post(
            reverse('edit_activity', args=[activity.id]),
            {
                'club': music_club.id,
                'title': 'Open Mic Night',
                'description': 'Evening jam',
                'date': event_time,
                'venue': 'Main Hall',
                'capacity': 15,
            },
        )
        self.assertRedirects(response, reverse('clubs'))
        activity.refresh_from_db()
        self.assertEqual(activity.title, 'Open Mic Night')
        self.assertEqual(activity.capacity, 15)

        # Delete activity
        response = self.client.post(reverse('delete_activity', args=[activity.id]))
        self.assertRedirects(response, reverse('clubs'))
        self.assertFalse(Activity.objects.filter(id=activity.id).exists())

    def test_membership_and_ajax_activity_registration_flow(self):
        activity = Activity.objects.create(
            club=self.club,
            title='Parliamentary Debate',
            description='Inter-college debate',
            date=timezone.now() + timedelta(days=3),
            venue='Seminar Hall',
            capacity=1,
        )

        # Student submits membership request
        self.client.login(username='student1', password='StrongPassword123!')
        response = self.client.post(
            reverse('membership'),
            {'club': self.club.id, 'reason': 'I love debating.', 'agreed_to_rules': 'on'},
        )
        self.assertRedirects(response, reverse('membership'))
        membership = Membership.objects.get(student=self.student, club=self.club)
        self.assertEqual(membership.status, 'Pending')

        # Registration denied before approval
        ajax_resp = self.client.post(reverse('register_activity', args=[activity.id]))
        self.assertEqual(ajax_resp.status_code, 403)
        self.assertFalse(ajax_resp.json()['success'])

        # Admin approves membership
        self.client.login(username='admin1', password='StrongPassword123!')
        approve_resp = self.client.post(
            reverse('update_membership_status', args=[membership.id]),
            {'status': 'Approved'},
        )
        self.assertRedirects(approve_resp, reverse('membership'))
        membership.refresh_from_db()
        self.assertEqual(membership.status, 'Approved')

        # Student registers via AJAX Fetch endpoint
        self.client.login(username='student1', password='StrongPassword123!')
        ajax_resp = self.client.post(reverse('register_activity', args=[activity.id]))
        self.assertEqual(ajax_resp.status_code, 200)
        self.assertTrue(ajax_resp.json()['success'])
        self.assertTrue(
            ActivityRegistration.objects.filter(student=self.student, activity=activity, status='Registered').exists()
        )

        # Duplicate registration rejected
        dup_resp = self.client.post(reverse('register_activity', args=[activity.id]))
        self.assertEqual(dup_resp.status_code, 400)
        self.assertFalse(dup_resp.json()['success'])

        # Cancel registration works
        cancel_resp = self.client.post(reverse('cancel_activity', args=[activity.id]))
        self.assertRedirects(cancel_resp, reverse('clubs'))
        self.assertTrue(
            ActivityRegistration.objects.filter(student=self.student, activity=activity, status='Cancelled').exists()
        )

    def test_signup_password_validation(self):
        response = self.client.post(
            reverse('signup'),
            {
                'first_name': 'New',
                'last_name': 'Student',
                'username': 'newstudent',
                'email': 'new@example.com',
                'password': '123',
                'confirm_password': '123',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newstudent').exists())

    def test_signup_creates_user_with_names_and_student_group(self):
        response = self.client.post(
            reverse('signup'),
            {
                'first_name': 'Riya',
                'last_name': 'Sharma',
                'username': 'riyasharma',
                'email': 'riya@example.com',
                'password': 'StrongPassword123!',
                'confirm_password': 'StrongPassword123!',
            },
        )
        self.assertRedirects(response, reverse('login'))
        user = User.objects.get(username='riyasharma')
        self.assertEqual(user.first_name, 'Riya')
        self.assertEqual(user.last_name, 'Sharma')
        self.assertTrue(user.groups.filter(name='Student').exists())
