from django import forms

from planos.models import PacoteRepublica

from .models import TAMANHO_CODIGO, Republica


class NovaRepublicaForm(forms.ModelForm):
    pacote = forms.ModelChoiceField(
        queryset=PacoteRepublica.objects.all(),
        label="Pacote",
        empty_label=None,
        widget=forms.Select(attrs={"class": "input"}),
    )

    class Meta:
        model = Republica
        fields = ("nome", "pacote")
        labels = {"nome": "Nome da república"}
        widgets = {
            "nome": forms.TextInput(attrs={"class": "input", "placeholder": "Ex.: República Xeque-Mate", "autofocus": True}),
        }


class EntrarRepublicaForm(forms.Form):
    codigo = forms.CharField(
        label="Código de convite",
        max_length=TAMANHO_CODIGO,
        min_length=TAMANHO_CODIGO,
        widget=forms.TextInput(attrs={
            "class": "input uppercase tracking-[.3em]",
            "placeholder": "ABC234",
            "autocomplete": "off",
        }),
    )

    def clean_codigo(self):
        codigo = self.cleaned_data["codigo"].strip().upper()
        republica = Republica.objects.filter(codigo=codigo).select_related("pacote").first()
        if republica is None:
            raise forms.ValidationError("Não encontramos uma república com esse código.")
        if republica.cheia:
            raise forms.ValidationError("Essa república já está com todas as vagas do pacote ocupadas.")
        self.republica = republica
        return codigo
