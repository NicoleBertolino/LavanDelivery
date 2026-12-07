from django.test import TestCase


class PaginaNaoEncontradaTests(TestCase):
    def test_endereco_inexistente_mostra_pagina_404_do_site(self):
        resposta = self.client.get("/essa-pagina-nao-existe/")
        self.assertEqual(resposta.status_code, 404)
        self.assertTemplateUsed(resposta, "404.html")
        self.assertContains(resposta, "Essa meia sumiu na máquina.", status_code=404)
        self.assertContains(resposta, "Voltar ao início", status_code=404)
