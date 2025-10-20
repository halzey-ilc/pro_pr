from rest_framework import permissions

class IsAdminOrReadOnly(permissions.IsAdminUser):
    """Разрешен запись (POST/PUT/DELETE) только admin, а чтение всем"""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool (request.user and request.user.is_staff)
    

class IsOwnerReadOnly(permissions.BasePermission):
    
    """Пример: только владелец ресурса может редактировать."""
    
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return getattr(obj, 'customer', None) and obj.customer.user == request.user
    