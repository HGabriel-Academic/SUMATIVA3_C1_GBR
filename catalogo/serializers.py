from rest_framework import serializers

from .models import Comic, Editorial


class EditorialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Editorial
        fields = ("id", "nombre")


class ComicSerializer(serializers.ModelSerializer):
    editorial = serializers.StringRelatedField()
    editorial_id = serializers.IntegerField(read_only=True)
    agotado = serializers.SerializerMethodField()

    class Meta:
        model = Comic
        fields = (
            "id", "titulo", "editorial", "editorial_id", "portada",
            "precio", "numero_tomo", "tapa_dura", "stock", "agotado",
            "disponible", "descripcion",
        )

    def get_agotado(self, obj):
        return obj.stock == 0