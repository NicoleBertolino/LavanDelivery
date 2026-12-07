from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from planos.models import Assinatura, Plano

from .models import Pedido
from .precos import TAXA_COLETA, calcular, kg_restantes

User = get_user_model()


class CalcularTests(TestCase):
    def test_sem_plano_cobra_todos_os_kg_e_a_taxa(self):
        valor = calcular(Pedido.LAVANDERIA, Decimal("5"))
        self.assertEqual(valor["kg_cobrados"], Decimal("5"))
        self.assertEqual(valor["valor_kg"], Decimal("34.50"))
        self.assertEqual(valor["taxa"], TAXA_COLETA)
        self.assertEqual(valor["total"], Decimal("42.50"))

    def test_lavadeira_tem_preco_proprio(self):
        valor = calcular(Pedido.LAVADEIRA, Decimal("2.5"))
        self.assertEqual(valor["valor_kg"], Decimal("19.75"))

    def test_com_plano_e_franquia_suficiente_nao_paga_nada(self):
        valor = calcular(Pedido.LAVANDERIA, Decimal("6"), kg_disponiveis=Decimal("20"))
        self.assertEqual(valor["kg_do_plano"], Decimal("6"))
        self.assertEqual(valor["total"], Decimal("0.00"))

    def test_com_plano_paga_so_o_excedente(self):
        valor = calcular(Pedido.LAVANDERIA, Decimal("6"), kg_disponiveis=Decimal("4"))
        self.assertEqual(valor["kg_do_plano"], Decimal("4"))
        self.assertEqual(valor["kg_cobrados"], Decimal("2"))
        self.assertEqual(valor["taxa"], Decimal("0.00"))
        self.assertEqual(valor["total"], Decimal("13.80"))


class KgRestantesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123")
        cls.plano = Plano.objects.create(nome="Padrão", kg_mes=20, preco="99.00", prazo="24–48h")

    def pedido(self, kg, **extra):
        dados = {
            "usuario": self.usuario, "peso_estimado": kg, "kg_do_plano": kg,
            "data_coleta": timezone.localdate(), "endereco": "Rua A, 1", "bairro": "Centro",
        }
        dados.update(extra)
        return Pedido.objects.create(**dados)

    def test_sem_assinatura_devolve_none(self):
        self.assertIsNone(kg_restantes(self.usuario))

    def test_desconta_pedidos_do_mes(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.plano)
        self.pedido(Decimal("6"))
        self.pedido(Decimal("3.5"))
        self.assertEqual(kg_restantes(self.usuario), Decimal("10.5"))

    def test_pedido_cancelado_devolve_os_kg(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.plano)
        self.pedido(Decimal("6"), status=Pedido.CANCELADO)
        self.assertEqual(kg_restantes(self.usuario), Decimal("20"))

    def test_pedido_do_mes_passado_nao_conta(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.plano)
        antigo = self.pedido(Decimal("6"))
        Pedido.objects.filter(pk=antigo.pk).update(criado_em=timezone.now() - timedelta(days=40))
        self.assertEqual(kg_restantes(self.usuario), Decimal("20"))

    def test_nunca_fica_negativo(self):
        Assinatura.objects.create(usuario=self.usuario, plano=self.plano)
        self.pedido(Decimal("25"))
        self.assertEqual(kg_restantes(self.usuario), Decimal("0"))
