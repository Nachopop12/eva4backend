from django.db import models
from django.conf import settings

class Auto(models.Model):
    ESTADO = [
        ('nuevo', 'Nuevo'),
        ('usado', 'Usado'),
    ]
    disponible = models.BooleanField(default=True, verbose_name="Disponible")
    marca = models.CharField(max_length=50, verbose_name="Marca")
    modelo = models.CharField(max_length=50, verbose_name="Modelo")
    anio = models.PositiveIntegerField(verbose_name="Año")
    precio = models.PositiveIntegerField(verbose_name="Precio")
    estado = models.CharField(max_length=10, choices=ESTADO, verbose_name="Estado")
    imagen = models.ImageField(upload_to="autos", verbose_name="Imagen", null=True, blank=True)

    def __str__(self):
        return f"{self.marca} {self.modelo} ({self.anio})"

    def delete(self, using=None, keep_parents=False):
        imagen = self.imagen
        super().delete(using, keep_parents)
        if imagen:
            imagen.storage.delete(imagen.name)
        
class Cliente(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cliente")
    rut = models.CharField(max_length=12, unique=True, verbose_name="RUT")
    telefono = models.CharField(max_length=15, verbose_name="Teléfono")
    direccion = models.CharField(max_length=120, verbose_name="Dirección")

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.rut})"


class Compra(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name="compras")
    auto = models.ForeignKey(Auto, on_delete=models.PROTECT, related_name="compras")
    fecha = models.DateTimeField(auto_now_add=True)
    precio_final = models.PositiveIntegerField(verbose_name="Precio final")

    def __str__(self):
        return f"{self.cliente} - {self.auto}"