from django.test import TestCase
from django.urls import reverse


class PaginaInicialTests(TestCase):
    def test_pagina_inicial_carrega(self):
        resposta = self.client.get(reverse("index"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Como funciona")
        self.assertContains(resposta, reverse("planos"))

    def test_menu_mostra_entrar_para_visitante(self):
        resposta = self.client.get(reverse("index"))
        self.assertContains(resposta, reverse("entrar"))
        self.assertNotContains(resposta, "Sair")
