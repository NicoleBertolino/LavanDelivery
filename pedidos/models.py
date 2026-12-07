from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Pedido(models.Model):
    """Pedido de coleta de roupa feito por um usuário."""

    LAVANDERIA = "lavanderia"
    LAVADEIRA = "lavadeira"
    SERVICOS = [
        (LAVANDERIA, "Lavanderia parceira"),
        (LAVADEIRA, "Lavadeira autônoma"),
    ]

    PERIODOS = [
        ("manha", "Manhã (8h–12h)"),
        ("tarde", "Tarde (13h–18h)"),
        ("noite", "Noite (18h–21h)"),
    ]

    SOLICITADO = "solicitado"
    COLETADO = "coletado"
    LAVANDO = "lavando"
    A_CAMINHO = "a_caminho"
    ENTREGUE = "entregue"
    CANCELADO = "cancelado"
    STATUS = [
        (SOLICITADO, "Coleta solicitada"),
        (COLETADO, "Roupa coletada"),
        (LAVANDO, "Lavando"),
        (A_CAMINHO, "Saiu para entrega"),
        (ENTREGUE, "Entregue"),
        (CANCELADO, "Cancelado"),
    ]
    # Ordem normal de um pedido (cancelado fica de fora).
    FLUXO = [SOLICITADO, COLETADO, LAVANDO, A_CAMINHO, ENTREGUE]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pedidos",
    )
    servico = models.CharField("serviço", max_length=12, choices=SERVICOS, default=LAVANDERIA)
    peso_estimado = models.DecimalField(
        "peso estimado (kg)",
        max_digits=4,
        decimal_places=1,
        validators=[MinValueValidator(Decimal("1")), MaxValueValidator(Decimal("40"))],
    )
    data_coleta = models.DateField("data da coleta")
    periodo = models.CharField("período", max_length=5, choices=PERIODOS, default="tarde")
    endereco = models.CharField("endereço", max_length=200)
    complemento = models.CharField(max_length=120, blank=True)
    bairro = models.CharField(max_length=80)
    observacoes = models.TextField("observações", blank=True)

    status = models.CharField(max_length=12, choices=STATUS, default=SOLICITADO)
    kg_do_plano = models.DecimalField(
        "kg descontados do plano", max_digits=4, decimal_places=1, default=Decimal("0"),
    )
    valor_estimado = models.DecimalField(max_digits=7, decimal_places=2, default=Decimal("0"))

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-criado_em"]

    def __str__(self):
        return f"Pedido #{self.pk} · {self.usuario}"

    @property
    def pode_cancelar(self):
        return self.status == self.SOLICITADO

    @property
    def em_andamento(self):
        return self.status not in (self.ENTREGUE, self.CANCELADO)

    @property
    def etapas(self):
        """Linha do tempo para o template: [{"nome", "feita", "atual"}, ...]."""
        if self.status == self.CANCELADO:
            return []
        rotulos = dict(self.STATUS)
        posicao = self.FLUXO.index(self.status)
        return [
            {"nome": rotulos[etapa], "feita": i < posicao, "atual": i == posicao}
            for i, etapa in enumerate(self.FLUXO)
        ]

    def avancar_status(self):
        """Passa para a próxima etapa. Devolve False se não houver próxima."""
        if self.status not in self.FLUXO or self.status == self.ENTREGUE:
            return False
        self.status = self.FLUXO[self.FLUXO.index(self.status) + 1]
        self.save(update_fields=["status", "atualizado_em"])
        return True
