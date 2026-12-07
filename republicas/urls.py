from django.urls import path

from . import views

urlpatterns = [
    path("", views.minha, name="republica"),
    path("nova/", views.nova, name="republica_nova"),
    path("entrar/", views.entrar, name="republica_entrar"),
    path("sair/", views.sair, name="republica_sair"),
]
