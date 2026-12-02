from contextlib import closing
from datetime import datetime
from database import conectar
from analytics import consultar


def listar_produtos():
    return consultar("""
        SELECT * FROM produtos
        ORDER BY nome
    """)


def listar_clientes():
    return consultar("""
        SELECT * FROM clientes
        ORDER BY nome
    """)


def cadastrar_produto(
    nome, categoria, preco, custo,
    estoque, estoque_minimo
):
    if not nome.strip() or not categoria.strip():
        raise ValueError("Preencha todos os campos obrigatórios.")

    with closing(conectar()) as conexao:
        with conexao:
            conexao.execute("""
                INSERT INTO produtos
                (nome, categoria, preco, custo,
                 estoque, estoque_minimo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                nome.strip(),
                categoria.strip(),
                preco,
                custo,
                estoque,
                estoque_minimo
            ))


def repor_estoque(produto_id, quantidade):
    if quantidade <= 0:
        raise ValueError("Quantidade inválida.")

    with closing(conectar()) as conexao:
        with conexao:
            cursor = conexao.execute("""
                UPDATE produtos
                SET estoque = estoque + ?
                WHERE id = ?
            """, (quantidade, produto_id))

            if cursor.rowcount == 0:
                raise ValueError("Produto não encontrado.")


def cadastrar_cliente(nome, telefone):
    if not nome.strip():
        raise ValueError("Informe o nome do cliente.")

    with closing(conectar()) as conexao:
        with conexao:
            conexao.execute("""
                INSERT INTO clientes (nome, telefone)
                VALUES (?, ?)
            """, (nome.strip(), telefone.strip()))


def registrar_venda(cliente_id, itens):

    if not itens:
        raise ValueError("Adicione produtos à venda.")

    with closing(conectar()) as conexao:

        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            cursor = conexao.cursor()

            data_hora = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            cursor.execute("""
                INSERT INTO vendas (cliente_id, data_hora)
                VALUES (?, ?)
            """, (cliente_id, data_hora))

            venda_id = cursor.lastrowid
            total = 0

            for item in itens:

                produto_id = int(item["produto_id"])
                quantidade = int(item["quantidade"])

                if quantidade <= 0:
                    raise ValueError("Quantidade inválida.")

                produto = cursor.execute("""
                    SELECT nome, preco, estoque
                    FROM produtos
                    WHERE id = ?
                """, (produto_id,)).fetchone()

                if produto is None:
                    raise ValueError("Produto não encontrado.")

                if produto["estoque"] < quantidade:
                    raise ValueError(
                        f"Estoque insuficiente: "
                        f"{produto['nome']}"
                    )

                preco = produto["preco"]

                cursor.execute("""
                    INSERT INTO itens_venda
                    (venda_id, produto_id,
                     quantidade, preco_unitario)
                    VALUES (?, ?, ?, ?)
                """, (
                    venda_id,
                    produto_id,
                    quantidade,
                    preco
                ))

                cursor.execute("""
                    UPDATE produtos
                    SET estoque = estoque - ?
                    WHERE id = ?
                """, (quantidade, produto_id))

                total += preco * quantidade

            return venda_id, round(total, 2)


def listar_vendas():
    return consultar("""
        SELECT
            v.id,
            v.data_hora,
            COALESCE(c.nome, 'Consumidor final') AS cliente,
            SUM(i.quantidade) AS unidades,
            ROUND(
                SUM(i.quantidade * i.preco_unitario), 2
            ) AS total
        FROM vendas v
        LEFT JOIN clientes c ON v.cliente_id = c.id
        JOIN itens_venda i ON v.id = i.venda_id
        GROUP BY v.id, v.data_hora, c.nome
        ORDER BY v.data_hora DESC, v.id DESC
    """)


if __name__ == "__main__":
    print("Módulo de gestão carregado com sucesso!")
    print("Produtos:", len(listar_produtos()))
    print("Clientes:", len(listar_clientes()))
    print("Vendas:", len(listar_vendas()))