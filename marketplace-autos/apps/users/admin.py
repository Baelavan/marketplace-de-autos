from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin de usuarios con campos extra del marketplace."""

    list_display = [
        'username', 'email', 'first_name', 'last_name',
        'role', 'city', 'province', 'is_staff', 'date_joined',
    ]
    list_filter = ['role', 'is_staff', 'is_superuser', 'is_active', 'province', 'city']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'city']
    ordering = ['-date_joined']
    readonly_fields = ['date_joined', 'last_login']

    # Extendemos fieldsets del UserAdmin base con los campos del marketplace
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Perfil de vendedor', {
            'fields': ('role', 'phone', 'city', 'province', 'bio'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Perfil de vendedor', {
            'fields': ('role', 'phone', 'city', 'province'),
        }),
    )