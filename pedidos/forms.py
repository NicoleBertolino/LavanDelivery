from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import Pedido

DIAS_DE_ANTECEDENCIA = 30


class PedidoForm(forms.ModelForm):
    salvar_endereco = forms.BooleanField(
        label="Salvar este endereço nos meus dados",
        required=False,
        initial=True,
    )

    class Meta:
        model = Pedido
        fields = (
            "servico", "peso_estimado", "data_coleta", "periodo",
            "endereco", "complemento", "bairro", "observacoes",
        )
        widgets = {
            "servico": forms.RadioSelect,
            "peso_estimado": forms.NumberInput(attrs={"class": "input", "step": "0.5", "min": "1", "max": "40"}),
            "data_coleta": forms.DateInput(attrs={"class": "input", "type": "date"}, format="%Y-%m-%d"),
            "periodo": forms.Select(attrs={"class": "input"}),
            "endereco": forms.TextInput(attrs={"class": "input", "placeholder": "Rua e número", "autocomplete": "street-address"}),
            "complemento": forms.TextInput(attrs={"class": "input", "placeholder": "Casa, apto, nome da república…"}),
            "bairro": forms.TextInput(attrs={"class": "input", "placeholder": "Ex.: Bauxita, Centro, Pilar"}),
            "observacoes": forms.Textarea(attrs={"class": "input", "rows": 3, "placeholder": "Ex.: tem uma peça delicada, tocar o interfone 2…"}),
        }
        help_texts = {
            "peso_estimado": "Uma sacola cheia pesa em torno de 4 kg.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        hoje = timezone.localdate()
        self.fields["data_coleta"].widget.attrs.update({
            "min": hoje.isoformat(),
            "max": (hoje + timedelta(days=DIAS_DE_ANTECEDENCIA)).isoformat(),
        })

    def clean_data_coleta(self):
        data = self.cleaned_data["data_coleta"]
        hoje = timezone.localdate()
        if data < hoje:
            raise forms.ValidationError("A data da coleta não pode estar no passado.")
        if data > hoje + timedelta(days=DIAS_DE_ANTECEDENCIA):
            raise forms.ValidationError(f"Agende com no máximo {DIAS_DE_ANTECEDENCIA} dias de antecedência.")
        return data
