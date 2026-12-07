from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse

from .models import Assinatura, Plano

User = get_user_model()


def avisos(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


class AssinaturaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.basico = Plano.objects.create(nome="Básico", kg_mes=12, preco="69.00", prazo="48h")
        cls.padrao = Plano.objects.create(nome="Padrão", kg_mes=20, preco="99.00", prazo="24–48h")
        cls.usuario = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123", first_name="Ana")

    def setUp(self):
        self.client.force_login(self.usuario)

    def test_visitante_vai_para_o_login(self):
        self.client.logout()
        url = reverse("assinar", args=[self.padrao.pk])
        resposta = self.client.get(url)
        self.assertRedirects(resposta, f"{reverse('entrar')}?next={url}")

    def test_pagina_de_confirmacao(self):
        resposta = self.client.get(reverse("assinar", args=[self.padrao.pk]))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Assinar o plano Padrão?")
        self.assertFalse(Assinatura.objects.exists())

    def test_confirmar_cria_assinatura_ativa(self):
        resposta = self.client.post(reverse("assinar", args=[self.padrao.pk]))
        self.assertRedirects(resposta, reverse("planos"))
        assinatura = Assinatura.objects.get()
        self.assertEqual(assinatura.plano, self.padrao)
        self.assertEqual(assinatura.status, Assinatura.ATIVA)
        self.assertIn("Assinatura do plano Padrão confirmada. Bem-vindo(a)!", avisos(resposta))

    def test_trocar_de_plano_cancela_o_anterior(self):
        antiga = Assinatura.objects.create(usuario=self.usuario, plano=self.basico)
        self.client.post(reverse("assinar", args=[self.padrao.pk]))
        antiga.refresh_from_db()
        self.assertEqual(antiga.status, Assinatura.CANCELADA)
        self.assertIsNotNone(antiga.cancelada_em)
        self.assertEqual(Assinatura.ativa_de(self.usuario).plano, self.padrao)

    def test_assinar_o_mesmo_plano_nao_duplica(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.padrao)
        resposta = self.client.post(reverse("assinar", args=[self.padrao.pk]))
        self.assertRedirects(resposta, reverse("planos"))
        self.assertEqual(Assinatura.objects.count(), 1)

    def test_cancelar_assinatura(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.padrao)
        resposta = self.client.post(reverse("cancelar_assinatura"))
        self.assertRedirects(resposta, reverse("planos"))
        self.assertIsNone(Assinatura.ativa_de(self.usuario))

    def test_cancelar_so_aceita_post(self):
        resposta = self.client.get(reverse("cancelar_assinatura"))
        self.assertEqual(resposta.status_code, 405)

    def test_pagina_de_planos_marca_o_plano_atual(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.padrao)
        resposta = self.client.get(reverse("planos"))
        self.assertContains(resposta, "Plano atual")
        self.assertContains(resposta, "Trocar para Básico")
        self.assertContains(resposta, "Cancelar assinatura")

    def test_banco_impede_duas_assinaturas_ativas(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.basico)
        with self.assertRaises(IntegrityError):
            Assinatura.objects.create(usuario=self.usuario, plano=self.padrao)
