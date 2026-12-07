from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from contas.models import Perfil
from planos.models import Assinatura, Plano

from .models import Pedido

User = get_user_model()
AMANHA = timezone.localdate() + timedelta(days=1)


class PaginasDePedidoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123", first_name="Ana")
        cls.bia = User.objects.create_user("bia@email.com", "bia@email.com", "senha-forte-123", first_name="Bia")

    def setUp(self):
        self.client.force_login(self.ana)

    def dados(self, **extra):
        dados = {
            "servico": Pedido.LAVANDERIA,
            "peso_estimado": "5",
            "data_coleta": AMANHA.isoformat(),
            "periodo": "tarde",
            "endereco": "Rua Padre Rolim, 120",
            "complemento": "",
            "bairro": "Bauxita",
            "observacoes": "",
            "salvar_endereco": "on",
        }
        dados.update(extra)
        return dados

    def pedido(self, usuario=None, **extra):
        campos = {
            "usuario": usuario or self.ana, "peso_estimado": Decimal("4"),
            "data_coleta": AMANHA, "endereco": "Rua A, 1", "bairro": "Centro",
        }
        campos.update(extra)
        return Pedido.objects.create(**campos)

    def test_paginas_exigem_login(self):
        self.client.logout()
        for nome in ("pedidos", "pedido_novo"):
            resposta = self.client.get(reverse(nome))
            self.assertRedirects(resposta, f"{reverse('entrar')}?next={reverse(nome)}")

    def test_formulario_vem_com_endereco_do_perfil(self):
        Perfil.objects.create(usuario=self.ana, endereco="Rua Direita, 50", bairro="Centro")
        resposta = self.client.get(reverse("pedido_novo"))
        self.assertContains(resposta, 'value="Rua Direita, 50"')

    def test_pedido_avulso_cobra_kg_e_taxa(self):
        resposta = self.client.post(reverse("pedido_novo"), self.dados())
        pedido = Pedido.objects.get()
        self.assertRedirects(resposta, reverse("pedido_detalhe", args=[pedido.pk]))
        self.assertEqual(pedido.usuario, self.ana)
        self.assertEqual(pedido.status, Pedido.SOLICITADO)
        self.assertEqual(pedido.valor_estimado, Decimal("42.50"))

    def test_assinante_usa_kg_do_plano(self):
        plano = Plano.objects.create(nome="Padrão", kg_mes=20, preco="99.00", prazo="24–48h")
        Assinatura.objects.create(usuario=self.ana, plano=plano)
        self.client.post(reverse("pedido_novo"), self.dados())
        pedido = Pedido.objects.get()
        self.assertEqual(pedido.kg_do_plano, Decimal("5"))
        self.assertEqual(pedido.valor_estimado, Decimal("0"))

    def test_salvar_endereco_atualiza_o_perfil(self):
        self.client.post(reverse("pedido_novo"), self.dados())
        self.assertEqual(Perfil.de(self.ana).endereco, "Rua Padre Rolim, 120")

    def test_sem_marcar_salvar_o_perfil_nao_muda(self):
        dados = self.dados()
        del dados["salvar_endereco"]
        self.client.post(reverse("pedido_novo"), dados)
        self.assertEqual(Perfil.de(self.ana).endereco, "")

    def test_data_no_passado_e_recusada(self):
        ontem = timezone.localdate() - timedelta(days=1)
        resposta = self.client.post(reverse("pedido_novo"), self.dados(data_coleta=ontem.isoformat()))
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "A data da coleta não pode estar no passado.")
        self.assertFalse(Pedido.objects.exists())

    def test_peso_acima_do_limite_e_recusado(self):
        resposta = self.client.post(reverse("pedido_novo"), self.dados(peso_estimado="80"))
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(Pedido.objects.exists())

    def test_lista_mostra_so_os_pedidos_do_usuario(self):
        meu = self.pedido()
        self.pedido(usuario=self.bia)
        resposta = self.client.get(reverse("pedidos"))
        self.assertEqual(resposta.context["em_andamento"], [meu])
        self.assertContains(resposta, f"Pedido #{meu.pk}")

    def test_lista_separa_historico(self):
        self.pedido(status=Pedido.ENTREGUE)
        resposta = self.client.get(reverse("pedidos"))
        self.assertEqual(resposta.context["em_andamento"], [])
        self.assertEqual(len(resposta.context["finalizados"]), 1)
        self.assertContains(resposta, "Histórico")

    def test_detalhe_de_outro_usuario_da_404(self):
        alheio = self.pedido(usuario=self.bia)
        resposta = self.client.get(reverse("pedido_detalhe", args=[alheio.pk]))
        self.assertEqual(resposta.status_code, 404)

    def test_detalhe_mostra_linha_do_tempo(self):
        pedido = self.pedido(status=Pedido.LAVANDO)
        resposta = self.client.get(reverse("pedido_detalhe", args=[pedido.pk]))
        self.assertContains(resposta, 'aria-current="step">Lavando')
        self.assertNotContains(resposta, "Cancelar pedido")

    def test_cancelar_pedido_solicitado(self):
        pedido = self.pedido()
        resposta = self.client.post(reverse("pedido_cancelar", args=[pedido.pk]))
        self.assertRedirects(resposta, reverse("pedido_detalhe", args=[pedido.pk]))
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Pedido.CANCELADO)

    def test_nao_cancela_depois_da_coleta(self):
        pedido = self.pedido(status=Pedido.COLETADO)
        self.client.post(reverse("pedido_cancelar", args=[pedido.pk]))
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Pedido.COLETADO)


class StatusDoPedidoTests(TestCase):
    def test_avancar_segue_o_fluxo_ate_entregue(self):
        usuario = User.objects.create_user("ana@email.com", "ana@email.com", "senha-forte-123")
        pedido = Pedido.objects.create(
            usuario=usuario, peso_estimado=Decimal("4"), data_coleta=AMANHA,
            endereco="Rua A, 1", bairro="Centro",
        )
        vistos = [pedido.status]
        while pedido.avancar_status():
            vistos.append(pedido.status)
        self.assertEqual(vistos, Pedido.FLUXO)
        self.assertFalse(pedido.avancar_status())
