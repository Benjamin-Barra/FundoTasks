from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.decoradores import staff_required
from .models import AsignacionTarea
from .forms import CrearTareaForm, AsignarTareaForm


@login_required
def ver_mis_tareasView(request):
    mis_asignaciones = (AsignacionTarea.objects.filter(personal__usuario=request.user).select_related('tarea'))

    pendientes = (mis_asignaciones.filter(estadoAsignacion=AsignacionTarea.EstadoTarea.PENDIENTE).order_by('tarea__fechaProgramada'))
    
    completadas = (mis_asignaciones.filter(estadoAsignacion=AsignacionTarea.EstadoTarea.COMPLETADA).order_by('-tarea__fechaProgramada'))

    return render(request, "tareas.html", {"pendientes": pendientes,"completadas": completadas,"hoy": timezone.localdate()})


@login_required
@staff_required
def crear_tareaView(request):
    if request.method == 'POST':
        form = CrearTareaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tarea creada con éxito")
            return redirect("tareas:ini_tareas")
        messages.error(request, "¡Ocurrió un error al crear la tarea!")
    else:
        form = CrearTareaForm()

    return render(request, "crear_editar_tarea.html", {"form": form})


@login_required
@staff_required
def asignar_tareaView(request):
    if request.method == "POST":
        form = AsignarTareaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tarea asignada correctamente")
            return redirect("tareas:ini_tareas")
        messages.error(request, "Error al asignar tarea.")
    else:
        form = AsignarTareaForm()

    return render(request, "asignar_tarea.html", {"form": form})


@require_POST
@login_required
def completar_tarea(request, id):
    asignacion = get_object_or_404(AsignacionTarea.objects.select_related('tarea'),id=id,personal__usuario=request.user)
    
    try:
        asignacion.completar()
    except ValidationError as e:
        return JsonResponse({'error': e.messages[0]}, status=400)
    return JsonResponse({'ok': True})


@login_required
@staff_required
def calendario_view(request):
    return render(request, "calendario.html")


@login_required
@staff_required
def eventos_calendario(request):
    inicio = request.GET.get('start', '')[:10]
    fin = request.GET.get('end', '')[:10]
    if not inicio or not fin:
        return JsonResponse({'error': 'Faltan start y end'}, status=400)

    asignaciones = (
        AsignacionTarea.objects
        .select_related('tarea', 'personal')
        .filter(tarea__fechaProgramada__range=(inicio, fin))
    )

    eventos = [{
        'title': f"{a.tarea.nombreTarea} · {a.personal}",
        'start': a.tarea.fechaProgramada.isoformat(),
        'allDay': True,
        'color': '#2e7d32' if a.estadoAsignacion == AsignacionTarea.EstadoTarea.COMPLETADA else '#f9a825',
    } for a in asignaciones]

    return JsonResponse(eventos, safe=False)