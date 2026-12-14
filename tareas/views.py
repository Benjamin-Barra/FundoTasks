from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.utils.dateparse import parse_date
from django.utils.http import url_has_allowed_host_and_scheme
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.decoradores import staff_required
from .models import Tarea, EjecucionTarea
from .forms import CrearTareaForm, AsignarTareaForm
from .services import generar_ejecuciones

MAX_DIAS = 31


def _fecha_o_none(valor):
    """Convierte 'YYYY-MM-DD' a date. Si viene vacío o inválido, devuelve None."""
    try:
        return parse_date(valor) if valor else None
    except ValueError:
        return None


def _rango(request):
    """Lee desde/hasta del GET. Sin filtro = solo hoy. Máximo MAX_DIAS."""
    hoy = timezone.localdate()
    desde = _fecha_o_none(request.GET.get('desde', ''))
    hasta = _fecha_o_none(request.GET.get('hasta', ''))

    if not desde:
        desde = hasta or hoy
    if not hasta:
        hasta = desde
    if hasta < desde:
        desde, hasta = hasta, desde
    hasta = min(hasta, desde + timedelta(days=MAX_DIAS))
    return desde, hasta


def _volver(request, defecto):
    """Vuelve a la página de origen (campo 'next') si es segura; si no, al destino por defecto."""
    destino = request.POST.get('next', '')
    if destino and url_has_allowed_host_and_scheme(
        destino, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(destino)
    return redirect(defecto)


@login_required
def ver_mis_tareasView(request):
    desde, hasta = _rango(request)  # sin filtro = solo hoy

    generar_ejecuciones(desde, hasta)

    todas = list(
        EjecucionTarea.objects
        .select_related('asignacion__tarea', 'asignacion__personal__usuario')
        .filter(fecha__range=(desde, hasta))
    )

    for e in todas:
        e.es_mia = e.asignacion.personal.usuario_id == request.user.pk

    # Primero las mías, luego pendientes antes que completadas, luego por fecha
    todas.sort(key=lambda e: (not e.es_mia, e.completada, e.fecha))

    mias = [e for e in todas if e.es_mia]
    base = todas if request.user.puede_administrar else mias

    contexto = {
        "tareas_totales": len(base),
        "total_pendientes": sum(1 for e in base if e.estadoEjecucion == EjecucionTarea.EstadoTarea.PENDIENTE),
        "total_completadas": sum(1 for e in base if e.completada),
    }

    # Filtro por estado (vacío o inválido = todas). Las tarjetas de resumen no se ven afectadas.
    estado = request.GET.get('estado', '')
    if estado not in EjecucionTarea.EstadoTarea.values:
        estado = ''
    if estado:
        todas = [e for e in todas if e.estadoEjecucion == estado]

    # Agrupar por momento del turno: inicio -> durante -> fin
    grupos = {}
    for valor, etiqueta in Tarea.MomentoTurno.choices:
        grupos[etiqueta] = [e for e in todas if e.asignacion.tarea.momentoTurno == valor]

    hay_filtro = bool(request.GET.get('desde') or request.GET.get('hasta'))

    return render(request, "tareas.html", {
        "contexto": contexto,
        "grupos": grupos,
        # Para los inputs: vacíos si no hay filtro
        "fecha_desde": request.GET.get('desde', ''),
        "fecha_hasta": request.GET.get('hasta', ''),
        # Para el texto "Mostrando..."
        "rango_desde": desde,
        "rango_hasta": hasta,
        "hoy": timezone.localdate(),
        "hay_filtro": hay_filtro,
        "estado": estado,
        "estados": EjecucionTarea.EstadoTarea.choices,
        "hay_tareas": bool(todas),
    })


@login_required
@staff_required
def crear_tareaView(request):

    tareas = Tarea.objects.all()

    grupos = {}
    for valor, etiqueta in Tarea.MomentoTurno.choices:
        grupos[etiqueta] = [t for t in tareas if t.momentoTurno == valor]

    if request.method == 'POST':
        form = CrearTareaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Tarea creada con éxito")
            return redirect("tareas:ini_tareas")
        messages.error(request, "¡Ocurrió un error al crear la tarea!")
    else:
        form = CrearTareaForm()

    return render(request, "crear_editar_tarea.html", {"form": form, "grupos": grupos})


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
    ejecucion = get_object_or_404(
        EjecucionTarea.objects.select_related('asignacion__tarea'),
        id=id,
        asignacion__personal__usuario=request.user,
    )
    try:
        ejecucion.completar()
    except ValidationError as e:
        messages.error(request, e.messages[0])
    else:
        messages.success(request, "Tarea completada")
    return _volver(request, "tareas:ini_tareas")


@login_required
@staff_required
@require_POST
def cancelar_tarea(request, id):
    ejecucion = get_object_or_404(
        EjecucionTarea.objects.select_related('asignacion__tarea'),
        id=id,
    )
    try:
        ejecucion.cancelar()
    except ValidationError as e:
        messages.error(request, e.messages[0])
    else:
        messages.success(request, "Tarea cancelada")
    return _volver(request, "tareas:ini_tareas")


@login_required
def calendario_view(request):
    return render(request, "calendario.html")


@login_required
def eventos_calendario(request):
    inicio = _fecha_o_none(request.GET.get('start', '')[:10])
    fin = _fecha_o_none(request.GET.get('end', '')[:10])
    if not inicio or not fin:
        return JsonResponse({'error': 'Faltan start y end'}, status=400)

    fin = min(fin, inicio + timedelta(days=62))   # un mes en el calendario cubre hasta ~42 días
    generar_ejecuciones(inicio, fin)

    ejecuciones = (
        EjecucionTarea.objects
        .select_related('asignacion__tarea', 'asignacion__personal')
        .filter(fecha__range=(inicio, fin))
    )

    colores = {
        EjecucionTarea.EstadoTarea.COMPLETADA: '#2e7d32',
        EjecucionTarea.EstadoTarea.PENDIENTE: '#f9a825',
        EjecucionTarea.EstadoTarea.CANCELADA: '#9e9e9e',
    }

    eventos = [{
        'title': f"{e.asignacion.tarea.nombreTarea} · {e.asignacion.personal}",
        'start': e.fecha.isoformat(),
        'allDay': True,
        'color': colores[e.estadoEjecucion],
    } for e in ejecuciones]

    return JsonResponse(eventos, safe=False)