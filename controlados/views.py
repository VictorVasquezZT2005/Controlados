import json
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt
from firebase_admin import auth

import controlados.firebase_config  # Inicializa Firebase


def login_view(request):
    return render(request, "login.html")


def dashboard_view(request):
    # Aquí renderizamos la nueva pantalla utilizando los datos de la sesión de Django
    user_name = request.user.first_name if request.user.is_authenticated else "Usuario"
    return render(request, "dashboard.html", {"user_name": user_name})


def controlados_view(request):
    # Obtenemos el nombre igual que en el dashboard para asegurar consistencia
    user_name = request.user.first_name if request.user.is_authenticated else "Usuario"
    return render(request, "dashboard/controlados.html", {"user_name": user_name})


def productos_view(request):
    # Obtenemos el nombre para la vista de productos
    user_name = request.user.first_name if request.user.is_authenticated else "Usuario"
    return render(request, "dashboard/productos.html", {"user_name": user_name})


@csrf_exempt
def firebase_login(request):
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            id_token = body.get("idToken")

            # Verificar el token con Firebase Admin SDK
            decoded_token = auth.verify_id_token(id_token)
            uid = decoded_token["uid"]
            email = decoded_token.get("email")

            # --- Lógica añadida para el nombre ---
            raw_name = email.split("@")[0].split(".")[0]
            display_name = raw_name.capitalize()

            # --- PERSISTENCIA EN TABLA USERS ---
            user, created = User.objects.get_or_create(
                email=email, defaults={"username": email, "first_name": display_name}
            )

            # Si ya existía pero el nombre cambió en Firebase, lo actualizamos aquí también
            if not created and user.first_name != display_name:
                user.first_name = display_name
                user.save()

            # --- VITAL: INICIAR SESIÓN EN DJANGO ---
            login(request, user)

            return JsonResponse(
                {
                    "status": "success",
                    "uid": uid,
                    "email": email,
                    "name": user.first_name,
                    "redirect_url": "/dashboard/",
                }
            )

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=401)

    return JsonResponse({"error": "Método no permitido"}, status=405)


@csrf_exempt
def update_profile(request):
    """Nueva función para guardar cambios realizados desde el Dashboard"""
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            new_name = body.get("name")
            email = body.get("email")

            # Actualizamos en la tabla users
            user = User.objects.get(email=email)
            user.first_name = new_name
            user.save()

            return JsonResponse(
                {"status": "success", "message": "Datos guardados en DB"}
            )
        except User.DoesNotExist:
            return JsonResponse(
                {"status": "error", "message": "Usuario no encontrado"}, status=404
            )
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    return JsonResponse({"error": "Método no permitido"}, status=405)