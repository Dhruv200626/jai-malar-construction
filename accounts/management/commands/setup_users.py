"""
Management command: python manage.py setup_users
Runs on Render after deploy to set up the two authorised users.
"""
from django.core.management.base import BaseCommand
from accounts.models import User


class Command(BaseCommand):
    help = 'Create / reset the two authorised users (hemant + mukesh)'

    def handle(self, *args, **kwargs):

        # Remove every other user so only these two exist
        User.objects.exclude(
            email__in=[
                'hemantmohite071193@gmail.com',
                'mukeshmohite@gmail.com',
            ]
        ).delete()
        self.stdout.write('Old users removed.')

        # Hemant
        u1, c1 = User.objects.get_or_create(email='hemantmohite071193@gmail.com')
        u1.username   = 'hemant'
        u1.first_name = 'Hemant'
        u1.last_name  = 'Mohite'
        u1.is_active  = True
        u1.is_superuser = True
        u1.is_staff   = True
        u1.set_password('Hemant@1234')
        u1.save()
        self.stdout.write(f"{'Created' if c1 else 'Updated'}: {u1.email}")

        # Mukesh
        u2, c2 = User.objects.get_or_create(email='mukeshmohite@gmail.com')
        u2.username   = 'mukesh'
        u2.first_name = 'Mukesh'
        u2.last_name  = 'Mohite'
        u2.is_active  = True
        u2.is_superuser = True
        u2.is_staff   = True
        u2.set_password('Mukesh@1234')
        u2.save()
        self.stdout.write(f"{'Created' if c2 else 'Updated'}: {u2.email}")

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Users ready:\n'
            '  hemantmohite071193@gmail.com  →  Hemant@1234\n'
            '  mukeshmohite@gmail.com        →  Mukesh@1234\n'
        ))
