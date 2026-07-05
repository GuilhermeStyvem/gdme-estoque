# 📦 GDEM Stock — Sistema de Gerenciamento de Estoque

Sistema web para controle de estoque, produtos, clientes e pedidos. API REST em **Python + FastAPI** conectada a um banco **SQL Server**, com front-end em **JavaScript puro (SPA)**.

## 📁 Estrutura do Projeto

```
gdme-estoque/
├── backend.py     # API FastAPI: rotas, conexão com o banco e regras de negócio
├── index.html     # Estrutura da SPA (login + dashboard)
├── app.js         # Lógica do front-end (chamadas à API, navegação, modais)
├── data.js        # Dados auxiliares usados pela interface
├── style.css      # Estilização (tema claro/escuro)
├── logo.png       # Logo do sistema
└── requirements.txt
```

## ⚙️ Como rodar o projeto

### Pré-requisitos
- Python 3.10+
- SQL Server (local) com o **ODBC Driver 17 for SQL Server** instalado
- Um banco chamado `GDME_STOCK` já criado, com as tabelas do sistema

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/GuilhermeStyvem/gdme-estoque.git
cd gdme-estoque

# 2. Crie e ative um ambiente virtual
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Crie um arquivo .env na raiz com a senha do banco
echo "DB_PASSWORD=sua_senha_aqui" > .env

# 5. Rode a API
uvicorn backend:app --reload
```

A API sobe em `http://127.0.0.1:8000` — os docs interativos (Swagger) ficam em `http://127.0.0.1:8000/docs`.

Depois, é só abrir o `index.html` no navegador: o front-end já consome a API rodando localmente.

## 🗄️ Banco de Dados

O sistema usa 6 tabelas principais no SQL Server:

```
usuario                → login e controle de acesso (cargo/tipo_usuario)
produto                → catálogo, preço, categoria e quantidade em estoque
clientes                → cadastro de clientes (CPF/CNPJ, contato)
pedidos                 → pedidos feitos por clientes, vinculados a um usuário
itens_pedido             → produtos de cada pedido (N:N entre pedidos e produtos)
movimentacoes_estoque    → histórico de entradas, saídas e devoluções de estoque
```

Ao finalizar um pedido, o sistema automaticamente:
- confere se há estoque suficiente para os itens pedidos;
- calcula o valor total do pedido;
- dá baixa na quantidade de cada produto;
- marca o produto como `indisponível` quando o estoque zera;
- registra a movimentação de saída correspondente.

## 📡 Principais Endpoints

### Usuários
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/usuarios/login` | Autenticação |
| GET | `/usuarios/listar` | Listar usuários |
| POST | `/usuarios/cadastro` | Cadastrar usuário |

### Produtos
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/produtos/listar` | Listar produtos |
| POST | `/produtos/cadastro` | Criar produto |
| PUT | `/produtos/atualizar/{id}` | Atualizar produto |
| DELETE | `/produtos/deletar/{id}` | Remover produto |

### Clientes
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/clientes/listar` | Listar clientes |
| POST | `/clientes/cadastro` | Cadastrar cliente |

### Pedidos
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/pedidos/listar` | Listar pedidos |
| POST | `/criar_pedidos` | Criar pedido (com itens e baixa automática de estoque) |

### Movimentações de Estoque
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/movimentacoes/listar` | Listar movimentações |
| POST | `/estoque/movimentacoes` | Registrar entrada, saída ou devolução |

## 🖥️ Funcionalidades do Front-end

- Tela de login
- Dashboard com KPIs (produtos, clientes, pedidos, alertas de estoque baixo)
- Gestão de produtos, com filtro por categoria e status
- Gestão de clientes
- Controle de pedidos
- Histórico de movimentações de estoque
- Relatórios gerenciais (produtos mais vendidos, níveis de estoque, status)
- Alternância entre tema claro e escuro

## 🛠️ Tecnologias utilizadas

- **FastAPI** — framework web para a API
- **pyodbc** — conexão do Python com o SQL Server
- **python-dotenv** — variáveis de ambiente (senha do banco fora do código)
- **SQL Server** — banco de dados relacional
- **JavaScript (vanilla)** — SPA do front-end, sem frameworks
- **HTML5 / CSS3** — estrutura e estilo da interface

## 👨‍💻 Desenvolvido para

Faculdade CCI — Curso de Análise e Desenvolvimento de Sistemas
Projeto em grupo, com front-end e back-end integrados via API REST.
