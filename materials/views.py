from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from .models import MaterialEntry
from suppliers.models import Supplier
from projects.models import Project
from accounts.decorators import admin_required


# ─────────────────────────────────────────────────────────────────
# Material Entries List
# ─────────────────────────────────────────────────────────────────
@login_required
def material_list(request):
    qs = MaterialEntry.objects.select_related('supplier', 'project').filter(
        project__created_by=request.user
    ).order_by('-date')

    q          = request.GET.get('q', '')
    supplier_id = request.GET.get('supplier', '')
    project_id  = request.GET.get('project', '')

    if q:
        qs = qs.filter(Q(material_name__icontains=q))
    if supplier_id:
        qs = qs.filter(supplier_id=supplier_id)
    if project_id:
        qs = qs.filter(project_id=project_id)

    totals = qs.aggregate(
        total_amount=Sum('amount'),
        total_paid=Sum('paid'),
        total_unpaid=Sum('unpaid'),
    )

    paginator = Paginator(qs, 30)
    page = paginator.get_page(request.GET.get('page', 1))

    return render(request, 'materials/list.html', {
        'page_title':  'Materials',
        'entries':     page,
        'q':           q,
        'supplier_id': supplier_id,
        'project_id':  project_id,
        'suppliers':   Supplier.objects.filter(is_active=True).order_by('name'),
        'projects':    Project.objects.filter(created_by=request.user),
        'totals':      totals,
        'unit_choices': MaterialEntry.UNIT_CHOICES,
    })


# ─────────────────────────────────────────────────────────────────
# Add Material Entry
# ─────────────────────────────────────────────────────────────────
@login_required
def material_add(request):
    suppliers = Supplier.objects.filter(is_active=True).order_by('name')
    projects  = Project.objects.filter(created_by=request.user).order_by('name')
    if request.method == 'POST':
        try:
            e = MaterialEntry()
            e.project_id    = request.POST['project']
            e.material_name = request.POST['material_name'].strip()
            e.unit          = request.POST.get('unit', 'pieces')
            e.quantity      = request.POST['quantity']
            e.date          = request.POST['date']
            e.price_per_unit = request.POST.get('price_per_unit') or 0
            e.paid          = request.POST.get('paid') or 0
            e.remarks       = request.POST.get('remarks', '')
            sup_id          = request.POST.get('supplier')
            e.supplier_id   = sup_id if sup_id else None
            e.created_by    = request.user
            e.save()   # auto-calculates amount and unpaid
            messages.success(request, f'Material "{e.material_name}" entry saved.')
            return redirect('materials:list')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return render(request, 'materials/form.html', {
        'page_title':   'Add Material Entry',
        'suppliers':    suppliers,
        'projects':     projects,
        'unit_choices': MaterialEntry.UNIT_CHOICES,
        'default_date': __import__('django.utils.timezone', fromlist=['now']).now().date().isoformat(),
    })


# ─────────────────────────────────────────────────────────────────
# Edit Material Entry
# ─────────────────────────────────────────────────────────────────
@login_required
def material_edit(request, pk):
    entry     = get_object_or_404(MaterialEntry, pk=pk)
    suppliers = Supplier.objects.filter(is_active=True).order_by('name')
    projects  = Project.objects.filter(created_by=request.user)
    if request.method == 'POST':
        try:
            entry.project_id    = request.POST['project']
            entry.material_name = request.POST['material_name'].strip()
            entry.unit          = request.POST.get('unit', 'pieces')
            entry.quantity      = request.POST['quantity']
            entry.date          = request.POST['date']
            entry.price_per_unit = request.POST.get('price_per_unit') or 0
            entry.paid          = request.POST.get('paid') or 0
            entry.remarks       = request.POST.get('remarks', '')
            sup_id              = request.POST.get('supplier')
            entry.supplier_id   = sup_id if sup_id else None
            entry.save()
            messages.success(request, f'Entry updated.')
            return redirect('materials:list')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return render(request, 'materials/form.html', {
        'page_title':   'Edit Material Entry',
        'entry':        entry,
        'suppliers':    suppliers,
        'projects':     projects,
        'unit_choices': MaterialEntry.UNIT_CHOICES,
    })


# ─────────────────────────────────────────────────────────────────
# Delete Material Entry
# ─────────────────────────────────────────────────────────────────
@login_required
def material_delete(request, pk):
    entry = get_object_or_404(MaterialEntry, pk=pk)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, 'Entry deleted.')
    return redirect('materials:list')


# ─────────────────────────────────────────────────────────────────
# Supplier management — Excel-style inline table
# ─────────────────────────────────────────────────────────────────
@login_required
def supplier_list(request):

    # Bulk save all rows
    if request.method == 'POST' and request.POST.get('action') == 'bulk_save':
        ids    = request.POST.getlist('sup_id')
        names  = request.POST.getlist('name')
        phones = request.POST.getlist('phone')
        notes_list = request.POST.getlist('notes')
        saved = 0
        for i, sid in enumerate(ids):
            if not sid:
                name = names[i].strip() if i < len(names) else ''
                if not name:
                    continue
                sup = Supplier()
                sup.created_by = request.user
            else:
                try:
                    sup = Supplier.objects.get(pk=int(sid))
                except Supplier.DoesNotExist:
                    continue
            sup.name  = names[i].strip()          if i < len(names)       else sup.name
            sup.phone = phones[i].strip()          if i < len(phones)      else ''
            sup.notes = notes_list[i].strip()      if i < len(notes_list)  else ''
            try:
                sup.save()
                saved += 1
            except Exception:
                continue
        messages.success(request, f'{saved} suppliers saved.')
        return redirect('materials:suppliers')

    # Add new row
    if request.method == 'POST' and request.POST.get('action') == 'add_row':
        name = request.POST.get('name', '').strip()
        if name:
            try:
                Supplier.objects.create(
                    name=name,
                    phone=request.POST.get('phone', '').strip(),
                    notes=request.POST.get('notes', '').strip(),
                    is_active=True,
                    created_by=request.user,
                )
                messages.success(request, f'"{name}" added.')
            except Exception as ex:
                messages.error(request, f'Error: {ex}')
        return redirect('materials:suppliers')

    # Delete row
    if request.method == 'POST' and request.POST.get('action') == 'delete':
        pk = request.POST.get('sup_pk')
        try:
            sup = Supplier.objects.get(pk=pk)
            sup.is_active = False
            sup.save()
            messages.success(request, f'"{sup.name}" removed.')
        except Supplier.DoesNotExist:
            messages.error(request, 'Supplier not found.')
        return redirect('materials:suppliers')

    suppliers = Supplier.objects.filter(is_active=True).order_by('name')
    q = request.GET.get('q', '')
    if q:
        suppliers = suppliers.filter(name__icontains=q)
    return render(request, 'materials/suppliers.html', {
        'page_title': 'Suppliers',
        'suppliers': suppliers,
        'q': q,
        'total': Supplier.objects.filter(is_active=True).count(),
    })


@login_required
def supplier_add(request):
    if request.method == 'POST':
        try:
            s = Supplier()
            s.name  = request.POST['name'].strip()
            s.phone = request.POST.get('phone', '').strip()
            s.notes = request.POST.get('notes', '')
            s.created_by = request.user
            s.save()
            messages.success(request, f'Supplier "{s.name}" added.')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return redirect('materials:suppliers')


@login_required
def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        try:
            supplier.name  = request.POST['name'].strip()
            supplier.phone = request.POST.get('phone', '').strip()
            supplier.notes = request.POST.get('notes', '')
            supplier.save()
            messages.success(request, f'Supplier updated.')
        except Exception as ex:
            messages.error(request, f'Error: {ex}')
    return redirect('materials:suppliers')


@login_required
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        supplier.is_active = False
        supplier.save()
        messages.success(request, 'Supplier removed.')
    return redirect('materials:suppliers')
