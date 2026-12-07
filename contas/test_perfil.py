from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Perfil

User = get_user_model()


class MeusDadosTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            "ana@email.com", "ana@email.com", "senha-forte-123", first_name="Ana",
        )
        self.client.force_login(self.usuario)

    def dados(self, **extra):
        dados = {
            "first_name": "Ana Clara",
            "telefone": "(31) 98888-7777",
            "endereco": "Rua Padre Rolim, 120",
            "complemento": "República Xeque-Mate",
            "bairro": "Bauxita",
        }
        dados.update(extra)
        return dados

    def test_visitante_vai_para_o_login(self):
        self.client.logout()
        resposta = self.client.get(reverse("meus_dados"))
        self.assertRedirects(resposta, f"{reverse('entrar')}?next={reverse('meus_dados')}")

    def test_pagina_cria_perfil_vazio_na_primeira_visita(self):
        resposta = self.client.get(reverse("meus_dados"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "ana@email.com")
        self.assertTrue(Perfil.objects.filter(usuario=self.usuario).exists())

    def test_salvar_atualiza_perfil_e_nome(self):
        resposta = self.client.post(reverse("meus_dados"), self.dados())
        self.assertRedirects(resposta, reverse("meus_dados"))
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "Ana Clara")
        perfil = self.usuario.perfil
        self.assertEqual(perfil.bairro, "Bauxita")
        self.assertEqual(perfil.endereco_completo, "Rua Padre Rolim, 120 · República Xeque-Mate · Bauxita")

    def test_telefone_sem_ddd_e_recusado(self):
        resposta = self.client.post(reverse("meus_dados"), self.dados(telefone="98888-7777"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Informe o telefone com DDD")
        self.assertEqual(Perfil.de(self.usuario).telefone, "")

    def test_nome_e_obrigatorio(self):
        resposta = self.client.post(reverse("meus_dados"), self.dados(first_name=""))
        self.assertEqual(resposta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.first_name, "Ana")
