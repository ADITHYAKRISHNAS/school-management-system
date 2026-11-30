from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    ParentProfile,
    StaffProfile,
    StudentParentLink,
    StudentProfile,
    TeacherProfile,
    User,
)


@admin.register(User)
class SMSUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("School", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("School", {"fields": ("role",)}),)
    list_display = ("username", "role", "is_active")
    list_filter = ("role", "is_active")


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("admission_no", "full_name", "gender")
    search_fields = ("admission_no", "full_name")


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "full_name")
    search_fields = ("employee_id", "full_name")


@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ("employee_id", "full_name", "designation")
    search_fields = ("employee_id", "full_name")


admin.site.register(ParentProfile)
admin.site.register(StudentParentLink)