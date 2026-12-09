"""Tabelas do banco (Django ORM).

As classes de domínio (Pessoa, Veiculo...) continuam em fronteira/modelos.py.
Aqui ficam as versões que são gravadas no SQLite. A tradução entre as duas
acontece em painel/repositorio_db.py.
"""
from django.db import models

from fronteira.modelos import NivelRisco, Sentido, TipoTransacao
from fronteira.utils import mascarar_cpf

SENTIDOS = [(s.name, s.value) for s in Sentido]
TIPOS = [(t.name, t.value) for t in TipoTransacao]
NIVEIS = [(n.name, n.value) for n in NivelRisco]


class Posto(models.Model):
    nome = models.CharField(max_length=80, unique=True)
    cidade_brasil = models.CharField(max_length=80)
    cidade_paraguai = models.CharField(max_length=80)

    def __str__(self):
        return self.nome


class Pessoa(models.Model):
    cpf = models.CharField(max_length=14, unique=True)
    nome = models.CharField(max_length=120)
    embedding_facial = models.JSONField(default=list)  # o "rosto": lista de 5 números
    antecedentes = models.JSONField(default=list, blank=True)
    mandado_prisao = models.BooleanField(default=False)

    class Meta:
        ordering = ["nome"]

    @property
    def cpf_mascarado(self):
        return mascarar_cpf(self.cpf)

    def __str__(self):
        return f"{self.nome} ({self.cpf_mascarado})"


class Veiculo(models.Model):
    placa = models.CharField(max_length=8, unique=True)  # sempre sem hífen e maiúscula
    proprietario = models.ForeignKey(Pessoa, on_delete=models.CASCADE, related_name="veiculos")
    queixa_roubo = models.BooleanField(default=False)

    def __str__(self):
        return self.placa


class Travessia(models.Model):
    pessoa = models.ForeignKey(Pessoa, on_delete=models.CASCADE, related_name="travessias")
    placa = models.CharField(max_length=8)
    posto = models.ForeignKey(Posto, on_delete=models.PROTECT)
    sentido = models.CharField(max_length=10, choices=SENTIDOS)
    data_hora = models.DateTimeField()

    class Meta:
        ordering = ["data_hora"]

    def __str__(self):
        return f"{self.placa} em {self.data_hora:%d/%m/%Y %H:%M}"


class TransacaoBancaria(models.Model):
    pessoa = models.ForeignKey(Pessoa, on_delete=models.CASCADE, related_name="transacoes")
    tipo = models.CharField(max_length=10, choices=TIPOS)
    valor = models.DecimalField(max_digits=12, decimal_places=2)
    data_hora = models.DateTimeField()

    class Meta:
        ordering = ["data_hora"]
        verbose_name = "transação bancária"
        verbose_name_plural = "transações bancárias"

    def __str__(self):
        return f"{self.get_tipo_display()} de R$ {self.valor}"


class Avaliacao(models.Model):
    """Resultado de uma abordagem. Fica gravado para consulta depois."""

    placa = models.CharField(max_length=8)
    posto = models.ForeignKey(Posto, on_delete=models.PROTECT)
    sentido = models.CharField(max_length=10, choices=SENTIDOS)
    momento = models.DateTimeField()
    embedding_capturado = models.JSONField(default=list)
    condutor = models.ForeignKey(Pessoa, null=True, blank=True, on_delete=models.SET_NULL)
    pontuacao = models.PositiveSmallIntegerField()
    nivel = models.CharField(max_length=5, choices=NIVEIS)
    recomendacao = models.TextField()
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "avaliação"
        verbose_name_plural = "avaliações"

    def __str__(self):
        return f"{self.placa} - {self.get_nivel_display()} ({self.pontuacao})"


class AlertaRegistrado(models.Model):
    avaliacao = models.ForeignKey(Avaliacao, on_delete=models.CASCADE, related_name="alertas")
    codigo = models.CharField(max_length=40)
    descricao = models.CharField(max_length=255)
    pontos = models.PositiveSmallIntegerField()
    origem = models.CharField(max_length=60)

    class Meta:
        ordering = ["-pontos", "id"]

    def __str__(self):
        return f"{self.codigo} (+{self.pontos})"


class CenarioDemo(models.Model):
    """Abordagens prontas para demonstrar o sistema com um clique."""

    titulo = models.CharField(max_length=80)
    descricao = models.CharField(max_length=200)
    placa = models.CharField(max_length=8)
    posto = models.ForeignKey(Posto, on_delete=models.CASCADE)
    sentido = models.CharField(max_length=10, choices=SENTIDOS)
    momento = models.DateTimeField()
    embedding_capturado = models.JSONField(default=list)

    class Meta:
        ordering = ["id"]
        verbose_name = "cenário de demonstração"
        verbose_name_plural = "cenários de demonstração"

    def __str__(self):
        return self.titulo
