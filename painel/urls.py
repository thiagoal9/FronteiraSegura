from django.urls import path

from painel import views

app_name = "painel"

urlpatterns = [
    path("", views.painel, name="painel"),
    path("abordagem/nova/", views.nova_abordagem, name="nova_abordagem"),
    path("demonstracao/", views.demonstracao, name="demonstracao"),
    path("avaliacoes/", views.avaliacoes, name="avaliacoes"),
    path("avaliacoes/<int:pk>/", views.avaliacao_detalhe, name="avaliacao_detalhe"),
    path("base/", views.base_dados, name="base_dados"),
]
