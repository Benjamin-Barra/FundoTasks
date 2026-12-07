from unittest.mock import patch

from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from usuarios.models import Usuario

from .models import Alerta, Cisterna, LecturaSensor


@override_settings(SENSOR_API_KEY="clave-de-prueba")
class CisternaTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        for cargo in Usuario.Cargo.values:
            Usuario.objects.create_user(cargo, f"{cargo}@prueba.cl", "Fundo-Clave-2026", cargo=cargo)

    def enviar(self, porcentaje, clave="clave-de-prueba"):
        return self.client.post(
            reverse("cisterna:api_lecturas"),
            {"nivelAgua": 100, "porcentajeLlenado": porcentaje},
            content_type="application/json",
            headers={"X-API-KEY": clave} if clave else {},
        )

    def entrar(self, cargo):
        self.client.force_login(Usuario.objects.get(username=cargo))

    def test_caso_02_cisterna_vacia_y_llena(self):
        # La API recibe el porcentaje ya calculado por el microcontrolador
        for porcentaje, litros, estado in ((0, 0, "critico"), (100, 30000, "lleno")):
            with self.subTest(porcentaje=porcentaje):
                self.assertEqual(self.enviar(porcentaje).status_code, 201)
                lectura = LecturaSensor.objects.latest("idLectura")
                self.assertEqual(lectura.litros, litros)
                self.assertEqual(lectura.estado, estado)

    def test_caso_13_api_key_ausente_o_incorrecta(self):
        for clave in (None, "incorrecta"):
            with self.subTest(clave=clave):
                self.assertEqual(self.enviar(50, clave).status_code, 401)
        self.assertEqual(LecturaSensor.objects.count(), 0)

    def test_caso_14_lectura_fuera_de_rango(self):
        for porcentaje in (-1, 101, "texto"):
            with self.subTest(porcentaje=porcentaje):
                self.assertEqual(self.enviar(porcentaje).status_code, 400)
        self.assertEqual(LecturaSensor.objects.count(), 0)
        self.assertEqual(Alerta.objects.count(), 0)

    def test_caso_15_umbrales(self):
        cisterna = Cisterna.obtener()
        for porcentaje, estado in ((39, "critico"), (40, "medio"), (89, "medio"), (90, "lleno")):
            with self.subTest(porcentaje=porcentaje):
                self.assertEqual(cisterna.estadoSegunPorcentaje(porcentaje), estado)

    def test_caso_16_mismo_estado_no_duplica_aviso(self):
        self.enviar(30)
        self.enviar(25)
        self.assertEqual(LecturaSensor.objects.count(), 2)
        self.assertEqual(Alerta.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_caso_17_cambio_de_estado_avisa_a_admin_y_secretario(self):
        self.enviar(30)
        self.assertEqual(Alerta.objects.get().nivelAlerta, "critico")
        self.assertCountEqual(mail.outbox[0].to, ["admin@prueba.cl", "secretario@prueba.cl"])

    def test_extra_fallo_de_correo_no_bota_la_api(self):
        with patch("cisterna.views.send_mail", side_effect=OSError("SMTP caído")):
            with self.assertLogs("cisterna.views", level="ERROR"):
                self.assertEqual(self.enviar(30).status_code, 201)
        self.assertEqual(Alerta.objects.count(), 1)

    def test_extra_pagina_sensor_con_y_sin_lecturas(self):
        self.entrar("trabajador")
        self.assertContains(self.client.get(reverse("usuarios:cisterna")), "Todavía no hay lecturas")
        self.enviar(30)
        self.assertContains(self.client.get(reverse("usuarios:cisterna")), "Nivel crítico")

    def test_extra_panel_agua_muestra_ultima_lectura(self):
        self.entrar("secretario")
        for porcentaje in (55, 72):
            self.enviar(porcentaje)
            self.assertContains(self.client.get(reverse("usuarios:agua")), f"{porcentaje}%")
        self.assertContains(self.client.get(reverse("usuarios:inicio")), 'id="panel-agua"')
        self.entrar("trabajador")
        self.assertRedirects(self.client.get(reverse("usuarios:agua")), reverse("usuarios:inicio"))

    def test_extra_grafico_resume_muchas_lecturas(self):
        cisterna = Cisterna.obtener()
        LecturaSensor.objects.bulk_create(
            LecturaSensor(cisterna=cisterna, nivelAgua=10, porcentajeLlenado=50) for _ in range(200)
        )
        self.entrar("trabajador")
        for _ in range(2):   # la segunda vez sale de la caché
            serie = self.client.get(reverse("usuarios:cisterna")).context["lecturas_json"]
            self.assertLessEqual(len(serie), 121)
            self.assertEqual(serie[0]["p"], 50)

    def test_extra_pagina_alertas_filtra_y_pagina(self):
        cisterna = Cisterna.obtener()
        for i in range(16):
            Alerta.objects.create(cisterna=cisterna, nivelAlerta="critico", descripcion=f"Alerta {i}")
        Alerta.objects.create(cisterna=cisterna, nivelAlerta="lleno", descripcion="Alerta de llenado")
        self.entrar("secretario")
        for filtro, total in (("", 17), ("critico", 16), ("medio", 0), ("inventado", 17)):
            with self.subTest(filtro=filtro):
                respuesta = self.client.get("/alertas", {"estado": filtro, "pagina": "2"})
                self.assertEqual(respuesta.status_code, 200)
                self.assertEqual(respuesta.context["pagina"].paginator.count, total)
