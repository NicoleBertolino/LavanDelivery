from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from pedidos.precos import kg_restantes
from planos.models import Assinatura
from republicas.models import Republica

from .forms import CadastroForm, DadosForm
from .models import Perfil


def _destino_seguro(request, destino):
    """Só aceita redirecionar para endereços do próprio site."""
    ok = url_has_allowed_host_and_scheme(
        destino,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    )
    return destino if destino and ok else "index"


def cadastrar(request):
    if request.user.is_authenticated:
        return redirect("index")

    destino = request.POST.get("next") or request.GET.get("next") or ""
    form = CadastroForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(request, f"Conta criada! Que bom ter você aqui, {usuario.first_name}.")
        return redirect(_destino_seguro(request, destino))

    return render(request, "contas/cadastrar.html", {"form": form, "next": destino})


@login_required
def meus_dados(request):
    perfil = Perfil.de(request.user)
    form = DadosForm(request.POST or None, instance=perfil, usuario=request.user)

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Seus dados foram atualizados.")
        return redirect("meus_dados")

    return render(request, "contas/meus_dados.html", {"form": form})


@login_required
def painel(request):
    contexto = {
        "assinatura": Assinatura.ativa_de(request.user),
        "kg_restantes": kg_restantes(request.user),
        "republica": Republica.de(request.user),
        "pedidos": request.user.pedidos.all()[:3],
        "perfil": Perfil.de(request.user),
    }
    return render(request, "contas/painel.html", contexto)
