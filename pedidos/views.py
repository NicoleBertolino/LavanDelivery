from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from contas.models import Perfil

from .forms import PedidoForm
from .models import Pedido
from .precos import PRECO_KG, TAXA_COLETA, calcular, kg_restantes


@login_required
def lista(request):
    pedidos = request.user.pedidos.all()
    contexto = {
        "em_andamento": [p for p in pedidos if p.em_andamento],
        "finalizados": [p for p in pedidos if not p.em_andamento],
    }
    return render(request, "pedidos/lista.html", contexto)


@login_required
def novo(request):
    perfil = Perfil.de(request.user)
    disponivel = kg_restantes(request.user)

    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.usuario = request.user
            valor = calcular(pedido.servico, pedido.peso_estimado, disponivel)
            pedido.kg_do_plano = valor["kg_do_plano"]
            pedido.valor_estimado = valor["total"]
            pedido.save()

            if form.cleaned_data["salvar_endereco"]:
                perfil.endereco = pedido.endereco
                perfil.complemento = pedido.complemento
                perfil.bairro = pedido.bairro
                perfil.save(update_fields=["endereco", "complemento", "bairro"])

            messages.success(request, f"Coleta do pedido #{pedido.pk} agendada para {pedido.data_coleta:%d/%m} · {pedido.get_periodo_display()}.")
            return redirect("pedido_detalhe", pk=pedido.pk)
    else:
        form = PedidoForm(initial={
            "endereco": perfil.endereco,
            "complemento": perfil.complemento,
            "bairro": perfil.bairro,
            "data_coleta": timezone.localdate() + timedelta(days=1),
        })

    contexto = {
        "form": form,
        "kg_restantes": disponivel,
        "preco_kg": PRECO_KG,
        "taxa": TAXA_COLETA,
    }
    return render(request, "pedidos/novo.html", contexto)


@login_required
def detalhe(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk, usuario=request.user)
    return render(request, "pedidos/detalhe.html", {"pedido": pedido})


@login_required
@require_POST
def cancelar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk, usuario=request.user)
    if pedido.pode_cancelar:
        pedido.status = Pedido.CANCELADO
        pedido.save(update_fields=["status", "atualizado_em"])
        messages.success(request, f"Pedido #{pedido.pk} cancelado.")
    else:
        messages.error(request, "Esse pedido já foi coletado e não pode mais ser cancelado.")
    return redirect("pedido_detalhe", pk=pedido.pk)
