"""
Admin configuration for DTR System
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Attendance


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'student_id', 'first_name', 'last_name', 'is_admin']
    list_filter = ['is_admin', 'is_staff', 'is_active']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('student_id', 'is_admin')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('student_id', 'is_admin')}),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'am_in', 'am_out', 'pm_in', 'pm_out', 'total_hours']
    list_filter = ['date', 'user']
    search_fields = ['user__student_id', 'user__first_name', 'user__last_name']
    date_hierarchy = 'date'
