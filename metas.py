from contextlib import closing
from datetime import datetime
from database import conectar


def sincronizar_metas():

    with closing(conectar()) as conexao:
        with conexao:

            conexao.execute("BEGIN IMMEDIATE")

            colunas = [
                c["name"]
                for c in conexao.execute(
                    "PRAGMA table_info(missoes)"
                )
            ]

            campos = [
                "valor_inicial",
                "meta",
                "progresso_atual"
            ]

            for campo in campos:

                if campo not in colunas:

                    conexao.execute(
                        f"ALTER TABLE missoes "
                        f"ADD COLUMN {campo} "
                        "INTEGER DEFAULT 0"
                    )

            total_vendas = conexao.execute(
                "SELECT COUNT(*) FROM vendas"
            ).fetchone()[0]

            total_clientes = conexao.execute(
                "SELECT COUNT(*) FROM clientes"
            ).fetchone()[0]

            regras = [
                {
                    "tipo": "Vendas",
                    "titulo": "Impulsionar as vendas",
                    "descricao": (
                        "Registre 10 novas vendas "
                        "no seu estabelecimento."
                    ),
                    "atual": total_vendas,
                    "meta": 10,
                    "xp": 100
                },
                {
                    "tipo": "Clientes",
                    "titulo": "Expandir sua clientela",
                    "descricao": (
                        "Cadastre 3 novos clientes "
                        "no seu negócio."
                    ),
                    "atual": total_clientes,
                    "meta": 3,
                    "xp": 75
                }
            ]

            xp_ganho = 0

            for regra in regras:

                missao = conexao.execute("""
                    SELECT *
                    FROM missoes
                    WHERE tipo = ?
                    ORDER BY id DESC
                    LIMIT 1
                """, (regra["tipo"],)).fetchone()

                if missao is None:

                    conexao.execute("""
                        INSERT INTO missoes (
                            titulo,
                            descricao,
                            tipo,
                            recompensa_xp,
                            status,
                            valor_inicial,
                            meta,
                            progresso_atual
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                    """, (
                        regra["titulo"],
                        regra["descricao"],
                        regra["tipo"],
                        regra["xp"],
                        "Pendente",
                        regra["atual"],
                        regra["meta"]
                    ))

                elif missao["status"] == "Pendente":

                    progresso = max(
                        0,
                        regra["atual"]
                        - missao["valor_inicial"]
                    )

                    conexao.execute("""
                        UPDATE missoes
                        SET progresso_atual = ?
                        WHERE id = ?
                    """, (progresso, missao["id"]))

                    if progresso >= missao["meta"]:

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

                        xp_ganho += missao[
                            "recompensa_xp"
                        ]

            if xp_ganho > 0:

                conexao.execute("""
                    UPDATE progresso
                    SET xp = xp + ?
                    WHERE id = 1
                """, (xp_ganho,))

                conexao.execute("""
                    UPDATE progresso
                    SET nivel =
                        CAST(xp / 100 AS INTEGER) + 1
                    WHERE id = 1
                """)

            return xp_ganho


if __name__ == "__main__":

    sincronizar_metas()

    print("Sistema de metas iniciado com sucesso!")