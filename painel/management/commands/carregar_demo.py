"""Carrega os dados fictícios de demonstração no banco de dados.

Uso: python manage.py carregar_demo          (só se o banco estiver vazio)
     python manage.py carregar_demo --limpar (apaga tudo antes de carregar)
"""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from fronteira.gerador_dados import POSTO_FOZ, POSTO_PONTA_PORA, GeradorDados
from painel import models as db


class Command(BaseCommand):
    help = "Carrega pessoas, veículos, travessias, movimentações e cenários fictícios."

    def add_arguments(self, parser):
        parser.add_argument("--limpar", action="store_true", help="apaga os dados atuais antes de carregar")

    @transaction.atomic
    def handle(self, *args, **opcoes):
        if opcoes["limpar"]:
            for modelo in (db.Avaliacao, db.CenarioDemo, db.Travessia, db.TransacaoBancaria,
                           db.Veiculo, db.Pessoa, db.Posto):
                modelo.objects.all().delete()
        elif db.Pessoa.objects.exists():
            raise CommandError("O banco já tem dados. Use --limpar para recomeçar do zero.")

        repo, cenarios = GeradorDados().montar_cenarios()

        postos = {}
        for p in (POSTO_FOZ, POSTO_PONTA_PORA):
            postos[p.nome] = db.Posto.objects.create(
                nome=p.nome, cidade_brasil=p.cidade_brasil, cidade_paraguai=p.cidade_paraguai
            )

        pessoas = {}
        for p in repo.todas_pessoas():
            pessoas[p.cpf] = db.Pessoa.objects.create(
                cpf=p.cpf, nome=p.nome, embedding_facial=p.embedding_facial,
                antecedentes=p.antecedentes, mandado_prisao=p.mandado_prisao,
            )

        for v in repo.todos_veiculos():
            db.Veiculo.objects.create(
                placa=v.placa, proprietario=pessoas[v.proprietario_cpf], queixa_roubo=v.queixa_roubo
            )

        db.Travessia.objects.bulk_create(
            db.Travessia(pessoa=pessoas[t.cpf], placa=t.placa, posto=postos[t.posto.nome],
                         sentido=t.sentido.name, data_hora=t.data_hora)
            for t in repo.todas_travessias()
        )
        db.TransacaoBancaria.objects.bulk_create(
            db.TransacaoBancaria(pessoa=pessoas[t.cpf], tipo=t.tipo.name, valor=t.valor, data_hora=t.data_hora)
            for t in repo.todas_transacoes()
        )

        for c in cenarios:
            v = c.verificacao
            db.CenarioDemo.objects.create(
                titulo=c.titulo, descricao=c.descricao, placa=v.placa, posto=postos[v.posto.nome],
                sentido=v.sentido.name, momento=v.momento, embedding_capturado=v.embedding_capturado,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Pronto: {len(pessoas)} pessoas, {db.Veiculo.objects.count()} veículos, "
            f"{db.Travessia.objects.count()} travessias, {db.TransacaoBancaria.objects.count()} "
            f"movimentações e {len(cenarios)} cenários."
        ))
