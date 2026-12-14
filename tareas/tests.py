from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from usuarios.models import Personal, Usuario

from .forms import AsignarTareaForm
from .models import AsignacionTarea, EjecucionTarea, Tarea


class TareasTests(TestCase):
    def setUp(self):
        self.hoy = timezone.localdate()
        self.secretario = self.crear_usuario("secretario", Usuario.Cargo.SECRETARIO)
        self.ana = self.crear_usuario("ana")
        self.luis = self.crear_usuario("luis")
        self.p_ana = Personal.objects.create(usuario=self.ana, nombre="Ana", rut="11111111-1")
        self.p_luis = Personal.objects.create(usuario=self.luis, nombre="Luis", rut="22222222-2")

    def crear_usuario(self, nombre, cargo=Usuario.Cargo.TRABAJADOR):
        return Usuario.objects.create_user(nombre, f"{nombre}@prueba.cl", "Fundo-Clave-2026", cargo=cargo)

    def crear_tarea(self, nombre="Revisar cisterna", **extra):
        datos = {"descripcion": "Detalle", "fecha_inicio": self.hoy, **extra}
        return Tarea.objects.create(nombreTarea=nombre, **datos)

    def test_caso_04_crear_asignar_y_completar(self):
        self.client.force_login(self.secretario)
        self.client.post(reverse("tareas:cre_tarea"), {
            "nombreTarea": "Limpiar sala", "descripcion": "Detalle", "tipo_tarea_tiempo": "diaria",
            "momentoTurno": "fin", "fecha_inicio": self.hoy.isoformat(),
        })
        tarea = Tarea.objects.get(nombreTarea="Limpiar sala")
        self.client.post(reverse("tareas:asign_tarea"), {"personal": self.p_ana.pk, "tarea": tarea.pk})

        self.client.force_login(self.ana)
        self.client.get(reverse("tareas:ini_tareas"))   # genera la ejecución de hoy
        ejecucion = EjecucionTarea.objects.get(asignacion__tarea=tarea, fecha=self.hoy)
        self.client.post(reverse("tareas:completar_tarea", args=[ejecucion.pk]))
        ejecucion.refresh_from_db()
        self.assertTrue(ejecucion.completada)
        self.assertIsNotNone(ejecucion.fechaCompletada)

    def test_caso_09_trabajador_no_crea_ni_asigna(self):
        tarea = self.crear_tarea()
        self.client.force_login(self.ana)
        r1 = self.client.post(reverse("tareas:cre_tarea"), {
            "nombreTarea": "No permitida", "descripcion": "x", "tipo_tarea_tiempo": "diaria",
            "momentoTurno": "inicio", "fecha_inicio": self.hoy.isoformat(),
        })
        r2 = self.client.post(reverse("tareas:asign_tarea"), {"personal": self.p_ana.pk, "tarea": tarea.pk})
        self.assertRedirects(r1, reverse("usuarios:inicio"))
        self.assertRedirects(r2, reverse("usuarios:inicio"))
        self.assertEqual(Tarea.objects.count(), 1)
        self.assertEqual(AsignacionTarea.objects.count(), 0)

    def test_caso_10_no_completa_tarea_ajena(self):
        asignacion = AsignacionTarea.objects.create(personal=self.p_luis, tarea=self.crear_tarea())
        ejecucion = EjecucionTarea.objects.create(asignacion=asignacion, fecha=self.hoy)
        self.client.force_login(self.ana)
        respuesta = self.client.post(reverse("tareas:completar_tarea", args=[ejecucion.pk]))
        ejecucion.refresh_from_db()
        self.assertEqual(respuesta.status_code, 404)
        self.assertFalse(ejecucion.completada)

    def test_caso_11_no_repite_asignacion(self):
        datos = {"personal": self.p_ana.pk, "tarea": self.crear_tarea().pk}
        primera = AsignarTareaForm(datos)
        self.assertTrue(primera.is_valid())
        primera.save()
        self.assertFalse(AsignarTareaForm(datos).is_valid())

    def test_caso_12_inicio_solo_muestra_tareas_de_hoy(self):
        manana = self.hoy + timedelta(days=1)
        for tarea in (self.crear_tarea("Tarea de hoy"), self.crear_tarea("Tarea de mañana", fecha_inicio=manana)):
            AsignacionTarea.objects.create(personal=self.p_ana, tarea=tarea)
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("usuarios:inicio"))
        self.assertContains(respuesta, "Tarea de hoy")
        self.assertNotContains(respuesta, "Tarea de mañana")

        otra_fecha = self.client.get(reverse("tareas:ini_tareas"), {"desde": manana.isoformat()})
        self.assertContains(otra_fecha, "Tarea de mañana")

    def test_caso_18_filtro_de_fechas_invalido_o_invertido(self):
        self.client.force_login(self.ana)
        url = reverse("tareas:ini_tareas")
        for filtro in ({"desde": "abc"}, {"desde": "2026-99-99"}):
            with self.subTest(filtro=filtro):
                respuesta = self.client.get(url, filtro)
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.context["rango_desde"], self.hoy)
        respuesta = self.client.get(url, {"desde": "2026-12-10", "hasta": "2026-12-01"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.context["rango_desde"], date(2026, 12, 1))
        self.assertEqual(respuesta.context["rango_hasta"], date(2026, 12, 10))

    def test_extra_frecuencia_semanal_y_mensual(self):
        semanal = self.crear_tarea(tipo_tarea_tiempo="semanal", fecha_inicio=date(2026, 1, 5))
        self.assertTrue(semanal.ocurre_en(date(2026, 1, 12)))
        self.assertFalse(semanal.ocurre_en(date(2026, 1, 13)))
        mensual = self.crear_tarea(tipo_tarea_tiempo="mensual", fecha_inicio=date(2026, 1, 31))
        self.assertTrue(mensual.ocurre_en(date(2026, 4, 30)))   # mes de 30 días: cae el último día
        self.assertFalse(mensual.ocurre_en(date(2026, 3, 30)))

    def test_extra_tareas_de_dias_pasados_se_completan_solas(self):
        asignacion = AsignacionTarea.objects.create(
            personal=self.p_ana, tarea=self.crear_tarea(fecha_inicio=self.hoy - timedelta(days=5)),
            fechaAsignacion=self.hoy - timedelta(days=5),
        )
        ayer = EjecucionTarea.objects.create(asignacion=asignacion, fecha=self.hoy - timedelta(days=1))
        hecha = EjecucionTarea.objects.create(
            asignacion=asignacion, fecha=self.hoy - timedelta(days=2),
            estadoEjecucion=EjecucionTarea.EstadoTarea.COMPLETADA, fechaCompletada=timezone.now(),
        )
        hora_original = hecha.fechaCompletada

        self.client.force_login(self.ana)
        self.client.get(reverse("tareas:ini_tareas"))

        ayer.refresh_from_db()
        hecha.refresh_from_db()
        hoy = EjecucionTarea.objects.get(asignacion=asignacion, fecha=self.hoy)
        self.assertTrue(ayer.completada)                        # nadie la marcó: se completó sola
        self.assertEqual(hecha.fechaCompletada, hora_original)  # la que ya estaba hecha no se toca
        self.assertFalse(hoy.completada)                        # la de hoy sigue pendiente

    def test_extra_cancelar_tarea(self):
        asignacion = AsignacionTarea.objects.create(personal=self.p_ana, tarea=self.crear_tarea())
        ejecucion = EjecucionTarea.objects.create(asignacion=asignacion, fecha=self.hoy)
        url = reverse("tareas:can_tarea", args=[ejecucion.pk])

        # Un trabajador no puede cancelar
        self.client.force_login(self.ana)
        self.client.post(url)
        ejecucion.refresh_from_db()
        self.assertFalse(ejecucion.cancelada)

        # El secretario sí, y la tarea cancelada no se completa sola al pasar el día
        self.client.force_login(self.secretario)
        self.client.post(url)
        ejecucion.refresh_from_db()
        self.assertTrue(ejecucion.cancelada)
        EjecucionTarea.objects.filter(pk=ejecucion.pk).update(fecha=self.hoy - timedelta(days=1))
        self.client.get(reverse("tareas:ini_tareas"))
        ejecucion.refresh_from_db()
        self.assertTrue(ejecucion.cancelada)

    def test_extra_trabajador_ve_calendario_de_todos(self):
        AsignacionTarea.objects.create(personal=self.p_luis, tarea=self.crear_tarea("Ordeña"))
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("tareas:eventos_calendario"), {
            "start": self.hoy.isoformat(), "end": self.hoy.isoformat(),
        })
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()[0]["title"], "Ordeña · Luis")
