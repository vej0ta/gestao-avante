from contextlib import closing
from datetime import datetime
from database import conectar, criar_tabelas
from analytics import consultar


def preparar_missoes():

    criar_tabelas()

    with closing(conectar()) as conexao:
        with conexao:

            colunas = [
                coluna["name"]
                for coluna in conexao.execute(
                    "PRAGMA table_info(missoes)"
                )
            ]

            if "produto_id" not in colunas:

                conexao.execute("""
                    ALTER TABLE missoes
                    ADD COLUMN produto_id INTEGER
                    REFERENCES produtos(id)
                """)

            conexao.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                idx_missao_estoque_pendente
                ON missoes(produto_id)
                WHERE status = 'Pendente'
                AND tipo = 'Estoque'
            """)


def sincronizar_missoes():

    preparar_missoes()

    with closing(conectar()) as conexao:
        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            # Verificar missões concluídas
            concluidas = conexao.execute("""
                SELECT m.id, m.recompensa_xp
                FROM missoes m
                JOIN produtos p ON m.produto_id = p.id
                WHERE m.status = 'Pendente'
                AND m.tipo = 'Estoque'
                AND p.estoque > p.estoque_minimo
            """).fetchall()

            xp_ganho = 0

            for missao in concluidas:

                conexao.execute("""
                    UPDATE missoes
                    SET status = 'Concluída',
                        data_conclusao = ?
                    WHERE id = ?
                """, (
                    datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    missao["id"]
                ))

                xp_ganho += missao["recompensa_xp"]

            # Atualizar experiência e nível
            if xp_ganho > 0:

                conexao.execute("""
                    UPDATE progresso
                    SET xp = xp + ?
                    WHERE id = 1
                """, (xp_ganho,))

                conexao.execute("""
                    UPDATE progresso
                    SET nivel = CAST(xp / 100 AS INTEGER) + 1
                    WHERE id = 1
                """)

            # Identificar novos problemas de estoque
            produtos = conexao.execute("""
                SELECT id, nome, estoque, estoque_minimo
                FROM produtos
                WHERE estoque <= estoque_minimo
            """).fetchall()

            for produto in produtos:

                titulo = f"Reabastecer {produto['nome']}"

                descricao = (
                    f"O produto {produto['nome']} "
                    "está com estoque crítico. "
                    "Realize uma reposição para superar "
                    "o estoque mínimo."
                )

                conexao.execute("""
                    INSERT OR IGNORE INTO missoes
                    (
                        titulo,
                        descricao,
                        tipo,
                        recompensa_xp,
                        status,
                        produto_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    titulo,
                    descricao,
                    "Estoque",
                    50,
                    "Pendente",
                    produto["id"]
                ))

            return len(concluidas), xp_ganho


def listar_missoes(status="Pendente"):

    return consultar("""
        SELECT
            m.*,
            p.estoque,
            p.estoque_minimo
        FROM missoes m
        LEFT JOIN produtos p
        ON m.produto_id = p.id
        WHERE m.status = ?
        ORDER BY m.id DESC
    """, (status,))



def obter_progresso():

    dados = consultar("""
        SELECT xp, nivel
        FROM progresso
        WHERE id = 1
    """)

    xp = int(dados.iloc[0]["xp"])
    nivel = int(dados.iloc[0]["nivel"])

    return {
        "xp": xp,
        "nivel": nivel,
        "xp_atual": xp % 100,
        "xp_necessario": 100
    }


if __name__ == "__main__":

    sincronizar_missoes()

    missoes = listar_missoes()

    print("Sistema de missões iniciado com sucesso!")
    print("Missões pendentes:", len(missoes))

    for _, missao in missoes.iterrows():

        print(
            f"{missao['titulo']} | "
            f"+{missao['recompensa_xp']} XP"
        )

    print("\nProgresso:")
    print(obter_progresso())