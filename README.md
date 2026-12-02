# RiskMind — Teste de Percepção de Risco

Experimento educativo simples para refletir sobre a identificação de riscos cotidianos. A análise é feita no backend por um provedor compatível com a API OpenAI Chat Completions. O teste não é uma avaliação psicológica profissional e não fornece diagnósticos.

## Requisitos

- Python 3.10 ou superior
- Uma chave de API e o identificador de um modelo compatível com Chat Completions
- Navegador moderno

## Instalação

No Windows, instale o Python pelo [python.org](https://www.python.org/downloads/) ou pela Microsoft Store. Durante a instalação pelo site, habilite a opção de adicionar Python ao PATH.

Abra um terminal na pasta `backend` e execute:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente, use o Prompt de Comando e execute `.venv\Scripts\activate.bat`.

## Configuração da IA

Copie `backend/.env.example` para `backend/.env` e preencha as credenciais:

```dotenv
AI_API_KEY=sua_chave
AI_MODEL=nome_do_modelo
AI_BASE_URL=https://api.openai.com/v1
```

`AI_BASE_URL` é opcional e permite usar outro provedor compatível com Chat Completions. A chave é lida exclusivamente pelo backend; não a coloque nos arquivos do frontend. Sem chave ou modelo configurado, `/analyze` responde com HTTP 503. Falhas do provedor não geram uma análise fictícia.

## Iniciar e abrir

No terminal, a partir de `backend`, inicie o servidor:

```powershell
uvicorn main:app --reload
```

A API e a documentação interativa ficarão disponíveis em:

- Status: http://127.0.0.1:8000/
- Documentação: http://127.0.0.1:8000/docs

Com o servidor ativo, abra `frontend/index.html` no navegador. A interface chama a API em `http://127.0.0.1:8000`.

## Testar endpoints

No PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/
Invoke-RestMethod http://127.0.0.1:8000/scenarios
```

Para testar `/analyze`, use a documentação `/docs` ou envie um JSON com cinco respostas, cada uma contendo `scenario_id`, `risk_level` e `justification`. Os IDs são `transito`, `ambiente-domestico`, `ambiente-trabalho`, `seguranca-digital` e `ambiente-publico`; os níveis aceitos são `Muito baixo`, `Baixo`, `Alto` e `Muito alto`. O endpoint `/feedback` recebe `{"helpful": true, "comment": "opcional"}`.

## Erros comuns

- **`uvicorn` não encontrado:** confirme que o ambiente virtual está ativado e que as dependências foram instaladas.
- **Erro de configuração da IA (503):** preencha `AI_API_KEY` e `AI_MODEL` em `backend/.env`; reinicie o servidor após alterar o arquivo.
- **Falha do provedor (502):** confira a chave, o nome do modelo, `AI_BASE_URL`, a conexão com a internet e os limites da conta do provedor.
- **A interface não conecta:** mantenha o backend em execução no endereço indicado e abra o HTML em um navegador.
- **Erro de validação (422):** envie exatamente cinco respostas, com IDs únicos válidos, um dos níveis permitidos e justificativas não vazias.
