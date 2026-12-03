from django.contrib.auth.hashers import check_password

from .models import SignUp


class SignUpEmailBackend:
    def authenticate(self, request, email=None, password=None, **kwargs):
        if not email or not password:
            return None

        usuario = SignUp.objects.filter(email=email).first()
        if usuario and check_password(password, usuario.password):
            return usuario

        return None
