from django.conf import settings
from django.db import models


class Perfil(models.Model):
    """Dados de contato e endereço de coleta do usuário."""

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil",
    )
    telefone = models.CharField("telefone (WhatsApp)", max_length=20, blank=True)
    endereco = models.CharField("endereço", max_length=200, blank=True)
    bairro = models.CharField(max_length=80, blank=True)
    complemento = models.CharField(max_length=120, blank=True)

    class Meta:
        verbose_name = "perfil"
        verbose_name_plural = "perfis"

    def __str__(self):
        return f"Perfil de {self.usuario}"

    @classmethod
    def de(cls, usuario):
        """Perfil do usuário, criado na hora se ainda não existir."""
        perfil, _ = cls.objects.get_or_create(usuario=usuario)
        return perfil

    @property
    def endereco_completo(self):
        partes = [self.endereco, self.complemento, self.bairro]
        return " · ".join(p for p in partes if p)
