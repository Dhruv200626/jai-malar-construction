from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Attendance
from employees.models import Employee
from projects.models import Project
from accounts.decorators import admin_required


# ─────────────────────────────────────────────────────────────────
# Attendance List
# ─────────────────────────────────────────────────────────────────
@login_required
def attendance_list(request):
    today  = timezone.now().date().isoformat()
    date_f = request.GET.get('date', today)
    proj_id= request.GET.get('project', '')
    status = request.GET.get('status', '')
    q      = request.GET.get('q', '')

    qs = Attendance.objects.select_related('employee', 'project').filter(date=date_f)
    if proj_id:
        qs = qs.filter(project_id=proj_id)
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(employee__full_name__icontains=q)

    summary = {
        'total':    qs.count(),
        'present':  qs.filter(status='present').count(),
        'half_day': qs.filter(status='half_day').count(),
        'absent':   qs.filter(status='absent').count(),
        'salary':   qs.aggregate(t=Sum('salary'))['t'] or 0,
        'paid':     qs.aggregate(t=Sum('paid'))['t'] or 0,
        'unpaid':   qs.aggregate(t=Sum('unpaid'))['t'] or 0,
    }

    paginator = Paginator(qs, 30)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'attendance/list.html', {
        'page_title': 'Attendance',
        'attendances': page,
        'summary': summary,
        'date_filter': date_f,
        'projects': Project.objects.filter(created_by=request.user, status='active'),
        'status_choices': Attendance.STATUS_CHOICES,
        'q': q, 'project_id': proj_id, 'status': status,
    })


# ─────────────────────────────────────────────────────────────────
# Mark Attendance  — pick date + project, mark all employees
# ─────────────────────────────────────────────────────────────────
@login_required
def mark_attendance(request):
    projects = Project.objects.filter(created_by=request.user, status='active')
    today    = timezone.now().date().isoformat()
    selected_project = request.GET.get('project', '')
    selected_date    = request.GET.get('date', today)

    if request.method == 'POST':
        project_id   = request.POST.get('project')
        date         = request.POST.get('date', today)
        employee_ids = request.POST.getlist('employee_ids')
        statuses     = request.POST.getlist('statuses')
        paids        = request.POST.getlist('paids')
        remarks_list = request.POST.getlist('remarks')

        saved = 0
        for i, emp_id in enumerate(employee_ids):
            try:
                emp    = Employee.objects.get(pk=emp_id)
                status = statuses[i] if i < len(statuses) else 'present'
                paid   = float(paids[i]) if i < len(paids) and paids[i] else 0
                remark = remarks_list[i] if i < len(remarks_list) else ''

                att, _ = Attendance.objects.get_or_create(
                    employee_id=emp_id, project_id=project_id, date=date,
                    defaults={'status': status, 'paid': paid, 'remarks': remark}
                )
                # Always update (handles edit scenario)
                att.status  = status
                att.paid    = paid
                att.remarks = remark
                att.save()   # triggers auto salary + unpaid calculation
                saved += 1
            except Exception:
                continue

        messages.success(request, f'Attendance saved for {saved} employees on {date}.')
        return redirect(f"{request.path}?project={project_id}&date={date}")

    # GET — load employees + existing attendance
    employees = []
    if selected_project:
        employees = Employee.objects.filter(
            created_by=request.user, status='active'
        ).order_by('full_name')
        # Attach today's attendance to each employee
        existing = {
            a.employee_id: a
            for a in Attendance.objects.filter(
                project_id=selected_project, date=selected_date
            )
        }
        for emp in employees:
            emp.today_att = existing.get(emp.pk)

    return render(request, 'attendance/mark.html', {
        'page_title':        'Mark Attendance',
        'projects':          projects,
        'employees':         employees,
        'today':             today,
        'selected_project':  selected_project,
        'selected_date':     selected_date,
        'status_choices':    Attendance.STATUS_CHOICES,
    })


# ─────────────────────────────────────────────────────────────────
# Delete single attendance record
# ─────────────────────────────────────────────────────────────────
@login_required
def attendance_delete(request, pk):
    att = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        att.delete()
        messages.success(request, 'Attendance record deleted.')
    return redirect('attendance:list')


# ─────────────────────────────────────────────────────────────────
# Update paid amount for an attendance record (AJAX-friendly POST)
# ─────────────────────────────────────────────────────────────────
@login_required
def attendance_pay(request, pk):
    att = get_object_or_404(Attendance, pk=pk)
    if request.method == 'POST':
        try:
            att.paid = float(request.POST.get('paid', 0))
            att.save()
            messages.success(request, 'Payment updated.')
        except Exception as e:
            messages.error(request, f'Error: {e}')
    return redirect(request.META.get('HTTP_REFERER', 'attendance:list'))
