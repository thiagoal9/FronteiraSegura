# FronteiraSegura

Sistema em Python que apoia a fiscalização em **rodovias de fronteira Brasil–Paraguai**. Ao abordar um veículo, ele cruza o rosto do condutor, o histórico criminal, a frequência de travessias e a movimentação bancária, e devolve uma **pontuação de risco** (BAIXO, MÉDIO ou ALTO) com o motivo de cada alerta.

> Projeto acadêmico. Todos os dados são **fictícios** e o reconhecimento facial é **simulado**.

- **Projeto Computacional 1:** núcleo do sistema, rodando no terminal (pasta `fronteira/`).
- **Projeto Computacional 2:** interface **web com Django** e persistência em **SQLite** (pastas `site_fronteira/` e `painel/`).

![Resultado de uma abordagem](docs/img/05_resultado_alto.png)

## Como executar o site

Precisa do Python 3.10 ou mais novo. Dentro da pasta do projeto (no Windows, troque `python3` por `python`):

```bash
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py carregar_demo
python3 manage.py runserver
```

Depois é só abrir http://127.0.0.1:8000/ no navegador.

- `carregar_demo` coloca no banco os dados fictícios e os 6 cenários de demonstração (use `--limpar` para recomeçar do zero).
- Para entrar na área de administração (`/admin/`), crie um usuário com `python3 manage.py createsuperuser`.

## Como executar a versão de terminal

```bash
python3 -m fronteira
```

## Testes

```bash
pytest                     # núcleo do sistema (analisadores, motor de risco)
python3 manage.py test     # site, banco de dados e integração
```

## Estrutura

```
fronteira-segura/
├── fronteira/              # núcleo do sistema (Projeto 1)
│   ├── modelos.py          # classes: Pessoa, Veiculo, Travessia, Alerta...
│   ├── config.py           # pontos e limites (é só mudar os valores)
│   ├── repositorio.py      # base de dados em memória
│   ├── motor_risco.py      # roda os analisadores e calcula o risco
│   ├── auditoria.py        # log de auditoria em arquivo (CPF mascarado)
│   ├── gerador_dados.py    # dados fictícios e cenários de demonstração
│   └── analisadores/       # facial, criminal, rota e bancário
├── site_fronteira/         # configuração do Django (settings, urls)
├── painel/                 # o site (Projeto 2)
│   ├── models.py           # tabelas do SQLite
│   ├── repositorio_db.py   # repositório que lê do banco (no lugar da memória)
│   ├── servicos.py         # roda o motor de risco e grava o resultado
│   ├── views.py, urls.py, forms.py
│   ├── admin.py            # cadastro e edição pela área de administração
│   ├── templates/, static/ # telas e CSS
│   ├── management/commands/carregar_demo.py
│   └── tests.py
├── tests/                  # testes do núcleo (pytest)
├── docs/                   # relatório, diagrama de classes e prints
├── manage.py
└── requirements.txt
```

## Documentação

- Relatório: [docs/RELATORIO.md](docs/RELATORIO.md)
- Diagrama de classes: [docs/diagrama_classes.png](docs/diagrama_classes.png) (código-fonte em `docs/diagrama_classes.dot`)
