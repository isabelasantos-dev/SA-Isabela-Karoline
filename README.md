# 🎓 Sistema Escolar — Gestão de Alunos

Aplicação web para **controle de alunos, notas e frequência** de uma escola. Ela substitui planilhas e anotações soltas por um sistema único, com cadastro de alunos, lançamento de notas, cálculo automático de média e situação, e registro de chamada diária — tudo salvo em um banco de dados local (SQLite).

O projeto resolve um problema comum no dia a dia de professores e coordenadores: **acompanhar o desempenho e a presença de cada aluno de forma rápida, organizada e sem erros de cálculo**.

---

## ✨ Funcionalidades Principais

- **Cadastro de alunos** com nome, idade e turma.
- **Bloqueio de duplicidade:** não permite dois alunos com o mesmo nome na mesma turma (a comparação ignora acentos, maiúsculas/minúsculas e espaços extras).
- **Lançamento de notas** com descrição (ex.: "Prova 1") e valor de 0 a 10, aceitando vírgula ou ponto como separador decimal.
- **Cálculo automático da média** (média aritmética) com prévia em tempo real antes de salvar.
- **Situação do aluno:** *Aprovado(a)*, *Abaixo da média mínima* (média mínima = **6,0**) ou *Sem notas*.
- **Registro de frequência diária** (Presente / Falta) com **percentual acumulado** de presença.
- **Proteção contra chamada duplicada:** só é possível registrar uma chamada por aluno em cada data.
- **Consulta de alunos** com **filtro por turma** e painel de estatísticas (total de alunos, aprovados e turmas).
- **Histórico de chamadas** e lista de notas visíveis no cartão de cada aluno.
- **Edição e remoção de notas** (correção de valor) e **remoção de alunos** com janela de confirmação.
- **Exclusão em cascata:** ao remover um aluno, suas notas e frequências são apagadas juntas.
- **Interface responsiva**, com navegação por abas e notificações de sucesso/erro.

---

## 🛠️ Tecnologias Utilizadas

| Camada | Tecnologia |
|---|---|
| Linguagem (back-end) | [Python 3](https://www.python.org/) |
| Framework web | [Flask](https://flask.palletsprojects.com/) |
| Banco de dados | [SQLite](https://www.sqlite.org/) (módulo `sqlite3` da biblioteca padrão) |
| Front-end | HTML5, CSS3 e JavaScript puro (Vanilla JS, com `fetch` para consumir a API) |
| Estilização | [Tailwind CSS](https://tailwindcss.com/) (via CDN) + CSS próprio |
| Tipografia | [Inter](https://fonts.google.com/specimen/Inter) (Google Fonts) |
| Arquitetura | API REST (JSON) + página única (SPA simples com abas) |

---

## 📁 Estrutura de Pastas

> A estrutura abaixo foi deduzida a partir dos caminhos usados no código (`../interface` e `../banco_de_dados`). Ajuste os nomes caso sua organização seja diferente.

```text
projeto/
├── backend/
│   ├── app.py                # Servidor Flask: rotas da API e inicialização do banco
│   └── templates/
│       └── index.html        # Página principal (HTML + JavaScript da aplicação)
├── interface/
│   └── style.css             # Arquivos estáticos (servidos em /interface)
├── banco_de_dados/
│   └── escola.db             # Banco SQLite (criado automaticamente na 1ª execução)
├── requirements.txt          # Dependências Python (opcional, ver abaixo)
└── README.md
```

---

## 📋 Pré-requisitos e Dependências

Antes de começar, você precisa ter instalado:

- **[Python 3.8 ou superior](https://www.python.org/downloads/)**
- **pip** (gerenciador de pacotes do Python, já incluso na maioria das instalações)
- **Git** (opcional, apenas se for clonar o repositório)
- Um navegador moderno (Chrome, Firefox, Edge, Safari)
- **Conexão com a internet** na primeira carga da página, pois o Tailwind CSS e a fonte Inter são carregados por CDN

**Dependência Python:**

- `Flask` — o SQLite já vem embutido no Python, não precisa instalar nada além disso.

---

## 🚀 Instalação e Execução

### 1. Clone ou baixe o projeto

```bash
git clone https://github.com/seu-usuario/seu-repositorio.git
cd seu-repositorio
```

> Se preferir, baixe o `.zip` pelo GitHub, extraia e entre na pasta do projeto.

### 2. (Recomendado) Crie e ative um ambiente virtual

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1
```

### 3. Instale as dependências

```bash
pip install flask
```

Se você criar um `requirements.txt` com o conteúdo `flask`, basta rodar:

```bash
pip install -r requirements.txt
```

### 4. Execute a aplicação

```bash
cd backend
python app.py
```

Na primeira execução, a pasta `banco_de_dados/` e o arquivo `escola.db` são criados automaticamente, junto com as tabelas. Você verá a mensagem:

```text
Banco de dados SQLite inicializado com sucesso!
```

### 5. Acesse no navegador

```text
http://localhost:5000
```

> O servidor escuta em `0.0.0.0:5000`, então outros dispositivos da mesma rede também podem acessar usando o IP da sua máquina (ex.: `http://192.168.0.10:5000`).

---

## 📖 Como Usar

A aplicação possui cinco abas no menu principal:

| Aba | O que faz |
|---|---|
| 📋 **Consultar Alunos** | Lista todos os alunos com média, situação, frequência, notas e histórico de chamada. Use o campo **Filtrar por Turma** (ex.: `8º Ano A`) ou clique em **Listar Todos**. |
| 👤 **Cadastrar Aluno** | Informe nome, idade e turma e salve. Cadastros duplicados (mesmo nome na mesma turma) são recusados. |
| 📝 **Adicionar Nota** | Escolha o aluno, informe a descrição (ex.: `Prova 1`) e o valor (0 a 10). Uma prévia mostra como ficará a média. |
| 📅 **Frequência** | Escolha o aluno, a data da aula e marque **Presente (P)** ou **Falta (F)**. A frequência acumulada é exibida antes de salvar. |
| ⚙️ **Editar / Remover** | Selecione um aluno para **corrigir** ou **remover** notas, ou **remover o aluno** (apaga também suas notas e frequências). |

### Exemplo de fluxo

1. Em **Cadastrar Aluno**, cadastre *Maria Silva, 14 anos, 8º Ano A*.
2. Em **Adicionar Nota**, lance `Prova 1` com valor `7,5` e `Trabalho` com valor `5,0`.
3. Em **Frequência**, registre presença na data de hoje.
4. Em **Consultar Alunos**, veja a média **6,25** (*Aprovado(a)*) e a frequência **1/1 aulas (100.0%)**.

---

## 🔌 Documentação da API

Todas as rotas retornam JSON. Erros de validação retornam status `400` com o campo `erro`.

| Método | Rota | Descrição | Corpo (JSON) |
|---|---|---|---|
| `GET` | `/` | Página principal | — |
| `GET` | `/api/alunos` | Lista alunos com notas e frequência | — |
| `POST` | `/api/alunos` | Cadastra um aluno | `{ "nome": "Maria Silva", "idade": 14, "turma": "8º Ano A" }` |
| `DELETE` | `/api/alunos/<id>` | Remove o aluno (e notas/frequências) | — |
| `POST` | `/api/alunos/<id>/notas` | Adiciona uma nota | `{ "descricao": "Prova 1", "valor": 7.5 }` |
| `PUT` | `/api/notas/<id>` | Corrige o valor de uma nota | `{ "valor": 8.0 }` |
| `DELETE` | `/api/notas/<id>` | Remove uma nota | — |
| `POST` | `/api/alunos/<id>/frequencia` | Registra chamada | `{ "data": "2026-12-03", "situacao": "P" }` (`P` = presente, `F` = falta) |

**Exemplo com `curl`:**

```bash
curl -X POST http://localhost:5000/api/alunos \
  -H "Content-Type: application/json" \
  -d '{"nome": "Maria Silva", "idade": 14, "turma": "8º Ano A"}'
```

---

## 🗄️ Modelo de Dados

```text
alunos (id, nome, idade, turma)
   │
   ├── notas       (id, aluno_id → alunos.id, descricao, valor)
   └── frequencia  (id, aluno_id → alunos.id, data, situacao)
```

As chaves estrangeiras usam `ON DELETE CASCADE`, então remover um aluno remove automaticamente seus registros relacionados.

---

## ⚙️ Configurações

Algumas constantes podem ser ajustadas diretamente no código:

| Configuração | Onde | Padrão |
|---|---|---|
| Média mínima para aprovação | `MEDIA_MINIMA` em `app.py` **e** em `index.html` | `6.0` |
| Porta do servidor | `app.run(..., port=5000)` em `app.py` | `5000` |
| Caminho do banco de dados | `DB_PATH` em `app.py` | `../banco_de_dados/escola.db` |

> ⚠️ Se alterar a média mínima, lembre-se de atualizar o valor nos dois arquivos para manter o comportamento consistente.

---

## 📄 Licença

Defina aqui a licença do projeto (por exemplo, [MIT](https://opensource.org/licenses/MIT)).
