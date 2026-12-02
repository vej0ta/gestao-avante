
import json

from contextlib import closing
from datetime import datetime, timedelta
from html import escape
from icones import icone_svg

import streamlit as st

from database import conectar


TIPOS_INTELIGENTES = [
    "Faturamento",
    "Ticket médio",
    "Fidelização"
]


def preparar_missoes_inteligentes(conexao):

    colunas = [
        c["name"]
        for c in conexao.execute(
            "PRAGMA table_info(missoes)"
        )
    ]

    campos = {
        "chave_inteligente": "TEXT",
        "meta_inteligente": "REAL DEFAULT 0",
        "progresso_inteligente": "REAL DEFAULT 0",
        "venda_inicial": "INTEGER DEFAULT 0",
        "clientes_alvo": "TEXT DEFAULT '[]'",
        "prazo": "TEXT",
        "amostra_atual": "INTEGER DEFAULT 0"
    }

    for campo, definicao in campos.items():

        if campo not in colunas:

            conexao.execute(
                f"ALTER TABLE missoes "
                f"ADD COLUMN {campo} {definicao}"
            )

    conexao.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        idx_missao_inteligente
        ON missoes(chave_inteligente)
    """)


def resumo_periodo(conexao, inicio, fim):

    dados = conexao.execute("""
        SELECT
            COUNT(DISTINCT v.id) AS vendas,
            COALESCE(
                SUM(
                    i.quantidade * i.preco_unitario
                ), 0
            ) AS faturamento

        FROM vendas v

        JOIN itens_venda i
            ON v.id = i.venda_id

        WHERE v.data_hora >= ?
        AND v.data_hora < ?
    """, (
        inicio.strftime("%Y-%m-%d"),
        fim.strftime("%Y-%m-%d")
    )).fetchone()

    vendas = int(dados["vendas"])

    faturamento = float(dados["faturamento"])

    return {
        "vendas": vendas,
        "faturamento": faturamento,
        "ticket": (
            faturamento / vendas
            if vendas else 0
        )
    }


def criar_missao(
    conexao, tipo, titulo, descricao,
    meta, xp, clientes=None
):

    pendente = conexao.execute("""
        SELECT id
        FROM missoes
        WHERE tipo = ?
        AND status = 'Pendente'
    """, (tipo,)).fetchone()

    if pendente:

        return

    agora = datetime.now()

    semana = agora.strftime("%G-%V")

    chave = f"{tipo}-{semana}"

    ultima_venda = conexao.execute("""
        SELECT COALESCE(MAX(id), 0)
        FROM vendas
    """).fetchone()[0]

    prazo = (
        agora + timedelta(days=7)
    ).strftime("%Y-%m-%d %H:%M:%S")

    conexao.execute("""
        INSERT OR IGNORE INTO missoes (
            titulo,
            descricao,
            tipo,
            recompensa_xp,
            status,
            data_criacao,
            chave_inteligente,
            meta_inteligente,
            progresso_inteligente,
            venda_inicial,
            clientes_alvo,
            prazo
        )
        VALUES (
            ?, ?, ?, ?, 'Pendente',
            ?, ?, ?, 0, ?, ?, ?
        )
    """, (
        titulo,
        descricao,
        tipo,
        xp,
        agora.strftime("%Y-%m-%d %H:%M:%S"),
        chave,
        meta,
        ultima_venda,
        json.dumps(clientes or []),
        prazo
    ))


def validar_missoes(conexao):

    agora = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    missoes = conexao.execute("""
        SELECT *
        FROM missoes
        WHERE status = 'Pendente'
        AND chave_inteligente IS NOT NULL
    """).fetchall()

    xp_ganho = 0

    for missao in missoes:

        tipo = missao["tipo"]

        meta = float(
            missao["meta_inteligente"]
        )

        inicial = missao["venda_inicial"]

        amostra = 0

        if tipo == "Fidelização":

            clientes_alvo = json.loads(
                missao["clientes_alvo"]
            )

            clientes_recuperados = conexao.execute("""
                SELECT DISTINCT cliente_id
                FROM vendas
                WHERE id > ?
                AND data_hora <= ?
                AND cliente_id IS NOT NULL
            """, (
                inicial,
                missao["prazo"]
            )).fetchall()

            recuperados = {
                c["cliente_id"]
                for c in clientes_recuperados
            }

            progresso = len(
                recuperados.intersection(
                    clientes_alvo
                )
            )

        else:

            dados = conexao.execute("""
                SELECT
                    COUNT(DISTINCT v.id) AS vendas,
                    COALESCE(
                        SUM(
                            i.quantidade *
                            i.preco_unitario
                        ), 0
                    ) AS faturamento

                FROM vendas v

                JOIN itens_venda i
                    ON v.id = i.venda_id

                WHERE v.id > ?
                AND v.data_hora <= ?
            """, (
                inicial,
                missao["prazo"]
            )).fetchone()

            amostra = int(dados["vendas"])

            faturamento = float(
                dados["faturamento"]
            )

            if tipo == "Faturamento":

                progresso = faturamento

            else:

                progresso = (
                    faturamento / amostra
                    if amostra else 0
                )

        conexao.execute("""
            UPDATE missoes
            SET progresso_inteligente = ?,
                amostra_atual = ?
            WHERE id = ?
        """, (
            progresso,
            amostra,
            missao["id"]
        ))

        concluida = progresso >= meta

        if tipo == "Ticket médio":

            concluida = (
                concluida and amostra >= 10
            )

        if concluida:

            cursor = conexao.execute("""
                UPDATE missoes
                SET status = 'Concluída',
                    data_conclusao = ?
                WHERE id = ?
                AND status = 'Pendente'
            """, (
                agora,
                missao["id"]
            ))

            if cursor.rowcount == 1:

                xp_ganho += missao[
                    "recompensa_xp"
                ]

        elif agora > missao["prazo"]:

            conexao.execute("""
                UPDATE missoes
                SET status = 'Expirada'
                WHERE id = ?
                AND status = 'Pendente'
            """, (missao["id"],))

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


def classificar_prioridade(queda):

    if queda > 20:

        return "Crítico", 150

    elif queda > 10:

        return "Prioridade alta", 100

    elif queda >= 5:

        return "Atenção", 75

    return "Crescimento", 50



def gerar_missoes(conexao):

    hoje = datetime.now().date()

    inicio_atual = hoje - timedelta(days=7)

    inicio_anterior = hoje - timedelta(days=14)

    atual = resumo_periodo(
        conexao,
        inicio_atual,
        hoje
    )

    anterior = resumo_periodo(
        conexao,
        inicio_anterior,
        inicio_atual
    )

    # =====================================
    # FATURAMENTO
    # =====================================

    if (
        anterior["faturamento"] > 0
        and anterior["vendas"] >= 10
    ):

        queda = (
            1 - atual["faturamento"]
            / anterior["faturamento"]
        ) * 100

        prioridade, xp = classificar_prioridade(
            queda
        )

        if queda >= 5:

            diferenca = (
                anterior["faturamento"]
                - atual["faturamento"]
            )

            criar_missao(
                conexao,
                "Faturamento",
                "Recuperar o desempenho semanal",
                (
                    f"[{prioridade}] "
                    f"O faturamento caiu {queda:.1f}%, "
                    f"representando uma redução de "
                    f"{formatar_moeda(diferenca)}. "
                    "Recupere o faturamento dos "
                    "sete dias anteriores."
                ),
                round(
                    anterior["faturamento"], 2
                ),
                xp
            )

        elif atual["vendas"] >= 10:

            meta = round(
                atual["faturamento"] * 1.05,
                2
            )

            criar_missao(
                conexao,
                "Faturamento",
                "Superar o faturamento semanal",
                (
                    "[Crescimento] "
                    "Amplie o desempenho comercial. "
                    "Aumente o faturamento em 5% "
                    "em relação aos últimos "
                    "sete dias completos."
                ),
                meta,
                100
            )

    # =====================================
    # TICKET MEDIO
    # =====================================

    if (
        anterior["ticket"] > 0
        and anterior["vendas"] >= 10
        and atual["vendas"] >= 10
    ):

        queda_ticket = (
            1 - atual["ticket"]
            / anterior["ticket"]
        ) * 100

        if queda_ticket >= 5:

            prioridade, xp = (
                classificar_prioridade(
                    queda_ticket
                )
            )

            criar_missao(
                conexao,
                "Ticket médio",
                "Recuperar o ticket médio",
                (
                    f"[{prioridade}] "
                    f"O ticket médio caiu "
                    f"{queda_ticket:.1f}%. "
                    "Recupere o valor médio "
                    "das compras em pelo menos "
                    "10 novas vendas."
                ),
                round(
                    anterior["ticket"], 2
                ),
                xp
            )

        else:

            meta_ticket = round(
                atual["ticket"] * 1.10,
                2
            )

            criar_missao(
                conexao,
                "Ticket médio",
                "Elevar o valor das compras",
                (
                    "[Crescimento] "
                    "Aumente o ticket médio em 10%. "
                    "Utilize ofertas complementares "
                    "e sugestões de produtos. "
                    "Registre pelo menos "
                    "10 novas vendas."
                ),
                meta_ticket,
                75
            )

    # =====================================
    # RECUPERACAO DE CLIENTES
    # =====================================

    inativos = conexao.execute("""
        SELECT c.id

        FROM clientes c

        JOIN vendas v
            ON c.id = v.cliente_id

        GROUP BY c.id

        HAVING DATE(MAX(v.data_hora)) <
            DATE('now', 'localtime', '-30 days')

    """).fetchall()

    clientes_alvo = [
        int(c["id"])
        for c in inativos
    ]

    if len(clientes_alvo) >= 3:

        criar_missao(
            conexao,
            "Fidelização",
            "Reconquistar clientes",
            (
                "[Atenção] "
                f"Existem {len(clientes_alvo)} "
                "clientes que não compram "
                "há mais de 30 dias. "
                "Recupere pelo menos 3 deles."
            ),
            3,
            60,
            clientes_alvo
        )

    # =====================================
    # FIDELIZACAO PREVENTIVA
    # =====================================

    else:

        recorrentes = conexao.execute("""
            SELECT c.id

            FROM clientes c

            JOIN vendas v
                ON c.id = v.cliente_id

            GROUP BY c.id

            HAVING COUNT(DISTINCT v.id) >= 5

            AND DATE(MAX(v.data_hora)) >=
                DATE('now', 'localtime', '-30 days')

        """).fetchall()

        clientes_recorrentes = [
            int(c["id"])
            for c in recorrentes
        ]

        if len(clientes_recorrentes) >= 5:

            criar_missao(
                conexao,
                "Fidelização",
                "Fortalecer a fidelidade",
                (
                    "[Preventiva] "
                    "Incentive novas compras de "
                    "pelo menos 5 clientes recorrentes. "
                    "Fortaleça o relacionamento "
                    "com sua carteira de clientes."
                ),
                5,
                75,
                clientes_recorrentes
            )

    # =====================================
    # REPOSICAO ESTRATEGICA
    # =====================================

    prioritarios = conexao.execute("""
        SELECT
            p.id,
            p.nome,
            SUM(i.quantidade) AS unidades

        FROM produtos p

        JOIN itens_venda i
            ON p.id = i.produto_id

        JOIN vendas v
            ON i.venda_id = v.id

        WHERE DATE(v.data_hora) BETWEEN
            DATE('now', 'localtime', '-29 days')
            AND DATE('now', 'localtime')

        GROUP BY p.id, p.nome

        ORDER BY unidades DESC

        LIMIT 5

    """).fetchall()

    for produto in prioritarios:

        conexao.execute("""
            UPDATE missoes

            SET titulo = ?,
                descricao = ?

            WHERE produto_id = ?

            AND tipo = 'Estoque'

            AND status = 'Pendente'

        """, (
            f"Reposição prioritária: {produto['nome']}",
            (
                "[Prioridade alta] "
                f"{produto['nome']} está entre "
                "os cinco produtos mais vendidos "
                "nos últimos 30 dias e possui "
                "estoque crítico. Priorize "
                "sua reposição."
            ),
            produto["id"]
        ))

def sincronizar_missoes_inteligentes():

    with closing(conectar()) as conexao:

        with conexao:

            conexao.execute(
                "BEGIN IMMEDIATE"
            )

            preparar_missoes_inteligentes(
                conexao
            )

            xp = validar_missoes(conexao)

            gerar_missoes(conexao)

            return xp


# =========================================
# COMPONENTE VISUAL
# =========================================

def formatar_moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )



ESTILO_MISSOES_INTELIGENTES = """
<style>

.missao-inteligente {
    background: linear-gradient(
        135deg,
        #182332,
        #131B28
    ) !important;
    border: 1px solid #293648 !important;
    border-left: 3px solid var(--cor) !important;
    border-radius: 15px !important;
    padding: 24px !important;
    transition: border-color .2s ease,
                background .2s ease;
}

.missao-inteligente:hover {
    border-color: var(--cor) !important;
}

.missao-inteligente .missao-icone {
    width: 48px;
    height: 48px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.mi-informacoes {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 20px;
}

.mi-prioridade {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 10px;
    border-radius: 7px;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: .7px;
}

.mi-prioridade-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: currentColor;
    box-shadow: 0 0 8px currentColor;
}

.mi-prazo {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 11px;
    color: #94A3B8;
}

.mi-descricao {
    color: #CBD5E1;
    font-size: 13px;
    line-height: 1.7;
    margin: 18px 0;
}

.mi-valores {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 18px 0;
}

.mi-valor-card {
    background: #101722;
    border: 1px solid #263244;
    border-radius: 10px;
    padding: 14px 16px;
    min-width: 0;
}

.mi-valor-label {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 500;
    margin-bottom: 7px;
}

.mi-valor-numero {
    font-size: 23px;
    font-weight: 800;
    color: #F1F5F9;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}

.mi-progresso-topo {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-top: 20px;
    margin-bottom: 10px;
    font-size: 12px;
    color: #94A3B8;
}

.mi-percentual {
    color: var(--cor);
    font-weight: 800;
    font-size: 13px;
}

.mi-barra {
    height: 8px;
    background: #293648;
    border-radius: 20px;
    overflow: hidden;
}

.mi-preenchimento {
    height: 100%;
    background: var(--cor);
    border-radius: 20px;
    transition: width .5s ease;
    box-shadow: 0 0 12px var(--cor);
}

.mi-complemento {
    color: #94A3B8;
    font-size: 11px;
    line-height: 1.6;
    margin-top: 10px;
}

.mi-amostra {
    background: #60A5FA09;
    border: 1px solid #60A5FA25;
    border-radius: 10px;
    padding: 12px 14px;
    margin-top: 16px;
}

.mi-amostra-topo {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    font-size: 11px;
    color: #CBD5E1;
    margin-bottom: 8px;
}

.mi-amostra-barra {
    height: 5px;
    background: #293648;
    border-radius: 10px;
    overflow: hidden;
}

.mi-amostra-fill {
    height: 100%;
    background: #60A5FA;
    border-radius: 10px;
}

.mi-rodape {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    border-top: 1px solid #293648;
    padding-top: 15px;
    margin-top: 20px;
    font-size: 11px;
    color: #94A3B8;
}

.mi-validacao {
    display: flex;
    align-items: center;
    gap: 7px;
}

.mi-validacao-check {
    color: #34D399;
    font-size: 14px;
    font-weight: 800;
}

@media (max-width: 600px) {

    .mi-valores {
        grid-template-columns: 1fr;
    }

    .mi-valor-numero {
        font-size: 20px;
    }

}

@media (prefers-reduced-motion: reduce) {

    .missao-inteligente,
    .mi-preenchimento {
        transition: none;
    }

}

</style>
"""


def cartao_missao_inteligente(missao):

    tipo = missao["tipo"]

    estilos = {
        "Faturamento": (
            "#60A5FA",
            "vendas",
            "INTELIGÊNCIA FINANCEIRA"
        ),

        "Ticket médio": (
            "#34D399",
            "carrinho",
            "DESEMPENHO COMERCIAL"
        ),

        "Fidelização": (
            "#A78BFA",
            "clientes",
            "FIDELIZAÇÃO DE CLIENTES"
        )
    }

    cor, simbolo, categoria = estilos[tipo]

    # =====================================
    # META E PROGRESSO
    # =====================================

    meta = float(
        missao["meta_inteligente"]
    )

    atual = float(
        missao["progresso_inteligente"]
    )

    percentual = min(
        max(atual / max(meta, 0.01) * 100, 0),
        100
    )

    amostra = int(
        missao["amostra_atual"] or 0
    )

    if tipo == "Ticket médio":

        percentual = min(
            percentual,
            amostra / 10 * 100,
            100
        )

    # =====================================
    # FORMATACAO DOS VALORES
    # =====================================

    if tipo == "Fidelização":

        valor_atual = f"{int(atual)} clientes"

        valor_meta = f"{int(meta)} clientes"

        faltam = max(
            int(meta - atual),
            0
        )

        complemento = (
            f"Faltam {faltam} clientes "
            "para alcançar a meta."
        )

    else:

        valor_atual = formatar_moeda(atual)

        valor_meta = formatar_moeda(meta)

        faltam = max(meta - atual, 0)

        if tipo == "Faturamento":

            complemento = (
                f"Restam {formatar_moeda(faltam)} "
                "para alcançar a meta."
            )

        else:

            complemento = (
                "A missão exige atingir o ticket "
                "médio definido e registrar pelo "
                "menos 10 novas vendas."
            )

    # =====================================
    # PRIORIDADE
    # =====================================

    descricao_original = str(
        missao["descricao"]
    ).strip()

    prioridades = {
        "Crítico": "#F87171",
        "Prioridade alta": "#FB923C",
        "Atenção": "#FBBF24",
        "Crescimento": "#34D399",
        "Preventiva": "#60A5FA"
    }

    prioridade = "Estratégica"

    for nome_prioridade in prioridades:

        marcador = f"[{nome_prioridade}]"

        if descricao_original.startswith(marcador):

            prioridade = nome_prioridade

            descricao_original = (
                descricao_original[
                    len(marcador):
                ].strip()
            )

            break

    cor_prioridade = prioridades.get(
        prioridade,
        "#A78BFA"
    )

    if prioridade in (
        "Crítico",
        "Prioridade alta",
        "Atenção"
    ):

        cor = cor_prioridade

    # =====================================
    # PRAZO E TEMPO RESTANTE
    # =====================================

    try:

        data_prazo = datetime.fromisoformat(
            str(missao["prazo"])
        )

        prazo = data_prazo.strftime(
            "%d/%m/%Y às %H:%M"
        )

        restante = (
            data_prazo - datetime.now()
        )

        segundos = restante.total_seconds()

        if segundos <= 0:

            tempo_restante = "Prazo encerrado"

            cor_prazo = "#F87171"

        elif segundos < 3600:

            minutos = max(
                int(segundos // 60),
                1
            )

            tempo_restante = (
                f"{minutos} min restantes"
            )

            cor_prazo = "#F87171"

        elif segundos < 86400:

            horas = int(
                segundos // 3600
            )

            tempo_restante = (
                f"{horas}h restantes"
            )

            cor_prazo = "#FBBF24"

        else:

            dias = restante.days

            horas = (
                restante.seconds // 3600
            )

            tempo_restante = (
                f"{dias}d e {horas}h restantes"
            )

            cor_prazo = "#94A3B8"

    except (ValueError, TypeError):

        prazo = "Não informado"

        tempo_restante = "Prazo não informado"

        cor_prazo = "#94A3B8"

    # =====================================
    # ICONES
    # =====================================

    icone = icone_svg(
        simbolo,
        cor,
        28
    )

    calendario = icone_svg(
        "calendario",
        "#94A3B8",
        15
    )

    calendario_prazo = icone_svg(
        "calendario",
        cor_prazo,
        15
    )

    titulo = escape(
        str(missao["titulo"])
    )

    descricao = escape(
        descricao_original
    )

    xp = int(
        missao["recompensa_xp"]
    )

    # =====================================
    # AMOSTRA MINIMA DO TICKET MEDIO
    # =====================================

    bloco_amostra = ""

    if tipo == "Ticket médio":

        percentual_amostra = min(
            amostra / 10 * 100,
            100
        )

        texto_amostra = (
            "Amostra mínima atingida"
            if amostra >= 10
            else f"{amostra} / 10 vendas"
        )

        bloco_amostra = f"""
<div class="mi-amostra">

    <div class="mi-amostra-topo">

        <span>Amostra mínima de vendas</span>

        <strong>
            {texto_amostra}
        </strong>

    </div>

    <div class="mi-amostra-barra">

        <div class="mi-amostra-fill"
             style="width:{percentual_amostra}%;">
        </div>

    </div>

</div>
"""

    # =====================================
    # CARTAO PRINCIPAL
    # =====================================

    html = f"""
<div class="missao-card missao-inteligente"
     style="--cor:{cor};">

    <div class="missao-cabecalho">

        <div class="missao-icone">

            {icone}

        </div>

        <div style="flex:1;min-width:0;">

            <div class="missao-categoria">

                {categoria}

            </div>

            <div class="missao-titulo">

                {titulo}

            </div>

        </div>

        <div class="missao-xp">

            +{xp} XP

        </div>

    </div>

    <div class="mi-informacoes">

        <div class="mi-prioridade"
             style="
                background:{cor_prioridade}15;
                color:{cor_prioridade};
                border:1px solid {cor_prioridade}35;
             ">

            <span class="mi-prioridade-dot"></span>

            {escape(prioridade.upper())}

        </div>

        <div class="mi-prazo"
             style="color:{cor_prazo};">

            {calendario_prazo}

            {escape(tempo_restante)}

        </div>

    </div>

    <div class="mi-descricao">

        {descricao}

    </div>

    <div class="mi-valores">

        <div class="mi-valor-card">

            <div class="mi-valor-label">

                Valor alcançado

            </div>

            <div class="mi-valor-numero"
                 style="color:#34D399;">

                {escape(valor_atual)}

            </div>

        </div>

        <div class="mi-valor-card">

            <div class="mi-valor-label">

                Meta da missão

            </div>

            <div class="mi-valor-numero">

                {escape(valor_meta)}

            </div>

        </div>

    </div>

    <div class="mi-progresso-topo">

        <span>Progresso da missão</span>

        <span class="mi-percentual">

            {percentual:.0f}%

        </span>

    </div>

    <div class="mi-barra">

        <div class="mi-preenchimento"
             style="width:{percentual}%;">

        </div>

    </div>

    <div class="mi-complemento">

        {escape(complemento)}

    </div>

    {bloco_amostra}

    <div class="mi-rodape">

        <div class="mi-validacao">

            <span class="mi-validacao-check">

                ✓

            </span>

            Validação automática pelo sistema

        </div>

        <div class="mi-prazo">

            {calendario}

            Prazo: {escape(prazo)}

        </div>

    </div>

</div>
"""

    st.html(
        ESTILO_MISSOES_INTELIGENTES + html
    )
