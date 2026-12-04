from django.db import models
from django.conf import settings


class Project(models.Model):
    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    name        = models.CharField(max_length=200)
    location    = models.CharField(max_length=300)
    start_date  = models.DateField()
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    budget      = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    description = models.TextField(blank=True)
    created_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='created_projects'
    )
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'projects'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    # ── live aggregated totals ──────────────────────────────

    @property
    def total_material_amount(self):
        from django.db.models import Sum
        return self.material_entries.aggregate(t=Sum('amount'))['t'] or 0

    @property
    def total_material_paid(self):
        from django.db.models import Sum
        return self.material_entries.aggregate(t=Sum('paid'))['t'] or 0

    @property
    def total_material_unpaid(self):
        return float(self.total_material_amount) - float(self.total_material_paid)

    @property
    def total_salary_amount(self):
        from django.db.models import Sum
        return self.attendances.aggregate(t=Sum('salary'))['t'] or 0

    @property
    def total_salary_paid(self):
        from django.db.models import Sum
        return self.attendances.aggregate(t=Sum('paid'))['t'] or 0

    @property
    def total_salary_unpaid(self):
        return float(self.total_salary_amount) - float(self.total_salary_paid)

    @property
    def total_expense(self):
        return float(self.total_material_amount) + float(self.total_salary_amount)

    @property
    def total_paid(self):
        return float(self.total_material_paid) + float(self.total_salary_paid)

    @property
    def total_unpaid(self):
        return float(self.total_material_unpaid) + float(self.total_salary_unpaid)

    def get_status_color(self):
        return {
            'planning': 'planning',
            'active': 'active',
            'on_hold': 'on-hold',
            'completed': 'completed',
            'cancelled': 'inactive',
        }.get(self.status, 'secondary')


class DailyNote(models.Model):
    """One text note per project per day."""
    project    = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='daily_notes')
    note_date  = models.DateField()
    note       = models.TextField()
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='daily_notes'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'daily_notes'
        ordering = ['-note_date']
        unique_together = ('project', 'note_date')

    def __str__(self):
        return f"{self.project.name} — {self.note_date}"
