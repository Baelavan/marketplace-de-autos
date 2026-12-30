from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Favorite
from .serializers import FavoriteSerializer, FavoriteCreateSerializer
from apps.cars.models import Car


class FavoriteViewSet(viewsets.ReadOnlyModelViewSet):
    """
    - GET /api/favorites/ → mis favoritos
    - POST /api/favorites/toggle/ → agregar/quitar de favoritos
    """

    serializer_class = FavoriteSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Favorite.objects
            .filter(user=self.request.user)
            .select_related('car', 'car__seller')
            .prefetch_related('car__images')
        )

    @action(detail=False, methods=['post'])
    def toggle(self, request):
        """
        POST /api/favorites/toggle/ — Body: {"car_id": 123}
        Si ya es favorito, lo quita. Si no, lo agrega.
        """
        serializer = FavoriteCreateSerializer(
            data=request.data, context={'request': request},
        )
        serializer.is_valid(raise_exception=True)
        car_id = serializer.validated_data['car_id']

        existing = Favorite.objects.filter(user=request.user, car_id=car_id).first()
        if existing:
            existing.delete()
            return Response(
                {'detail': 'Auto quitado de favoritos.', 'is_favorited': False},
                status=status.HTTP_200_OK,
            )

        serializer.save()
        return Response(
            {'detail': 'Auto agregado a favoritos.', 'is_favorited': True},
            status=status.HTTP_201_CREATED,
        )