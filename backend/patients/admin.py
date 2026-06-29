from django.contrib import admin

from .models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = (
        "legacy_id",
        "lastname",
        "firstname",
        "dept",
        "visitdate",
        "balance",
        "active",
        "was_deleted",
    )
    list_filter = ("dept", "active", "was_deleted")
    search_fields = ("lastname", "firstname")
    ordering = ("legacy_id",)
