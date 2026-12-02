from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

class Car(models.Model):
    FUEL = [(x, x) for x in ("Petrol", "Diesel", "Hybrid", "Electric")]
    TRANSMISSION = [(x, x) for x in ("Automatic", "Manual")]
    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=60)
    model = models.CharField(max_length=60)
    registration_number = models.CharField(max_length=20, unique=True)
    fuel_type = models.CharField(max_length=20, choices=FUEL)
    transmission = models.CharField(max_length=20, choices=TRANSMISSION)
    seats = models.PositiveSmallIntegerField(default=5)
    price_per_day = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    location = models.CharField(max_length=100, default="Mumbai")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="cars/", blank=True)
    available = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-featured", "price_per_day"]
    def __str__(self):
        return f"{self.brand} {self.name}"

class Booking(models.Model):
    STATUS = [("pending", "Pending approval"), ("approved", "Approved"), ("rejected", "Rejected"), ("cancelled", "Cancelled"), ("completed", "Completed")]
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    car = models.ForeignKey(Car, on_delete=models.PROTECT, related_name="bookings")
    pickup_date = models.DateField()
    return_date = models.DateField()
    pickup_location = models.CharField(max_length=150)
    days = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=15, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
    def __str__(self):
        return f"Booking #{self.pk} - {self.car}"
    @property
    def overlaps_existing(self):
        return Booking.objects.filter(car=self.car, status__in=["pending", "approved"], pickup_date__lt=self.return_date, return_date__gt=self.pickup_date).exclude(pk=self.pk).exists()

class Payment(models.Model):
    METHODS = [("card", "Credit / debit card"), ("upi", "UPI"), ("cash", "Pay at pickup")]
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="payment")
    method = models.CharField(max_length=10, choices=METHODS)
    status = models.CharField(max_length=20, default="pending")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.subject} - {self.name}"
