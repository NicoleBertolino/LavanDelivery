from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path("planos/", include("planos.urls")),
    path("pedidos/", include("pedidos.urls")),
    path("republica/", include("republicas.urls")),
    path("", include("contas.urls")),
    path("", include("home.urls")),
]