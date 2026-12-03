# Requirement Validator

Ferramenta de linha de comando para avaliar a qualidade de requisitos de software com o auxílio de um modelo de linguagem (Google Gemini). O sistema verifica se um requisito atende a seis critérios de qualidade, apresenta justificativas para os critérios não atendidos e, quando necessário, sugere uma reescrita em formato de história de usuário com critérios de aceitação em Gherkin.

## Funcionalidades

- Analisa requisitos informados diretamente no terminal ou lidos de um arquivo `.txt`.
- Avalia seis critérios:
  1. **Ator definido:** identifica quem executa a ação.
  2. **Ação específica:** verifica se a operação descrita é clara e única.
  3. **Objeto/dado definido:** verifica se a entidade e seus dados estão suficientemente especificados.
  4. **Atomicidade:** verifica se o requisito descreve uma única funcionalidade.
  5. **Restrições de negócio explícitas:** verifica se regras de acesso, prazo e escopo estão declaradas.
  6. **Testabilidade:** verifica se é possível derivar critérios de aceitação objetivos.
- Exibe o resultado como **COMPLETO** ou **INCOMPLETO**, com justificativas por critério.
- Apresenta perguntas em aberto para esclarecer informações ausentes.
- Pode sugerir uma reescrita em formato de User Story e critérios de aceitação Gherkin.
- Valida a estrutura da resposta da IA usando modelos do Pydantic.

## Tecnologias

- Python 3.10 ou superior
- Google Gemini, por meio do pacote `google-genai`
- Pydantic
- Rich
- python-dotenv
- Tenacity
- pytest

## Como funciona

O fluxo principal da aplicação é:

1. O usuário fornece um requisito pelo terminal ou por um arquivo de texto.
2. O cliente envia o requisito ao Google Gemini junto com o prompt de sistema.
3. O modelo retorna uma resposta estruturada em JSON.
4. O parser converte e valida o JSON usando os modelos Pydantic. Também verifica se os seis critérios esperados estão presentes e se o campo `completo` é coerente com os resultados.
5. O formatador apresenta a análise no terminal.

O prompt utilizado por padrão está em `src/validator/prompts/system_prompt.md`. É possível selecionar outro arquivo de prompt por meio da variável `PROMPT_FILE`.

## Pré-requisitos

Antes de executar, tenha instalado:

- Python 3.10 ou superior;
- pip;
- uma chave de API do Google Gemini.

A chave pode ser obtida no [Google AI Studio](https://aistudio.google.com/apikey).

## Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/JoaoPedroNevesAI/requirement-validator.git
cd requirement-validator
```

### 2. Crie e ative um ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (Prompt de Comando):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux ou macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instale as dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e . --no-deps
```

O último comando instala o projeto em modo editável e disponibiliza o comando `validador`. O uso de `--no-deps` evita instalar dependências declaradas atualmente no `pyproject.toml` que não correspondem integralmente às importações utilizadas pelo código. As dependências efetivamente utilizadas pela aplicação estão listadas em `requirements.txt`.

### 4. Configure as variáveis de ambiente

Crie um arquivo chamado `.env` na raiz do projeto, usando `.env.example` como referência:

```env
GOOGLE_API_KEY=sua_chave_do_google_gemini
MODEL_NAME=gemini-2.5-flash
```

- `GOOGLE_API_KEY`: chave de API do Google Gemini. É obrigatória.
- `MODEL_NAME`: identificador do modelo Gemini utilizado. Se omitida, a aplicação usa `gemini-2.5-flash`.
- `PROMPT_FILE`: nome do arquivo de prompt dentro de `src/validator/prompts/`. Se omitida, usa `system_prompt.md`.

Não compartilhe nem envie seu arquivo `.env` ao GitHub. O repositório inclui um `.gitignore` para arquivos locais e ambientes virtuais; mantenha suas credenciais fora do controle de versão.

## Como executar

Com o ambiente virtual ativado e o arquivo `.env` configurado, há três formas de fornecer o requisito.

### 1. Informar o requisito diretamente

```bash
validador "O sistema deve permitir que o aluno consulte suas notas."
```

Também é possível executar pelo módulo Python:

```bash
python -m validator "O sistema deve permitir que o aluno consulte suas notas."
```

### 2. Informar um arquivo de texto

Crie um arquivo, por exemplo `requisito.txt`, contendo o requisito e execute:

```bash
validador --arquivo requisito.txt
```

Ou, usando a opção curta:

```bash
validador -f requisito.txt
```

### 3. Digitar o requisito no terminal

Execute o comando sem argumentos:

```bash
validador
```

A aplicação solicitará que o requisito seja informado.

## Exemplo de resultado

A saída apresenta uma classificação geral, o resultado de cada critério e, quando aplicável, perguntas em aberto e uma sugestão de reescrita.

De forma ilustrativa:

```text
INCOMPLETO

✕ ator_definido — O ator responsável pela ação não está especificado.
✓ acao_especifica — A operação descrita está clara.
✕ objeto_definido — Não foram definidos os dados necessários.

Perguntas em aberto:
  • Qual perfil de usuário poderá executar a operação?

Sugestão de reescrita
Como [ator], eu quero [ação] para [benefício].
Dado que..., Quando..., Então...
```

O conteúdo exato depende do requisito analisado e da resposta gerada pelo modelo.

## Testes

Os testes automatizados estão no diretório `tests/`. Para executá-los:

```bash
pytest
```

Para executar somente os testes do parser:

```bash
pytest tests/test_parser.py -v
```

Os testes existentes verificam a leitura de uma resposta válida, a rejeição de JSON inválido e a identificação de respostas incoerentes com o schema.

## Estrutura do projeto

```text
requirement-validator/
├── dados/                         # Bases de requisitos e arquivos de avaliação
├── resultados/                    # Resultados de execuções e experimentos
├── scripts/                       # Scripts auxiliares de análise e avaliação
├── src/
│   └── validator/
│       ├── prompts/               # Prompts de sistema utilizados pelo modelo
│       ├── __main__.py             # Execução como módulo Python
│       ├── cli.py                  # Interface de linha de comando
│       ├── client.py               # Integração com a API Gemini
│       ├── config.py               # Configurações e carregamento do prompt
│       ├── formatter.py            # Exibição dos resultados no terminal
│       ├── parser.py               # Conversão e validação da resposta JSON
│       └── schema.py               # Modelos e regras de validação Pydantic
├── tests/
│   ├── fixtures/                   # Dados auxiliares dos testes
│   └── test_parser.py              # Testes do parser
├── .env.example                    # Modelo de configuração das variáveis
├── .gitignore
├── pyproject.toml                  # Metadados e configuração de empacotamento
└── requirements.txt                # Dependências da aplicação e dos testes
```

### Scripts auxiliares

O diretório `scripts/` reúne rotinas utilizadas no processo de experimentação e análise, incluindo:

- execução de avaliações em lote de requisitos;
- comparação entre versões de prompts;
- análise de critérios e desacordos;
- conferência e resumo de conjuntos de teste;
- exportação de requisitos para avaliação;
- diagnóstico do ambiente e dos prompts.

Esses scripts são auxiliares ao fluxo principal de linha de comando. Alguns dependem dos arquivos CSV existentes em `dados/` e dos resultados presentes em `resultados/`; execute-os a partir da raiz do repositório para que os caminhos relativos sejam resolvidos corretamente.

## Prompts

Os arquivos de prompt estão em `src/validator/prompts/`:

- `system_prompt.md`: prompt utilizado por padrão;
- `system_prompt_v1.md`: versão identificada como v1;
- `system_prompt_v2.md`: versão identificada como v2.

Para selecionar outro prompt sem alterar o código, defina `PROMPT_FILE` no ambiente ou no arquivo `.env`. Exemplo:

```env
PROMPT_FILE=system_prompt_v2.md
```

O valor deve ser apenas o nome do arquivo localizado no diretório de prompts.

## Observações

- A aplicação depende de conexão com a internet e de uma chave válida da API Gemini para realizar análises.
- O modelo utilizado pode ser alterado pela variável `MODEL_NAME`.
- As respostas são geradas por IA; portanto, devem ser revisadas por uma pessoa responsável pela especificação dos requisitos.
- A instalação documentada utiliza `requirements.txt` como referência para as dependências efetivamente importadas pelo código. O `pyproject.toml` também contém metadados e a configuração do comando de terminal; suas dependências declaradas devem ser alinhadas em uma atualização futura.

## Licença

Nenhuma licença foi identificada no repositório até o momento. Consulte o responsável pelo projeto antes de reutilizar ou distribuir o código.
