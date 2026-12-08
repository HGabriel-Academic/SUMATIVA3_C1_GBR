from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Comic, Editorial
from .serializers import ComicSerializer, EditorialSerializer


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