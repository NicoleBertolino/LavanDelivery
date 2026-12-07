from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class MenuTests(TestCase):
    def test_visitante_nao_ve_pedidos_nem_conta(self):
        resposta = self.client.get(reverse("index"))
        self.assertNotContains(resposta, reverse("pedidos"))
        self.assertNotContains(resposta, reverse("painel"))

    def test_logado_ve_pedidos_e_minha_conta(self):
        usuario = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123", first_name="Ana")
        self.client.force_login(usuario)
        resposta = self.client.get(reverse("index"))
        self.assertContains(resposta, f'href="{reverse("pedidos")}"')
        self.assertContains(resposta, f'href="{reverse("painel")}"')
        self.assertContains(resposta, "Pedir coleta")

    def test_avisos_aparecem_no_topo_da_pagina(self):
        dados = {
            "first_name": "Nicole", "email": "nicole@email.com",
            "password1": "senha-forte-123", "password2": "senha-forte-123",
        }
        resposta = self.client.post(reverse("cadastrar"), dados, follow=True)
        self.assertContains(resposta, 'class="aviso aviso-success"')
        self.assertContains(resposta, "Conta criada! Que bom ter você aqui, Nicole.")
