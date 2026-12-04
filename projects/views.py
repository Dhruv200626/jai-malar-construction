from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.utils import timezone
from .models import Project, DailyNote
from accounts.decorators import admin_required


# ─────────────────────────────────────────────────────────────────
# Project List
# ─────────────────────────────────────────────────────────────────
@login_required
def project_list(request):
    qs = Project.objects.filter(created_by=request.user).order_by('-created_at')
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(location__icontains=q))
    if status:
        qs = qs.filter(status=status)
    return render(request, 'projects/list.html', {
        'page_title': 'Projects',
        'projects': qs,
        'q': q, 'status': status,
        'status_choices': Project.STATUS_CHOICES,
        'counts': {
            'all':       Project.objects.filter(created_by=request.user).count(),
            'active':    Project.objects.filter(created_by=request.user, status='active').count(),
            'completed': Project.objects.filter(created_by=request.user, status='completed').count(),
        },
    })


# ─────────────────────────────────────────────────────────────────
# Add Project
# ─────────────────────────────────────────────────────────────────
@login_required
def project_add(request):
    if request.method == 'POST':
        try:
            p = Project()
            p.name       = request.POST['name'].strip()
            p.location   = request.POST['location'].strip()
            p.start_date = request.POST['start_date']
            p.status     = request.POST.get('status', 'active')
            p.budget     = request.POST.get('budget') or 0
            p.description = request.POST.get('description', '')
            p.created_by = request.user
            p.save()
            messages.success(request, f'Project "{p.name}" created.')
            return redirect('projects:detail', pk=p.pk)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'projects/form.html', {
        'page_title': 'Add Project',
        'status_choices': Project.STATUS_CHOICES,
    })


# ─────────────────────────────────────────────────────────────────
# Project Detail — 5 tabs: Workers, Materials, Expenses, Salary, Daily Note
# ─────────────────────────────────────────────────────────────────
@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)

    from materials.models import MaterialEntry
    from attendance.models import Attendance
    from employees.models import Employee

    # ── Workers tab ──────────────────────────────────────────
    # Distinct employees who have attendance records on this project
    worker_ids = Attendance.objects.filter(project=project).values_list('employee_id', flat=True).distinct()
    workers    = Employee.objects.filter(id__in=worker_ids)
    # Per-worker stats
    worker_stats = []
    for w in workers:
        att_qs = Attendance.objects.filter(project=project, employee=w)
        worker_stats.append({
            'employee':   w,
            'days_present': att_qs.filter(status='present').count(),
            'days_half':    att_qs.filter(status='half_day').count(),
            'days_absent':  att_qs.filter(status='absent').count(),
            'total_days':   att_qs.count(),
            'total_salary': att_qs.aggregate(t=Sum('salary'))['t'] or 0,
            'salary_paid':  att_qs.aggregate(t=Sum('paid'))['t'] or 0,
            'salary_unpaid':att_qs.aggregate(t=Sum('unpaid'))['t'] or 0,
        })

    # ── Materials tab ────────────────────────────────────────
    material_entries = MaterialEntry.objects.filter(project=project).select_related('supplier').order_by('-date')

    # ── Salary tab ───────────────────────────────────────────
    attendance_records = Attendance.objects.filter(project=project).select_related('employee').order_by('-date')

    # ── Daily Notes tab ──────────────────────────────────────
    daily_notes = DailyNote.objects.filter(project=project).order_by('-note_date')

    # ── Handle Daily Note POST ───────────────────────────────
    if request.method == 'POST' and request.POST.get('action') == 'save_note':
        note_date = request.POST.get('note_date')
        note_text = request.POST.get('note', '').strip()
        if note_date and note_text:
            obj, created = DailyNote.objects.update_or_create(
                project=project, note_date=note_date,
                defaults={'note': note_text, 'created_by': request.user}
            )
            messages.success(request, 'Note saved.')
        return redirect('projects:detail', pk=pk)

    if request.method == 'POST' and request.POST.get('action') == 'delete_note':
        note_id = request.POST.get('note_id')
        DailyNote.objects.filter(pk=note_id, project=project).delete()
        messages.success(request, 'Note deleted.')
        return redirect('projects:detail', pk=pk)

    return render(request, 'projects/detail.html', {
        'page_title':        project.name,
        'project':           project,
        'worker_stats':      worker_stats,
        'material_entries':  material_entries,
        'attendance_records': attendance_records,
        'daily_notes':       daily_notes,
        'today':             timezone.now().date().isoformat(),
    })


# ─────────────────────────────────────────────────────────────────
# Edit Project
# ─────────────────────────────────────────────────────────────────
@login_required
def project_edit(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        try:
            project.name       = request.POST['name'].strip()
            project.location   = request.POST['location'].strip()
            project.start_date = request.POST['start_date']
            project.status     = request.POST.get('status', 'active')
            project.budget     = request.POST.get('budget') or 0
            project.description = request.POST.get('description', '')
            project.save()
            messages.success(request, f'Project "{project.name}" updated.')
            return redirect('projects:detail', pk=project.pk)
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return render(request, 'projects/form.html', {
        'page_title': 'Edit Project',
        'project': project,
        'status_choices': Project.STATUS_CHOICES,
    })


# ─────────────────────────────────────────────────────────────────
# Delete Project
# ─────────────────────────────────────────────────────────────────
@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Project "{name}" deleted.')
    return redirect('projects:list')
