from django.contrib.auth.views import redirect_to_login
from django.urls import reverse


class LoginRequiredMiddleware:
    """Send signed-out visitors to a login page before anything else."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            return self.get_response(request)

        path = request.path
        open_paths = {reverse("login"), reverse("signup"), reverse("private:login")}
        if path in open_paths or path.startswith(("/static/", "/admin/")):
            return self.get_response(request)

        if path.startswith("/pawhaven-admin/"):
            return redirect_to_login(request.get_full_path(), reverse("private:login"))
        return redirect_to_login(request.get_full_path(), reverse("login"))