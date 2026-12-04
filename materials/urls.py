from django.urls import path
from . import views
app_name = 'materials'
urlpatterns = [
    path('',                        views.material_list,   name='list'),
    path('add/',                    views.material_add,    name='add'),
    path('<int:pk>/edit/',          views.material_edit,   name='edit'),
    path('<int:pk>/delete/',        views.material_delete, name='delete'),
    # Supplier management (lives inside materials nav)
    path('suppliers/',              views.supplier_list,   name='suppliers'),
    path('suppliers/add/',          views.supplier_add,    name='supplier_add'),
    path('suppliers/<int:pk>/edit/',views.supplier_edit,   name='supplier_edit'),
    path('suppliers/<int:pk>/delete/',views.supplier_delete,name='supplier_delete'),
]
