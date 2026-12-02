import random
from datetime import datetime, timedelta
from database import conectar, criar_tabelas

random.seed(42)

PRODUTOS = [
    ("Arroz 1kg", "Alimentos", 6.99, 4.50),
    ("Feijão 1kg", "Alimentos", 8.99, 6.00),
    ("Macarrão 500g", "Alimentos", 4.99, 2.80),
    ("Açúcar 1kg", "Alimentos", 4.79, 3.10),
    ("Café 250g", "Alimentos", 14.99, 10.00),
    ("Farinha 1kg", "Alimentos", 7.99, 5.00),
    ("Óleo 900ml", "Alimentos", 8.49, 6.20),
    ("Sal 1kg", "Alimentos", 2.99, 1.40),
    ("Leite 1L", "Laticínios", 5.99, 4.10),
    ("Iogurte", "Laticínios", 3.99, 2.10),
    ("Queijo 200g", "Laticínios", 12.99, 8.50),
    ("Manteiga 200g", "Laticínios", 11.99, 8.00),
    ("Refrigerante 2L", "Bebidas", 9.99, 6.50),
    ("Água mineral", "Bebidas", 2.50, 0.90),
    ("Suco 1L", "Bebidas", 7.99, 4.80),
    ("Energético", "Bebidas", 10.99, 6.80),
    ("Biscoito", "Alimentos", 3.99, 1.90),
    ("Chocolate", "Alimentos", 6.99, 4.20),
    ("Pão de forma", "Padaria", 8.99, 5.10),
    ("Pão francês", "Padaria", 0.90, 0.40),
    ("Detergente", "Limpeza", 2.99, 1.50),
    ("Sabão em pó", "Limpeza", 12.99, 8.00),
    ("Água sanitária", "Limpeza", 4.99, 2.80),
    ("Desinfetante", "Limpeza", 6.99, 3.80),
    ("Sabonete", "Higiene", 2.99, 1.40),
    ("Shampoo", "Higiene", 15.99, 9.50),
    ("Creme dental", "Higiene", 5.99, 3.20),
    ("Papel higiênico", "Higiene", 9.99, 6.00),
    ("Ovos 12 unidades", "Alimentos", 12.99, 8.50),
    ("Frango 1kg", "Carnes", 16.99, 12.00),
]


def gerar_dados():
    criar_tabelas()
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("SELECT COUNT(*) FROM vendas")

    if cursor.fetchone()[0] > 0:
        print("O banco já possui vendas cadastradas.")
        conexao.close()
        return

    # Cadastro dos produtos
    for indice, produto in enumerate(PRODUTOS):
        nome, categoria, preco, custo = produto

        if indice < 5:
            estoque = random.randint(1, 4)
        else:
            estoque = random.randint(15, 150)

        cursor.execute("""
            INSERT INTO produtos
            (nome, categoria, preco, custo,
             estoque, estoque_minimo)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (nome, categoria, preco, custo, estoque, 10))

    # Cadastro dos clientes fictícios
    for numero in range(1, 201):
        cursor.execute("""
            INSERT INTO clientes (nome, telefone)
            VALUES (?, ?)
        """, (f"Cliente {numero:03d}", None))

    produtos = cursor.execute("""
        SELECT id, preco FROM produtos
    """).fetchall()

    clientes = cursor.execute("""
        SELECT id FROM clientes
    """).fetchall()

    agora = datetime.now()

    # Geração das 5.000 vendas
    for _ in range(5000):
        dias_atras = random.randint(1, 90)

        hora = random.choices(
            list(range(7, 22)),
            weights=[
                2, 3, 5, 7, 10,
                12, 8, 5, 5, 7,
                10, 15, 18, 10, 3
            ],
            k=1
        )[0]

        data_venda = (
            agora - timedelta(days=dias_atras)
        ).replace(
            hour=hora,
            minute=random.randint(0, 59),
            second=0,
            microsecond=0
        )

        cliente_id = random.choice(clientes)["id"]

        cursor.execute("""
            INSERT INTO vendas (cliente_id, data_hora)
            VALUES (?, ?)
        """, (
            cliente_id,
            data_venda.strftime("%Y-%m-%d %H:%M:%S")
        ))

        venda_id = cursor.lastrowid

        itens = random.sample(
            produtos,
            random.randint(1, 6)
        )

        for produto in itens:
            quantidade = random.randint(1, 4)

            cursor.execute("""
                INSERT INTO itens_venda
                (venda_id, produto_id,
                 quantidade, preco_unitario)
                VALUES (?, ?, ?, ?)
            """, (
                venda_id,
                produto["id"],
                quantidade,
                produto["preco"]
            ))

    conexao.commit()

    # Conferência dos dados gerados
    print("Dados simulados criados com sucesso!")

    for tabela in [
        "produtos", "clientes", "vendas", "itens_venda"
    ]:
        total = cursor.execute(
            f"SELECT COUNT(*) FROM {tabela}"
        ).fetchone()[0]

        print(f"{tabela}: {total} registros")

    conexao.close()


if __name__ == "__main__":
    gerar_dados()
