from django.db import models
from django.utils import timezone
from employees.models import Employee
from projects.models import Project


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('present',  'Present'),
        ('half_day', 'Half Day'),
        ('absent',   'Absent'),
    ]

    employee   = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='attendances')
    project    = models.ForeignKey(Project,  on_delete=models.CASCADE, related_name='attendances')
    date       = models.DateField(default=timezone.now)
    status     = models.CharField(max_length=10, choices=STATUS_CHOICES, default='present')

    # salary auto-calculated: present = daily_wage, half_day = daily_wage/2, absent = 0
    salary     = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid       = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unpaid     = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    remarks    = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'attendance'
        unique_together = ('employee', 'date', 'project')
        ordering = ['-date', 'employee__full_name']

    def __str__(self):
        return f"{self.employee.full_name} | {self.project.name} | {self.date} | {self.status}"

    def save(self, *args, **kwargs):
        # Auto-calculate salary from daily_wage + status
        wage = float(self.employee.daily_wage)
        if self.status == 'present':
            self.salary = wage
        elif self.status == 'half_day':
            self.salary = round(wage / 2, 2)
        else:
            self.salary = 0
        # unpaid = salary - paid  (clamp to 0)
        self.unpaid = max(0, float(self.salary) - float(self.paid))
        super().save(*args, **kwargs)
