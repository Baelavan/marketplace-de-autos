from rest_framework import serializers
from .models import Car, CarImage


class CarImageSerializer(serializers.ModelSerializer):
    """Serializer simple de imagen (lectura)."""

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = CarImage
        fields = ['id', 'image', 'image_url', 'is_cover', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if request and obj.image:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url if obj.image else None


class CarListSerializer(serializers.ModelSerializer):
    """Serializer liviano para listados (evita N+1 con imágenes)."""

    cover_image = serializers.SerializerMethodField()
    seller_name = serializers.CharField(source='seller.username', read_only=True)
    fuel_type_display = serializers.CharField(
        source='get_fuel_type_display', read_only=True,
    )
    transmission_display = serializers.CharField(
        source='get_transmission_display', read_only=True,
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True,
    )
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            'id', 'brand', 'model', 'year', 'mileage', 'price',
            'fuel_type', 'fuel_type_display',
            'transmission', 'transmission_display',
            'color', 'status', 'status_display',
            'city', 'province', 'cover_image', 'seller_name',
            'is_favorited', 'created_at',
        ]

    def get_cover_image(self, obj):
        # Usa prefetch_related('images') desde la view
        images = list(obj.images.all())
        cover = next((img for img in images if img.is_cover), None)
        if not cover and images:
            cover = images[0]
        if not cover:
            return None
        request = self.context.get('request')
        return request.build_absolute_uri(cover.image.url) if request else cover.image.url

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        # Se anota desde la view con prefetch/annotate para evitar N+1
        return getattr(obj, 'is_favorited', False)


class CarDetailSerializer(serializers.ModelSerializer):
    """Serializer completo con todas las imágenes y datos del vendedor."""

    images = CarImageSerializer(many=True, read_only=True)
    seller = serializers.SerializerMethodField()
    fuel_type_display = serializers.CharField(
        source='get_fuel_type_display', read_only=True,
    )
    transmission_display = serializers.CharField(
        source='get_transmission_display', read_only=True,
    )
    status_display = serializers.CharField(
        source='get_status_display', read_only=True,
    )
    is_favorited = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = [
            'id', 'brand', 'model', 'year', 'mileage', 'price',
            'fuel_type', 'fuel_type_display',
            'transmission', 'transmission_display',
            'color', 'description',
            'status', 'status_display',
            'city', 'province',
            'seller', 'images',
            'is_favorited', 'is_owner',
            'created_at', 'updated_at',
        ]

    def get_seller(self, obj):
        return {
            'id': obj.seller.id,
            'username': obj.seller.username,
            'role': obj.seller.role,
            'role_display': obj.seller.get_role_display(),
            'phone': obj.seller.phone,
            'city': obj.seller.city,
            'province': obj.seller.province,
            'bio': obj.seller.bio,
        }

    def get_is_favorited(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return getattr(obj, 'is_favorited', False)

    def get_is_owner(self, obj):
        request = self.context.get('request')
        return bool(
            request and request.user.is_authenticated
            and obj.seller_id == request.user.id
        )


class CarWriteSerializer(serializers.ModelSerializer):
    """
    Serializer para crear/actualizar autos.
    El vendedor se asigna automáticamente desde el request.
    Soporta subida de imágenes en el mismo request (multipart).
    """

    images = CarImageSerializer(many=True, read_only=True)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
        help_text='Lista de imágenes a subir (multipart/form-data).',
    )
    cover_index = serializers.IntegerField(
        write_only=True, required=False, min_value=0,
        help_text='Índice (0-based) de la imagen que será la portada.',
    )

    class Meta:
        model = Car
        fields = [
            'id', 'brand', 'model', 'year', 'mileage', 'price',
            'fuel_type', 'transmission', 'color', 'description',
            'status', 'city', 'province',
            'images', 'uploaded_images', 'cover_index',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_year(self, value):
        current_year = 2026  # o datetime.now().year
        if value > current_year + 1:
            raise serializers.ValidationError(
                f'El año no puede ser mayor a {current_year + 1}.'
            )
        return value

    def validate(self, attrs):
        # En creación, año y kilometraje son obligatorios
        if self.instance is None:
            for field in ('brand', 'model', 'year', 'mileage', 'price',
                          'fuel_type', 'transmission', 'color', 'city', 'province'):
                if field not in attrs or attrs[field] in (None, ''):
                    raise serializers.ValidationError(
                        {field: 'Este campo es obligatorio.'}
                    )

        # cover_index no puede exceder la cantidad de imágenes subidas
        uploaded = attrs.get('uploaded_images') or []
        cover_index = attrs.get('cover_index')
        if cover_index is not None and uploaded and cover_index >= len(uploaded):
            raise serializers.ValidationError(
                {'cover_index': 'El índice de portada es mayor a la cantidad de imágenes.'}
            )

        # Máximo 15 imágenes por auto
        if len(uploaded) > 15:
            raise serializers.ValidationError(
                {'uploaded_images': 'Máximo 15 imágenes por auto.'}
            )

        return attrs

    def create(self, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        cover_index = validated_data.pop('cover_index', None)
        validated_data['seller'] = self.context['request'].user

        car = Car.objects.create(**validated_data)

        for idx, image in enumerate(uploaded_images):
            CarImage.objects.create(
                car=car,
                image=image,
                is_cover=(idx == (cover_index if cover_index is not None else 0)),
            )

        return car

    def update(self, instance, validated_data):
        uploaded_images = validated_data.pop('uploaded_images', [])
        cover_index = validated_data.pop('cover_index', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if uploaded_images:
            # Si el auto no tenía portada, la primera nueva lo es
            has_cover = instance.images.filter(is_cover=True).exists()
            for idx, image in enumerate(uploaded_images):
                is_cover = False
                if cover_index is not None:
                    is_cover = (idx == cover_index)
                elif not has_cover and idx == 0:
                    is_cover = True
                CarImage.objects.create(car=instance, image=image, is_cover=is_cover)

        return instance


class CarStatusSerializer(serializers.Serializer):
    """Endpoint dedicado para cambiar estado (disponible/reservado/vendido)."""

    status = serializers.ChoiceField(choices=Car.Status.choices)

    def validate_status(self, value):
        car = self.context['car']
        # Si ya está vendido, no se puede volver atrás
        if car.status == Car.Status.SOLD and value != Car.Status.SOLD:
            raise serializers.ValidationError(
                'Un auto vendido no puede volver a otro estado.'
            )
        return value