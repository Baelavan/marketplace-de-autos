from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """
    Cualquiera puede leer (GET/HEAD/OPTIONS).
    Solo el dueño del auto puede editar/eliminar.
    """

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return obj.seller_id == request.user.id


class IsSellerOfCar(BasePermission):
    """Permiso para acciones sobre un auto que requieren ser el vendedor."""

    def has_object_permission(self, request, view, obj):
        return obj.seller_id == request.user.id