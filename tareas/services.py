from datetime import timedelta

from django.utils import timezone

from .models import AsignacionTarea, EjecucionTarea, Tarea


def generar_ejecuciones(desde, hasta):
    """
    Crea las EjecucionTarea que falten entre 'desde' y 'hasta' (ambos incluidos).
    Se puede llamar las veces que quieras: no duplica nada.
    """
    asignaciones = list(
        AsignacionTarea.objects
        .select_related('tarea')
        .filter(tarea__activa=True)
    )

    # Un solo query con las que ya existen, para no repetirlas
    existentes = set(
        EjecucionTarea.objects
        .filter(fecha__range=(desde, hasta))
        .values_list('asignacion_id', 'fecha')
    )

    nuevas = []
    dia = desde
    while dia <= hasta:
        for a in asignaciones:
            if (
                dia >= a.fechaAsignacion
                and a.tarea.ocurre_en(dia)
                and (a.id, dia) not in existentes
            ):
                nuevas.append(EjecucionTarea(asignacion=a, fecha=dia))
        dia += timedelta(days=1)

    EjecucionTarea.objects.bulk_create(nuevas, ignore_conflicts=True)


def contexto_tareas_inicio(usuario, personal=None):
    """
    Datos de tareas para la página de inicio.
    - Admin/secretario: tareas de hoy de TODOS.
    - Trabajador: solo las suyas.
    Devuelve un dict con: grupos_hoy, hay_tareas_hoy y resumen.
    """
    hoy = timezone.localdate()
    Estado = EjecucionTarea.EstadoTarea

    # Genera hoy y la última semana, para poder contar las vencidas
    generar_ejecuciones(hoy - timedelta(days=7), hoy)

    de_hoy = (
        EjecucionTarea.objects
        .select_related('asignacion__tarea', 'asignacion__personal')
        .filter(fecha=hoy)
        .exclude(estadoEjecucion=Estado.CANCELADA)
    )
    vencidas = EjecucionTarea.objects.filter(
        fecha__lt=hoy,
        estadoEjecucion=Estado.PENDIENTE,
    )

    # El trabajador solo ve lo suyo
    if not usuario.puede_administrar:
        if personal:
            de_hoy = de_hoy.filter(asignacion__personal=personal)
            vencidas = vencidas.filter(asignacion__personal=personal)
        else:
            de_hoy = de_hoy.none()
            vencidas = vencidas.none()

    ejecuciones = list(de_hoy)
    # Pendientes primero, luego completadas
    ejecuciones.sort(key=lambda e: (e.completada, e.asignacion.personal_id))

    # Lista de (etiqueta, tareas) en orden: inicio -> durante -> fin
    grupos = [
        (etiqueta, [e for e in ejecuciones if e.asignacion.tarea.momentoTurno == valor])
        for valor, etiqueta in Tarea.MomentoTurno.choices
    ]

    total = len(ejecuciones)
    completadas = sum(1 for e in ejecuciones if e.completada)

    return {
        "grupos_hoy": grupos,
        "hay_tareas_hoy": total > 0,
        "resumen": {
            "hoy_total": total,
            "hoy_completadas": completadas,
            "hoy_pendientes": total - completadas,
            "porcentaje": int(completadas * 100 / total) if total else 0,
            "vencidas": vencidas.count(),
        },
    }