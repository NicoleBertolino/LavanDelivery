from django.urls import path

from . import views

urlpatterns = [
    path("", views.lista, name="planos"),
    path("assinar/<int:pk>/", views.assinar, name="assinar"),
    path("cancelar/", views.cancelar_assinatura, name="cancelar_assinatura"),
]
