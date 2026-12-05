import os
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import Group, User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    ActivityForm,
    AnnouncementForm,
    ClubForm,
    DocumentForm,
    MembershipForm,
    ProfileImageForm,
)
from .models import (
    Activity,
    ActivityRegistration,
    Announcement,
    Club,
    Document,
    Membership,
    Profile,
)

DEFAULT_PROFILE_IMAGE_NAME = 'default.png'

DEFAULT_PROFILE_IMAGE_URL = "https://res.cloudinary.com/xwo6dwnv/image/upload/v1796307802/default.png"
LEGACY_DEFAULT_IMAGE_NAMES = {
    'media/profile_images/default_qewkcj',
    'default.png',
}

# CHECK ADMIN ROLE
def is_admin(user):
    return user.is_superuser or user.groups.filter(name='Admin').exists()


# HOME PAGE
def home(request):
    return render(
        request,
        'clubmembership/index.html',
        {'is_admin': request.user.is_authenticated and is_admin(request.user)},
    )


# MEMBERSHIP PAGE
@login_required
def membership(request):
    admin_user = is_admin(request.user)
    initial_data = {}
    preselected_club = request.GET.get('club', '').strip()
    if preselected_club.isdigit() and Club.objects.filter(id=int(preselected_club)).exists():
        initial_data['club'] = int(preselected_club)

    if request.method == 'POST':
        if admin_user:
            messages.error(request, 'Administrators cannot request club membership.')
            return redirect('membership')

        form = MembershipForm(request.POST)
        if form.is_valid():
            club = form.cleaned_data['club']
            reason = form.cleaned_data['reason']
            existing = Membership.objects.filter(student=request.user, club=club).first()

            if existing:
                if existing.status == 'Approved':
                    messages.info(request, 'You are already a registered member of this club.')
                elif existing.status == 'Pending':
                    messages.info(request, 'Your membership request is already pending.')
                else:
                    # Rejected earlier, so allow re-applying
                    existing.reason = reason
                    existing.agreed_to_rules = True
                    existing.status = 'Pending'
                    existing.joined_at = timezone.now()
                    existing.save()
                    messages.success(request, 'Your new membership request has been submitted successfully!')
            else:
                # First-time request (create a new pending membership)
                Membership.objects.create(
                    student=request.user,
                    club=club,
                    reason=reason,
                    agreed_to_rules=True,
                    status='Pending',
                )
                messages.success(request, 'Your membership request has been submitted successfully!')

            return redirect('membership')  
    else:
        form = MembershipForm(initial=initial_data)

    if admin_user:
        memberships = Membership.objects.select_related('student', 'club').order_by('-joined_at')
    else:
        memberships = Membership.objects.filter(student=request.user).select_related('club').order_by('-joined_at')

    context = {
        'form': form,
        'clubs': Club.objects.all().order_by('name'),
        'memberships': memberships,
        'is_admin': admin_user,
    }
    return render(request, 'clubmembership/membership.html', context)

# DISPLAY ALL CLUBS AND ACTIVITIES
@login_required
def clubs(request):
    club_list = Club.objects.all().order_by('name')
    activities = Activity.objects.select_related('club').filter(date__gte=timezone.now()).order_by('date')

    registered_activities = ActivityRegistration.objects.filter(
        student=request.user,
        status='Registered',
    ).select_related('activity', 'activity__club')

    approved_club_ids = list(
        Membership.objects.filter(
            student=request.user,
            status='Approved',
        ).values_list('club_id', flat=True)
    )

    registered_activity_ids = list(
        registered_activities.values_list('activity_id', flat=True)
    )

    context = {
        'clubs': club_list,
        'activities': activities,
        'registered_activities': registered_activities,
        'approved_club_ids': approved_club_ids,
        'registered_activity_ids': registered_activity_ids,
        'is_admin': is_admin(request.user),
    }
    return render(request, 'clubmembership/clubs.html', context)


# STUDENT SHORTCUT TO PRE-SELECT A CLUB ON MEMBERSHIP PAGE
@login_required
@require_POST
def join_club(request, club_id):
    get_object_or_404(Club, id=club_id)
    return redirect(f"{reverse('membership')}?club={club_id}")


# ADMIN - APPROVE OR REJECT MEMBERSHIP REQUEST
@login_required
@user_passes_test(is_admin, login_url='home')
@require_POST
def update_membership_status(request, membership_id):
    membership_obj = get_object_or_404(Membership, id=membership_id)
    new_status = request.POST.get('status')

    if new_status in ['Approved', 'Rejected']:
        membership_obj.status = new_status
        membership_obj.save()
        messages.success(request, f'Membership request {new_status.lower()} successfully!')
    else:
        messages.error(request, 'Invalid membership status.')

    return redirect('membership')


# ANNOUNCEMENTS - ADMIN CAN POST, EVERYONE CAN VIEW
@login_required
def announcements(request):
    admin_user = is_admin(request.user)

    if request.method == 'POST':
        if not admin_user:
            messages.error(request, 'You are not allowed to post announcements.')
            return redirect('announcements')

        form = AnnouncementForm(request.POST)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.posted_by = request.user
            announcement.save()
            messages.success(request, 'Announcement posted successfully!')
            return redirect('announcements')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = AnnouncementForm()

    announcement_list = Announcement.objects.select_related('club', 'posted_by').order_by('-created_at')
    context = {
        'form': form,
        'announcements': announcement_list,
        'clubs': Club.objects.all().order_by('name'),
        'is_admin': admin_user,
    }
    return render(request, 'clubmembership/announcements.html', context)


# CREATE - ADD A NEW CLUB
@login_required
@user_passes_test(is_admin, login_url='home')
def add_club(request):
    if request.method == 'POST':
        form = ClubForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Club added successfully!')
            return redirect('clubs')
    else:
        form = ClubForm()

    return render(
        request,
        'clubmembership/club_form.html',
        {'form': form, 'is_admin': True},
    )


# UPDATE - EDIT A CLUB
@login_required
@user_passes_test(is_admin, login_url='home')
def edit_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if request.method == 'POST':
        form = ClubForm(request.POST, instance=club)
        if form.is_valid():
            form.save()
            messages.success(request, 'Club updated successfully!')
            return redirect('clubs')
    else:
        form = ClubForm(instance=club)

    return render(
        request,
        'clubmembership/club_form.html',
        {'form': form, 'club': club, 'is_admin': True},
    )


# DELETE - DELETE A CLUB
@login_required
@user_passes_test(is_admin, login_url='home')
def delete_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)

    if request.method == 'POST':
        club.delete()
        messages.success(request, 'Club deleted successfully!')
        return redirect('clubs')

    return render(
        request,
        'clubmembership/club_confirm_delete.html',
        {'club': club, 'is_admin': True},
    )


# CREATE - ADD A NEW ACTIVITY (ADMIN)
@login_required
@user_passes_test(is_admin, login_url='home')
def add_activity(request):
    if request.method == 'POST':
        form = ActivityForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity added successfully!')
            return redirect('clubs')
    else:
        form = ActivityForm()

    return render(
        request,
        'clubmembership/activity_form.html',
        {'form': form, 'is_admin': True},
    )


# UPDATE - EDIT AN ACTIVITY (ADMIN)
@login_required
@user_passes_test(is_admin, login_url='home')
def edit_activity(request, activity_id):
    activity = get_object_or_404(Activity, id=activity_id)

    if request.method == 'POST':
        form = ActivityForm(request.POST, instance=activity)
        if form.is_valid():
            form.save()
            messages.success(request, 'Activity updated successfully!')
            return redirect('clubs')
    else:
        form = ActivityForm(instance=activity)

    return render(
        request,
        'clubmembership/activity_form.html',
        {'form': form, 'activity': activity, 'is_admin': True},
    )


# DELETE - DELETE AN ACTIVITY (ADMIN)
@login_required
@user_passes_test(is_admin, login_url='home')
def delete_activity(request, activity_id):
    activity = get_object_or_404(Activity, id=activity_id)

    if request.method == 'POST':
        activity.delete()
        messages.success(request, 'Activity deleted successfully!')
        return redirect('clubs')

    return render(
        request,
        'clubmembership/activity_confirm_delete.html',
        {'activity': activity, 'is_admin': True},
    )


# USER SIGNUP

def signup(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if not first_name or not last_name:
            messages.error(request, 'Please enter your first and last name.')

        elif not username or not email or not password:
            messages.error(request, 'Please fill in all required fields.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, 'Username already exists.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already exists.')

        else:
            try:
                validate_password(
                    password,
                    user=User(
                        username=username,
                        email=email,
                        first_name=first_name,
                        last_name=last_name,
                    ),
                )
            except ValidationError as exc:
                for err in exc.messages:
                    messages.error(request, err)
                return render(request, 'clubmembership/signup.html')

            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            student_group, created = Group.objects.get_or_create(
                name='Student'
            )
            user.groups.add(student_group)

            messages.success(request, 'Account created successfully!')
            return redirect('login')

    return render(request, 'clubmembership/signup.html')


# USER LOGIN
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            Profile.objects.get_or_create(user=user)
            login(request, user)

            request.session['username'] = user.username
            request.session['login_time'] = timezone.localtime().strftime('%d-%m-%Y %H:%M:%S')
            request.session['dashboard_visits'] = 0

            messages.success(request, 'Login successful. Welcome!')

            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)

            return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'clubmembership/login.html')


# USER LOGOUT
@login_required
def user_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out successfully.')
    return redirect('home')


# DISPLAY DOCUMENTS
@login_required
def documents(request):
    document_list = Document.objects.select_related('uploaded_by').order_by('-uploaded_at')
    context = {
        'documents': document_list,
        'is_admin': is_admin(request.user),
        'form': DocumentForm(),
    }
    return render(request, 'clubmembership/documents.html', context)


# UPLOAD DOCUMENT
@login_required
@user_passes_test(is_admin, login_url='home')
def upload_document(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.uploaded_by = request.user
            document.save()
            messages.success(request, 'Document uploaded successfully!')
            return redirect('documents')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = DocumentForm()

    return render(
        request,
        'clubmembership/documents.html',
        {
            'documents': Document.objects.select_related('uploaded_by').order_by('-uploaded_at'),
            'is_admin': True,
            'form': form,
        },
    )



# DOWNLOAD DOCUMENT
@login_required
def download_document(request, document_id):
    document = get_object_or_404(Document, id=document_id)

    if not document.file:
        raise Http404("Document file not found.")

    try:
        file_url = document.file.url
    except Exception:
        raise Http404("Unable to access the document.")

    return redirect(file_url)


# DELETE DOCUMENT
@login_required
@user_passes_test(is_admin, login_url='home')
@require_POST
def delete_document(request, document_id):
    document = get_object_or_404(Document, id=document_id)
    if document.file:
        document.file.delete(save=False)
    document.delete()
    messages.success(request, 'Document deleted successfully!')
    return redirect('documents')


# DASHBOARD - SESSION AND COOKIE IMPLEMENTATION
@login_required
def dashboard(request):
    visits = request.session.get('dashboard_visits', 0) + 1
    request.session['dashboard_visits'] = visits

    previous_visit = request.COOKIES.get('previous_dashboard_visit') or None
    current_visit = timezone.localtime().strftime('%d-%m-%Y %H:%M:%S')

    context = {
        'username': request.user.username,
        'visits': visits,
        'previous_visit': previous_visit,
        'theme': request.COOKIES.get('preferred_theme', 'light'),
        'is_admin': is_admin(request.user),
    }

    response = render(request, 'clubmembership/dashboard.html', context)
    response.set_cookie(
        'previous_dashboard_visit',
        current_visit,
        max_age=60 * 60 * 24 * 30,
    )
    return response


# DISPLAY USER PROFILE
@login_required
def profile(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    image_name = user_profile.image.name if user_profile.image else ''

    if image_name in LEGACY_DEFAULT_IMAGE_NAMES or not image_name:
        profile_image_url = DEFAULT_PROFILE_IMAGE_URL

        # Correct old database image references
        if image_name != DEFAULT_PROFILE_IMAGE_NAME:
            user_profile.image = DEFAULT_PROFILE_IMAGE_NAME
            user_profile.save(update_fields=['image'])

    elif user_profile.image.storage.exists(image_name):
        profile_image_url = user_profile.image.url

    else:
        profile_image_url = DEFAULT_PROFILE_IMAGE_URL

    return render(
        request,
        'clubmembership/profile.html',
        {
            'profile': user_profile,
            'profile_image_url': profile_image_url,
            'default_image_url': DEFAULT_PROFILE_IMAGE_URL,
            'form': ProfileImageForm(),
            'is_admin': is_admin(request.user),
        },
    )

# UPLOAD OR UPDATE PROFILE IMAGE
@login_required
@require_POST
def upload_profile_image(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    old_image_name = user_profile.image.name if user_profile.image else None

    form = ProfileImageForm(request.POST, request.FILES, instance=user_profile)

    if form.is_valid():

        if old_image_name and old_image_name not in LEGACY_DEFAULT_IMAGE_NAMES:
            user_profile.image.storage.delete(old_image_name)

        form.save()
        messages.success(request, 'Profile image updated successfully!')

    else:
        for error_list in form.errors.values():
            for err in error_list:
                messages.error(request, err)

    return redirect('profile')
# DELETE PROFILE IMAGE
@login_required
@require_POST
def delete_profile_image(request):
    user_profile, _ = Profile.objects.get_or_create(user=request.user)

    old_image_name = user_profile.image.name if user_profile.image else None

    if old_image_name and old_image_name not in LEGACY_DEFAULT_IMAGE_NAMES:
        user_profile.image.storage.delete(old_image_name)

    user_profile.image = DEFAULT_PROFILE_IMAGE_NAME
    user_profile.save()

    messages.success(request, 'Profile image deleted successfully!')

    return redirect('profile')
# ADMIN - VIEW ALL ACTIVITY REGISTRATIONS
@login_required
@user_passes_test(is_admin, login_url='home')
def all_activity_registrations(request):
    clubs_list = Club.objects.all().order_by('name')
    selected_club = request.GET.get('club', '').strip()

    registrations = ActivityRegistration.objects.select_related(
        'student',
        'activity',
        'activity__club',
    ).order_by('-registered_at')

    if selected_club.isdigit():
        registrations = registrations.filter(activity__club_id=int(selected_club))
    else:
        selected_club = ''

    return render(
        request,
        'clubmembership/admin_activity_registrations.html',
        {
            'registrations': registrations,
            'clubs': clubs_list,
            'selected_club': selected_club,
            'is_admin': True,
        },
    )


# STUDENT - REGISTER FOR AN ACTIVITY (AJAX / FETCH API)
@login_required
@require_POST
def register_activity(request, activity_id):
    if is_admin(request.user):
        return JsonResponse(
            {'success': False, 'message': 'Administrators cannot register for activities.'},
            status=403,
        )

    activity = get_object_or_404(Activity.objects.select_related('club'), id=activity_id)

    approved_membership = Membership.objects.filter(
        student=request.user,
        club=activity.club,
        status='Approved',
    ).exists()

    if not approved_membership:
        return JsonResponse(
            {
                'success': False,
                'message': 'You must have approved membership in this club to register for its activities.',
            },
            status=403,
        )

    existing_registration = ActivityRegistration.objects.filter(
        student=request.user,
        activity=activity,
    ).first()

    if existing_registration and existing_registration.status == 'Registered':
        return JsonResponse(
            {'success': False, 'message': 'You are already registered for this activity.'},
            status=400,
        )

    registered_count = ActivityRegistration.objects.filter(
        activity=activity,
        status='Registered',
    ).count()

    if registered_count >= activity.capacity:
        return JsonResponse(
            {'success': False, 'message': 'Sorry, this activity is full.'},
            status=400,
        )

    if existing_registration:
        existing_registration.status = 'Registered'
        existing_registration.save()
    else:
        ActivityRegistration.objects.create(
            student=request.user,
            activity=activity,
            status='Registered',
        )

    return JsonResponse(
        {
            'success': True,
            'message': f'Successfully registered for {activity.title}',
            'activity': {
                'id': activity.id,
                'title': activity.title,
                'club': activity.club.name,
                'date': timezone.localtime(activity.date).strftime('%d-%m-%Y %H:%M'),
                'venue': activity.venue,
                'status': 'Registered',
            },
        }
    )


# STUDENT - CANCEL ACTIVITY REGISTRATION
@login_required
@require_POST
def cancel_activity(request, activity_id):
    registration = get_object_or_404(
        ActivityRegistration,
        student=request.user,
        activity_id=activity_id,
        status='Registered',
    )
    registration.status = 'Cancelled'
    registration.save()
    messages.success(request, f'Cancelled registration for {registration.activity.title}.')
    return redirect('clubs')
