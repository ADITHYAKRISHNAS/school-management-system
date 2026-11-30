from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class SMSUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("School", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("School", {"fields": ("role",)}),)
    list_display = ("username", "role", "is_active")
    list_filter = ("role", "is_active")