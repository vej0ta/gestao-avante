from contextlib import closing
from database import conectar
from categorias import obter_categoria


with closing(conectar()) as conexao:

    with conexao:

        produtos = conexao.execute("""
            SELECT id, nome, categoria
            FROM produtos
        """).fetchall()

        for produto in produtos:

            categoria = obter_categoria(
                produto["nome"],
                produto["categoria"]
            )

            conexao.execute("""
                UPDATE produtos
                SET categoria = ?
                WHERE id = ?
            """, (
                categoria,
                produto["id"]
            ))

            print(
                f"{produto['nome']} -> {categoria}"
            )

print("\nCategorias atualizadas com sucesso!")