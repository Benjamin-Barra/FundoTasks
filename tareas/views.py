from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_date
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.decoradores import staff_required
from .models import AsignacionTarea
from .forms import CrearTareaForm, AsignarTareaForm

def _fecha_o_none(valor):
    """Convierte 'YYYY-MM-DD' a date. Si viene vacío o inválido, devuelve None."""
    try:
        return parse_date(valor) if valor else None
    except ValueError:
        return None

@login_required
def ver_mis_tareasView(request):
    qs = (AsignacionTarea.objects.select_related('tarea', 'personal__usuario'))

    fecha_desde = request.GET.get('desde', '')
    fecha_hasta = request.GET.get('hasta', '')
    desde = _fecha_o_none(fecha_desde)
    hasta = _fecha_o_none(fecha_hasta)

    if desde:
        qs = qs.filter(tarea__fechaProgramada__gte=desde)
    if hasta:
        qs = qs.filter(tarea__fechaProgramada__lte=hasta)

    todas = list(qs.order_by('tarea__fechaProgramada'))

    for a in todas:
        a.es_mia = a.personal.usuario_id == request.user.pk

    
    todas.sort(key=lambda a: (not a.es_mia, a.completada))

    mias = [a for a in todas if a.es_mia]

    base = todas if request.user.puede_administrar else mias

    contexto = {
        "tareas_totales": len(base),
        "total_pendientes": sum(1 for a in base if a.estadoAsignacion == AsignacionTarea.EstadoTarea.PENDIENTE),
        "total_completadas": sum(1 for a in base if a.completada),
    }

    return render(request, "tareas.html", { "contexto": contexto, "asignaciones": todas, "fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta, "hoy": timezone.localdate(),})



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


@login_required
@require_POST
def completar_tarea(request, id):
    asignacion = get_object_or_404( AsignacionTarea.objects.select_related('tarea'), id=id, personal__usuario=request.user,)
    try:
        asignacion.completar()
    except ValidationError as e:
        messages.error(request, e.messages[0])
    else:
        messages.success(request, "Tarea completada")
    return redirect("tareas:ini_tareas")

@login_required
@staff_required
@require_POST
def cancelar_tarea(request, id):
    asignacion = get_object_or_404(AsignacionTarea.objects.select_related('tarea'), id=id)
    try:
        asignacion.cancelar()
    except ValidationError as e:
        messages.error(request, e.messages[0])
    else:
        messages.success(request, "Tarea cancelada")
    return redirect("tareas:ini_tareas")
    

@login_required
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