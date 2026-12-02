import pandas as pd
from database import conectar


def consultar(sql, parametros=()):
    conexao = conectar()

    try:
        return pd.read_sql_query(
            sql, conexao, params=parametros
        )
    finally:
        conexao.close()


def indicadores():
    dados = consultar("""
        SELECT
            COUNT(DISTINCT v.id) AS total_vendas,
            COALESCE(
                SUM(i.quantidade * i.preco_unitario), 0
            ) AS faturamento
        FROM vendas v
        JOIN itens_venda i ON v.id = i.venda_id
    """)

    faturamento = float(dados.iloc[0]["faturamento"])
    total_vendas = int(dados.iloc[0]["total_vendas"])

    ticket_medio = (
        faturamento / total_vendas
        if total_vendas > 0 else 0
    )

    produtos = consultar("""
        SELECT COUNT(*) AS total FROM produtos
    """)

    clientes = consultar("""
        SELECT COUNT(*) AS total FROM clientes
    """)

    return {
        "faturamento": faturamento,
        "total_vendas": total_vendas,
        "ticket_medio": ticket_medio,
        "total_produtos": int(produtos.iloc[0]["total"]),
        "total_clientes": int(clientes.iloc[0]["total"])
    }


def faturamento_diario():
    return consultar("""
        SELECT
            DATE(v.data_hora) AS data,
            ROUND(
                SUM(i.quantidade * i.preco_unitario), 2
            ) AS faturamento
        FROM vendas v
        JOIN itens_venda i ON v.id = i.venda_id
        GROUP BY DATE(v.data_hora)
        ORDER BY data
    """)


def produtos_mais_vendidos():
    return consultar("""
        SELECT
            p.nome AS produto,
            SUM(i.quantidade) AS quantidade,
            ROUND(
                SUM(i.quantidade * i.preco_unitario), 2
            ) AS faturamento
        FROM itens_venda i
        JOIN produtos p ON i.produto_id = p.id
        GROUP BY p.id, p.nome
        ORDER BY quantidade DESC
        LIMIT 10
    """)


def horarios_de_pico():
    return consultar("""
        SELECT
            STRFTIME('%H', data_hora) AS hora,
            COUNT(*) AS vendas
        FROM vendas
        GROUP BY hora
        ORDER BY hora
    """)


def faturamento_por_categoria():
    return consultar("""
        SELECT
            p.categoria,
            ROUND(
                SUM(i.quantidade * i.preco_unitario), 2
            ) AS faturamento
        FROM itens_venda i
        JOIN produtos p ON i.produto_id = p.id
        GROUP BY p.categoria
        ORDER BY faturamento DESC
    """)


def estoque_critico():
    return consultar("""
        SELECT
            id,
            nome,
            categoria,
            estoque,
            estoque_minimo
        FROM produtos
        WHERE estoque <= estoque_minimo
        ORDER BY estoque ASC
    """)


def produtos_menos_vendidos():
    return consultar("""
        SELECT
            p.id,
            p.nome AS produto,
            p.estoque,
            COALESCE(SUM(i.quantidade), 0) AS quantidade
        FROM produtos p
        LEFT JOIN itens_venda i ON p.id = i.produto_id
        GROUP BY p.id, p.nome, p.estoque
        ORDER BY quantidade ASC
        LIMIT 5
    """)


def listar_clientes_analitico():

    return consultar("""
        WITH resumo_vendas AS (

            SELECT
                v.cliente_id,

                COUNT(DISTINCT v.id) AS compras,

                ROUND(
                    SUM(
                        i.quantidade * i.preco_unitario
                    ), 2
                ) AS total_gasto,

                MAX(v.data_hora) AS ultima_compra

            FROM vendas v

            JOIN itens_venda i
                ON v.id = i.venda_id

            WHERE v.cliente_id IS NOT NULL

            GROUP BY v.cliente_id

        )

        SELECT

            c.id,
            c.nome,
            c.telefone,
            c.data_cadastro,

            COALESCE(r.compras, 0) AS compras,

            COALESCE(
                r.total_gasto, 0
            ) AS total_gasto,

            COALESCE(
                ROUND(
                    r.total_gasto /
                    NULLIF(r.compras, 0), 2
                ), 0
            ) AS ticket_medio,

            r.ultima_compra,

            CASE

                WHEN DATE(c.data_cadastro) >=
                    DATE('now', 'localtime', '-30 days')
                    AND COALESCE(r.compras, 0) <= 1

                    THEN 'Novo'

                WHEN r.ultima_compra IS NULL

                    THEN 'Sem compras'

                WHEN DATE(r.ultima_compra) >=
                    DATE('now', 'localtime', '-30 days')

                    THEN 'Ativo'

                ELSE 'Inativo'

            END AS status

        FROM clientes c

        LEFT JOIN resumo_vendas r
            ON c.id = r.cliente_id

        ORDER BY c.nome

    """)



if __name__ == "__main__":
    print("INDICADORES DO NEGÓCIO")
    print(indicadores())

    print("\nPRODUTOS MAIS VENDIDOS")
    print(produtos_mais_vendidos())

    print("\nHORÁRIOS DE PICO")
    print(horarios_de_pico())

    print("\nESTOQUE CRÍTICO")
    print(estoque_critico())