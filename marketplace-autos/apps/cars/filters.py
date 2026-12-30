import django_filters
from .models import Car


class CarFilter(django_filters.FilterSet):
    """Filtros avanzados para el listado de autos."""

    brand = django_filters.CharFilter(lookup_expr='iexact')
    model = django_filters.CharFilter(lookup_expr='icontains')
    city = django_filters.CharFilter(lookup_expr='iexact')
    province = django_filters.CharFilter(lookup_expr='iexact')
    fuel_type = django_filters.ChoiceFilter(choices=Car.FuelType.choices)
    transmission = django_filters.ChoiceFilter(choices=Car.Transmission.choices)
    status = django_filters.ChoiceFilter(choices=Car.Status.choices)

    # Rangos
    year_min = django_filters.NumberFilter(field_name='year', lookup_expr='gte')
    year_max = django_filters.NumberFilter(field_name='year', lookup_expr='lte')
    price_min = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    price_max = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    mileage_max = django_filters.NumberFilter(field_name='mileage', lookup_expr='lte')

    # Dueño (para "mis autos" o filtrar por vendedor)
    seller = django_filters.NumberFilter(field_name='seller_id')

    class Meta:
        model = Car
        fields = [
            'brand', 'model', 'city', 'province',
            'fuel_type', 'transmission', 'status',
            'year_min', 'year_max', 'price_min', 'price_max', 'mileage_max',
            'seller',
        ]