import secrets

from django.conf import settings
from django.db import models

from planos.models import PacoteRepublica

# Sem letras e números que se confundem (0/O, 1/I/L).
ALFABETO_CODIGO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
TAMANHO_CODIGO = 6


def gerar_codigo():
    while True:
        codigo = "".join(secrets.choice(ALFABETO_CODIGO) for _ in range(TAMANHO_CODIGO))
        if not Republica.objects.filter(codigo=codigo).exists():
            return codigo


class Republica(models.Model):
    """Grupo de moradores que fecha um pacote de lavagem junto."""

    nome = models.CharField(max_length=80)
    pacote = models.ForeignKey(PacoteRepublica, on_delete=models.PROTECT, related_name="republicas")
    responsavel = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="republicas_criadas",
    )
    membros = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="republicas")
    codigo = models.CharField("código de convite", max_length=TAMANHO_CODIGO, unique=True, editable=False)
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "república"
        verbose_name_plural = "repúblicas"

    def __str__(self):
        return self.nome

    def save(self, *args, **kwargs):
        if not self.codigo:
            self.codigo = gerar_codigo()
        super().save(*args, **kwargs)

    @classmethod
    def de(cls, usuario):
        """República de que o usuário participa, ou None."""
        return usuario.republicas.select_related("pacote", "responsavel").first()

    @property
    def total_membros(self):
        return self.membros.count()

    @property
    def vagas(self):
        return max(self.pacote.pessoas - self.total_membros, 0)

    @property
    def cheia(self):
        return self.vagas == 0

    @property
    def valor_da_casa(self):
        """Quanto a república paga por semana com os moradores atuais."""
        return self.pacote.preco_morador * self.total_membros
