from django.db.models import Prefetch, Exists, OuterRef
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
#from django.shortcuts import render
from .models import Car, CarImage
from .serializers import (
    CarListSerializer,
    CarDetailSerializer,
    CarWriteSerializer,
    CarStatusSerializer,
    CarImageSerializer,
)
from .permissions import IsOwnerOrReadOnly
from .filters import CarFilter
from apps.favorites.models import Favorite


class CarViewSet(viewsets.ModelViewSet):
    """
    ViewSet principal de autos.

    - list/retrieve: público (solo muestra autos disponibles salvo filtro explícito)
    - create: requiere autenticación
    - update/partial_update/destroy: solo el dueño
    """

    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = CarFilter
    search_fields = ['brand', 'model', 'description']
    ordering_fields = ['created_at', 'price', 'year', 'mileage']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Car.objects.select_related('seller').prefetch_related(
            Prefetch(
                'images',
                queryset=CarImage.objects.order_by('-is_cover', 'uploaded_at'),
            )
        )

        # Anota si el usuario logueado tiene el auto en favoritos (evita N+1)
        user = self.request.user
        if user.is_authenticated:
            qs = qs.annotate(
                is_favorited=Exists(
                    Favorite.objects.filter(user=user, car=OuterRef('pk'))
                )
            )

        # En listados públicos, por defecto solo autos disponibles.
        # En "mis autos" o si se filtra por status explícito, se muestra todo.
        if self.action == 'list':
            status_filter = self.request.query_params.get('status')
            if not status_filter:
                qs = qs.filter(status=Car.Status.AVAILABLE)

        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return CarListSerializer
        if self.action in ('create', 'update', 'partial_update'):
            return CarWriteSerializer
        return CarDetailSerializer

    def get_permissions(self):
        # Crear requiere autenticación; el resto usa la clase base
        if self.action == 'create':
            return [IsAuthenticated()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)

    # ---------- Acciones custom ----------

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_cars(self, request):
        """GET /api/cars/my_cars/ — Autos del usuario logueado (todos los estados)."""
        qs = self.get_queryset().filter(seller=request.user)
        # No filtramos por status acá porque get_queryset solo filtra en action == 'list'
        page = self.paginate_queryset(qs)
        serializer = CarListSerializer(
            page or qs, many=True, context=self.get_serializer_context(),
        )
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def set_status(self, request, pk=None):
        """
        POST /api/cars/{id}/set_status/ — Cambia el estado del auto.
        Body: {"status": "reservado" | "vendido" | "disponible"}
        Solo el dueño.
        """
        car = self.get_object()
        if car.seller_id != request.user.id:
            return Response(
                {'detail': 'Solo el dueño puede cambiar el estado.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        serializer = CarStatusSerializer(
            data=request.data, context={'car': car},
        )
        serializer.is_valid(raise_exception=True)
        car.status = serializer.validated_data['status']
        car.save(update_fields=['status', 'updated_at'])

        return Response(
            CarDetailSerializer(car, context={'request': request}).data,
        )

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def add_images(self, request, pk=None):
        """
        POST /api/cars/{id}/add_images/ — Agrega imágenes a un auto existente.
        Multipart: uploaded_images (múltiples) + cover_index (opcional).
        Solo el dueño.
        """
        car = self.get_object()
        if car.seller_id != request.user.id:
            return Response(
                {'detail': 'Solo el dueño puede agregar imágenes.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        uploaded = request.FILES.getlist('uploaded_images')
        if not uploaded:
            return Response(
                {'detail': 'No se enviaron imágenes.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        cover_index = request.data.get('cover_index')
        try:
            cover_index = int(cover_index) if cover_index is not None else None
        except (TypeError, ValueError):
            return Response(
                {'detail': 'cover_index debe ser un número.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        has_cover = car.images.filter(is_cover=True).exists()
        created = []
        for idx, image in enumerate(uploaded):
            is_cover = False
            if cover_index is not None:
                is_cover = (idx == cover_index)
            elif not has_cover and idx == 0:
                is_cover = True
            created.append(
                CarImage.objects.create(car=car, image=image, is_cover=is_cover)
            )

        serializer = CarImageSerializer(
            created, many=True, context={'request': request},
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True, methods=['delete'],
        url_path='images/(?P<image_id>[^/.]+)',
        permission_classes=[IsAuthenticated],
    )
    def delete_image(self, request, pk=None, image_id=None):
        """DELETE /api/cars/{id}/images/{image_id}/ — Elimina una imagen."""
        car = self.get_object()
        if car.seller_id != request.user.id:
            return Response(
                {'detail': 'Solo el dueño puede eliminar imágenes.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            image = car.images.get(pk=image_id)
        except CarImage.DoesNotExist:
            return Response(
                {'detail': 'Imagen no encontrada.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        image.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)