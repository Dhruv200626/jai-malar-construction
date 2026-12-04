from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        ('attendance', '0001_initial'),
        ('employees', '0004_remove_employee_address_and_more'),
        ('projects', '0003_remove_project_actual_end_date_remove_project_client_and_more'),
    ]

    operations = [
        # 1. Drop columns that no longer exist in the new model
        migrations.RemoveField(model_name='attendance', name='check_in'),
        migrations.RemoveField(model_name='attendance', name='check_out'),
        migrations.RemoveField(model_name='attendance', name='working_hours'),
        migrations.RemoveField(model_name='attendance', name='overtime_hours'),
        migrations.RemoveField(model_name='attendance', name='marked_by'),

        # 2. Add new fields (nullable first, fill, then constrain where needed)
        migrations.AddField(
            model_name='attendance',
            name='salary',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
        migrations.AddField(
            model_name='attendance',
            name='paid',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),
        migrations.AddField(
            model_name='attendance',
            name='unpaid',
            field=models.DecimalField(decimal_places=2, default=0, max_digits=10),
        ),

        # 3. Make project non-nullable — existing NULL rows get deleted first via RunPython
        migrations.RunSQL(
            sql="DELETE FROM attendance WHERE project_id IS NULL",
            reverse_sql=migrations.RunSQL.noop,
        ),
        migrations.AlterField(
            model_name='attendance',
            name='project',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='attendances',
                to='projects.project',
            ),
        ),

        # 4. Update status choices
        migrations.AlterField(
            model_name='attendance',
            name='status',
            field=models.CharField(
                choices=[('present', 'Present'), ('half_day', 'Half Day'), ('absent', 'Absent')],
                default='present',
                max_length=10,
            ),
        ),

        # 5. Update unique_together
        migrations.AlterUniqueTogether(
            name='attendance',
            unique_together={('employee', 'date', 'project')},
        ),
    ]
