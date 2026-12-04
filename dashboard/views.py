from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count


@login_required
def index(request):
    from projects.models import Project
    from employees.models import Employee
    from attendance.models import Attendance
    from materials.models import MaterialEntry
    from suppliers.models import Supplier

    now   = timezone.now()
    today = now.date()

    # ── KPI counts ───────────────────────────────────────────
    total_projects  = Project.objects.filter(created_by=request.user).count()
    active_projects = Project.objects.filter(created_by=request.user, status='active').count()
    total_employees = Employee.objects.filter(created_by=request.user, status='active').count()
    total_suppliers = Supplier.objects.filter(is_active=True).count()

    # ── Today's attendance ───────────────────────────────────
    today_att = Attendance.objects.filter(date=today)
    att_present  = today_att.filter(status='present').count()
    att_half     = today_att.filter(status='half_day').count()
    att_absent   = today_att.filter(status='absent').count()
    att_total    = today_att.count()

    # ── Material totals (all projects of this user) ──────────
    mat_qs = MaterialEntry.objects.filter(project__created_by=request.user)
    mat_totals = mat_qs.aggregate(
        total=Sum('amount'),
        paid=Sum('paid'),
        unpaid=Sum('unpaid'),
    )

    # ── Salary totals ────────────────────────────────────────
    sal_qs = Attendance.objects.filter(project__created_by=request.user)
    sal_totals = sal_qs.aggregate(
        total=Sum('salary'),
        paid=Sum('paid'),
        unpaid=Sum('unpaid'),
    )

    # ── Recent projects ──────────────────────────────────────
    recent_projects = Project.objects.filter(
        created_by=request.user
    ).order_by('-created_at')[:5]

    # ── Recent material entries ──────────────────────────────
    recent_materials = MaterialEntry.objects.filter(
        project__created_by=request.user
    ).select_related('project', 'supplier').order_by('-date', '-created_at')[:6]

    # ── Recent attendance ────────────────────────────────────
    recent_att = Attendance.objects.filter(
        project__created_by=request.user, date=today
    ).select_related('employee', 'project').order_by('employee__full_name')[:8]

    return render(request, 'dashboard/index.html', {
        'page_title':      'Dashboard',
        'total_projects':  total_projects,
        'active_projects': active_projects,
        'total_employees': total_employees,
        'total_suppliers': total_suppliers,
        'att_present':     att_present,
        'att_half':        att_half,
        'att_absent':      att_absent,
        'att_total':       att_total,
        'mat_totals':      mat_totals,
        'sal_totals':      sal_totals,
        'recent_projects': recent_projects,
        'recent_materials':recent_materials,
        'recent_att':      recent_att,
        'today':           today,
        'current_time':    now,
    })
