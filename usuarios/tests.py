from django.test import TestCase
from django.urls import reverse

from .forms import AutoRegistroForm, RegistroPersonalForm
from .models import Asistencia, Personal, Usuario

CLAVE = "Fundo-Clave-2026"


def crear_usuario(nombre, cargo=Usuario.Cargo.TRABAJADOR, **extra):
    return Usuario.objects.create_user(nombre, f"{nombre}@prueba.cl", CLAVE, cargo=cargo, **extra)


class SeguridadTests(TestCase):
    def setUp(self):
        self.admin = crear_usuario("admin", Usuario.Cargo.ADMIN)
        self.secretario = crear_usuario("secretario", Usuario.Cargo.SECRETARIO)
        self.trabajador = crear_usuario("trabajador")

    def login(self, usuario, clave=CLAVE):
        return self.client.post(reverse("usuarios:login"), {"username": usuario, "password": clave})

    def test_caso_01a_contrasena_incorrecta(self):
        respuesta = self.login("trabajador", "incorrecta")
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Usuario, RUT o contraseña incorrectos")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_caso_01b_trabajador_no_abre_listado_personal(self):
        self.client.force_login(self.trabajador)
        respuesta = self.client.get(reverse("usuarios:list_personal"))
        self.assertRedirects(respuesta, reverse("usuarios:inicio"))

    def test_caso_05_cuenta_autorregistrada_queda_pendiente(self):
        self.client.post(reverse("usuarios:auto_registro"), {
            "username": "nuevo", "email": "nuevo@prueba.cl", "password1": CLAVE, "password2": CLAVE,
        })
        self.assertFalse(Usuario.objects.get(username="nuevo").is_active)
        self.assertContains(self.login("nuevo"), "pendiente de aprobación")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_caso_19_trabajador_no_entra_a_rutas_administrativas(self):
        ficha = Personal.objects.create(usuario=self.admin, nombre="Admin", rut="11111111-1")
        rutas = [
            reverse("usuarios:register"),
            reverse("usuarios:edit_usuario", args=[self.admin.pk]),
            reverse("usuarios:list_usuarios"),
            reverse("usuarios:regis_personal"),
            reverse("usuarios:list_personal"),
            reverse("usuarios:edit_personal", args=[ficha.pk]),
            "/alertas",
        ]
        self.client.force_login(self.trabajador)
        for ruta in rutas:
            with self.subTest(ruta=ruta):
                self.assertRedirects(self.client.get(ruta), reverse("usuarios:inicio"))

    def test_caso_20_autorregistro_rechaza_claves_debiles(self):
        for clave in ("password", "8273645091827"):
            with self.subTest(clave=clave):
                form = AutoRegistroForm({
                    "username": "nuevo", "email": "nuevo@prueba.cl", "password1": clave, "password2": clave,
                })
                self.assertFalse(form.is_valid())
                self.assertIn("password2", form.errors)

    def test_extra_admin_por_cargo_puede_administrar(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("usuarios:list_personal")).status_code, 200)

    def test_extra_secretario_no_crea_admin(self):
        datos = {"username": "otro", "email": "otro@prueba.cl", "cargo": "admin",
                 "password1": CLAVE, "password2": CLAVE}
        self.client.force_login(self.secretario)
        self.client.post(reverse("usuarios:register"), datos)
        self.assertFalse(Usuario.objects.filter(username="otro").exists())

        self.client.force_login(self.admin)
        self.client.post(reverse("usuarios:register"), datos)
        self.assertTrue(Usuario.objects.filter(username="otro", cargo="admin").exists())


class PersonalTests(TestCase):
    def setUp(self):
        self.secretario = crear_usuario("secretario", Usuario.Cargo.SECRETARIO)
        self.trabajador = crear_usuario("trabajador")
        self.personal = Personal.objects.create(
            usuario=self.trabajador, nombre="Trabajador", rut="11111111-1"
        )

    def test_caso_06_baja_de_trabajador(self):
        self.client.force_login(self.secretario)
        self.client.post(reverse("usuarios:baja_personal", args=[self.personal.pk]))
        self.personal.refresh_from_db()
        self.trabajador.refresh_from_db()
        self.assertEqual(self.personal.estado, Personal.Estado.INACTIVO)
        self.assertFalse(self.trabajador.is_active)

        self.client.logout()
        self.client.post(reverse("usuarios:login"), {"username": "trabajador", "password": CLAVE})
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_extra_login_con_usuario_o_rut(self):
        Personal.objects.create(usuario=self.secretario, nombre="Secretario", rut="1000005-K")
        casos = (
            ("trabajador", self.trabajador), ("11111111-1", self.trabajador),
            ("11.111.111-1", self.trabajador), ("111111111", self.trabajador),
            ("1.000.005-k", self.secretario),
        )
        url = reverse("usuarios:login")
        for ingresado, usuario in casos:
            with self.subTest(ingresado=ingresado):
                self.client.logout()
                self.client.post(url, {"username": ingresado, "password": CLAVE})
                self.assertEqual(self.client.session.get("_auth_user_id"), str(usuario.pk))

        self.client.logout()
        for ingresado, clave in (("11111111-1", "incorrecta"), ("22222222-2", CLAVE), ("-", CLAVE)):
            with self.subTest(ingresado=ingresado, clave=clave):
                respuesta = self.client.post(url, {"username": ingresado, "password": clave})
                self.assertEqual(respuesta.status_code, 200)
                self.assertNotIn("_auth_user_id", self.client.session)

    def form_rut(self, rut):
        return RegistroPersonalForm({
            "usuario": self.secretario.pk, "nombre": "Secretario", "rut": rut, "estado": "activo",
        })

    def test_caso_07_rut_invalido_y_repetido(self):
        self.assertTrue(self.form_rut("22.222.222-2").is_valid())
        self.assertIn("rut", self.form_rut("22.222.222-3").errors)   # dígito verificador malo
        self.assertIn("rut", self.form_rut("11.111.111-1").errors)   # repetido

    def test_extra_rut_sin_numeros(self):
        self.assertIn("rut", self.form_rut("-").errors)

    def test_caso_08_asistencia_no_se_duplica(self):
        self.client.force_login(self.trabajador)
        url = reverse("usuarios:marcar_asistencia")
        self.client.post(url)
        respuesta = self.client.post(url, follow=True)
        self.assertEqual(Asistencia.objects.filter(personal=self.personal).count(), 1)
        self.assertContains(respuesta, "Ya habías iniciado tu turno hoy.")
