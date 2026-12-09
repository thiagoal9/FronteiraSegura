from django.contrib import admin

from painel import models


class AlertaInline(admin.TabularInline):
    model = models.AlertaRegistrado
    extra = 0


@admin.register(models.Posto)
class PostoAdmin(admin.ModelAdmin):
    list_display = ("nome", "cidade_brasil", "cidade_paraguai")


@admin.register(models.Pessoa)
class PessoaAdmin(admin.ModelAdmin):
    list_display = ("nome", "cpf_mascarado", "mandado_prisao")
    list_filter = ("mandado_prisao",)
    search_fields = ("nome", "cpf")


@admin.register(models.Veiculo)
class VeiculoAdmin(admin.ModelAdmin):
    list_display = ("placa", "proprietario", "queixa_roubo")
    list_filter = ("queixa_roubo",)
    search_fields = ("placa", "proprietario__nome")


@admin.register(models.Travessia)
class TravessiaAdmin(admin.ModelAdmin):
    list_display = ("pessoa", "placa", "posto", "sentido", "data_hora")
    list_filter = ("posto", "sentido")


@admin.register(models.TransacaoBancaria)
class TransacaoAdmin(admin.ModelAdmin):
    list_display = ("pessoa", "tipo", "valor", "data_hora")
    list_filter = ("tipo",)


@admin.register(models.Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ("placa", "nivel", "pontuacao", "posto", "condutor", "criado_em")
    list_filter = ("nivel", "posto")
    inlines = [AlertaInline]


@admin.register(models.CenarioDemo)
class CenarioAdmin(admin.ModelAdmin):
    list_display = ("titulo", "placa", "posto")
