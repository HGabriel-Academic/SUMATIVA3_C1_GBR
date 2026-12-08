from rest_framework.routers import DefaultRouter
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .api_views import ComicViewSet, EditorialViewSet, ReservaViewSet

app_name = "api"

router = DefaultRouter()
router.register("editoriales", EditorialViewSet, basename="editorial")
router.register("comics", ComicViewSet, basename="comic")
router.register("reservas", ReservaViewSet, basename="reserva")

urlpatterns = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
] + router.urls