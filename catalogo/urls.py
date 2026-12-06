from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = "catalogo"
urlpatterns = [
    path("", views.catalogo, name="inicio"),
    path("comics/<int:pk>/", views.detalle, name="detalle"),
    path("comics/<int:pk>/reservar/", views.reservar, name="reservar"),
    path("reservas/<uuid:codigo>/comprobante/",views.comprobante,name="comprobante"),
    path("registro/", views.registro, name="registro"),
    path("entrar/", auth_views.LoginView.as_view(template_name="catalogo/login.html"), name="login"),
    path("salir/", auth_views.LogoutView.as_view(), name="logout"),
    path("mis-reservas/", views.mis_reservas, name="mis_reservas"),
]
