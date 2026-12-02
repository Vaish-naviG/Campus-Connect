from django.urls import path
from . import views

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('clubs/', views.clubs, name='clubs'),
    path('membership/', views.membership, name='membership'),
    path('update-membership/<int:membership_id>/', views.update_membership_status, name='update_membership_status'),

    # Activity Registration & Membership shortcut
    path('register-activity/<int:activity_id>/', views.register_activity, name='register_activity'),
    path('cancel-activity/<int:activity_id>/', views.cancel_activity, name='cancel_activity'),
    path('join-club/<int:club_id>/', views.join_club, name='join_club'),

    # Signup, Login and Logout
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Club CRUD operations
    path('add-club/', views.add_club, name='add_club'),
    path('edit-club/<int:club_id>/', views.edit_club, name='edit_club'),
    path('delete-club/<int:club_id>/', views.delete_club, name='delete_club'),

    # Activity CRUD operations (Admin)
    path('add-activity/', views.add_activity, name='add_activity'),
    path('edit-activity/<int:activity_id>/', views.edit_activity, name='edit_activity'),
    path('delete-activity/<int:activity_id>/', views.delete_activity, name='delete_activity'),

    # Announcements
    path('announcements/', views.announcements, name='announcements'),

    # File Upload and Download
    path('documents/', views.documents, name='documents'),
    path('documents/upload/', views.upload_document, name='upload_document'),
    path('documents/download/<int:document_id>/', views.download_document, name='download_document'),
    path('documents/delete/<int:document_id>/', views.delete_document, name='delete_document'),

    # Dashboard, Profile, and Admin Registrations
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('profile/upload/', views.upload_profile_image, name='upload_profile_image'),
    path('profile/delete/', views.delete_profile_image, name='delete_profile_image'),
    path('activity-registrations/', views.all_activity_registrations, name='all_activity_registrations'),
]
