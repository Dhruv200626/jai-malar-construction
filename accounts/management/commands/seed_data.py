"""
Management command: python manage.py seed_data
Seeds employees and suppliers if they don't exist yet.
"""
from django.core.management.base import BaseCommand
from employees.models import Employee
from suppliers.models import Supplier
from accounts.models import User


EMPLOYEES = [
    "Pankaj Mistry", "Ramesh Mistry", "Atul", "Kalu", "Sunil", "Shankar",
    "Pradip", "Kishan", "Papu", "Kiran", "Umesh", "Mehul",
    "Ashish Nagvashi", "Santosh", "Karsan", "Ashish Vadu", "Ruchita Vadu",
    "Sayatri", "Vasru Bhimra", "Ramila", "Shalu", "Raadku Harpati",
    "Baarki", "Gajru Vavi", "Baby", "Kalpana", "Vanjara", "Shanti",
    "Gita", "Kalpana Kosbad", "Sangita", "Vanjara 2", "Sonali", "Parvati",
    "Yamu", "Surekha", "Renuka", "Terubai",
]

SUPPLIERS = [
    "Sai Fabrication Work (Rameshwar)",
    "Gupta Traders (Mukesh Gupta)",
    "Kakarya (Kirti)",
    "Rajesh Mohite",
    "Shibhu Dhodi",
    "Pravin Machhi",
    "Ramu Pagi",
    "Vinod Medha",
    "Rahul Patkar",
    "Sahkar Khedva",
    "Jivlya Umbersada",
    "Sunil",
]


class Command(BaseCommand):
    help = 'Seed employees and suppliers into the database'

    def handle(self, *args, **kwargs):
        admin = User.objects.filter(is_superuser=True).first()
        if not admin:
            self.stdout.write(self.style.ERROR('No superuser found. Run setup_users first.'))
            return

        # Employees
        emp_created = 0
        for name in EMPLOYEES:
            if not Employee.objects.filter(full_name=name, created_by=admin).exists():
                Employee.objects.create(
                    full_name=name, phone='', daily_wage=0,
                    employee_type='labour', status='active', created_by=admin,
                )
                emp_created += 1
        self.stdout.write(f'Employees created: {emp_created}  total: {Employee.objects.filter(created_by=admin).count()}')

        # Suppliers
        sup_created = 0
        for name in SUPPLIERS:
            if not Supplier.objects.filter(name=name).exists():
                Supplier.objects.create(
                    name=name, phone='', is_active=True, created_by=admin,
                )
                sup_created += 1
        self.stdout.write(f'Suppliers created: {sup_created}  total: {Supplier.objects.filter(is_active=True).count()}')

        self.stdout.write(self.style.SUCCESS('✅ Seed complete!'))
