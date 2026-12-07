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
        return Comic.objects.filter(disponible=True).select_related("editorial")