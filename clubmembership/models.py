
from django.db import models
from django.conf import settings
from django.db.models import Q
from django.contrib.auth.models import User
from cloudinary_storage.storage import MediaCloudinaryStorage, RawMediaCloudinaryStorage
# 1. CLUB MODEL
class Club(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100)
    description = models.TextField()
    image = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.name


# 2. DOCUMENT MODEL
class Document(models.Model):
    title = models.CharField(max_length=100)

    file = models.FileField(
    upload_to='documents/',
    storage=RawMediaCloudinaryStorage()
    )

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# 3. ACTIVITY MODEL
class Activity(models.Model):
    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name='activities'
    )

    title = models.CharField(max_length=150)
    description = models.TextField()
    date = models.DateTimeField()
    venue = models.CharField(max_length=150)
    capacity = models.IntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(capacity__gt=0),
                name='activity_capacity_positive'
            )
        ]

    def __str__(self):
        return self.title


# 4. MEMBERSHIP MODEL
class Membership(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    club = models.ForeignKey(Club, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='Pending')

    reason = models.TextField(
        blank=False,
        help_text="Why do you want to join this club?"
    )

    agreed_to_rules = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'club'],
                name='unique_student_club'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.club.name}"


# 5. ACTIVITY REGISTRATION MODEL
class ActivityRegistration(models.Model):

    STATUS_CHOICES = [
        ('Registered', 'Registered'),
        ('Cancelled', 'Cancelled'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='activity_registrations'
    )

    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='registrations'
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
    max_length=20,
    choices=STATUS_CHOICES,
    default='Registered',
    db_default='Registered'
 )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'activity'],
                name='unique_student_activity'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.activity.title}"


# 6. ANNOUNCEMENT MODEL
class Announcement(models.Model):

    club = models.ForeignKey(
        Club,
        on_delete=models.CASCADE,
        related_name='announcements'
    )

    title = models.CharField(max_length=150)
    message = models.TextField()

    posted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='club_announcements'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    image = models.ImageField(
    upload_to='profile_images/',
    default='media/profile_images/default_qewkcj',
    storage=MediaCloudinaryStorage()
    )

    def __str__(self):
        return self.user.username
