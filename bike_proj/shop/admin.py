from django.contrib import admin
from .models import BikeOrder, CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_active", "is_staff")

@admin.register(BikeOrder)
class BikeOrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "bike_type", "frame", "color", "price", "created_at")
    list_filter = ("bike_type", "color", "frame")
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at",)
