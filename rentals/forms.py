from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils.timezone import localdate
from .models import Booking, Car, Contact, Payment

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    class Meta:
        model = User
        fields = ("first_name", "last_name", "username", "email", "password1", "password2")
    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError("An account with this email already exists.")
        return email

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("That email is already in use.")
        return email

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ("pickup_date", "return_date", "pickup_location")
        widgets = {"pickup_date": forms.DateInput(attrs={"type": "date"}), "return_date": forms.DateInput(attrs={"type": "date"})}
    def clean(self):
        data = super().clean()
        start, end = data.get("pickup_date"), data.get("return_date")
        if start and start < localdate(): self.add_error("pickup_date", "Pickup date cannot be in the past.")
        if start and end and end <= start: self.add_error("return_date", "Return date must be after pickup date.")
        return data

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ("method",)

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ("name", "email", "subject", "message")

class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        fields = "__all__"
