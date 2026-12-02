from django.contrib import admin
from .models import (
    Club,
    Document,
    Activity,
    Membership,
    ActivityRegistration,
    Announcement,
    Profile,
)


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    search_fields = ('name', 'category')


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('title', 'club', 'date', 'venue', 'capacity')
    list_filter = ('club', 'date')
    search_fields = ('title', 'venue')


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('student', 'club', 'status', 'agreed_to_rules', 'joined_at')
    list_filter = ('status', 'club')
    search_fields = ('student__username', 'club__name')


@admin.register(ActivityRegistration)
class ActivityRegistrationAdmin(admin.ModelAdmin):
    list_display = ('student', 'activity', 'status', 'registered_at')
    list_filter = ('status', 'activity__club')
    search_fields = ('student__username', 'activity__title')


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'club', 'posted_by', 'created_at')
    list_filter = ('club', 'created_at')
    search_fields = ('title', 'message')


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_by', 'uploaded_at')
    search_fields = ('title', 'uploaded_by__username')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'image')
    search_fields = ('user__username',)
