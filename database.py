import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "negocio.db"


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def criar_tabelas():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            preco REAL NOT NULL CHECK(preco >= 0),
            custo REAL NOT NULL CHECK(custo >= 0),
            estoque INTEGER NOT NULL DEFAULT 0
                CHECK(estoque >= 0),
            estoque_minimo INTEGER NOT NULL DEFAULT 5
                CHECK(estoque_minimo >= 0)
        );

        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            telefone TEXT,
            data_cadastro TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente_id INTEGER,
            data_hora TEXT NOT NULL,
            FOREIGN KEY (cliente_id) REFERENCES clientes(id)
        );

        CREATE TABLE IF NOT EXISTS itens_venda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL CHECK(quantidade > 0),
            preco_unitario REAL NOT NULL CHECK(preco_unitario >= 0),
            FOREIGN KEY (venda_id) REFERENCES vendas(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        );

        CREATE TABLE IF NOT EXISTS missoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descricao TEXT NOT NULL,
            tipo TEXT NOT NULL,
            recompensa_xp INTEGER NOT NULL,
            status TEXT DEFAULT 'Pendente',
            data_criacao TEXT DEFAULT CURRENT_TIMESTAMP,
            data_conclusao TEXT
        );

        CREATE TABLE IF NOT EXISTS progresso (
            id INTEGER PRIMARY KEY CHECK(id = 1),
            xp INTEGER NOT NULL DEFAULT 0,
            nivel INTEGER NOT NULL DEFAULT 1
        );

        INSERT OR IGNORE INTO progresso (id, xp, nivel)
        VALUES (1, 0, 1);
    """)

    conexao.commit()
    conexao.close()


if __name__ == "__main__":
    criar_tabelas()
    print("Banco de dados criado com sucesso!")