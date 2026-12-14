"""
Pobla la base con datos de ejemplo para mostrar el sistema.

    python manage.py poblar_demo

Se puede correr varias veces: no duplica usuarios, personal, tareas ni asignaciones.
Solo da estados (completada/cancelada) a ejecuciones que siguen pendientes.
"""
import random
from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from usuarios.models import Asistencia, Personal, Usuario
from tareas.models import AsignacionTarea, EjecucionTarea, Tarea
from tareas.services import generar_ejecuciones

CLAVE_DEMO = "Fundo2026!"
DIAS_ATRAS = 14
DIAS_ADELANTE = 7

# (usuario, nombre completo, RUT válido, cargo)
PERSONAS = [
    ("jperez", "Juan Pérez Soto", "12345678-5", Usuario.Cargo.TRABAJADOR),
    ("mgonzalez", "María González Rojas", "15678234-3", Usuario.Cargo.TRABAJADOR),
    ("pmunoz", "Pedro Muñoz Díaz", "17890123-0", Usuario.Cargo.TRABAJADOR),
    ("crojas", "Camila Rojas Vera", "19456789-8", Usuario.Cargo.TRABAJADOR),
    ("lsilva", "Luis Silva Castro", "16234567-2", Usuario.Cargo.TRABAJADOR),
    ("afuentes", "Andrea Fuentes Lagos", "14567890-0", Usuario.Cargo.SECRETARIO),
]

D, S, M = Tarea.TipoTarea.DIARIA, Tarea.TipoTarea.SEMANAL, Tarea.TipoTarea.MENSUAL
INI, DUR, FIN = Tarea.MomentoTurno.INICIO_TURNO, Tarea.MomentoTurno.DURANTE_TURNO, Tarea.MomentoTurno.FIN_TURNO

# (nombre, descripción, momento, frecuencia, días atrás de fecha_inicio, usuarios asignados)
TAREAS = [
    ("Revisar nivel de la cisterna",
     "Verificar el nivel de agua y que el sensor esté marcando bien. Avisar si baja del 30%.",
     INI, D, 30, ["jperez"]),
    ("Alimentar animales",
     "Entregar alimento y agua fresca a vacunos y ovejas del corral principal.",
     INI, D, 30, ["mgonzalez", "pmunoz"]),
    ("Revisar cercos del potrero norte",
     "Recorrer el cerco y anotar postes caídos o alambres cortados.",
     INI, D, 30, ["lsilva"]),
    ("Riego de hortalizas",
     "Regar el sector de hortalizas por goteo durante 40 minutos.",
     DUR, D, 30, ["crojas", "jperez"]),
    ("Ordeña",
     "Ordeña de la tarde y limpieza de los equipos de ordeña.",
     DUR, D, 30, ["mgonzalez"]),
    ("Cosecha en invernadero",
     "Cosechar tomates y lechugas listos y dejarlos en la bodega fría.",
     DUR, D, 30, ["crojas"]),
    ("Limpieza de establos",
     "Sacar el guano, cambiar la paja y desinfectar bebederos.",
     DUR, S, 28, ["pmunoz", "lsilva"]),
    ("Mantención de maquinaria",
     "Revisar aceite, filtros y neumáticos del tractor y la motobomba.",
     DUR, S, 26, ["jperez"]),
    ("Fumigación de frutales",
     "Aplicar tratamiento preventivo en el sector de frutales. Usar equipo de protección.",
     DUR, S, 24, ["lsilva"]),
    ("Limpieza del filtro de la bomba",
     "Desarmar y limpiar el filtro de la bomba de la cisterna.",
     FIN, M, 20, ["jperez", "pmunoz"]),
    ("Inventario de bodega",
     "Contar insumos (alimento, fertilizante, herramientas) y registrar faltantes.",
     FIN, S, 25, ["mgonzalez"]),
    ("Cerrar bodegas y portones",
     "Cerrar con llave bodegas, portones y apagar las luces del galpón.",
     FIN, D, 30, ["crojas", "lsilva"]),
]


class Command(BaseCommand):
    help = "Crea usuarios, personal, tareas, asignaciones e historial de ejemplo."

    @transaction.atomic
    def handle(self, *args, **options):
        hoy = timezone.localdate()
        rnd = random.Random(2026)  # siempre los mismos resultados

        # 1) Usuarios y personal
        personal = {}
        for username, nombre, rut, cargo in PERSONAS:
            usuario, creado = Usuario.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com", "cargo": cargo, "is_active": True},
            )
            if creado:
                usuario.set_password(CLAVE_DEMO)
                usuario.save()
            p, _ = Personal.objects.get_or_create(usuario=usuario, defaults={"nombre": nombre, "rut": rut})
            personal[username] = p

        # 2) Tareas y asignaciones
        for nombre, desc, momento, tipo, dias, asignados in TAREAS:
            tarea, _ = Tarea.objects.get_or_create(
                nombreTarea=nombre,
                defaults={
                    "descripcion": desc,
                    "momentoTurno": momento,
                    "tipo_tarea_tiempo": tipo,
                    "fecha_inicio": hoy - timedelta(days=dias),
                },
            )
            for username in asignados:
                AsignacionTarea.objects.get_or_create(
                    personal=personal[username],
                    tarea=tarea,
                    defaults={"fechaAsignacion": hoy - timedelta(days=DIAS_ATRAS)},
                )

        # 3) Ejecuciones desde hace 2 semanas hasta la próxima
        generar_ejecuciones(hoy - timedelta(days=DIAS_ATRAS), hoy + timedelta(days=DIAS_ADELANTE))

        # 4) Estados variados en las ejecuciones de demo (solo la primera vez)
        P = EjecucionTarea.EstadoTarea
        de_demo = EjecucionTarea.objects.filter(asignacion__personal__in=personal.values())
        ya_poblado = de_demo.exclude(estadoEjecucion=P.PENDIENTE).exists()
        pendientes = [] if ya_poblado else de_demo.order_by("fecha", "id")

        cambiadas = []
        for e in pendientes:
            r = rnd.random()
            if e.fecha < hoy:
                # Pasado: casi todo completado, algo cancelado y unas pocas vencidas
                nuevo = P.COMPLETADA if r < 0.80 else P.CANCELADA if r < 0.88 else None
            elif e.fecha == hoy:
                # Hoy: la mitad ya hecha, el resto pendiente para mostrar en vivo
                nuevo = P.COMPLETADA if r < 0.5 else None
            else:
                # Futuro: alguna cancelada, el resto pendiente
                nuevo = P.CANCELADA if r < 0.08 else None

            if nuevo:
                e.estadoEjecucion = nuevo
                if nuevo == P.COMPLETADA:
                    hora = time(rnd.randint(8, 18), rnd.choice([0, 15, 30, 45]))
                    e.fechaCompletada = timezone.make_aware(datetime.combine(e.fecha, hora))
                cambiadas.append(e)

        EjecucionTarea.objects.bulk_update(cambiadas, ["estadoEjecucion", "fechaCompletada"])

        # 5) Asistencia de los trabajadores en días pasados
        asistencias = []
        trabajadores = [p for p in personal.values() if p.usuario.cargo == Usuario.Cargo.TRABAJADOR]
        for i in range(1, DIAS_ATRAS + 1):
            dia = hoy - timedelta(days=i)
            for p in trabajadores:
                if rnd.random() < 0.9:
                    asistencias.append(Asistencia(personal=p, fecha=dia, estadoAsistencia=True))
        Asistencia.objects.bulk_create(asistencias, ignore_conflicts=True)

        conteo = {
            estado: EjecucionTarea.objects.filter(estadoEjecucion=estado).count()
            for estado in P.values
        }
        self.stdout.write(self.style.SUCCESS(
            f"Listo: {len(personal)} personas, {len(TAREAS)} tareas, "
            f"{AsignacionTarea.objects.count()} asignaciones, ejecuciones {conteo}. "
            f"Clave de los usuarios demo: {CLAVE_DEMO}"
        ))
