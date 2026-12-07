from django.conf import settings
from django.db import models
from django.utils import timezone


class Plano(models.Model):
    """Assinatura mensal individual."""

    nome = models.CharField(max_length=60)
    kg_mes = models.PositiveIntegerField()
    preco = models.DecimalField(max_digits=7, decimal_places=2)
    coletas_semana = models.PositiveSmallIntegerField(default=1)
    prazo = models.CharField(max_length=40)
    beneficios = models.TextField(blank=True, help_text="Um benefício por linha.")
    destaque = models.BooleanField(default=False)

    class Meta:
        ordering = ["preco"]

    def __str__(self):
        return self.nome

    @property
    def lista_beneficios(self):
        return [linha.strip() for linha in self.beneficios.splitlines() if linha.strip()]


class PacoteRepublica(models.Model):
    """Pacote semanal para repúblicas (preço por morador)."""

    pessoas = models.PositiveSmallIntegerField()
    kg_semana = models.PositiveIntegerField()
    preco_morador = models.DecimalField(max_digits=6, decimal_places=2)
    ciclos = models.PositiveSmallIntegerField()
    coletas_semana = models.PositiveSmallIntegerField(default=1)
    destaque = models.BooleanField(default=False)

    class Meta:
        ordering = ["pessoas"]
        verbose_name = "pacote de república"
        verbose_name_plural = "pacotes de república"

    def __str__(self):
        return f"Pacote para {self.pessoas} pessoas"


class Assinatura(models.Model):
    """Assinatura de um plano individual por um usuário."""

    ATIVA = "ativa"
    CANCELADA = "cancelada"
    STATUS = [(ATIVA, "Ativa"), (CANCELADA, "Cancelada")]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assinaturas",
    )
    plano = models.ForeignKey(Plano, on_delete=models.PROTECT, related_name="assinaturas")
    status = models.CharField(max_length=10, choices=STATUS, default=ATIVA)
    criada_em = models.DateTimeField(auto_now_add=True)
    cancelada_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-criada_em"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario"],
                condition=models.Q(status="ativa"),
                name="uma_assinatura_ativa_por_usuario",
            ),
        ]

    def __str__(self):
        return f"{self.usuario} · {self.plano} ({self.get_status_display()})"

    @classmethod
    def ativa_de(cls, usuario):
        """Assinatura ativa do usuário, ou None (também para visitantes)."""
        if not usuario.is_authenticated:
            return None
        return cls.objects.filter(usuario=usuario, status=cls.ATIVA).select_related("plano").first()

    def cancelar(self):
        self.status = self.CANCELADA
        self.cancelada_em = timezone.now()
        self.save(update_fields=["status", "cancelada_em"])
