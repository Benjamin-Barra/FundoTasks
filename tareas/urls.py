from django.urls import path
from . import views

app_name = "tareas"

urlpatterns = [
    path('mis_tareas', views.ver_mis_tareasView, name="ini_tareas"),
    path('crear_tarea', views.crear_tareaView, name="cre_tarea"),
    path('asignar_tarea', views.asignar_tareaView, name="asign_tarea"),
    path('completar_tarea/<int:id>', views.completar_tarea, name="completar_tarea"),
    path('cancelar_tarea/<int:id>', views.cancelar_tarea, name="can_tarea"),
    path('calendario/', views.calendario_view, name='calendario'),
    path('calendario/eventos/', views.eventos_calendario, name='eventos_calendario'),
]