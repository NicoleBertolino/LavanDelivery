from django.contrib import admin

from .models import Republica


@admin.register(Republica)
class RepublicaAdmin(admin.ModelAdmin):
    list_display = ("nome", "pacote", "responsavel", "total_membros", "codigo", "criada_em")
    search_fields = ("nome", "codigo", "responsavel__email")
    readonly_fields = ("codigo",)
    filter_horizontal = ("membros",)

    @admin.display(description="membros")
    def total_membros(self, obj):
        return obj.total_membros
