from django.db import models
from suppliers.models import Supplier
from projects.models import Project
from django.conf import settings


class MaterialEntry(models.Model):
    """One delivery / issue of a material — always linked to a project."""

    UNIT_CHOICES = [
        ('bags',        'Bags'),
        ('kg',          'Kg'),
        ('ton',         'Ton'),
        ('pieces',      'Pieces'),
        ('meter',       'Meter'),
        ('sqft',        'Sqft'),
        ('litre',       'Litre'),
        ('cubic_meter', 'Cubic Meter'),
        ('nos',         'Nos'),
        ('truck',       'Truck'),
        ('brass',       'Brass'),
        ('rft',         'Rft'),
    ]

    supplier   = models.ForeignKey(Supplier, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name='material_entries')
    project    = models.ForeignKey(Project,  on_delete=models.CASCADE,
                                   related_name='material_entries')
    material_name = models.CharField(max_length=200, help_text='e.g. Brick, Cement, Sand')
    unit       = models.CharField(max_length=20, choices=UNIT_CHOICES, default='pieces')
    quantity   = models.DecimalField(max_digits=12, decimal_places=2)
    date       = models.DateField()
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    amount     = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    paid       = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    unpaid     = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    remarks    = models.CharField(max_length=500, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='material_entries'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'material_entries'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.material_name} | {self.project.name} | {self.date}"

    def save(self, *args, **kwargs):
        # Auto-calculate amount and unpaid
        self.amount = round(float(self.quantity) * float(self.price_per_unit), 2)
        self.unpaid = max(0, round(float(self.amount) - float(self.paid), 2))
        super().save(*args, **kwargs)
