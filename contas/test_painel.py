from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from pedidos.models import Pedido
from planos.models import Assinatura, PacoteRepublica, Plano
from republicas.models import Republica

User = get_user_model()


class PainelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123", first_name="Ana")

    def setUp(self):
        self.client.force_login(self.ana)

    def test_visitante_vai_para_o_login(self):
        self.client.logout()
        resposta = self.client.get(reverse("painel"))
        self.assertRedirects(resposta, f"{reverse('entrar')}?next={reverse('painel')}")

    def test_conta_nova_mostra_convites(self):
        resposta = self.client.get(reverse("painel"))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Você ainda não tem assinatura.")
        self.assertContains(resposta, "Criar ou entrar numa república")
        self.assertContains(resposta, "Nenhum pedido ainda.")

    def test_mostra_assinatura_franquia_republica_e_pedidos(self):
        plano = Plano.objects.create(nome="Padrão", kg_mes=20, preco="99.00", prazo="24–48h")
        Assinatura.objects.create(usuario=self.ana, plano=plano)
        pacote = PacoteRepublica.objects.create(pessoas=10, kg_semana=38, preco_morador="45.00", ciclos=3)
        republica = Republica.objects.create(nome="Xeque-Mate", pacote=pacote, responsavel=self.ana)
        republica.membros.add(self.ana)
        pedido = Pedido.objects.create(
            usuario=self.ana, peso_estimado=Decimal("5"), kg_do_plano=Decimal("5"),
            data_coleta=timezone.localdate(), endereco="Rua A, 1", bairro="Centro",
        )

        resposta = self.client.get(reverse("painel"))
        self.assertContains(resposta, "Plano Padrão")
        self.assertEqual(resposta.context["kg_restantes"], Decimal("15"))
        self.assertContains(resposta, "Xeque-Mate")
        self.assertContains(resposta, f"Pedido #{pedido.pk}")

    def test_mostra_no_maximo_tres_pedidos(self):
        for _ in range(5):
            Pedido.objects.create(
                usuario=self.ana, peso_estimado=Decimal("4"),
                data_coleta=timezone.localdate(), endereco="Rua A, 1", bairro="Centro",
            )
        resposta = self.client.get(reverse("painel"))
        self.assertEqual(len(resposta.context["pedidos"]), 3)
