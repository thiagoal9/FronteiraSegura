"""Liga o site ao motor de risco: avalia a abordagem e grava o resultado."""
from django.conf import settings
from django.db import transaction

from fronteira import modelos as dominio
from fronteira.auditoria import RegistroAuditoria
from fronteira.gerador_dados import GeradorDados
from fronteira.motor_risco import MotorRisco
from fronteira.repositorio import normalizar_placa
from painel.models import AlertaRegistrado, Avaliacao, Pessoa
from painel.repositorio_db import RepositorioDjango


def capturar_rosto(pessoa=None):
    """Simula a câmera do posto. Sem pessoa, gera um rosto que não está na base."""
    gerador = GeradorDados(semente=None)
    if pessoa is None:
        return gerador.captura_de(gerador.embedding())
    return gerador.captura_de(pessoa.embedding_facial)


def avaliar_e_salvar(placa, posto, sentido, embedding_capturado, momento):
    """Roda o motor de risco com os dados do banco e grava a avaliação.

    posto é um painel.models.Posto e sentido é o nome do enum (ex.: "BR_PY").
    Devolve a Avaliacao salva.
    """
    placa = normalizar_placa(placa.strip())
    auditoria = RegistroAuditoria(str(settings.AUDITORIA_LOG))
    motor = MotorRisco(RepositorioDjango(), auditoria=auditoria)

    verificacao = dominio.Verificacao(
        placa,
        embedding_capturado,
        dominio.PostoFronteira(posto.nome, posto.cidade_brasil, posto.cidade_paraguai),
        dominio.Sentido[sentido],
        momento,
    )
    relatorio = motor.avaliar(verificacao)

    with transaction.atomic():
        condutor = None
        if relatorio.condutor is not None:
            condutor = Pessoa.objects.filter(cpf=relatorio.condutor.cpf).first()
        avaliacao = Avaliacao.objects.create(
            placa=placa,
            posto=posto,
            sentido=sentido,
            momento=momento,
            embedding_capturado=embedding_capturado,
            condutor=condutor,
            pontuacao=relatorio.pontuacao,
            nivel=relatorio.nivel.name,
            recomendacao=relatorio.recomendacao,
        )
        AlertaRegistrado.objects.bulk_create(
            AlertaRegistrado(
                avaliacao=avaliacao,
                codigo=a.codigo,
                descricao=a.descricao,
                pontos=a.pontos,
                origem=a.origem,
            )
            for a in relatorio.alertas
        )
    return avaliacao
