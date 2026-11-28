from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()
SENHA = "senha-forte-123"


class CadastroTests(TestCase):
    def dados(self, **extra):
        dados = {
            "first_name": "Nicole",
            "email": "nicole@email.com",
            "password1": SENHA,
            "password2": SENHA,
        }
        dados.update(extra)
        return dados

    def test_cadastro_cria_usuario_e_faz_login(self):
        resposta = self.client.post(reverse("cadastrar"), self.dados())
        self.assertRedirects(resposta, reverse("index"))
        usuario = User.objects.get(email="nicole@email.com")
        self.assertEqual(usuario.username, "nicole@email.com")
        self.assertEqual(usuario.first_name, "Nicole")
        self.assertEqual(int(self.client.session["_auth_user_id"]), usuario.pk)

    def test_email_repetido_e_recusado(self):
        User.objects.create_user("nicole@email.com", "nicole@email.com", SENHA)
        resposta = self.client.post(reverse("cadastrar"), self.dados())
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Já existe uma conta com esse e-mail.")
        self.assertEqual(User.objects.count(), 1)

    def test_senhas_diferentes_sao_recusadas(self):
        resposta = self.client.post(reverse("cadastrar"), self.dados(password2="outra-senha-456"))
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_cadastro_volta_para_a_pagina_pedida(self):
        resposta = self.client.post(reverse("cadastrar"), self.dados(next=reverse("planos")))
        self.assertRedirects(resposta, reverse("planos"))

    def test_next_de_outro_site_e_ignorado(self):
        resposta = self.client.post(reverse("cadastrar"), self.dados(next="https://exemplo.com/"))
        self.assertRedirects(resposta, reverse("index"), fetch_redirect_response=False)


class EntrarSairTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user(
            "ana@email.com", "ana@email.com", SENHA, first_name="Ana",
        )

    def test_login_com_email_e_senha(self):
        resposta = self.client.post(reverse("entrar"), {"username": "ana@email.com", "password": SENHA})
        self.assertRedirects(resposta, reverse("index"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.usuario.pk)

    def test_login_volta_para_o_next(self):
        resposta = self.client.post(
            reverse("entrar"),
            {"username": "ana@email.com", "password": SENHA, "next": reverse("planos")},
        )
        self.assertRedirects(resposta, reverse("planos"))

    def test_senha_errada_mostra_erro(self):
        resposta = self.client.post(reverse("entrar"), {"username": "ana@email.com", "password": "errada"})
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "E-mail ou senha incorretos.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_menu_mostra_nome_e_sair_para_quem_esta_logado(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse("index"))
        self.assertContains(resposta, "Olá, Ana")
        self.assertContains(resposta, "Sair")

    def test_sair_encerra_a_sessao(self):
        self.client.force_login(self.usuario)
        resposta = self.client.post(reverse("sair"))
        self.assertRedirects(resposta, reverse("index"))
        self.assertNotIn("_auth_user_id", self.client.session)
