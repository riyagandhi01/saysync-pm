from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Project, ProjectMembership, Task, TaskComment

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('PMS Operational Control Roles', {
            'fields': ('global_role', 'full_name', 'is_project_manager')
        }),
    )
    list_display = ('username', 'email', 'global_role', 'is_staff')
    list_filter = ('global_role', 'is_staff')
    search_fields = ('username', 'email', 'full_name')

admin.site.register(Project)
admin.site.register(ProjectMembership)
admin.site.register(Task)
admin.site.register(TaskComment)