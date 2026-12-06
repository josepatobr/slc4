import json

from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth.hashers import make_password
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .models import SignUp


def sign_up(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "GET":
        return render(request, "sign_up.html")

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            first_name = data.get("first_name")
            last_name = data.get("last_name")
            email = data.get("email")
            password = data.get("password")

            if SignUp.objects.filter(email=email).exists():
                return JsonResponse(
                    {
                        "sucesso": False,
                        "erro": "este email ja esta sendo usado em outra conta",
                    }
                )

            password_crip = make_password(password)

            SignUp.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=password_crip,
            )
            return JsonResponse({"sucesso": True}, status=200)

        except (KeyError, ValueError):
            return JsonResponse({"sucesso": False, "erro": "dados invalidos"})


def login(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "GET":
        return render(request, "login.html")

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            email = data.get("email")
            password = data.get("password")

            if not SignUp.objects.filter(email=email).exists():
                return JsonResponse({"sucesso": False, "erro": "este email não existe"})

            user = authenticate(request, email=email, password=password)
            if user is None:
                return JsonResponse({"sucesso": False, "erro": "dados inválidas"})

            auth_login(request, user)
            return JsonResponse({"sucesso": True})
        except (KeyError, ValueError):
            return JsonResponse({"sucesso": False, "erro": "dados invalidos"})
