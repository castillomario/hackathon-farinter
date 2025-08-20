from django.urls import path
from . import views

urlpatterns = [
    # Endpoints básicos
    path('', views.inicio, name='inicio'),
    path('salud/', views.salud, name='salud'),
    
    # TODO: Implementar estos endpoints para tareas
    path('tareas/', views.listar_tareas, name='listar_tareas'),
    path('tareas/<str:tarea_id>/', views.obtener_tarea, name='obtener_tarea'),
    
    # Para POST, PUT, PATCH, DELETE necesitas manejar en las vistas
    path('crear-tarea/', views.crear_tarea, name='crear_tarea'),
    path('editar-tarea/<str:tarea_id>/', views.actualizar_tarea, name='actualizar_tarea'),
    path('modificar-tarea/<str:tarea_id>/', views.modificar_tarea, name='modificar_tarea'),
    path('eliminar-tarea/<str:tarea_id>/', views.eliminar_tarea, name='eliminar_tarea'),
    # ya que Django no distingue por método en las URLs
]