from django.contrib import admin

from .models import Shift, Worker


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ("name", "vest_id", "zone", "is_active", "created_at")
    list_filter = ("is_active", "zone")
    search_fields = ("name", "smart_vest__vest_id")


@admin.register(Shift)
class ShiftAdmin(admin.ModelAdmin):
    list_display = ("name", "start_time", "end_time", "days_of_week", "zone", "break_threshold_minutes", "is_active")
    list_filter = ("is_active", "zone")
