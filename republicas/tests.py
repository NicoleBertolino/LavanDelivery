from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from planos.models import PacoteRepublica

from .models import ALFABETO_CODIGO, Republica

User = get_user_model()
SENHA = "senha-forte-123"


class RepublicaTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.pacote = PacoteRepublica.objects.create(pessoas=2, kg_semana=10, preco_morador="45.00", ciclos=1)
        cls.ana = User.objects.create_user("ana@email.com", "ana@email.com", SENHA, first_name="Ana")
        cls.bia = User.objects.create_user("bia@email.com", "bia@email.com", SENHA, first_name="Bia")
        cls.caio = User.objects.create_user("caio@email.com", "caio@email.com", SENHA, first_name="Caio")

    def criar(self, responsavel=None, *outros):
        responsavel = responsavel or self.ana
        republica = Republica.objects.create(nome="Xeque-Mate", pacote=self.pacote, responsavel=responsavel)
        republica.membros.add(responsavel, *outros)
        return republica

    def test_paginas_exigem_login(self):
        resposta = self.client.get(reverse("republica"))
        self.assertRedirects(resposta, f"{reverse('entrar')}?next={reverse('republica')}")

    def test_card_do_pacote_leva_para_criar_republica(self):
        resposta = self.client.get(reverse("planos"), {"aba": "republica"})
        self.assertContains(resposta, f"{reverse('republica_nova')}?pacote={self.pacote.pk}")

    def test_criar_republica(self):
        self.client.force_login(self.ana)
        resposta = self.client.post(reverse("republica_nova"), {"nome": "Xeque-Mate", "pacote": self.pacote.pk})
        self.assertRedirects(resposta, reverse("republica"))
        republica = Republica.objects.get()
        self.assertEqual(republica.responsavel, self.ana)
        self.assertEqual(list(republica.membros.all()), [self.ana])
        self.assertEqual(len(republica.codigo), 6)
        self.assertTrue(set(republica.codigo) <= set(ALFABETO_CODIGO))

    def test_pacote_da_url_vem_selecionado(self):
        self.client.force_login(self.ana)
        resposta = self.client.get(reverse("republica_nova"), {"pacote": self.pacote.pk})
        self.assertEqual(str(resposta.context["form"]["pacote"].value()), str(self.pacote.pk))

    def test_pagina_mostra_codigo_e_moradores(self):
        republica = self.criar(self.ana, self.bia)
        self.client.force_login(self.bia)
        resposta = self.client.get(reverse("republica"))
        self.assertContains(resposta, republica.codigo)
        self.assertContains(resposta, "2 de 2")
        self.assertContains(resposta, "R$ 90,00")

    def test_entrar_com_codigo(self):
        republica = self.criar()
        self.client.force_login(self.bia)
        resposta = self.client.post(reverse("republica_entrar"), {"codigo": republica.codigo.lower()})
        self.assertRedirects(resposta, reverse("republica"))
        self.assertIn(self.bia, republica.membros.all())

    def test_link_de_convite_preenche_o_codigo(self):
        republica = self.criar()
        self.client.force_login(self.bia)
        resposta = self.client.get(reverse("republica_entrar"), {"codigo": republica.codigo})
        self.assertContains(resposta, f'value="{republica.codigo}"')

    def test_codigo_invalido(self):
        self.client.force_login(self.bia)
        resposta = self.client.post(reverse("republica_entrar"), {"codigo": "ZZZZZZ"})
        self.assertContains(resposta, "Não encontramos uma república com esse código.")

    def test_republica_cheia_nao_aceita_mais_gente(self):
        republica = self.criar(self.ana, self.bia)
        self.client.force_login(self.caio)
        resposta = self.client.post(reverse("republica_entrar"), {"codigo": republica.codigo})
        self.assertContains(resposta, "todas as vagas do pacote ocupadas")
        self.assertNotIn(self.caio, republica.membros.all())

    def test_quem_ja_participa_nao_cria_outra(self):
        self.criar()
        self.client.force_login(self.ana)
        resposta = self.client.post(reverse("republica_nova"), {"nome": "Outra", "pacote": self.pacote.pk})
        self.assertRedirects(resposta, reverse("republica"))
        self.assertEqual(Republica.objects.count(), 1)

    def test_morador_sai_da_republica(self):
        republica = self.criar(self.ana, self.bia)
        self.client.force_login(self.bia)
        self.client.post(reverse("republica_sair"))
        self.assertNotIn(self.bia, republica.membros.all())

    def test_responsavel_nao_sai_com_moradores_na_casa(self):
        republica = self.criar(self.ana, self.bia)
        self.client.force_login(self.ana)
        self.client.post(reverse("republica_sair"))
        self.assertIn(self.ana, republica.membros.all())

    def test_responsavel_sozinho_encerra_a_republica(self):
        self.criar()
        self.client.force_login(self.ana)
        self.client.post(reverse("republica_sair"))
        self.assertFalse(Republica.objects.exists())
