from rest_framework import serializers

from .models import Auto, Compra


class AutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Auto
        fields = ['id', 'marca', 'modelo', 'anio', 'precio', 'estado', 'imagen', 'disponible']
        # Al crear un auto se usa el valor del modelo. La compra cambia su disponibilidad.
        read_only_fields = ['disponible']
        extra_kwargs = {'anio': {'min_value': 1}, 'precio': {'min_value': 1}}


class CompraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Compra
        fields = ['id', 'auto', 'fecha', 'precio_final']
        read_only_fields = ['fecha', 'precio_final']
