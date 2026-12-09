from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from fronteira.config import ConfigRisco
from painel import servicos
from painel.forms import AbordagemForm
from painel.models import (
    Avaliacao,
    CenarioDemo,
    Pessoa,
    TransacaoBancaria,
    Travessia,
    Veiculo,
)

NIVEIS = ["BAIXO", "MEDIO", "ALTO"]


def painel(request):
    total = Avaliacao.objects.count()
    contagem = []
    for nivel in NIVEIS:
        qtd = Avaliacao.objects.filter(nivel=nivel).count()
        percentual = round(qtd * 100 / total) if total else 0
        contagem.append({"nivel": nivel, "qtd": qtd, "percentual": percentual})
    contexto = {
        "total": total,
        "contagem": contagem,
        "recentes": Avaliacao.objects.select_related("posto", "condutor")[:8],
        "tem_dados": Pessoa.objects.exists(),
    }
    return render(request, "painel/painel.html", contexto)


def nova_abordagem(request):
    if request.method == "POST":
        form = AbordagemForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            avaliacao = servicos.avaliar_e_salvar(
                d["placa"], d["posto"], d["sentido"], servicos.capturar_rosto(d["rosto"]), d["momento"]
            )
            return redirect("painel:avaliacao_detalhe", pk=avaliacao.pk)
    else:
        form = AbordagemForm()
    return render(request, "painel/nova_abordagem.html", {"form": form})


def demonstracao(request):
    cenarios = CenarioDemo.objects.select_related("posto")
    if request.method == "POST":
        if "todos" in request.POST:
            for c in cenarios:
                servicos.avaliar_e_salvar(c.placa, c.posto, c.sentido, c.embedding_capturado, c.momento)
            messages.success(request, f"{cenarios.count()} cenários avaliados.")
            return redirect("painel:avaliacoes")
        cenario = get_object_or_404(CenarioDemo, pk=request.POST.get("cenario"))
        avaliacao = servicos.avaliar_e_salvar(
            cenario.placa, cenario.posto, cenario.sentido, cenario.embedding_capturado, cenario.momento
        )
        return redirect("painel:avaliacao_detalhe", pk=avaliacao.pk)
    return render(request, "painel/demonstracao.html", {"cenarios": cenarios})


def avaliacoes(request):
    nivel = request.GET.get("nivel", "")
    lista = Avaliacao.objects.select_related("posto", "condutor")
    if nivel in NIVEIS:
        lista = lista.filter(nivel=nivel)
    else:
        nivel = ""
    return render(request, "painel/avaliacoes.html", {"avaliacoes": lista, "nivel": nivel, "niveis": NIVEIS})


def avaliacao_detalhe(request, pk):
    avaliacao = get_object_or_404(
        Avaliacao.objects.select_related("posto", "condutor").prefetch_related("alertas"), pk=pk
    )
    cfg = ConfigRisco()
    contexto = {
        "av": avaliacao,
        "corte_medio": cfg.nivel_medio,
        "corte_alto": cfg.nivel_alto,
        "faixa_medio": cfg.nivel_alto - cfg.nivel_medio,
        "faixa_alto": 100 - cfg.nivel_alto,
    }
    return render(request, "painel/avaliacao_detalhe.html", contexto)


def base_dados(request):
    contexto = {
        "pessoas": Pessoa.objects.all(),
        "veiculos": Veiculo.objects.select_related("proprietario"),
        "totais": {
            "travessias": Travessia.objects.count(),
            "transacoes": TransacaoBancaria.objects.count(),
        },
    }
    return render(request, "painel/base_dados.html", contexto)
