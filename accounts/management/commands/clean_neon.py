"""
Management command: python manage.py clean_neon
Wipes ALL project data, attendance, material entries, daily notes.
Keeps: users (hemant + mukesh), employees, suppliers.
Run once after deploy to start fresh.
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Wipe all project/attendance/material data. Keep users, employees, suppliers.'

    def handle(self, *args, **kwargs):
        from projects.models import Project, DailyNote
        from attendance.models import Attendance
        from materials.models import MaterialEntry

        a = Attendance.objects.all().delete()
        self.stdout.write(f'Attendance deleted: {a[0]}')

        m = MaterialEntry.objects.all().delete()
        self.stdout.write(f'MaterialEntry deleted: {m[0]}')

        n = DailyNote.objects.all().delete()
        self.stdout.write(f'DailyNote deleted: {n[0]}')

        p = Project.objects.all().delete()
        self.stdout.write(f'Projects deleted: {p[0]}')

        self.stdout.write(self.style.SUCCESS(
            '✅ Database cleaned. Users, Employees and Suppliers are intact.'
        ))
