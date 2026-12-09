from django import forms

from fronteira.gerador_dados import MOMENTO_DEMO
from fronteira.modelos import Sentido
from painel.models import Pessoa, Posto

FORMATO_DATA = "%Y-%m-%dT%H:%M"


class AbordagemForm(forms.Form):
    placa = forms.CharField(
        label="Placa do veículo",
        max_length=8,
        help_text="Com ou sem hífen. A base de demonstração tem placas na página Base de dados.",
    )
    posto = forms.ModelChoiceField(label="Posto de fronteira", queryset=Posto.objects.all())
    sentido = forms.ChoiceField(label="Sentido da travessia", choices=[(s.name, s.value) for s in Sentido])
    rosto = forms.ModelChoiceField(
        label="Rosto capturado pela câmera",
        queryset=Pessoa.objects.all(),
        required=False,
        empty_label="Rosto desconhecido (não está na base)",
        help_text="O reconhecimento facial é simulado: escolha de quem é o rosto que a câmera \"viu\".",
    )
    momento = forms.DateTimeField(
        label="Data e hora da abordagem",
        initial=MOMENTO_DEMO,
        input_formats=[FORMATO_DATA, "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"],
        widget=forms.DateTimeInput(attrs={"type": "datetime-local"}, format=FORMATO_DATA),
        help_text="Os dados de demonstração foram gerados para 24/09/2026 às 14:00.",
    )

    def clean_placa(self):
        return self.cleaned_data["placa"].strip().upper()
