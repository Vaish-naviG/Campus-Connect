from django.db import migrations


def update_default_image(apps, schema_editor):
    Profile = apps.get_model('clubmembership', 'Profile')

    Profile.objects.filter(
        image='profile_images/default.png'
    ).update(
        image='media/profile_images/default_qewkcj'
    )


class Migration(migrations.Migration):

    dependencies = [
        ('clubmembership', '0008_alter_profile_image'),
    ]

    operations = [
        migrations.RunPython(
            update_default_image,
            migrations.RunPython.noop
        ),
    ]