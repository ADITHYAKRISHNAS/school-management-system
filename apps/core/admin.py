from django.contrib import admin

from .models import AuditLog, SchoolSettings


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "model_name", "object_id")
    list_filter = ("action", "model_name")
    search_fields = ("object_id", "actor__username")

    # An audit trail that can be edited is not an audit trail.
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SchoolSettings)
class SchoolSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "attendance_threshold_percent",
        "answer_sheet_window_days",
        "max_answer_sheet_mb",
    )

    # Only one row is allowed, so hide "Add" once it exists, and never delete it.
    def has_add_permission(self, request):
        return not SchoolSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False