from rest_framework import serializers
from .models import Favorite
from apps.cars.serializers import CarListSerializer


class FavoriteSerializer(serializers.ModelSerializer):
    """Listado de favoritos con datos resumidos del auto."""

    car = CarListSerializer(read_only=True)

    class Meta:
        model = Favorite
        fields = ['id', 'car', 'created_at']
        read_only_fields = ['id', 'created_at']


class FavoriteCreateSerializer(serializers.Serializer):
    """Crear favorito pasando solo el car_id."""

    car_id = serializers.IntegerField()

    def validate_car_id(self, value):
        from apps.cars.models import Car
        try:
            car = Car.objects.get(pk=value)
        except Car.DoesNotExist:
            raise serializers.ValidationError('El auto no existe.')
        if car.seller_id == self.context['request'].user.id:
            raise serializers.ValidationError('No podés agregar tu propio auto a favoritos.')
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        car_id = validated_data['car_id']
        fav, _ = Favorite.objects.get_or_create(user=user, car_id=car_id)
        return fav