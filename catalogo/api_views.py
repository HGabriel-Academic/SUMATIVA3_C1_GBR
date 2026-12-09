from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser,IsAuthenticated

from .models import Comic, Editorial, Reserva
from .serializers import ( ComicSerializer, EditorialSerializer, ReservaSerializer)


class EditorialViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer
    permission_classes = [AllowAny]


class ComicViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ComicSerializer
    http_method_names = ["get", "patch", "head", "options"]

    def get_permissions(self):
        if self.action == "partial_update":
            return [IsAdminUser()]
        return [AllowAny()]

    def get_queryset(self):
        comics = Comic.objects.select_related("editorial")
        if not self.request.user.is_staff:
            comics = comics.filter(disponible=True)
        if self.action == "list":
            editorial = self.request.query_params.get("editorial", "").strip()
            buscar = self.request.query_params.get("buscar", "").strip()
            if editorial:
                if editorial.isascii() and editorial.isdigit() and len(editorial) <= 9:
                    comics = comics.filter(editorial_id=int(editorial))
                else:
                    comics = comics.none()
            if buscar:
                comics = comics.filter(titulo__icontains=buscar)
        return comics

class ReservaViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ReservaSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return (
            Reserva.objects.filter(usuario=self.request.user)
            .select_related("comic")
            .order_by("-fecha")
        )