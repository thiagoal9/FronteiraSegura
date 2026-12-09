"""Repositório que lê do banco de dados (SQLite) em vez da memória.

Tem os mesmos métodos do RepositorioDados (fronteira/repositorio.py) e devolve
as classes de domínio, então o MotorRisco e os analisadores funcionam sem
nenhuma mudança.
"""
from fronteira import modelos as dominio
from fronteira.repositorio import normalizar_placa
from painel import models as db


def _pessoa(p):
    return dominio.Pessoa(p.cpf, p.nome, p.embedding_facial, p.antecedentes, p.mandado_prisao)


def _posto(p):
    return dominio.PostoFronteira(p.nome, p.cidade_brasil, p.cidade_paraguai)


class RepositorioDjango:
    def buscar_pessoa(self, cpf):
        p = db.Pessoa.objects.filter(cpf=cpf).first()
        return _pessoa(p) if p else None

    def buscar_veiculo(self, placa):
        v = db.Veiculo.objects.select_related("proprietario").filter(placa=normalizar_placa(placa)).first()
        if v is None:
            return None
        return dominio.Veiculo(v.placa, v.proprietario.cpf, v.queixa_roubo)

    def todas_pessoas(self):
        return [_pessoa(p) for p in db.Pessoa.objects.all()]

    def travessias_da_pessoa(self, cpf, inicio, fim):
        consulta = (
            db.Travessia.objects.select_related("posto")
            .filter(pessoa__cpf=cpf, data_hora__range=(inicio, fim))
            .order_by("data_hora")
        )
        return [
            dominio.Travessia(cpf, t.placa, _posto(t.posto), dominio.Sentido[t.sentido], t.data_hora)
            for t in consulta
        ]

    def transacoes_da_pessoa(self, cpf, inicio, fim):
        consulta = db.TransacaoBancaria.objects.filter(
            pessoa__cpf=cpf, data_hora__range=(inicio, fim)
        ).order_by("data_hora")
        return [
            dominio.TransacaoBancaria(cpf, dominio.TipoTransacao[t.tipo], float(t.valor), t.data_hora)
            for t in consulta
        ]
