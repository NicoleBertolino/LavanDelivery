from django.contrib import admin, messages

from .models import Pedido


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "servico", "peso_estimado", "data_coleta", "periodo", "bairro", "status", "valor_estimado")
    list_filter = ("status", "servico", "periodo", "data_coleta")
    search_fields = ("usuario__email", "usuario__first_name", "endereco", "bairro")
    date_hierarchy = "data_coleta"
    actions = ["avancar_status"]

    @admin.action(description="Avançar para a próxima etapa")
    def avancar_status(self, request, queryset):
        avancados = sum(1 for pedido in queryset if pedido.avancar_status())
        self.message_user(request, f"{avancados} pedido(s) avançado(s).", messages.SUCCESS)
