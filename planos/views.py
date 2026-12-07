from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Assinatura, PacoteRepublica, Plano

ABAS = ("individual", "republica")


def lista(request):
    aba = request.GET.get("aba", "individual")
    if aba not in ABAS:
        aba = "individual"

    contexto = {
        "planos": Plano.objects.all(),
        "pacotes": PacoteRepublica.objects.all(),
        "aba": aba,
        "assinatura": Assinatura.ativa_de(request.user),
    }
    return render(request, "planos/lista.html", contexto)


@login_required
def assinar(request, pk):
    plano = get_object_or_404(Plano, pk=pk)
    atual = Assinatura.ativa_de(request.user)

    if atual and atual.plano_id == plano.pk:
        messages.info(request, f"Você já assina o plano {plano.nome}.")
        return redirect("planos")

    if request.method == "POST":
        with transaction.atomic():
            if atual:
                atual.cancelar()
            Assinatura.objects.create(usuario=request.user, plano=plano)
        if atual:
            messages.success(request, f"Pronto! Você trocou do plano {atual.plano.nome} para o {plano.nome}.")
        else:
            messages.success(request, f"Assinatura do plano {plano.nome} confirmada. Bem-vindo(a)!")
        return redirect("planos")

    return render(request, "planos/assinar.html", {"plano": plano, "atual": atual})


@login_required
@require_POST
def cancelar_assinatura(request):
    atual = Assinatura.ativa_de(request.user)
    if atual:
        atual.cancelar()
        messages.success(request, f"Sua assinatura do plano {atual.plano.nome} foi cancelada.")
    else:
        messages.info(request, "Você não tem assinatura ativa.")
    return redirect("planos")
