from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import EntrarRepublicaForm, NovaRepublicaForm
from .models import Republica


@login_required
def minha(request):
    republica = Republica.de(request.user)
    contexto = {"republica": republica}
    if republica is None:
        contexto["form_entrar"] = EntrarRepublicaForm()
    else:
        contexto["membros"] = republica.membros.order_by("first_name")
        contexto["link_convite"] = request.build_absolute_uri(
            f"{reverse('republica_entrar')}?codigo={republica.codigo}"
        )
    return render(request, "republicas/minha.html", contexto)


@login_required
def nova(request):
    if Republica.de(request.user):
        messages.info(request, "Você já participa de uma república. Saia dela para criar outra.")
        return redirect("republica")

    form = NovaRepublicaForm(request.POST or None, initial={"pacote": request.GET.get("pacote")})
    if request.method == "POST" and form.is_valid():
        republica = form.save(commit=False)
        republica.responsavel = request.user
        republica.save()
        republica.membros.add(request.user)
        messages.success(request, f"República {republica.nome} criada! Mande o código {republica.codigo} para os moradores.")
        return redirect("republica")

    return render(request, "republicas/nova.html", {"form": form})


@login_required
def entrar(request):
    if Republica.de(request.user):
        messages.info(request, "Você já participa de uma república.")
        return redirect("republica")

    if request.method == "POST":
        form = EntrarRepublicaForm(request.POST)
        if form.is_valid():
            form.republica.membros.add(request.user)
            messages.success(request, f"Você entrou na república {form.republica.nome}.")
            return redirect("republica")
    else:
        form = EntrarRepublicaForm(initial={"codigo": request.GET.get("codigo", "")})

    return render(request, "republicas/entrar.html", {"form": form})


@login_required
@require_POST
def sair(request):
    republica = Republica.de(request.user)
    if republica is None:
        return redirect("republica")

    if republica.responsavel_id == request.user.pk:
        if republica.total_membros > 1:
            messages.error(request, "Você é responsável pela república. Peça para os outros moradores saírem antes.")
            return redirect("republica")
        nome = republica.nome
        republica.delete()
        messages.success(request, f"A república {nome} foi encerrada.")
    else:
        republica.membros.remove(request.user)
        messages.success(request, f"Você saiu da república {republica.nome}.")
    return redirect("republica")
