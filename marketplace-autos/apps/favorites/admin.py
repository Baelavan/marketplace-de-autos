from django.contrib import admin
from .models import Favorite


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'car', 'car_seller', 'created_at']
    list_filter = ['created_at']
    search_fields = [
        'user__username', 'user__email',
        'car__brand', 'car__model',
    ]
    list_select_related = ['user', 'car', 'car__seller']
    readonly_fields = ['created_at']
    autocomplete_fields = ['user', 'car']

    @admin.display(description='Vendedor del auto', ordering='car__seller')
    def car_seller(self, obj):
        return obj.car.seller.username