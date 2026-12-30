from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count

from .models import Car, CarImage


class CarImageInline(admin.TabularInline):
    """Inlines de imágenes dentro del auto (más compacto que StackedInline)."""

    model = CarImage
    extra = 1
    fields = ['image', 'preview', 'is_cover']
    readonly_fields = ['preview']

    @admin.display(description='Vista previa')
    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:60px;border-radius:4px;" />',
                obj.image.url,
            )
        return '—'


@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'brand', 'model', 'year', 'price_display',
        'status_badge', 'city', 'province', 'seller', 'images_count',
        'created_at',
    ]
    list_filter = [
        'status', 'fuel_type', 'transmission',
        'province', 'city', 'brand', 'year',
    ]
    search_fields = ['brand', 'model', 'description', 'seller__username', 'city']
    ordering = ['-created_at']
    list_select_related = ['seller']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [CarImageInline]

    fieldsets = (
        ('Vehículo', {
            'fields': (
                'brand', 'model', 'year', 'mileage', 'price',
                'fuel_type', 'transmission', 'color',
            ),
        }),
        ('Descripción y ubicación', {
            'fields': ('description', 'city', 'province'),
        }),
        ('Publicación', {
            'fields': ('seller', 'status', 'created_at', 'updated_at'),
        }),
    )

    # --- Columnas custom ---

    @admin.display(description='Precio', ordering='price')
    def price_display(self, obj):
        return f'${obj.price:,.0f}'

    @admin.display(description='Estado', ordering='status')
    def status_badge(self, obj):
        colors = {
            Car.Status.AVAILABLE: '#16a34a',  # verde
            Car.Status.RESERVED: '#d97706',   # ámbar
            Car.Status.SOLD: '#dc2626',       # rojo
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;'
            'border-radius:10px;font-size:12px;">{}</span>',
            color, obj.get_status_display(),
        )

    @admin.display(description='Imágenes')
    def images_count(self, obj):
        return obj.images.count()

    # --- Optimización del listado ---

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('seller').prefetch_related('images')

    # --- Acciones masivas ---

    actions = ['mark_as_sold', 'mark_as_reserved', 'mark_as_available']

    @admin.action(description='Marcar como vendidos')
    def mark_as_sold(self, request, queryset):
        updated = queryset.update(status=Car.Status.SOLD)
        self.message_user(request, f'{updated} auto(s) marcados como vendidos.')

    @admin.action(description='Marcar como reservados')
    def mark_as_reserved(self, request, queryset):
        updated = queryset.update(status=Car.Status.RESERVED)
        self.message_user(request, f'{updated} auto(s) marcados como reservados.')

    @admin.action(description='Marcar como disponibles')
    def mark_as_available(self, request, queryset):
        updated = queryset.update(status=Car.Status.AVAILABLE)
        self.message_user(request, f'{updated} auto(s) marcados como disponibles.')


@admin.register(CarImage)
class CarImageAdmin(admin.ModelAdmin):
    """Admin directo de imágenes (útil para limpiar huérfanas o revisar uploads)."""

    list_display = ['id', 'car', 'thumbnail', 'is_cover', 'uploaded_at']
    list_filter = ['is_cover', 'uploaded_at']
    search_fields = ['car__brand', 'car__model', 'car__seller__username']
    list_select_related = ['car']
    readonly_fields = ['thumbnail', 'uploaded_at']

    @admin.display(description='Miniatura')
    def thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:50px;border-radius:4px;" />',
                obj.image.url,
            )
        return '—'