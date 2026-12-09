from django.core.exceptions import ValidationError as DjangoValidationError 
from rest_framework import serializers
from .models import Comic, Editorial, Reserva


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
        read_only_fields = (
            "titulo", "portada", "numero_tomo", "tapa_dura", "descripcion",
        )    

    def get_agotado(self, obj):
        return obj.stock == 0

class ReservaSerializer(serializers.ModelSerializer):
    comic_titulo = serializers.CharField(source="comic.titulo", read_only=True)
    total = serializers.IntegerField(read_only=True)

    class Meta:
        model = Reserva
        fields = (
            "id", "codigo", "comic", "comic_titulo", "nombre", "correo",
            "rut", "cantidad", "precio_unitario", "total", "fecha",
        )
        read_only_fields = (
            "id", "codigo", "nombre", "correo", "precio_unitario", "fecha",
        )

    def create(self, validated_data):
        usuario = self.context["request"].user
        if not usuario.email:
            raise serializers.ValidationError(
                {"detalle": ["Tu cuenta no tiene correo registrado."]}
            )
        reserva = Reserva(
            usuario=usuario,
            nombre=(usuario.get_full_name() or usuario.username)[:120],
            correo=usuario.email,
            **validated_data,
        )
        try:
            reserva.save()
        except DjangoValidationError as error:
            raise serializers.ValidationError({"detalle": error.messages})
        return reserva