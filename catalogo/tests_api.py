from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken

from .models import Comic, Editorial, Reserva

User = get_user_model()
CLAVE = "Inacap.2026"
RUT = "12.345.678-5"


class ApiTests(APITestCase):
    def setUp(self):
        self.ed_a = Editorial.objects.create(nombre="Editorial A")
        self.ed_b = Editorial.objects.create(nombre="Editorial B")
        self.batman = Comic.objects.create(
            titulo="Batman Año Uno", editorial=self.ed_a,
            portada="portadas/a.jpg", precio=10000,
            numero_tomo=1, stock=5, disponible=True)
        self.agotado = Comic.objects.create(
            titulo="Superman", editorial=self.ed_b,
            portada="portadas/b.jpg", precio=9000,
            numero_tomo=1, stock=0, disponible=True)
        self.oculto = Comic.objects.create(
            titulo="Oculto", editorial=self.ed_a,
            portada="portadas/c.jpg", precio=8000,
            numero_tomo=1, stock=3, disponible=False)
        self.cliente = User.objects.create_user(
            "api_cliente", password=CLAVE,
            first_name="Cliente", email="cliente@example.com")
        self.otra = User.objects.create_user(
            "api_otra", password=CLAVE,
            first_name="Otra", email="otra@example.com")
        self.staff = User.objects.create_user(
            "api_staff", password=CLAVE, first_name="Staff",
            email="staff@example.com", is_staff=True)

    def token(self, usuario):
        r = self.client.post(
            reverse("api:token_obtain_pair"),
            {"username": usuario.username, "password": CLAVE}, format="json")
        self.assertEqual(r.status_code, 200)
        return r.data["access"]

    def entrar(self, usuario):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token(usuario))

    def reservar(self, comic, **extra):
        datos = {"comic": comic.pk, "rut": RUT, "cantidad": 1}
        datos.update(extra)
        return self.client.post(reverse("api:reserva-list"), datos, format="json")

    def reserva_de(self, usuario):
        return Reserva.objects.create(
            comic=self.batman, usuario=usuario, nombre=usuario.first_name,
            correo=usuario.email, rut=RUT, cantidad=1)

    def test_publico_lista_solo_disponibles(self):
        r = self.client.get(reverse("api:comic-list"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(
            {c["titulo"] for c in r.data}, {"Batman Año Uno", "Superman"})
        superman = next(c for c in r.data if c["titulo"] == "Superman")
        self.assertTrue(superman["agotado"])
        self.assertTrue(superman["portada"].startswith("http"))

    def test_filtro_y_busqueda_combinados(self):
        r = self.client.get(reverse("api:comic-list"),
                            {"editorial": self.ed_a.pk, "buscar": "batman"})
        self.assertEqual(len(r.data), 1)
        r = self.client.get(reverse("api:comic-list"),
                            {"editorial": self.ed_b.pk, "buscar": "batman"})
        self.assertEqual(len(r.data), 0)

    def test_detalle_no_disponible_o_inexistente_404(self):
        for pk in (self.oculto.pk, 99999):
            r = self.client.get(reverse("api:comic-detail", args=[pk]))
            self.assertEqual(r.status_code, 404)

    def test_escritura_sin_token_rechazada(self):
        self.assertEqual(self.client.post(reverse("api:comic-list")).status_code, 405)
        self.assertEqual(self.client.post(reverse("api:editorial-list")).status_code, 405)
        r = self.client.patch(
            reverse("api:comic-detail", args=[self.batman.pk]),
            {"stock": 9}, format="json")
        self.assertEqual(r.status_code, 401)

    def test_token_de_acceso_dura_30_minutos(self):
        acceso = AccessToken(self.token(self.cliente))
        self.assertEqual(acceso["exp"] - acceso["iat"], 1800)

    def test_reservas_exigen_token_valido(self):
        url = reverse("api:reserva-list")
        self.assertEqual(self.client.get(url).status_code, 401)
        vencido = AccessToken.for_user(self.cliente)
        vencido.set_exp(lifetime=-timedelta(seconds=10))
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + str(vencido))
        self.assertEqual(self.client.get(url).status_code, 401)

    def test_lista_solo_reservas_propias(self):
        self.reserva_de(self.cliente)
        self.reserva_de(self.otra)
        self.entrar(self.cliente)
        r = self.client.get(reverse("api:reserva-list"))
        self.assertEqual(len(r.data), 1)

    def test_detalle_de_reserva_ajena_404(self):
        ajena = self.reserva_de(self.otra)
        self.entrar(self.cliente)
        r = self.client.get(reverse("api:reserva-detail", args=[ajena.pk]))
        self.assertEqual(r.status_code, 404)

    def test_crear_reserva_toma_el_dueno_del_token(self):
        self.entrar(self.cliente)
        r = self.reservar(self.batman, cantidad=2, usuario=self.otra.pk)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Reserva.objects.get().usuario, self.cliente)
        self.batman.refresh_from_db()
        self.assertEqual(self.batman.stock, 3)

    def test_reserva_invalida_responde_400(self):
        self.entrar(self.cliente)
        self.assertEqual(self.reservar(self.batman, cantidad=4).status_code, 400)
        self.assertEqual(self.reservar(self.batman, rut="12.345.678-9").status_code, 400)
        self.assertEqual(self.reservar(self.agotado).status_code, 400)
        self.assertEqual(self.reservar(self.oculto).status_code, 400)
        self.batman.stock = 2
        self.batman.save()
        r = self.reservar(self.batman, cantidad=3)
        self.assertEqual(r.status_code, 400)
        self.assertIn("detalle", r.data)
        self.assertEqual(Reserva.objects.count(), 0)
        self.batman.refresh_from_db()
        self.assertEqual(self.batman.stock, 2)

    def test_reservas_no_se_borran_ni_se_editan(self):
        reserva = self.reserva_de(self.cliente)
        self.entrar(self.cliente)
        url = reverse("api:reserva-detail", args=[reserva.pk])
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.assertEqual(self.client.patch(url, {"cantidad": 2}, format="json").status_code, 405)

    def test_cliente_no_modifica_comics(self):
        self.entrar(self.cliente)
        r = self.client.patch(
            reverse("api:comic-detail", args=[self.batman.pk]),
            {"stock": 9}, format="json")
        self.assertEqual(r.status_code, 403)

    def test_staff_modifica_ve_ocultos_y_no_elimina(self):
        self.entrar(self.staff)
        url = reverse("api:comic-detail", args=[self.batman.pk])
        r = self.client.patch(url, {"stock": 9, "precio": 11000}, format="json")
        self.assertEqual(r.status_code, 200)
        self.batman.refresh_from_db()
        self.assertEqual((self.batman.stock, self.batman.precio), (9, 11000))
        oculto = reverse("api:comic-detail", args=[self.oculto.pk])
        self.assertEqual(self.client.get(oculto).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 405)