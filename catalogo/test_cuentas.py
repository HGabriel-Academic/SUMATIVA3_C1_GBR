from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Comic, Editorial, Reserva

User = get_user_model()


class CuentasTests(TestCase):
    def setUp(self):
        editorial = Editorial.objects.create(nombre="Editorial de prueba")
        self.comic = Comic.objects.create(
            titulo="Aventura", editorial=editorial,
            portada="portadas/prueba.jpg", precio=12990,
            numero_tomo=1, stock=5, disponible=True,
        )
        self.ana = User.objects.create_user(
            "ana", password="Inacap.2026",
            first_name="Ana", email="ana@example.com")
        self.beto = User.objects.create_user(
            "beto", password="Inacap.2026",
            first_name="Beto", email="beto@example.com")

    def reserva_de(self, usuario):
        return Reserva.objects.create(
            comic=self.comic, usuario=usuario, nombre=usuario.first_name,
            correo=usuario.email, rut="12.345.678-5", cantidad=1)

    def datos_registro(self, **cambios):
        datos = {
            "username": "nueva", "first_name": "Nueva",
            "email": "nueva@example.com",
            "password1": "ClaveSegura.2026x", "password2": "ClaveSegura.2026x",
        }
        datos.update(cambios)
        return datos

    def test_registro_valido_abre_sesion(self):
        r = self.client.post(reverse("catalogo:registro"), self.datos_registro())
        self.assertRedirects(r, reverse("catalogo:inicio"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_registro_rechaza_correo_repetido_y_clave_debil(self):
        url = reverse("catalogo:registro")
        self.client.post(url, self.datos_registro(email="ANA@example.com"))
        self.client.post(url, self.datos_registro(
            username="otra", password1="12345678", password2="12345678"))
        self.assertFalse(User.objects.filter(username__in=["nueva", "otra"]).exists())

    def test_cerrar_sesion(self):
        self.client.force_login(self.ana)
        self.client.post(reverse("catalogo:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_reservar_sin_sesion_y_regreso(self):
        url = reverse("catalogo:reservar", args=[self.comic.pk])
        login = reverse("catalogo:login")
        self.assertRedirects(self.client.get(url), f"{login}?next={url}")
        r = self.client.post(f"{login}?next={url}", {
            "username": "ana", "password": "Inacap.2026", "next": url})
        self.assertRedirects(r, url)

    def test_reserva_toma_datos_de_la_cuenta(self):
        self.client.force_login(self.ana)
        url = reverse("catalogo:reservar", args=[self.comic.pk])
        r = self.client.post(url, {"rut": "12.345.678-5", "cantidad": 2})
        reserva = Reserva.objects.get()
        self.assertEqual(reserva.usuario, self.ana)
        self.assertEqual(reserva.nombre, "Ana")
        self.assertEqual(reserva.correo, "ana@example.com")
        self.assertRedirects(
            r, reverse("catalogo:comprobante", args=[reserva.codigo]))

    def test_mis_reservas_solo_las_propias(self):
        propia, ajena = self.reserva_de(self.ana), self.reserva_de(self.beto)
        self.client.force_login(self.ana)
        r = self.client.get(reverse("catalogo:mis_reservas"))
        self.assertContains(r, str(propia.codigo))
        self.assertNotContains(r, str(ajena.codigo))

    def test_comprobante_ajeno_responde_404(self):
        ajena, propia = self.reserva_de(self.beto), self.reserva_de(self.ana)
        self.client.force_login(self.ana)
        self.assertEqual(self.client.get(
            reverse("catalogo:comprobante", args=[ajena.codigo])).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("catalogo:comprobante", args=[propia.codigo])).status_code, 200)