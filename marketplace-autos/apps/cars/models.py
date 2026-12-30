from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Car(models.Model):
    """Auto publicado en el marketplace."""

    class FuelType(models.TextChoices):
        NAFTA = 'nafta', 'Nafta'
        DIESEL = 'diesel', 'Diésel'
        GNC = 'gnc', 'GNC'
        HIBRIDO = 'hibrido', 'Híbrido'
        ELECTRICO = 'electrico', 'Eléctrico'

    class Transmission(models.TextChoices):
        MANUAL = 'manual', 'Manual'
        AUTOMATICA = 'automatica', 'Automática'

    class Status(models.TextChoices):
        AVAILABLE = 'disponible', 'Disponible'
        RESERVED = 'reservado', 'Reservado'
        SOLD = 'vendido', 'Vendido'

    # Relación con el vendedor
    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='cars',
    )

    # Datos del vehículo
    brand = models.CharField(max_length=60, db_index=True)
    model = models.CharField(max_length=80, db_index=True)
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1950), MaxValueValidator(2100)],
    )
    mileage = models.PositiveIntegerField(help_text='Kilometraje en km.')
    price = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    fuel_type = models.CharField(max_length=12, choices=FuelType.choices)
    transmission = models.CharField(max_length=12, choices=Transmission.choices)
    color = models.CharField(max_length=40)
    description = models.TextField(blank=True, max_length=2000)

    # Estado y ubicación
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.AVAILABLE,
        db_index=True,
    )
    city = models.CharField(max_length=80, db_index=True)
    province = models.CharField(max_length=80, db_index=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Auto'
        verbose_name_plural = 'Autos'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['brand', 'model']),
            models.Index(fields=['status', 'city']),
            models.Index(fields=['price']),
        ]

    def __str__(self):
        return f'{self.brand} {self.model} ({self.year})'


class CarImage(models.Model):
    """Imagen asociada a un auto (1..N)."""

    car = models.ForeignKey(
        Car, on_delete=models.CASCADE, related_name='images',
    )
    image = models.ImageField(upload_to='cars/%Y/%m/')
    is_cover = models.BooleanField(default=False, help_text='Foto principal.')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Imagen de auto'
        verbose_name_plural = 'Imágenes de autos'
        ordering = ['-is_cover', 'uploaded_at']

    def __str__(self):
        return f'Imagen de {self.car}'