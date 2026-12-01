# Customer Support Agent — OpenAI Agents SDK

Esta implementação atende à tarefa de criar um `Agent`, uma `@function_tool` que chama o endpoint existente `POST /classify` e uma demonstração de conversa com três turnos usando `Runner.run`.

## Arquivos

- `agent.py`: define a função `classify_customer_intent` e o `support_agent`.
- `demo_agent.py`: executa três turnos, mantém o histórico e salva a transcrição real em `conversation_demo.txt`.

## 1. Variáveis de ambiente

Linux/macOS (bash ou zsh):

```bash
export OPENAI_API_KEY="sua-chave-da-openai"
export CLASSIFY_API_URL="http://127.0.0.1:8000/classify"
export CLASSIFY_API_TOKEN="seu-jwt"
```

- `OPENAI_API_KEY`: chave para o modelo utilizado pelo Agents SDK.
- `CLASSIFY_API_URL`: endereço completo do endpoint. O padrão é `http://127.0.0.1:8000/classify`.
- `CLASSIFY_API_TOKEN`: JWT válido para autenticar na API. A rota fornecida usa `RoleChecker` e permite usuários com perfil `admin` ou `default`.

## 2. Inicie a API

```bash
uvicorn main:app --reload --port 8000
```

## 3. Execute a demonstração

Em outro terminal, entre no diretório `fastapi/` e execute:

```bash
python demo_agent.py
```

A saída é exibida no terminal e a transcrição, incluindo chamadas e retornos reais da ferramenta, é salva em `conversation_demo.txt`.

## 4. Contrato usado para `/classify`

A implementação segue exatamente o contrato fornecido:

- Método: `POST`
- Endpoint: `/classify`
- Cabeçalho: `Authorization: Bearer <JWT>`
- Corpo: `{"text": "..."}`
- Restrição: texto entre 1 e 2000 caracteres
- Resposta: `intent`, `probability` e `probabilities`

A função verifica o tamanho do texto, envia o JWT, trata erros HTTP comuns (401, 403, 422 e 429) e retorna a resposta JSON da API ao agente.

## 6. Limitação do classificador

O próprio endpoint documenta que o classificador atual tem desempenho próximo ao acaso (acurácia em torno de 20% e ROC AUC em torno de 0,5) e que `probability` não deve ser interpretada como confiança real. Por isso, as instruções do agente exigem que ele apresente a intenção como uma previsão experimental sujeita a validação humana, sem tratar os valores numéricos como confiança.
