from rest_framework import permissions
from .models import ProjectMembership

class IsSystemAdmin(permissions.BasePermission):
    """Allows write/read access exclusively to global System Administrators."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.global_role == 'Admin'


class IsCompanyManagement(permissions.BasePermission):
    """Allows global read-only access to Company Management."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS: # GET, HEAD, OPTIONS
            return request.user.is_authenticated and request.user.global_role == 'Management'
        return False


class HasProjectAccess(permissions.BasePermission):
    """
    Evaluates workspace context permissions dynamically at the Project level.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        # 1. Company Management and Admin bypass operational restrictions
        if request.user.global_role in ['Admin', 'Management']:
            return True

        # 2. If the user is the explicit creator/manager of this project, grant full access
        if obj.manager == request.user:
            return True

        # 3. Check membership bridge table for Task Leaders, Task Members, and Project Clients
        has_membership = ProjectMembership.objects.filter(project=obj, user=request.user).exists()
        if has_membership and request.method in permissions.SAFE_METHODS:
            return True

        return False


class HasTaskAccess(permissions.BasePermission):
    """
    Evaluates task modifications against specific user roles.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        # System Admin and Management checks
        if request.user.global_role in ['Admin', 'Management']:
            return True

        # Project Manager check
        if obj.project.manager == request.user:
            return True

        try:
            membership = ProjectMembership.objects.get(project=obj.project, user=request.user)
            role = membership.project_role
        except ProjectMembership.DoesNotExist:
            return False

        # Project Client can only View
        if role == 'Client' and request.method in permissions.SAFE_METHODS:
            return True

        # Task Member can only View if assigned
        if role == 'Task Member':
            is_assigned = (obj.task_leader == request.user or obj.task_members.filter(id=request.user.id).exists())
            return is_assigned and request.method in permissions.SAFE_METHODS

        # Task Leader modification guardrail
        if role == 'Task Leader':
            if request.method in permissions.SAFE_METHODS:
                return True
            if request.method in ['PATCH', 'PUT']:
                # Lock down body payload fields from modifications by Task Leaders
                allowed_fields = {'completion_status_percentage'}
                input_fields = set(request.data.keys())
                # If they try to alter name, dates, or details, reject the request
                return input_fields.issubset(allowed_fields)

        return False