# Relatório do Projeto Computacional 2

## 1. Título

**FronteiraSegura: sistema web de análise de risco para rodovias de fronteira Brasil–Paraguai**

Repositório: https://github.com/thiagoal9/FronteiraSegura

## 2. Descrição

O FronteiraSegura ajuda agentes de fiscalização nos postos de fronteira. Quando um veículo é abordado, o sistema recebe a placa e o rosto do condutor e faz quatro verificações:

1. **Rosto:** o rosto do condutor é o mesmo do dono registrado do veículo? Se não for, quem é?
2. **Histórico criminal:** o condutor tem mandado de prisão ou antecedentes? O veículo tem queixa de roubo?
3. **Rota:** o condutor faz a rota Brasil–Paraguai com muita frequência?
4. **Banco:** houve saque ou depósito muito alto nas horas antes da viagem?

Cada problema encontrado vira um **alerta com pontos**. A soma define o risco (BAIXO, MÉDIO ou ALTO) e o sistema mostra o motivo de cada alerta. A decisão final é sempre do agente.

**O que mudou do Projeto 1 para o Projeto 2:** na primeira versão tudo rodava no terminal e os dados ficavam só na memória. Agora o sistema tem uma **interface web feita com Django** e os dados ficam gravados em um **banco SQLite**, então as avaliações continuam lá depois que o programa fecha. O motor de risco e os analisadores não mudaram: só criamos um repositório que lê do banco no lugar do repositório em memória.

Os dados são fictícios e o reconhecimento facial é simulado: cada rosto é uma lista de 5 números, e rostos da mesma pessoa têm números parecidos.

### Por que fazer um sistema assim

As fronteiras com o Paraguai são rota de contrabando, descaminho e tráfico. O agente tem pouco tempo por abordagem e as informações ficam em sistemas separados. Juntar tudo em uma avaliação só ajuda a priorizar os casos mais suspeitos e a explicar cada decisão.

Esse tipo de sistema usa dado sensível, e isso foi levado em conta:

- **Biometria** é dado pessoal sensível (LGPD, Lei 13.709/2018).
- **Dados bancários** têm sigilo (Lei Complementar 105/2001). Na prática o acesso dependeria de ordem judicial ou de comunicações formais, como as ao COAF.
- **Erros são possíveis:** por isso o sistema só recomenda, mostra o motivo de cada alerta e deixa a decisão para o agente.
- **Privacidade:** o CPF sempre aparece mascarado, na tela e no log, e cada avaliação fica registrada para auditoria.

Por isso usamos só dados fictícios.

## 3. Temas relacionados

- Programação orientada a objetos: classes, herança, classe abstrata e polimorfismo
- Desenvolvimento web com o padrão MVT do Django (models, views e templates)
- Banco de dados relacional: tabelas, chaves estrangeiras, migrações e ORM
- Persistência de dados em banco e em arquivo
- Modelagem com diagrama de classes (UML)
- Reconhecimento facial (conceito): rosto representado por números e comparado por distância
- Testes automatizados
- Ética, privacidade e legislação (LGPD e sigilo bancário)

## 4. Bibliotecas

| Biblioteca | Para que serve |
|---|---|
| **Django** | Interface web, banco de dados (ORM), formulários e área de administração |
| **sqlite3** (já vem com o Python e é usado pelo Django) | Banco de dados |
| **pytest** | Testes do núcleo do sistema |
| `enum`, `abc`, `datetime`, `math`, `random`, `os` | Biblioteca padrão do Python, usadas no núcleo (níveis de risco, classe abstrata `Analisador`, datas, distância entre rostos, dados fictícios e pasta do log) |
| Graphviz | Geração do diagrama de classes |

## 5. Interface gráfica

Escolhemos a opção **web**, feita com **Django**. As telas são:

| Tela | O que faz |
|---|---|
| **Painel** | Mostra quantas abordagens foram avaliadas por nível de risco e as mais recentes |
| **Nova abordagem** | Formulário: placa, posto, sentido, rosto capturado e data/hora. Ao enviar, o sistema avalia e abre o resultado |
| **Resultado** | Medidor de 0 a 100 com as faixas de risco, o condutor, a tabela de alertas com o motivo de cada um e a recomendação |
| **Demonstração** | Roda os 6 cenários prontos, um por vez ou todos juntos |
| **Avaliações** | Histórico de tudo que foi avaliado, com filtro por nível |
| **Base de dados** | Mostra as pessoas e os veículos gravados |
| **Administração** | Área do Django para cadastrar e editar qualquer tabela |

![Painel](img/01_painel.png)

![Nova abordagem](img/02_nova_abordagem.png)

![Resultado de risco ALTO](img/05_resultado_alto.png)

![Resultado de risco MÉDIO](img/06_resultado_medio.png)

![Histórico de avaliações](img/04_avaliacoes.png)

### Como o site se liga ao núcleo

```
Formulário (views.py) -> servicos.avaliar_e_salvar() -> MotorRisco -> analisadores
                                   |                        |
                                   |                 RepositorioDjango (lê do SQLite)
                                   +-> grava Avaliacao e AlertaRegistrado no banco
                                   +-> grava linha no log de auditoria (arquivo)
```

Como o `RepositorioDjango` tem os mesmos métodos do `RepositorioDados` e devolve as mesmas classes, o `MotorRisco` funciona igual com os dois. Isso tem um teste: os 6 cenários dão exatamente as mesmas pontuações na memória e no banco.

## 6. Persistência de dados

Usamos **banco de dados (SQLite + Django)** e também **arquivo**.

**Banco de dados (`db.sqlite3`):** as tabelas são criadas pelas migrações do Django a partir de `painel/models.py`.

| Tabela | Guarda |
|---|---|
| `Posto` | Postos de fronteira |
| `Pessoa` | CPF, nome, rosto (lista de números), antecedentes e mandado |
| `Veiculo` | Placa, proprietário (chave estrangeira para `Pessoa`) e queixa de roubo |
| `Travessia` | Quem atravessou, com qual placa, em qual posto, sentido e data/hora |
| `TransacaoBancaria` | Saques e depósitos de cada pessoa |
| `Avaliacao` | Resultado de cada abordagem: pontuação, nível, condutor e recomendação |
| `AlertaRegistrado` | Alertas de cada avaliação (código, motivo, pontos e origem) |
| `CenarioDemo` | Os 6 cenários de demonstração |

**Arquivo (`logs/auditoria.log`):** cada avaliação também grava uma linha com data, placa, condutor (CPF mascarado), risco, pontos e códigos dos alertas.

Os dados fictícios entram no banco com `python3 manage.py carregar_demo`.

![Avaliações no banco, vistas pela administração do Django](img/08_admin_avaliacoes.png)

## 7. Funcionalidades

- Comparar o rosto do condutor com o do dono do veículo
- Identificar o condutor na base quando o rosto não é do dono
- Consultar mandado de prisão, antecedentes e queixa de roubo do veículo
- Contar as travessias dos últimos 30 dias e detectar idas e voltas em menos de 24h
- Detectar saque ou depósito alto nas 72 horas antes da viagem e fracionamento de valores
- Avisar quando a placa não tem dono cadastrado
- Calcular a pontuação (máximo 100) e classificar o risco
- Gravar as avaliações no banco e no log de auditoria
- Cadastrar e editar dados pela área de administração

### Pontos de cada alerta (configuráveis em `fronteira/config.py`)

| Alerta | Pontos |
|---|---|
| Rosto diferente do dono do veículo | 30 |
| Condutor não identificado na base | 20 |
| Placa não cadastrada | 50 |
| Mandado de prisão | 60 |
| Veículo com queixa de roubo | 60 |
| Antecedentes | 20 |
| 6 ou mais travessias em 30 dias | 25 |
| 2 ou mais idas e voltas em menos de 24h | 15 |
| Saque ou depósito de R$ 10.000 ou mais | 30 |
| 3 ou mais valores entre R$ 40.000 e R$ 50.000 (fracionamento) | 25 |

Classificação: menos de 30 pontos é **BAIXO**, de 30 a 59 é **MÉDIO**, 60 ou mais é **ALTO**. Os valores são ilustrativos.

### Resultado da demonstração

| Cenário | Pontos | Nível |
|---|---|---|
| Viajante ocasional | 0 | BAIXO |
| Viajante frequente (bate-e-volta) | 40 | MÉDIO |
| Saques altos antes da viagem | 55 | MÉDIO |
| Condutor diferente do dono, com mandado | 90 | ALTO |
| Veículo roubado, condutor desconhecido | 100 | ALTO |
| Placa não cadastrada | 50 | MÉDIO |

## 8. Diagrama de classes

![Diagrama de classes](diagrama_classes.png)

O diagrama tem duas partes. O **núcleo** (`fronteira/`) tem as classes de domínio, o motor de risco e os quatro analisadores, que herdam da classe abstrata `Analisador`. A parte **web e persistência** (`painel/`) tem as tabelas do banco, o `RepositorioDjango`, o serviço que liga tudo e as views. A versão do Projeto 1 está em `docs/diagrama_classes_v1.jpeg`.

## 9. Testes

- `pytest`: 11 testes do núcleo (analisadores, motor de risco, auditoria)
- `python3 manage.py test`: 10 testes do site e do banco (carga de dados, cenários, páginas, formulário, log sem CPF completo e comparação memória × banco)

## 10. Distribuição das tarefas

> Preencher com os nomes da equipe.

| Parte | Arquivos | Responsável |
|---|---|---|
| Banco de dados: tabelas, migrações, repositório em banco, carga dos dados e administração | `painel/models.py`, `repositorio_db.py`, `servicos.py`, `admin.py`, `management/` | |
| Interface web: telas, formulário, rotas e CSS | `painel/views.py`, `urls.py`, `forms.py`, `templates/`, `static/`, `site_fronteira/` | |
| Relatório, diagrama de classes, testes e repositório no GitHub | `docs/`, `painel/tests.py`, `tests/`, `README.md` | |

## 11. Limitações e próximos passos

- O reconhecimento facial continua simulado. O próximo passo é usar fotos reais com uma biblioteca de reconhecimento facial.
- Os dados são fictícios e os pesos dos alertas são ilustrativos. Precisariam ser calibrados com dados reais.
- O site não tem login para os agentes (só a área de administração). Num sistema real, cada consulta precisaria de usuário e permissão.
- Ler a placa automaticamente por imagem e usar um banco maior que o SQLite.

## 12. Como executar

```bash
pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py carregar_demo
python3 manage.py runserver
```

Depois abrir http://127.0.0.1:8000/. Versão de terminal: `python3 -m fronteira`.
