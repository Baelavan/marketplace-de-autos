from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Usuario extendido con datos de vendedor."""

    class Role(models.TextChoices):
        PARTICULAR = 'part', 'Particular'
        CONCESIONARIO = 'conc', 'Pequeño concesionario'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.PARTICULAR,
        help_text='Tipo de vendedor.',
    )
    phone = models.CharField(max_length=30, blank=True)
    city = models.CharField(max_length=80, blank=True)
    province = models.CharField(max_length=80, blank=True)
    bio = models.TextField(max_length=300, blank=True, help_text='Descripción corta.')

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-date_joined']

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'