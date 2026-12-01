# TP4 - Projeto de Bloco: Análise e Segurança de Agentes de IA

## Objetivo
TP4 do Projeto de Bloco de Análise e Segurança de Agentes de IA, continuação do 
[TP3](https://github.com/analise-seguranca-agentes-ia/ana_victor_yohann_PB_TP3). 
Este TP dá inteligência real ao sistema e inicia o pentest adversarial, nas seguintes frentes:

- **Classificador de intenções** treino do classificador com `scikit-learn` (`CountVectorizer` + Regressão Logística), avaliado com matriz de confusão, precisão, recall e F1 por classe, ROC-AUC e comparação com a linha de base, além da busca de hiperparâmetros com `GridSearchCV`;
- **API e agente** exposição do classificador no endpoint `POST /classify` autenticado por JWT, com o modelo serializado em `joblib`, e um agente autônomo (OpenAI Agents SDK) que consome esse endpoint como ferramenta (`@function_tool`);
- **Automação e CI/CD** suíte de testes com `pytest` e `TestClient` do FastAPI e pipeline do GitHub Actions executando os testes a cada push e pull request;
- **Segurança adversarial** auditoria passiva com OWASP ZAP e o pentest adversarial parcial contra a API de outro grupo (JWT attacks, reconhecimento ativo e autorização quebrada), documentado em `pentest/`.

O objetivo é transformar a API em um sistema com inteligência real e, ao mesmo tempo, exercitar a segurança ofensiva atacando a API de um grupo adversário e documentando cada teste com evidências.

## Equipe
- Ana Beatriz Rangel Mattos
- Victor Henrique Watanabe
- Yohann Matheus Gusso Guedes

## Dataset
**Customer Support Ticket Dataset**, disponível no Kaggle:
https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset/data

O arquivo já está versionado neste repositório em `data/customer_support_tickets.csv`.
A fonte, as principais características, o dicionário de dados (significado de 
cada coluna) e o motivo da escolha do dataset estão documentados no início do 
notebook [eda/eda_tp3.ipynb](eda/eda_tp3.ipynb).

## Estrutura de pastas
```
ana_victor_yohann_PB_TP4/
├── .github/
│   └── workflows/
│       └── pytest.yml           # CI: executa a suíte de testes a cada push e pull request
├── data/                        # dataset original
│   └── customer_support_tickets.csv
├── eda/
│   ├── eda_tp3.ipynb            # EDA completo (TP1 a TP4), regressão linear, pergunta de classificação e classificador de intenções
│   └── requirements.txt
├── fastapi/
│   ├── main.py                  # ponto de entrada + metadados do Swagger + middlewares (headers, CORS, SlowAPI)
│   ├── database.py              # engine e sessão SQLModel
│   ├── sqlite_database.py       # criação e população inicial do banco (sqlite3)
│   ├── database.db              # banco SQLite com usuários e predictions de exemplo
│   ├── limiter.py               # instância do rate limiter (SlowAPI)
│   ├── classifier.py            # carrega o modelo treinado uma única vez e faz a classificação
│   ├── agent.py                 # agente OpenAI Agents SDK + @function_tool que chama POST /classify
│   ├── demo_agent.py            # executa o agente com Runner.run e grava a conversa de 3 turnos
│   ├── AGENT_README.md          # como configurar e rodar o agente (env vars e contrato do /classify)
│   ├── conversation_demo.txt    # transcrição da conversa de demonstração (3 turnos)
│   ├── modelo/
│   │   └── classificador_intencoes.joblib  # pipeline CountVectorizer + regressão logística (seção 4 do notebook)
│   ├── requirements.txt
│   ├── models/                  # tabelas SQLModel e modelos Pydantic (extra='forbid')
│   ├── routes/                  # endpoints (auth, classify, docs, health, prediction, user) e respostas documentadas
│   └── security/                # JWT + OAuth2PasswordBearer e RBAC
├── tests/
│   ├── conftest.py              # banco temporário e fixtures de autenticação
│   ├── test_security.py         # testes dos controles de segurança
│   └── test_classify.py         # testes do POST /classify
├── zap/
│   ├── zap_plan.yaml            # plano de automação do scan passivo
│   ├── zap_report_tp3.html      # relatório da auditoria final do TP3 (+ .json)
│   ├── scan_passivo_zap_tp3.md  # documentação da auditoria final do TP3
│   ├── zap_report_inicial.html  # histórico do TP2: scan antes das correções (+ .json)
│   ├── zap_report.html          # histórico do TP2: scan após as correções (+ .json)
│   └── scan_passivo_zap.md      # histórico do TP2: análise dos findings Medium
├── others/
│   ├── dfd.png                  # DFD com trust boundaries e tríade CIA
│   ├── dfd-cia.md               # descrição do DFD e análise CIA
│   └── planejamento.md          # algoritmo candidato, CountVectorizer e URL pública da API
├── pentest/                     # PDF com a documentação dos testes de segurança e arquivos gerados nos testes
└── README.md
```

## Pré-requisitos
- Python 3.12 ou superior (versão usada no CI; algumas dependências fixadas em `fastapi/requirements.txt` não instalam em versões anteriores)
- `pip`
- [Docker](https://www.docker.com/) (apenas para reproduzir o scan do OWASP ZAP)

Opcionalmente, crie um ambiente virtual antes de instalar as dependências:

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Linux/macOS
```

## EDA - Instruções

### Dependências

Para instalar as dependências do notebook, execute:

```bash
cd eda
pip install -r requirements.txt
```

### Pacotes Utilizados

- pandas: Leitura e manipulação do dataset;
- numpy: Operações numéricas;
- matplotlib: Geração dos gráficos;
- seaborn: Visualizações estatísticas;
- scipy: Testes de hipótese (t-test / Mann-Whitney);
- scikit-learn: Regressão linear, validação cruzada e teste preliminar de classificação;
- jupyter: Execução do notebook.

### Etapas do EDA

O notebook começa pela documentação do dataset (fonte, características, 
dicionário de dados e motivo da escolha) e segue as etapas do enunciado:

1. Compreensão do problema e do dataset
2. Inspeção inicial
3. Verificação da qualidade dos dados
4. Limpeza e preparação dos dados
5. Análise univariada
6. Análise multivariada, incluindo as hipóteses e os testes formais 
   (Mann-Whitney / t-test de Welch)
7. Identificação de outliers e anomalias
8. Documentação do EDA e conclusões
9. Regressão linear (seção 2), com R², RMSE, validação cruzada, residual plot, 
   QQ plot e a justificativa de por que a regressão não representa o problema
10. Pergunta de classificação (seção 3), com a distribuição das classes do 
    `Ticket Type` e um teste preliminar de separabilidade do texto
11. Classificador de intenções (seção 4), com o pipeline `CountVectorizer` e 
    regressão logística, comparação com a linha de base, matriz de confusão, 
    precisão, recall e F1 por classe, curva ROC com AUC e persistência do modelo 
    em `fastapi/modelo/classificador_intencoes.joblib`. Ao executar a seção 4, 
    o notebook gera o arquivo do modelo usado pela API

O notebook já está versionado com as saídas, então dá para ler os resultados 
sem executá-lo.


### Execução

Inicie o Jupyter com:

```bash
cd eda
jupyter notebook eda_tp3.ipynb
```

Ou, se preferir, abra o arquivo `eda/eda_tp3.ipynb` diretamente no VS Code (com as 
extensões *Python* e *Jupyter* instaladas) e execute as células por lá.

Em ambos os casos o notebook roda a partir do diretório `eda/`, o que é 
necessário porque ele lê o dataset pelo caminho relativo 
`../data/customer_support_tickets.csv`.

## FastAPI - Instruções

### Dependências

Para instalar as dependências necessárias, execute:

```bash
cd fastapi
pip install -r requirements.txt
```

### Pacotes Utilizados

- fastapi[standard]: Framework web;
- uvicorn: Servidor para execução da API;
- pydantic: Validação e tipagem de dados;
- sqlmodel: ORM para modelos e consultas ao banco SQLite;
- pyjwt: Geração e verificação de tokens;
- pwdlib[argon2]: Hashing de senhas;
- slowapi: Rate limiting;
- email-validator: Validação de e-mails nos modelos.

### Banco de dados (SQLite)

O banco `fastapi/database.db` possui duas tabelas:

| Tabela | Descrição |
|---|---|
| `user` | Usuários da API (id, username, roles, e-mail, nome e hash da senha) |
| `prediction` | Predições de intenção, cada uma com um `owner_id` (FK para `user.user_id`) que identifica seu proprietário |

A criação e a população inicial são feitas pelo script 
[fastapi/sqlite_database.py](fastapi/sqlite_database.py), utilizando `sqlite3`. 
O seed cria dois usuários (`johndoe` e `janedoe`) e uma prediction para cada um, 
o que permite demonstrar o controle de acesso por ownership.

O banco é criado e populado **automaticamente** ao iniciar a API, pois o 
`database.py` chama `init_and_seed_db()` na inicialização. O caminho do banco é 
resolvido a partir da pasta do código, então ele sempre é criado em 
`fastapi/database.db`, independentemente do diretório de onde a API ou os testes 
são executados. Para criá-lo manualmente, execute:

```bash
cd fastapi
python -c "from sqlite_database import init_and_seed_db; init_and_seed_db()"
```

O seed só insere dados se a tabela `user` estiver vazia, então executar o script 
mais de uma vez não duplica registros. Para recriar o banco do zero, apague o 
arquivo `fastapi/database.db` e execute o comando acima novamente.

O `sqlite3` é usado apenas na criação/população inicial. Todas as consultas 
realizadas pela API utilizam **SQLModel**, sem SQL raw.

### Execução

A partir do diretório `fastapi/`, inicie o servidor com um dos dois comandos:

```bash
python main.py
```

ou

```bash
uvicorn main:app --reload
```

Também é possível iniciar a partir da raiz do projeto:

```bash
python fastapi/main.py
```

ou

```bash
uvicorn main:app --app-dir fastapi --reload
```

A pasta da aplicação se chama `fastapi`, o mesmo nome da biblioteca, então ela 
não pode virar um pacote Python (um `fastapi/__init__.py` esconderia o framework). 
Por isso o `main.py` adiciona a própria pasta ao `sys.path`, o que faz os imports 
internos funcionarem independentemente do diretório de onde a API é executada.

No Linux/macOS, use `python3` caso `python` não esteja disponível.

- **API URL:** `http://127.0.0.1:8000`
- **Documentação Swagger:** `http://127.0.0.1:8000/docs`

O Swagger descreve cada rota (resumo, descrição, parâmetros, exemplos e todas as 
respostas de erro possíveis) e explica como obter e usar o token JWT.

### Rotas

| Método | Rota | Protegida | Descrição |
|---|---|---|---|
| `GET` | `/health` | Não | Verifica se a API está ativa |
| `POST` | `/auth/token` | Não | Autentica o usuário (form-urlencoded) e retorna o token JWT. Limitada a **10 requisições/minuto** por cliente |
| `POST` | `/auth/register` | Não | Cadastra um novo usuário com `{"username", "password"}` |
| `GET` | `/users` | Sim (admin) | Lista os usuários cadastrados |
| `POST` | `/predictions/predict` | Sim (Bearer) | Recebe `{"text": "..."}`, salva a prediction com o usuário autenticado como proprietário e retorna `201` |
| `GET` | `/predictions` | Sim (Bearer) | Lista apenas as predictions do usuário autenticado |
| `POST` | `/classify` | Sim (Bearer) | Recebe `{"text": "..."}` (entre 1 e 2000 caracteres), passa o texto pelo classificador treinado e retorna `intent`, `probability` e `probabilities` (uma por classe). Limitada a **30 requisições/minuto** por cliente |
| `GET` | `/predictions/{id}` | Sim (Bearer) | Retorna a prediction pelo ID somente se ela pertencer ao usuário autenticado (`403` caso pertença a outro usuário, `404` caso não exista) |

Nas rotas protegidas, o token só é aceito se tiver assinatura válida, as claims 
`sub` e `exp` e se o `sub` corresponder a um usuário cadastrado no banco. Depois 
disso, o RBAC confere se a role do usuário tem permissão para a rota.

### Controles de segurança

| Controle | Implementação |
|---|---|
| Autenticação | JWT HS256 com expiração de 30 minutos e senhas em hash Argon2 ([security/auth.py](fastapi/security/auth.py)) |
| Autorização | RBAC por role ([security/rbac.py](fastapi/security/rbac.py)) e controle por ownership contra BOLA ([routes/prediction.py](fastapi/routes/prediction.py)) |
| Validação de entrada | Modelos Pydantic com `extra='forbid'` ([models/](fastapi/models/)) |
| Banco de dados | Consultas com SQLModel, sem SQL raw |
| Headers HTTP | HSTS, X-Frame-Options, X-Content-Type-Options e Content-Security-Policy via middleware ([main.py](fastapi/main.py)) |
| CORS | Allowlist explícita de origens: `http://localhost:3000` e `http://localhost:8080` ([main.py](fastapi/main.py)) |
| Rate limiting | SlowAPI com 10 requisições/minuto por cliente em `/auth/token` ([routes/auth.py](fastapi/routes/auth.py)) e 30 requisições/minuto em `/classify` ([routes/classify.py](fastapi/routes/classify.py)) |
| Entrada do modelo | Texto do `/classify` limitado a 2000 caracteres, contra negação de serviço por textos enormes ([models/classify.py](fastapi/models/classify.py)) |
| Documentação | Swagger servido com versão fixa, SRI e sem script inline, compatível com o CSP ([routes/docs.py](fastapi/routes/docs.py)) |

#### Autenticação

Para testar as rotas protegidas, autentique-se via `/auth/token` ou use o botão `Authorize` no Swagger com um dos seguintes usuários:

##### Usuário admin:

Username: `johndoe`
Password: `johndoe123`

##### Usuário normal

Username: `janedoe`
Password: `janedoe123`

## Testes - Instruções

### Dependências

O `pytest` já está incluído no `fastapi/requirements.txt`. Caso ainda não tenha 
instalado as dependências da API, execute:

```bash
cd fastapi
pip install -r requirements.txt
```

### Execução

A partir da **raiz do projeto**, execute:

```bash
python -m pytest tests -v
```

O arquivo [tests/conftest.py](tests/conftest.py) adiciona o diretório `fastapi/` 
ao `sys.path` e direciona a aplicação para um **banco temporário**, criado e 
populado com o mesmo seed (`johndoe` e `janedoe`) a cada execução e removido ao 
final. Assim, os testes sempre partem do mesmo estado e não alteram o 
`fastapi/database.db` versionado.

Os tokens JWT são gerados uma única vez por execução, para não consumir o 
limite de 10 requisições/minuto do `/auth/token`.

### Cenários cobertos

Os testes estão em [tests/test_security.py](tests/test_security.py):

| Teste | Cenário | Resultado esperado |
|---|---|---|
| `test_access_without_token` | Acesso a `GET /predictions` sem token JWT | `401 Unauthorized` |
| `test_reject_token_for_unknown_user` | Token com assinatura válida, mas com `sub` de um usuário que não existe no banco | `401 Unauthorized` |
| `test_reject_token_without_exp` | Token de um usuário válido, mas sem a claim `exp` | `401 Unauthorized` |
| `test_access_other_user_resource_bola` | `johndoe` cria uma prediction e `janedoe` tenta acessá-la pelo ID (BOLA) | `403 Forbidden` |
| `test_reject_extra_fields_in_request_body` | Envio do campo extra `role` no body de `POST /predictions/predict` | `422 Unprocessable Entity` com erro do tipo `extra_forbidden` no campo `role` |
| `test_rate_limit_on_auth_token` | 11 tentativas de login com senha errada em sequência (simulação de brute force) | `401` nas 10 primeiras e `429 Too Many Requests` na 11ª |

Os testes do endpoint de classificação, adicionados no TP4, estão em [tests/test_classify.py](tests/test_classify.py).

| Teste | Cenário | Resultado esperado |
|---|---|---|
| `test_classify_without_token` | `POST /classify` sem token JWT | `401 Unauthorized` |
| `test_classify_with_invalid_token` | `POST /classify` com um token malformado | `401 Unauthorized` |
| `test_classify_returns_intent_and_probability` | Texto válido enviado pelo usuário normal e pelo admin | `200 OK`, com `intent` entre as cinco classes do modelo, `probability` entre 0 e 1 e igual à maior das `probabilities`, que somam 1 |
| `test_classify_rejects_extra_fields` | Envio do campo extra `intent` no body | `422 Unprocessable Entity` com erro do tipo `extra_forbidden` |
| `test_classify_rejects_invalid_text` | Texto vazio, só com espaços ou com mais de 2000 caracteres | `422 Unprocessable Entity` |
| `test_classify_rate_limit` | 31 chamadas seguidas ao `/classify` | `200` nas 30 primeiras e `429 Too Many Requests` na 31ª |

## Integração contínua (GitHub Actions)

O workflow [.github/workflows/pytest.yml](.github/workflows/pytest.yml) executa a 
suíte de testes a cada `push` e `pull request` para a branch `main`. Ele faz o 
checkout do repositório, configura o Python 3.12, instala as dependências de 
`fastapi/requirements.txt` e roda `pytest tests -v`. Se algum teste falhar, a 
execução é marcada como falha na aba **Actions** do GitHub.

## OWASP ZAP - Auditoria final (TP3)

A API foi auditada com um scan **passivo** do OWASP ZAP 2.17.0, executado via 
Docker com o plano de automação [zap/zap_plan.yaml](zap/zap_plan.yaml). O plano 
importa o `/openapi.json`, requisita a página `/docs` e as rotas protegidas 
(incluindo `/users`, exclusiva de admin) e exporta os relatórios, sem nenhum job 
de scan ativo.

Para reproduzir (Git Bash, a partir da raiz do projeto), suba a API aceitando 
conexões do container:

```bash
uvicorn main:app --app-dir fastapi --host 0.0.0.0 --port 8000
```

Em outro terminal, gere um token e execute o ZAP. O token é enviado em todas as 
requisições, para que o ZAP também analise as respostas das rotas protegidas. A 
variável `MSYS_NO_PATHCONV=1` impede que o Git Bash converta o caminho do plano 
para um caminho do Windows:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/token -d "username=janedoe&password=janedoe123" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

MSYS_NO_PATHCONV=1 docker run --rm \
  -e ZAP_AUTH_HEADER_VALUE="Bearer $TOKEN" \
  -e ZAP_AUTH_HEADER_SITE="host.docker.internal" \
  -v "$(pwd -W)/zap:/zap/wrk:rw" \
  ghcr.io/zaproxy/zaproxy:stable zap.sh -cmd -autorun /zap/wrk/zap_plan.yaml
```

Os relatórios são gerados em `zap/zap_report_tp3.html` e `zap/zap_report_tp3.json`. 
O scan cria registros de exemplo no banco, então pare a API e restaure-o depois com 
`git restore fastapi/database.db`.

**A auditoria final não tem nenhum finding Medium ou High**, apenas dois findings 
Informational. Os dois findings Medium encontrados no TP2 (CSP ausente e SRI 
ausente no Swagger) continuam corrigidos, e os trechos do código onde foram 
corrigidos estão marcados com comentários `Correção ZAP`. A documentação completa 
(finding, severidade, risco, correção, onde está no código e evidência) está em 
[zap/scan_passivo_zap_tp3.md](zap/scan_passivo_zap_tp3.md). Os relatórios e a 
análise do TP2 foram mantidos na pasta `zap/` como histórico.

## Planejamento e URL pública

O arquivo [others/planejamento.md](others/planejamento.md) registra o planejamento 
da fase preditiva. Ele define a regressão logística como algoritmo candidato, 
justifica a representação do texto com `CountVectorizer`, documenta o risco 
encontrado no teste preliminar (o texto da descrição não separou as classes) e 
informa a URL pública da API, gerada com Cloudflare Tunnel, que é o alvo 
autorizado para o pentest dos TP4 e TP5.

## Agente autônomo (OpenAI Agents SDK)

O agente de atendimento ao cliente está em [fastapi/agent.py](fastapi/agent.py): um `Agent`
(OpenAI Agents SDK) com system prompt de atendimento e uma ferramenta `@function_tool`
(`classify_customer_intent`) que chama o endpoint `POST /classify` da API com o texto do cliente.
O script [fastapi/demo_agent.py](fastapi/demo_agent.py) executa o ciclo do agente com `Runner.run`,
mantendo o histórico entre as mensagens, e grava a conversa de demonstração (3 turnos) em
[fastapi/conversation_demo.txt](fastapi/conversation_demo.txt).

As variáveis de ambiente necessárias (`OPENAI_API_KEY`, `CLASSIFY_API_URL`, `CLASSIFY_API_TOKEN`)
e as instruções de execução estão em [fastapi/AGENT_README.md](fastapi/AGENT_README.md). O agente
trata o resultado do classificador como uma previsão experimental (desempenho próximo ao acaso) que
precisa de validação humana, e nunca solicita senhas, códigos ou número de cartão.

## Pentest adversarial

A pasta [pentest/](pentest/) reúne a documentação e as evidências do pentest adversarial parcial
(TP4), em que a API deste grupo ataca a API pública de outro grupo. Cobre JWT attacks (com
`jwt_tool`: None Attack, Algorithm Confusion e crack de segredo HS256), reconhecimento ativo
(Kiterunner, Nmap e Gobuster) e autorização quebrada/fuzzing (BOLA, BFLA, IDOR com Burp Intruder e
fuzzing de parâmetros). Cada teste é documentado com identificação, alvo, execução, resposta,
evidência e conclusão. O resultado final é consolidado no PDF `Nome1_Nome2_Nome3_PENTEST.pdf`, que
identifica o grupo adversário e a URL testada.

## DFD e Tríade CIA

O DFD da API do TP2, com entradas, saídas, trust boundaries e a classificação 
CIA de cada componente indicada no próprio diagrama, está em 
[others/dfd.png](others/dfd.png).

A descrição dos componentes, dos fluxos, das trust boundaries, a justificativa 
da classificação CIA, as fragilidades e os controles implementados estão em 
[others/dfd-cia.md](others/dfd-cia.md).