from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [path("", views.home, name="home"), path("cars/", views.car_list, name="cars"), path("cars/<int:pk>/", views.car_detail, name="car_detail"), path("register/", views.register, name="register"), path("login/", auth_views.LoginView.as_view(template_name="rentals/login.html"), name="login"), path("logout/", auth_views.LogoutView.as_view(), name="logout"), path("profile/", views.profile, name="profile"), path("book/<int:car_id>/", views.book_car, name="book_car"), path("payment/<int:booking_id>/", views.payment, name="payment"), path("receipt/<int:booking_id>/", views.receipt, name="receipt"), path("booking/<int:booking_id>/cancel/", views.cancel_booking, name="cancel_booking"), path("about/", views.about, name="about"), path("contact/", views.contact, name="contact"), path("fleet-admin/", views.dashboard, name="dashboard")]
