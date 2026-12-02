from django.apps import AppConfig


class ClubmembershipConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'clubmembership'

    def ready(self):
        import clubmembership.signals