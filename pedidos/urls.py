from django.urls import path

from . import views

urlpatterns = [
    path("", views.lista, name="pedidos"),
    path("novo/", views.novo, name="pedido_novo"),
    path("<int:pk>/", views.detalhe, name="pedido_detalhe"),
    path("<int:pk>/cancelar/", views.cancelar, name="pedido_cancelar"),
]
