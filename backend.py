from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from datetime import datetime
import pyodbc
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="GDEM Stock API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# CONEXÃO COM SQL SERVER
# ============================================
def get_conn():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost;"
        "DATABASE=GDME_STOCK;"
        "UID=sa;"
        f"PWD={os.getenv('DB_PASSWORD')};"
    )
    return conn


# ============================================
# SCHEMAS (Pydantic)
# ============================================
class LoginRequest(BaseModel):
    email: str
    senha: str

class UsuarioSchema(BaseModel):
    nome: str
    email: str
    cargo: str
    senha: str

class ProdutoSchema(BaseModel):
    nome_produto: str
    descricao: str
    categoria: str
    preco: float
    quantidade_estoque: int
    status: str

class ClienteSchema(BaseModel):
    nome: str
    cpf_cnpj: str
    telefone: str
    email: str
    endereco: str

class ItemPedido(BaseModel):
    produto_id: int
    preco_unitario: float
    quantidade: int

class PedidoSchema(BaseModel):
    cliente_id: int
    forma_pagamento: str
    produtos: List[ItemPedido]

class MovimentacaoSchema(BaseModel):
    produto_id: int
    tipo_movimentacao: str
    quantidade: int
    observacao: str


# ============================================
# ROTAS DE USUÁRIOS
# ============================================
@app.post("/usuarios/login")
def login(payload: LoginRequest):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id_usuario, nome, email, tipo_usuario, data_criacao FROM dbo.usuario WHERE email = ? AND senha = ?",
        payload.email, payload.senha
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos")
    return {
        "id": row.id_usuario,
        "nome": row.nome,
        "email": row.email,
        "cargo": row.tipo_usuario,
        "data_cadastro": str(row.data_criacao)
    }

@app.get("/usuarios/listar")
def listar_usuarios():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id_usuario, nome, email, tipo_usuario, data_criacao FROM dbo.usuario")
    rows = cursor.fetchall()
    conn.close()
    return [
        {"id": r.id_usuario, "nome": r.nome, "email": r.email, "cargo": r.tipo_usuario, "data_cadastro": str(r.data_criacao)}
        for r in rows
    ]

@app.post("/usuarios/cadastro")
def cadastrar_usuario(u: UsuarioSchema):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO dbo.usuario (nome, email, senha, tipo_usuario) VALUES (?, ?, ?, ?)",
        u.nome, u.email, u.senha, u.cargo
    )
    conn.commit()
    conn.close()
    return {"message": "Usuário cadastrado com sucesso"}


# ============================================
# ROTAS DE PRODUTOS
# ============================================
@app.get("/produtos/listar")
def listar_produtos():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id_produto, nome_produto, descricao, categoria, preco, quantidade_estoque, status FROM dbo.produto")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r.id_produto,
            "nome_produto": r.nome_produto,
            "descricao": r.descricao,
            "categoria": r.categoria,
            "preco": float(r.preco),
            "quantidade_estoque": r.quantidade_estoque,
            "status": r.status
        }
        for r in rows
    ]

@app.post("/produtos/cadastro")
def cadastrar_produto(p: ProdutoSchema):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO dbo.produto (nome_produto, descricao, categoria, preco, quantidade_estoque, status) VALUES (?, ?, ?, ?, ?, ?)",
        p.nome_produto, p.descricao, p.categoria, p.preco, p.quantidade_estoque, p.status
    )
    conn.commit()
    conn.close()
    return {"message": "Produto criado com sucesso"}

@app.put("/produtos/atualizar/{id}")
def atualizar_produto(id: int, p: ProdutoSchema):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE dbo.produto SET nome_produto=?, descricao=?, categoria=?, preco=?, quantidade_estoque=?, status=? WHERE id_produto=?",
        p.nome_produto, p.descricao, p.categoria, p.preco, p.quantidade_estoque, p.status, id
    )
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    conn.commit()
    conn.close()
    return {"message": "Produto atualizado com sucesso"}

@app.delete("/produtos/deletar/{id}")
def deletar_produto(id: int, isAdmin: bool = Query(False)):
    if not isAdmin:
        raise HTTPException(status_code=403, detail="Acesso exclusivo para administradores")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM dbo.produto WHERE id_produto=?", id)
    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    conn.commit()
    conn.close()
    return {"message": "Produto eliminado com sucesso"}


# ============================================
# ROTAS DE CLIENTES
# ============================================
@app.get("/clientes/listar")
def listar_clientes():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id_cliente, nome_cliente, cpf_cnpj, telefone, email_empresa, endereco FROM dbo.clientes")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r.id_cliente,
            "nome": r.nome_cliente,
            "cpf_cnpj": r.cpf_cnpj,
            "telefone": r.telefone,
            "email": r.email_empresa,
            "endereco": r.endereco
        }
        for r in rows
    ]

@app.post("/clientes/cadastro")
def cadastrar_cliente(c: ClienteSchema):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO dbo.clientes (nome_cliente, cpf_cnpj, telefone, email_empresa, endereco) VALUES (?, ?, ?, ?, ?)",
        c.nome, c.cpf_cnpj, c.telefone, c.email, c.endereco
    )
    conn.commit()
    conn.close()
    return {"message": "Cliente cadastrado com sucesso"}


# ============================================
# ROTAS DE PEDIDOS
# ============================================
@app.get("/pedidos/listar")
def listar_pedidos():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id_pedido, id_cliente, id_usuario, data_pedido, valor_total, forma_pagamento, status FROM dbo.pedidos")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r.id_pedido,
            "id_cliente": r.id_cliente,
            "id_usuario": r.id_usuario,
            "data_pedido": str(r.data_pedido),
            "valor_total": float(r.valor_total),
            "forma_pagamento": r.forma_pagamento,
            "status_pedido": r.status
        }
        for r in rows
    ]

@app.post("/criar_pedidos")
def criar_pedido(p: PedidoSchema):
    conn = get_conn()
    cursor = conn.cursor()
    total = 0

    for item in p.produtos:
        # Verifica produto e estoque
        cursor.execute("SELECT nome_produto, quantidade_estoque FROM dbo.produto WHERE id_produto=?", item.produto_id)
        prod = cursor.fetchone()
        if not prod:
            conn.close()
            raise HTTPException(status_code=404, detail=f"Produto {item.produto_id} não encontrado")
        if prod.quantidade_estoque < item.quantidade:
            conn.close()
            raise HTTPException(status_code=400, detail=f"Estoque insuficiente para {prod.nome_produto}")
        total += item.preco_unitario * item.quantidade

    # Cria pedido
    cursor.execute(
        "INSERT INTO dbo.pedidos (id_cliente, id_usuario, valor_total, forma_pagamento, status) OUTPUT INSERTED.id_pedido VALUES (?, ?, ?, ?, ?)",
        p.cliente_id, 1, total, p.forma_pagamento, "finalizado"
    )
    novo_id_pedido = cursor.fetchone()[0]

    for item in p.produtos:
        subtotal = item.preco_unitario * item.quantidade
        # Insere item do pedido
        cursor.execute(
            "INSERT INTO dbo.itens_pedido (id_pedido, id_produto, quantidade, preco_unitario, subtotal) VALUES (?, ?, ?, ?, ?)",
            novo_id_pedido, item.produto_id, item.quantidade, item.preco_unitario, subtotal
        )
        # Atualiza estoque
        cursor.execute(
            "UPDATE dbo.produto SET quantidade_estoque = quantidade_estoque - ? WHERE id_produto = ?",
            item.quantidade, item.produto_id
        )
        # Atualiza status se zerou
        cursor.execute(
            "UPDATE dbo.produto SET status = 'indisponível' WHERE id_produto = ? AND quantidade_estoque = 0",
            item.produto_id
        )
        # Registra movimentação automática
        cursor.execute(
            "INSERT INTO dbo.movimentacoes_estoque (id_produto, tipo_movimentacoes, quantidade, observacao) VALUES (?, ?, ?, ?)",
            item.produto_id, "saida", item.quantidade, f"Venda pedido #{novo_id_pedido}"
        )

    conn.commit()
    conn.close()
    return {"message": "Pedido criado com sucesso", "id_pedido": novo_id_pedido, "valor_total": total}


# ============================================
# ROTAS DE MOVIMENTAÇÕES
# ============================================
@app.get("/movimentacoes/listar")
def listar_movimentacoes():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id_movimentacoes, id_produto, tipo_movimentacoes, quantidade, data_movimentacao, observacao FROM dbo.movimentacoes_estoque")
    rows = cursor.fetchall()
    conn.close()
    return [
        {
            "id": r.id_movimentacoes,
            "id_produto": r.id_produto,
            "tipo_movimentacao": r.tipo_movimentacoes,
            "quantidade": r.quantidade,
            "data_movimentacao": str(r.data_movimentacao),
            "observacao": r.observacao
        }
        for r in rows
    ]

@app.post("/estoque/movimentacoes")
def criar_movimentacao(m: MovimentacaoSchema):
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("SELECT quantidade_estoque, status FROM dbo.produto WHERE id_produto=?", m.produto_id)
    prod = cursor.fetchone()
    if not prod:
        conn.close()
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    if m.tipo_movimentacao == "saida":
        if prod.quantidade_estoque < m.quantidade:
            conn.close()
            raise HTTPException(status_code=400, detail="Estoque insuficiente")
        cursor.execute(
            "UPDATE dbo.produto SET quantidade_estoque = quantidade_estoque - ? WHERE id_produto = ?",
            m.quantidade, m.produto_id
        )
    elif m.tipo_movimentacao in ["entrada", "devolucao"]:
        cursor.execute(
            "UPDATE dbo.produto SET quantidade_estoque = quantidade_estoque + ? WHERE id_produto = ?",
            m.quantidade, m.produto_id
        )

    # Atualiza status do produto
    cursor.execute(
        "UPDATE dbo.produto SET status = CASE WHEN quantidade_estoque = 0 THEN 'indisponível' ELSE 'ativo' END WHERE id_produto = ?",
        m.produto_id
    )

    cursor.execute(
        "INSERT INTO dbo.movimentacoes_estoque (id_produto, tipo_movimentacoes, quantidade, observacao) VALUES (?, ?, ?, ?)",
        m.produto_id, m.tipo_movimentacao, m.quantidade, m.observacao
    )
    conn.commit()
    conn.close()
    return {"message": "Movimentação registrada com sucesso"}
