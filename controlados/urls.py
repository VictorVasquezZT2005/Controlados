from django.urls import path

# AQUÍ AGREGAMOS EL NOMBRE DE LA FUNCIÓN AL FINAL DE LA LISTA
from .views import (
    controlados_view,
    dashboard_view,
    firebase_login,
    login_view,
    update_profile,
    productos_view,  # Nueva función añadida
)

urlpatterns = [
    path("", login_view, name="login"),
    path("login/", firebase_login, name="firebase_login"),
    path("dashboard/", dashboard_view, name="dashboard"),
    path("update-profile/", update_profile, name="update_profile"),
    # Esta es la línea que llama a la función
    path("dashboard/controlados/", controlados_view, name="controlados_vista"),
    # Nueva ruta para la gestión de productos
    path("dashboard/productos/", productos_view, name="productos_vista"),
]