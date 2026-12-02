from decimal import Decimal
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import BookingForm, ContactForm, PaymentForm, ProfileForm, RegisterForm
from .models import Booking, Car, Payment

def home(request):
    featured = Car.objects.filter(available=True, featured=True)[:3]
    if not featured.exists(): featured = Car.objects.filter(available=True)[:3]
    return render(request, "rentals/home.html", {"featured_cars": featured})

def car_list(request):
    cars = Car.objects.filter(available=True)
    q, brand, fuel, transmission, location = (request.GET.get(k, "").strip() for k in ("q", "brand", "fuel", "transmission", "location"))
    if q: cars = cars.filter(name__icontains=q) | cars.filter(brand__icontains=q) | cars.filter(model__icontains=q)
    if brand: cars = cars.filter(brand__iexact=brand)
    if fuel: cars = cars.filter(fuel_type=fuel)
    if transmission: cars = cars.filter(transmission=transmission)
    if location: cars = cars.filter(location__icontains=location)
    return render(request, "rentals/cars.html", {"cars": cars.distinct(), "brands": Car.objects.values_list("brand", flat=True).distinct(), "filters": request.GET})

def car_detail(request, pk):
    return render(request, "rentals/car_detail.html", {"car": get_object_or_404(Car, pk=pk)})

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(); login(request, user); messages.success(request, "Your account is ready."); return redirect("profile")
    return render(request, "rentals/register.html", {"form": form})

@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save(); messages.success(request, "Profile updated."); return redirect("profile")
    return render(request, "rentals/profile.html", {"bookings": request.user.bookings.select_related("car"), "profile_form": form})

@login_required
def book_car(request, car_id):
    car = get_object_or_404(Car, pk=car_id, available=True); form = BookingForm(request.POST or None, initial={"pickup_location": car.location})
    if request.method == "POST" and form.is_valid():
        start, end = form.cleaned_data["pickup_date"], form.cleaned_data["return_date"]; days = (end - start).days
        with transaction.atomic():
            overlap = Booking.objects.select_for_update().filter(car=car, status__in=("pending", "approved"), pickup_date__lt=end, return_date__gt=start).exists()
            if overlap: form.add_error(None, "This car has a booking during those dates. Please choose another date range.")
            else:
                booking = form.save(commit=False); booking.customer = request.user; booking.car = car; booking.days = days; booking.total_price = car.price_per_day * days; booking.save(); return redirect("payment", booking_id=booking.pk)
    return render(request, "rentals/book.html", {"car": car, "form": form})

@login_required
def payment(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related("car"), pk=booking_id, customer=request.user)
    if booking.status in ("rejected", "cancelled"): messages.error(request, "This booking cannot be paid."); return redirect("profile")
    existing = getattr(booking, "payment", None)
    if request.method == "POST":
        form = PaymentForm(request.POST, instance=existing)
        if form.is_valid():
            pay = form.save(commit=False); pay.booking = booking; pay.amount = booking.total_price; pay.status = "pay at pickup" if pay.method == "cash" else "pending"; pay.save(); messages.success(request, "Payment preference saved. Your booking is awaiting approval."); return redirect("receipt", booking_id=booking.pk)
    else: form = PaymentForm(instance=existing)
    return render(request, "rentals/payment.html", {"booking": booking, "form": form})

@login_required
def receipt(request, booking_id):
    booking = get_object_or_404(Booking.objects.select_related("car", "customer"), pk=booking_id, customer=request.user)
    return render(request, "rentals/receipt.html", {"booking": booking})

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, customer=request.user)
    if request.method == "POST" and booking.status == "pending": booking.status = "cancelled"; booking.save(update_fields=["status"]); messages.success(request, "Booking cancelled.")
    return redirect("profile")

def about(request): return render(request, "rentals/about.html")
def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid(): form.save(); messages.success(request, "Thanks for reaching out. Our team will be in touch."); return redirect("contact")
    return render(request, "rentals/contact.html", {"form": form})

@user_passes_test(lambda u: u.is_staff, login_url="login")
def dashboard(request):
    stats = {"users": User.objects.filter(is_staff=False).count(), "cars": Car.objects.count(), "bookings": Booking.objects.count(), "revenue": Payment.objects.filter(status__in=("paid", "pay at pickup")).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")}
    if request.method == "POST":
        booking = get_object_or_404(Booking, pk=request.POST.get("booking_id")); action = request.POST.get("action")
        if action in ("approved", "rejected") and booking.status == "pending":
            if action == "approved" and Booking.objects.filter(car=booking.car, status="approved", pickup_date__lt=booking.return_date, return_date__gt=booking.pickup_date).exclude(pk=booking.pk).exists(): messages.error(request, "Another booking was approved for overlapping dates.")
            else: booking.status = action; booking.save(update_fields=["status"]); messages.success(request, f"Booking #{booking.pk} {action}.")
        return redirect("dashboard")
    return render(request, "rentals/dashboard.html", {"stats": stats, "bookings": Booking.objects.select_related("customer", "car")[:30], "cars": Car.objects.all()})
