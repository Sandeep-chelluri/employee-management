"""
Admin configuration for employees app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Employee, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']


@admin.register(Employee)
class EmployeeAdmin(BaseUserAdmin):
    list_display = ['employee_id', 'username', 'email', 'get_full_name', 'role', 'department', 'status']
    list_filter = ['role', 'status', 'department', 'is_active', 'is_staff']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Employee Information', {
            'fields': ('employee_id', 'phone', 'role', 'department', 'position', 'salary', 'hire_date', 'status', 'profile_picture', 'address', 'bio')
        }),
    )
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Employee Information', {
            'fields': ('employee_id', 'phone', 'role', 'department', 'position', 'salary', 'hire_date', 'status', 'profile_picture', 'address', 'bio')
        }),
    )

