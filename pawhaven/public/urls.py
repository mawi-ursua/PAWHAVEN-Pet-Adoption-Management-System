from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("adoptable-pets/", views.adoptable_pets, name="adoptable_pets"),
    path("adopt/<int:pk>/", views.apply_to_adopt, name="apply"),
    path("report-rescue/", views.report_rescue, name="report_rescue"),
    path("contact/", views.contact, name="contact"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="private/login.html",
            extra_context={"public_login": True},
            next_page="home",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    path("signup/", views.signup, name="signup"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
]