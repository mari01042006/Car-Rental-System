from django.contrib import admin
from .models import Booking, Car, Contact, Payment

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ("name", "brand", "registration_number", "price_per_day", "available", "featured")
    list_filter = ("brand", "fuel_type", "transmission", "available")
    search_fields = ("name", "brand", "registration_number")
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "customer", "car", "pickup_date", "return_date", "total_price", "status")
    list_filter = ("status", "pickup_date")
    list_editable = ("status",)
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("booking", "amount", "method", "status", "created_at")
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "resolved")
    list_editable = ("resolved",)
