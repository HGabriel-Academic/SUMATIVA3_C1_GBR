from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Comic, Editorial, Reserva
from .serializers import ( ComicSerializer, EditorialSerializer, ReservaSerializer)


class EditorialViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Editorial.objects.all()
    serializer_class = EditorialSerializer
    permission_classes = [AllowAny]


class ComicViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ComicSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        comics = Comic.objects.filter(disponible=True).select_related("editorial")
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