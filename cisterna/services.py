import math
from datetime import timedelta

from django.core.cache import cache
from django.core.paginator import Paginator
from django.db.models import Avg, Min
from django.utils import timezone

from .models import Alerta, Cisterna, LecturaSensor

LECTURAS_EN_TABLA = 10
ALERTAS_EN_LISTA = 5
ALERTAS_POR_PAGINA = 15
MAX_PUNTOS_GRAFICO = 120
SEGUNDOS_CACHE_GRAFICO = 60


def _serie_grafico(lecturas):
    """
    Serie para el gráfico: lecturas de las últimas 24 h.
    Si son pocas se envían tal cual; si son muchas, se promedian en tramos
    para no mandar miles de puntos al navegador, y el resultado se guarda
    un minuto para no releer todo el día en cada actualización de la página.
    """
    guardada = cache.get('serie_cisterna')
    if guardada is not None:
        return guardada

    filas = list(
        lecturas.order_by('fechaHora').values_list('fechaHora', 'porcentajeLlenado')
    )

    if len(filas) <= MAX_PUNTOS_GRAFICO:
        return [{"t": fecha.isoformat(), "p": pct} for fecha, pct in filas]

    inicio = filas[0][0].timestamp()
    fin = filas[-1][0].timestamp()
    tramo = max(60, math.ceil((fin - inicio) / MAX_PUNTOS_GRAFICO))

    grupos = {}
    for fecha, pct in filas:
        grupos.setdefault(int((fecha.timestamp() - inicio) // tramo), []).append((fecha, pct))

    serie = [
        {
            "t": grupo[len(grupo) // 2][0].isoformat(),
            "p": round(sum(p for _, p in grupo) / len(grupo), 1),
        }
        for _, grupo in sorted(grupos.items())
    ]
    cache.set('serie_cisterna', serie, SEGUNDOS_CACHE_GRAFICO)
    return serie


def contexto_alertas(estado='', pagina=1):
    """Todo lo que necesita la página 'Alertas' (alertas.html)."""
    cisterna = Cisterna.obtener()
    todas = Alerta.objects.filter(cisterna=cisterna).order_by('-fechaHora', '-idAlerta')
    ultimos_7d = todas.filter(fechaHora__gte=timezone.now() - timedelta(days=7))

    # Un estado desconocido en la URL se ignora y se muestran todas
    if estado not in Cisterna.EstadoAlerta.values:
        estado = ''
    filtradas = todas.filter(nivelAlerta=estado) if estado else todas

    return {
        "estado_actual": cisterna.estadoAlerta,
        "estado_actual_display": cisterna.get_estadoAlerta_display(),
        "n_7d": ultimos_7d.count(),
        "n_criticas_7d": ultimos_7d.filter(nivelAlerta=Cisterna.EstadoAlerta.CRITICO).count(),
        "ultima": todas.first(),
        "total_alertas": todas.count(),
        "estados": Cisterna.EstadoAlerta.choices,
        "estado_filtro": estado,
        "pagina": Paginator(filtradas, ALERTAS_POR_PAGINA).get_page(pagina),
        "umbral_critico": cisterna.nivelMinimo,
        "umbral_lleno": Cisterna.UMBRAL_LLENO,
    }


def contexto_cisterna():
    """Todo lo que necesita la página 'Sensor estanque' (cisterna.html)."""
    cisterna = Cisterna.obtener()
    ahora = timezone.now()

    todas = LecturaSensor.objects.filter(cisterna=cisterna)
    ultimas_24h = todas.filter(fechaHora__gte=ahora - timedelta(hours=24))
    con_cisterna = todas.select_related('cisterna')   # evita una consulta extra por fila

    ultima = con_cisterna.order_by('-fechaHora').first()
    resumen_24h = ultimas_24h.aggregate(minimo=Min('porcentajeLlenado'), promedio=Avg('porcentajeLlenado'))

    sin_senal = bool(ultima) and (
        ahora - ultima.fechaHora > timedelta(minutes=Cisterna.MINUTOS_SIN_SENAL)
    )

    return {
        "cisterna": cisterna,
        "ultima_lectura": ultima,
        "estado": ultima.estado if ultima else None,
        "estado_display": ultima.get_estado_display() if ultima else "",
        "nivel_pct": ultima.porcentaje if ultima else None,
        "litros": ultima.litros if ultima else None,
        "umbral_critico": cisterna.nivelMinimo,
        "umbral_lleno": Cisterna.UMBRAL_LLENO,
        "sin_senal": sin_senal,
        "lecturas": list(con_cisterna.order_by('-fechaHora')[:LECTURAS_EN_TABLA]),
        "alertas": list(Alerta.objects.filter(cisterna=cisterna).order_by('-fechaHora')[:ALERTAS_EN_LISTA]),
        "n_alertas_7d": Alerta.objects.filter(
            cisterna=cisterna, fechaHora__gte=ahora - timedelta(days=7)
        ).count(),
        "min_24h": resumen_24h['minimo'],
        "prom_24h": resumen_24h['promedio'],
        "lecturas_json": _serie_grafico(ultimas_24h),
    }