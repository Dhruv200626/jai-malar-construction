from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.http import JsonResponse
from .models import Employee
from accounts.decorators import admin_required


# ─────────────────────────────────────────────────────────────────
# Employee List  — Excel-style inline-editable table
# ─────────────────────────────────────────────────────────────────
@login_required
def employee_list(request):

    # ── Bulk save (all rows at once) ─────────────────────────
    if request.method == 'POST' and request.POST.get('action') == 'bulk_save':
        ids         = request.POST.getlist('emp_id')
        names       = request.POST.getlist('full_name')
        phones      = request.POST.getlist('phone')
        wages       = request.POST.getlist('daily_wage')
        types       = request.POST.getlist('employee_type')
        statuses    = request.POST.getlist('status')
        saved = 0
        for i, eid in enumerate(ids):
            if not eid:          # new row (empty id)
                name = names[i].strip() if i < len(names) else ''
                if not name:
                    continue
                emp = Employee()
                emp.created_by = request.user
            else:
                try:
                    emp = Employee.objects.get(pk=int(eid))
                except Employee.DoesNotExist:
                    continue

            emp.full_name     = names[i].strip()   if i < len(names)   else emp.full_name
            emp.phone         = phones[i].strip()   if i < len(phones)  else ''
            emp.daily_wage    = wages[i]             if i < len(wages) and wages[i] else 0
            emp.employee_type = types[i]             if i < len(types)   else 'labour'
            emp.status        = statuses[i]          if i < len(statuses) else 'active'
            try:
                emp.save()
                saved += 1
            except Exception:
                continue
        messages.success(request, f'{saved} employees saved.')
        return redirect('employees:list')

    # ── Add new row ──────────────────────────────────────────
    if request.method == 'POST' and request.POST.get('action') == 'add_row':
        name = request.POST.get('full_name', '').strip()
        if name:
            try:
                Employee.objects.create(
                    full_name=name,
                    phone=request.POST.get('phone', '').strip(),
                    daily_wage=request.POST.get('daily_wage') or 0,
                    employee_type=request.POST.get('employee_type', 'labour'),
                    status=request.POST.get('status', 'active'),
                    created_by=request.user,
                )
                messages.success(request, f'"{name}" added.')
            except Exception as ex:
                messages.error(request, f'Error: {ex}')
        return redirect('employees:list')

    # ── Delete single employee ───────────────────────────────
    if request.method == 'POST' and request.POST.get('action') == 'delete':
        pk = request.POST.get('emp_pk')
        try:
            emp = Employee.objects.get(pk=pk)
            name = emp.full_name
            emp.delete()
            messages.success(request, f'"{name}" deleted.')
        except Employee.DoesNotExist:
            messages.error(request, 'Employee not found.')
        return redirect('employees:list')

    # ── GET — render table ───────────────────────────────────
    qs = Employee.objects.filter(created_by=request.user).order_by('full_name')
    q  = request.GET.get('q', '')
    if q:
        qs = qs.filter(Q(full_name__icontains=q) | Q(phone__icontains=q))

    return render(request, 'employees/list.html', {
        'page_title':     'Employees',
        'employees':      qs,
        'q':              q,
        'type_choices':   Employee.TYPE_CHOICES,
        'status_choices': Employee.STATUS_CHOICES,
        'total':          qs.count(),
        'active':         qs.filter(status='active').count(),
    })


# ─────────────────────────────────────────────────────────────────
# Employee Detail
# ─────────────────────────────────────────────────────────────────
@login_required
def employee_detail(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    from attendance.models import Attendance
    from projects.models import Project
    projects_worked = Project.objects.filter(attendances__employee=emp).distinct()
    project_stats = []
    for proj in projects_worked:
        att = Attendance.objects.filter(employee=emp, project=proj)
        project_stats.append({
            'project':       proj,
            'days_present':  att.filter(status='present').count(),
            'days_half':     att.filter(status='half_day').count(),
            'days_absent':   att.filter(status='absent').count(),
            'total_salary':  att.aggregate(t=Sum('salary'))['t'] or 0,
            'salary_paid':   att.aggregate(t=Sum('paid'))['t'] or 0,
            'salary_unpaid': att.aggregate(t=Sum('unpaid'))['t'] or 0,
        })
    recent_att = Attendance.objects.filter(employee=emp).select_related('project').order_by('-date')[:20]
    return render(request, 'employees/detail.html', {
        'page_title':    emp.full_name,
        'emp':           emp,
        'project_stats': project_stats,
        'recent_att':    recent_att,
    })


# ─────────────────────────────────────────────────────────────────
# Single add / edit form (kept for direct-link access)
# ─────────────────────────────────────────────────────────────────
@login_required
def employee_add(request):
    if request.method == 'POST':
        try:
            e = Employee()
            e.full_name     = request.POST['full_name'].strip()
            e.phone         = request.POST.get('phone', '').strip()
            e.employee_type = request.POST.get('employee_type', 'labour')
            e.daily_wage    = request.POST.get('daily_wage') or 0
            e.status        = request.POST.get('status', 'active')
            e.notes         = request.POST.get('notes', '')
            e.created_by    = request.user
            e.save()
            messages.success(request, f'Employee "{e.full_name}" added.')
            return redirect('employees:list')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return render(request, 'employees/form.html', {
        'page_title':     'Add Employee',
        'type_choices':   Employee.TYPE_CHOICES,
        'status_choices': Employee.STATUS_CHOICES,
    })


@login_required
def employee_edit(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        try:
            emp.full_name     = request.POST['full_name'].strip()
            emp.phone         = request.POST.get('phone', '').strip()
            emp.employee_type = request.POST.get('employee_type', 'labour')
            emp.daily_wage    = request.POST.get('daily_wage') or 0
            emp.status        = request.POST.get('status', 'active')
            emp.notes         = request.POST.get('notes', '')
            emp.save()
            messages.success(request, f'Employee "{emp.full_name}" updated.')
            return redirect('employees:list')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return render(request, 'employees/form.html', {
        'page_title':     'Edit Employee',
        'emp':            emp,
        'type_choices':   Employee.TYPE_CHOICES,
        'status_choices': Employee.STATUS_CHOICES,
    })


@login_required
def employee_delete(request, pk):
    emp = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        name = emp.full_name
        emp.delete()
        messages.success(request, f'"{name}" deleted.')
    return redirect('employees:list')
