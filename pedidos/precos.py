"""Cálculo do valor estimado de um pedido de coleta.

Regras:
- Cada serviço tem um preço por kg (avulso).
- Quem não tem assinatura paga também a taxa de coleta e entrega.
- Quem tem assinatura usa primeiro os kg da franquia do mês (sem taxa);
  só o que passar da franquia é cobrado no preço avulso.
"""
from decimal import Decimal

from django.db.models import Sum
from django.utils import timezone

from planos.models import Assinatura

from .models import Pedido

PRECO_KG = {
    Pedido.LAVANDERIA: Decimal("6.90"),
    Pedido.LAVADEIRA: Decimal("7.90"),
}
TAXA_COLETA = Decimal("8.00")


def kg_restantes(usuario, hoje=None):
    """Kg da franquia que ainda sobram no mês, ou None se não houver assinatura."""
    assinatura = Assinatura.ativa_de(usuario)
    if assinatura is None:
        return None

    hoje = hoje or timezone.localdate()
    usados = (
        Pedido.objects.filter(
            usuario=usuario,
            criado_em__year=hoje.year,
            criado_em__month=hoje.month,
        )
        .exclude(status=Pedido.CANCELADO)
        .aggregate(total=Sum("kg_do_plano"))["total"]
        or Decimal("0")
    )
    return max(Decimal(assinatura.plano.kg_mes) - usados, Decimal("0"))


def calcular(servico, peso, kg_disponiveis=None):
    """Devolve um dicionário com o detalhamento do valor estimado."""
    peso = Decimal(peso)
    tem_plano = kg_disponiveis is not None
    kg_do_plano = min(peso, kg_disponiveis) if tem_plano else Decimal("0")
    kg_cobrados = peso - kg_do_plano
    valor_kg = (kg_cobrados * PRECO_KG[servico]).quantize(Decimal("0.01"))
    taxa = Decimal("0.00") if tem_plano else TAXA_COLETA

    return {
        "kg_do_plano": kg_do_plano,
        "kg_cobrados": kg_cobrados,
        "valor_kg": valor_kg,
        "taxa": taxa,
        "total": valor_kg + taxa,
    }
