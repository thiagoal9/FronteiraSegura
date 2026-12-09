"""Testes do site e da persistência. Para rodar: python manage.py test"""
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from fronteira.gerador_dados import GeradorDados
from fronteira.motor_risco import MotorRisco
from painel import servicos
from painel.models import AlertaRegistrado, Avaliacao, CenarioDemo, Pessoa, Veiculo

LOG_TEMPORARIO = Path(tempfile.mkdtemp()) / "auditoria.log"


@override_settings(AUDITORIA_LOG=LOG_TEMPORARIO)
class TestesDoSite(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("carregar_demo", stdout=StringIO())

    def avaliar_cenarios(self):
        return [
            servicos.avaliar_e_salvar(c.placa, c.posto, c.sentido, c.embedding_capturado, c.momento)
            for c in CenarioDemo.objects.all()
        ]

    def test_carga_de_dados(self):
        self.assertEqual(CenarioDemo.objects.count(), 6)
        self.assertGreaterEqual(Pessoa.objects.count(), 26)
        self.assertGreaterEqual(Veiculo.objects.count(), 5)

    def test_carga_nao_duplica_sem_limpar(self):
        from django.core.management.base import CommandError
        with self.assertRaises(CommandError):
            call_command("carregar_demo", stdout=StringIO())

    def test_cenarios_dao_os_niveis_esperados(self):
        resultado = [(a.nivel, a.pontuacao) for a in self.avaliar_cenarios()]
        self.assertEqual(resultado, [
            ("BAIXO", 0), ("MEDIO", 40), ("MEDIO", 55), ("ALTO", 90), ("ALTO", 100), ("MEDIO", 50),
        ])

    def test_banco_e_memoria_dao_o_mesmo_resultado(self):
        repo, cenarios = GeradorDados().montar_cenarios()
        motor = MotorRisco(repo)
        em_memoria = [motor.avaliar(c.verificacao).pontuacao for c in cenarios]
        no_banco = [a.pontuacao for a in self.avaliar_cenarios()]
        self.assertEqual(em_memoria, no_banco)

    def test_alertas_ficam_gravados(self):
        avaliacoes = self.avaliar_cenarios()
        mandado = avaliacoes[3]  # condutor diferente do dono, com mandado
        codigos = set(mandado.alertas.values_list("codigo", flat=True))
        self.assertEqual(codigos, {"FACE_DIVERGENTE", "MANDADO_PRISAO"})
        self.assertEqual(AlertaRegistrado.objects.filter(avaliacao=mandado).count(), 2)

    def test_log_de_auditoria_nao_mostra_cpf_inteiro(self):
        self.avaliar_cenarios()
        texto = LOG_TEMPORARIO.read_text(encoding="utf-8")
        self.assertIn("***.", texto)
        for pessoa in Pessoa.objects.all():
            self.assertNotIn(pessoa.cpf, texto)

    def test_paginas_abrem(self):
        av = self.avaliar_cenarios()[3]
        for nome, args in [("painel", []), ("nova_abordagem", []), ("demonstracao", []),
                           ("avaliacoes", []), ("base_dados", []), ("avaliacao_detalhe", [av.pk])]:
            resposta = self.client.get(reverse(f"painel:{nome}", args=args))
            self.assertEqual(resposta.status_code, 200, nome)

    def test_nova_abordagem_grava_avaliacao(self):
        veiculo = Veiculo.objects.select_related("proprietario").first()
        antes = Avaliacao.objects.count()
        resposta = self.client.post(reverse("painel:nova_abordagem"), {
            "placa": veiculo.placa.lower(),
            "posto": CenarioDemo.objects.first().posto.pk,
            "sentido": "BR_PY",
            "rosto": veiculo.proprietario.pk,
            "momento": "2026-09-24T14:00",
        })
        self.assertEqual(Avaliacao.objects.count(), antes + 1)
        nova = Avaliacao.objects.first()
        self.assertRedirects(resposta, reverse("painel:avaliacao_detalhe", args=[nova.pk]))
        self.assertEqual(nova.placa, veiculo.placa)

    def test_placa_desconhecida_gera_alerta(self):
        resposta = self.client.post(reverse("painel:nova_abordagem"), {
            "placa": "ZZZ-9Z99", "posto": CenarioDemo.objects.first().posto.pk,
            "sentido": "PY_BR", "rosto": "", "momento": "2026-09-24T14:00",
        })
        self.assertEqual(resposta.status_code, 302)
        codigos = set(Avaliacao.objects.first().alertas.values_list("codigo", flat=True))
        self.assertIn("PLACA_NAO_CADASTRADA", codigos)
        self.assertIn("CONDUTOR_NAO_IDENTIFICADO", codigos)

    def test_demonstracao_roda_todos(self):
        self.client.post(reverse("painel:demonstracao"), {"todos": "1"})
        self.assertEqual(Avaliacao.objects.count(), 6)
