
import sqlite3
import random
import time

from pathlib import Path
from contextlib import closing
from datetime import datetime, timedelta
from html import escape

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from icones import icone_svg


DB_LAB = (
    Path(__file__).resolve().parent
    / "laboratorio_bigdata.db"
)

TAMANHO_LOTE = 50000

VERDE = "#34D399"
AZUL = "#60A5FA"
ROXO = "#A78BFA"
DOURADO = "#FBBF24"
VERMELHO = "#F87171"
CINZA = "#94A3B8"


# =========================================
# GERACAO DE DADOS
# =========================================

def gerar_dados(quantidade):

    inicio = time.perf_counter()

    sorteador = random.Random(42)

    categorias = [
        "Grãos e secos",
        "Mercearia",
        "Bebidas",
        "Laticínios",
        "Carnes e proteínas",
        "Limpeza",
        "Higiene pessoal",
        "Padaria",
        "Doces e lanches"
    ]

    referencia = datetime.now().replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    with closing(sqlite3.connect(DB_LAB)) as conexao:

        with conexao:

            conexao.execute("""
                DROP TABLE IF EXISTS registros
            """)

            conexao.execute("""
                DROP TABLE IF EXISTS resumo_categorias
            """)

            conexao.execute("""
                CREATE TABLE registros (
                    id INTEGER PRIMARY KEY,
                    cliente_id INTEGER,
                    categoria TEXT,
                    quantidade INTEGER,
                    preco_centavos INTEGER,
                    data_hora TEXT,
                    pagamento TEXT
                )
            """)

            lote = []

            for indice in range(quantidade):

                data = referencia - timedelta(
                    seconds=sorteador.randint(
                        1, 90 * 86400
                    )
                )

                unidades = sorteador.randint(
                    1, 5
                )

                # Simulacao de aproximadamente
                # 1% de registros invalidos.

                if sorteador.random() < 0.01:

                    unidades = -1

                lote.append((
                    indice + 1,
                    sorteador.randint(1, 10000),
                    sorteador.choice(categorias),
                    unidades,
                    sorteador.randint(199, 5000),
                    data.strftime(
                        "%Y-%m-%d %H:%M:%S"
                    ),
                    sorteador.choice([
                        "PIX",
                        "Crédito",
                        "Débito",
                        "Dinheiro"
                    ])
                ))

                if len(lote) >= 10000:

                    conexao.executemany("""
                        INSERT INTO registros
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, lote)

                    lote.clear()

            if lote:

                conexao.executemany("""
                    INSERT INTO registros
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, lote)

    return time.perf_counter() - inicio


# =========================================
# PIPELINE ETL EM LOTES
# =========================================

def processar_dados():

    inicio_total = time.perf_counter()

    tempo_extracao = 0
    tempo_transformacao = 0
    tempo_carregamento = 0

    total = 0
    descartados = 0
    lotes = 0

    acumulados = []

    with closing(sqlite3.connect(DB_LAB)) as conexao:

        inicio = time.perf_counter()

        iterador = pd.read_sql_query(
            "SELECT * FROM registros",
            conexao,
            chunksize=TAMANHO_LOTE
        )

        tempo_extracao += (
            time.perf_counter() - inicio
        )

        while True:

            inicio = time.perf_counter()

            try:

                dados = next(iterador)

            except StopIteration:

                break

            tempo_extracao += (
                time.perf_counter() - inicio
            )

            inicio = time.perf_counter()

            if dados.empty:

                continue

            lotes += 1

            total += len(dados)

            dados["data_hora"] = pd.to_datetime(
                dados["data_hora"],
                errors="coerce"
            )

            validos = dados[
                (dados["quantidade"] > 0)
                &
                (dados["preco_centavos"] >= 0)
                &
                (dados["data_hora"].notna())
                &
                (dados["categoria"].notna())
            ].copy()

            descartados += (
                len(dados) - len(validos)
            )

            validos["receita_centavos"] = (
                validos["quantidade"]
                * validos["preco_centavos"]
            )

            resumo = (
                validos.groupby(
                    "categoria",
                    as_index=False
                )
                .agg(
                    unidades=(
                        "quantidade", "sum"
                    ),
                    receita_centavos=(
                        "receita_centavos", "sum"
                    ),
                    registros=("id", "count")
                )
            )

            acumulados.append(resumo)

            tempo_transformacao += (
                time.perf_counter() - inicio
            )

        inicio = time.perf_counter()

        if acumulados:

            resultado = (
                pd.concat(
                    acumulados,
                    ignore_index=True
                )
                .groupby(
                    "categoria",
                    as_index=False
                )
                .sum()
            )

            resultado["faturamento"] = (
                resultado["receita_centavos"] / 100
            )

            resultado = resultado.drop(
                columns=["receita_centavos"]
            )

        else:

            resultado = pd.DataFrame(
                columns=[
                    "categoria",
                    "unidades",
                    "registros",
                    "faturamento"
                ]
            )

        tempo_transformacao += (
            time.perf_counter() - inicio
        )

        inicio = time.perf_counter()

        resultado.to_sql(
            "resumo_categorias",
            conexao,
            if_exists="replace",
            index=False
        )

        tempo_carregamento = (
            time.perf_counter() - inicio
        )

    duracao = (
        time.perf_counter() - inicio_total
    )

    return {
        "total": total,
        "validos": total - descartados,
        "descartados": descartados,
        "lotes": lotes,
        "duracao": duracao,

        "velocidade": (
            total / max(duracao, 0.000001)
        ),

        "extracao": tempo_extracao,
        "transformacao": tempo_transformacao,
        "carregamento": tempo_carregamento,

        "tamanho_mb": (
            DB_LAB.stat().st_size / 1024**2
        ),

        "resultado": resultado
    }


# =========================================
# FORMATACAO
# =========================================

def numero(valor):

    return f"{valor:,.0f}".replace(",", ".")


def moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def decimal(valor, casas=2):

    return (
        f"{valor:,.{casas}f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# =========================================
# ESTILOS DO LABORATORIO
# =========================================

ESTILO_LAB = """
<style>

.lab-header {
    margin-bottom: 14px;
}

.lab-tag {
    color: #60A5FA;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.lab-titulo {
    color: #F1F5F9;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -1px;
}

.lab-subtitulo {
    color: #94A3B8;
    font-size: 13px;
    margin-top: 7px;
}

.lab-ambiente {
    display: flex;
    align-items: center;
    gap: 13px;
    background: #60A5FA09;
    border: 1px solid #60A5FA30;
    border-left: 3px solid #60A5FA;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

.lab-ambiente-titulo {
    color: #60A5FA;
    font-weight: 700;
    font-size: 13px;
}

.lab-ambiente-texto {
    color: #94A3B8;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 5px;
}

.lab-secao {
    font-size: 10px;
    color: #94A3B8;
    font-weight: 700;
    letter-spacing: 1.8px;
    margin: 20px 0 10px;
}

.lab-kpi {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        135deg,
        #182332,
        #131B28
    );
    border: 1px solid #293648;
    border-radius: 14px;
    padding: 18px;
    min-height: 145px;
    box-sizing: border-box;
    transition: transform .2s ease,
                border-color .2s ease;
}

.lab-kpi:hover {
    border-color: var(--lab-cor);
    transform: translateY(-2px);
}

.lab-kpi::before {
    content: "";
    position: absolute;
    height: 1px;
    left: 15%;
    right: 15%;
    top: 0;
    background: linear-gradient(
        90deg,
        transparent,
        var(--lab-cor),
        transparent
    );
}

.lab-kpi-topo {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 9px;
}

.lab-kpi-label {
    font-size: 12px;
    color: #94A3B8;
    font-weight: 600;
}

.lab-kpi-icone {
    width: 36px;
    height: 36px;
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.lab-kpi-valor {
    color: var(--lab-cor);
    font-weight: 850;
    font-size: clamp(20px, 2vw, 29px);
    letter-spacing: -.8px;
    margin-top: 12px;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}

.lab-kpi-detalhe {
    color: #94A3B8;
    font-size: 10px;
    margin-top: 9px;
}

.lab-pipeline {
    display: flex;
    align-items: stretch;
    gap: 12px;
    margin: 14px 0 12px;
}

.lab-etapa {
    position: relative;
    flex: 1;
    min-width: 0;
    background: #151E2C;
    border: 1px solid #293648;
    border-top: 2px solid var(--etapa-cor);
    border-radius: 13px;
    padding: 20px 16px;
    text-align: center;
    box-sizing: border-box;
}

.lab-etapa-icone {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 48px;
    height: 48px;
    margin: 0 auto 14px;
    border-radius: 12px;
}

.lab-etapa-numero {
    color: var(--etapa-cor);
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 1.5px;
}

.lab-etapa-titulo {
    font-size: 17px;
    font-weight: 750;
    color: #F1F5F9;
    margin-top: 8px;
}

.lab-etapa-descricao {
    font-size: 11px;
    color: #94A3B8;
    margin-top: 7px;
    line-height: 1.6;
}

.lab-etapa-tempo {
    font-size: 19px;
    font-weight: 800;
    color: var(--etapa-cor);
    margin-top: 15px;
}

.lab-seta {
    display: flex;
    align-items: center;
    justify-content: center;
    color: #64748B;
    font-size: 23px;
    flex-shrink: 0;
}

.lab-qualidade {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    background: #151E2C;
    border: 1px solid #293648;
    border-radius: 10px;
    padding: 12px 15px;
    margin-bottom: 8px;
}

.lab-qualidade-label {
    font-size: 12px;
    color: #CBD5E1;
    display: flex;
    align-items: center;
    gap: 8px;
}

.lab-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
}

.lab-qualidade-valor {
    font-size: 13px;
    font-weight: 750;
    color: #F1F5F9;
}

.lab-resumo {
    background: #10B98109;
    border: 1px solid #10B98125;
    border-radius: 12px;
    padding: 17px;
    color: #CBD5E1;
    font-size: 12px;
    line-height: 1.7;
    margin: 10px 0;
}

.lab-nota {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 10px;
    padding: 15px;
    font-size: 12px;
    color: #94A3B8;
    line-height: 1.7;
    margin-top: 15px;
}

@media (max-width: 650px) {

    .lab-pipeline {
        flex-direction: column;
    }

    .lab-seta {
        transform: rotate(90deg);
    }

}

@media (prefers-reduced-motion: reduce) {

    .lab-kpi {
        transition: none;
    }

    .lab-kpi:hover {
        transform: none;
    }

}

</style>
"""


# =========================================
# COMPONENTES VISUAIS
# =========================================

def secao(titulo):

    st.html(f"""
<div class="lab-secao">
    {escape(titulo.upper())}
</div>
""")


def cartao_lab(
    titulo,
    valor,
    simbolo,
    cor,
    detalhe=""
):

    icone = icone_svg(
        simbolo,
        cor,
        22
    )

    st.html(f"""
<div class="lab-kpi"
     style="--lab-cor:{cor};">

    <div class="lab-kpi-topo">

        <div class="lab-kpi-label">

            {escape(titulo)}

        </div>

        <div class="lab-kpi-icone"
             style="
                background:{cor}15;
                border:1px solid {cor}30;
             ">

            {icone}

        </div>

    </div>

    <div class="lab-kpi-valor">

        {escape(str(valor))}

    </div>

    <div class="lab-kpi-detalhe">

        {escape(detalhe)}

    </div>

</div>
""")


def etapa_pipeline(
    indice,
    titulo,
    descricao,
    simbolo,
    cor,
    tempo=None
):

    icone = icone_svg(
        simbolo,
        cor,
        27
    )

    tempo_html = ""

    if tempo is not None:

        tempo_html = f"""
<div class="lab-etapa-tempo">

    {decimal(tempo, 3)} s

</div>
"""

    return f"""
<div class="lab-etapa"
     style="--etapa-cor:{cor};">

    <div class="lab-etapa-icone"
         style="
            background:{cor}15;
            border:1px solid {cor}30;
         ">

        {icone}

    </div>

    <div class="lab-etapa-numero">

        ETAPA {indice:02d}

    </div>

    <div class="lab-etapa-titulo">

        {escape(titulo)}

    </div>

    <div class="lab-etapa-descricao">

        {escape(descricao)}

    </div>

    {tempo_html}

</div>
"""


def exibir_pipeline(resultado=None):

    extracao = (
        resultado["extracao"]
        if resultado is not None
        else None
    )

    transformacao = (
        resultado["transformacao"]
        if resultado is not None
        else None
    )

    carregamento = (
        resultado["carregamento"]
        if resultado is not None
        else None
    )

    etapa1 = etapa_pipeline(
        1,
        "Extração",
        "Leitura dos registros SQLite "
        "em lotes de 50.000 linhas.",
        "outros",
        AZUL,
        extracao
    )

    etapa2 = etapa_pipeline(
        2,
        "Transformação",
        "Validação, limpeza, cálculo "
        "de receita e agregação com Pandas.",
        "vendas",
        ROXO,
        transformacao
    )

    etapa3 = etapa_pipeline(
        3,
        "Carregamento",
        "Persistência dos resultados "
        "consolidados no SQLite.",
        "outros",
        VERDE,
        carregamento
    )

    st.html(f"""
<div class="lab-pipeline">

    {etapa1}

    <div class="lab-seta">→</div>

    {etapa2}

    <div class="lab-seta">→</div>

    {etapa3}

</div>
""")


def linha_qualidade(
    titulo,
    quantidade,
    percentual,
    cor
):

    st.html(f"""
<div class="lab-qualidade">

    <div class="lab-qualidade-label">

        <span class="lab-dot"
              style="background:{cor};">
        </span>

        {escape(titulo)}

    </div>

    <div class="lab-qualidade-valor">

        {numero(quantidade)}

        <span style="
            color:{cor};
            font-size:11px;
            margin-left:8px;
        ">

            {decimal(percentual, 2)}%

        </span>

    </div>

</div>
""")


# =========================================
# CONFIGURACAO DOS GRAFICOS
# =========================================

def configurar_grafico(
    fig,
    altura=320
):

    fig.update_layout(
        template="plotly_dark",

        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="Arial, sans-serif",
            color="#94A3B8",
            size=11
        ),

        height=altura,

        margin=dict(
            l=10,
            r=15,
            t=25,
            b=15
        ),

        separators=",.",
        bargap=0.4,

        hoverlabel=dict(
            bgcolor="#1E293B",
            bordercolor="#334155",
            font_color="#F1F5F9"
        )
    )

    fig.update_xaxes(
        gridcolor="#263244",
        zeroline=False,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#263244",
        zeroline=False,
        automargin=True
    )

    return fig


def mostrar_grafico(fig, chave):

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None,
        key=chave,
        config={
            "displayModeBar": False,
            "responsive": True,
            "scrollZoom": False
        }
    )


# =========================================
# GRAFICO DE TEMPO DO ETL
# =========================================

def exibir_tempos_etl(resultado):

    etapas = [
        "Extração",
        "Transformação",
        "Carregamento"
    ]

    tempos = [
        resultado["extracao"],
        resultado["transformacao"],
        resultado["carregamento"]
    ]

    fig = go.Figure(
        go.Bar(
            x=etapas,
            y=tempos,
            marker=dict(
                color=[
                    AZUL,
                    ROXO,
                    VERDE
                ],
                line=dict(width=0)
            ),
            text=[
                f"{decimal(t, 3)} s"
                for t in tempos
            ],
            textposition="auto",
            customdata=[
                f"{decimal(t, 4)} s"
                for t in tempos
            ],
            hovertemplate=(
                "%{x}<br>"
                "<b>%{customdata}</b>"
                "<extra></extra>"
            )
        )
    )

    fig = configurar_grafico(
        fig,
        285
    )

    fig.update_layout(
        showlegend=False
    )

    fig.update_xaxes(
        showgrid=False,
        title_text=None
    )

    fig.update_yaxes(
        title_text="Tempo (s)",
        rangemode="tozero"
    )

    mostrar_grafico(
        fig,
        "lab_tempos_etl"
    )

    maior_indice = max(
        range(len(tempos)),
        key=lambda i: tempos[i]
    )

    st.caption(
        "Etapa com maior tempo medido: "
        f"{etapas[maior_indice]}."
    )


# =========================================
# QUALIDADE DOS DADOS
# =========================================

def exibir_qualidade(resultado):

    total = max(
        resultado["total"],
        1
    )

    validos = resultado["validos"]

    descartados = resultado["descartados"]

    taxa_validos = validos / total * 100

    taxa_descartados = (
        descartados / total * 100
    )

    fig = go.Figure(
        go.Pie(
            labels=[
                "Válidos",
                "Descartados"
            ],
            values=[
                validos,
                descartados
            ],
            hole=0.77,
            marker=dict(
                colors=[
                    VERDE,
                    VERMELHO
                ],
                line=dict(
                    color="#151E2C",
                    width=2
                )
            ),
            textinfo="none",
            hovertemplate=(
                "%{label}<br>"
                "%{value:,} registros<br>"
                "%{percent}"
                "<extra></extra>"
            )
        )
    )

    fig = configurar_grafico(
        fig,
        235
    )

    fig.update_layout(
        showlegend=False,

        margin=dict(
            l=10,
            r=10,
            t=10,
            b=10
        ),

        annotations=[
            dict(
                text=(
                    f"<b>{decimal(taxa_validos, 1)}%</b>"
                ),
                x=0.5,
                y=0.55,
                font=dict(
                    size=28,
                    color="#F1F5F9"
                ),
                showarrow=False
            ),

            dict(
                text="DADOS VÁLIDOS",
                x=0.5,
                y=0.42,
                font=dict(
                    size=10,
                    color=CINZA
                ),
                showarrow=False
            )
        ]
    )

    mostrar_grafico(
        fig,
        "lab_qualidade"
    )

    linha_qualidade(
        "Registros válidos",
        validos,
        taxa_validos,
        VERDE
    )

    linha_qualidade(
        "Registros descartados",
        descartados,
        taxa_descartados,
        VERMELHO
    )


# =========================================
# RESULTADO DA ANALISE
# =========================================

def exibir_resultado_analise(resultado):

    tabela = resultado["resultado"].copy()

    if tabela.empty:

        st.info(
            "Nenhum registro válido "
            "para consolidar."
        )

        return

    faturamento = tabela["faturamento"].sum()

    unidades = tabela["unidades"].sum()

    categorias = len(tabela)

    c1, c2, c3 = st.columns(3)

    with c1:

        cartao_lab(
            "Faturamento simulado",
            moeda(faturamento),
            "vendas",
            VERDE,
            "Receita dos registros válidos"
        )

    with c2:

        cartao_lab(
            "Unidades comercializadas",
            numero(unidades),
            "outros",
            AZUL,
            "Quantidade total consolidada"
        )

    with c3:

        cartao_lab(
            "Categorias analisadas",
            numero(categorias),
            "outros",
            ROXO,
            "Resultado da agregação"
        )

    with st.container(border=True):

        st.subheader(
            "Faturamento por categoria"
        )

        st.caption(
            "Resultado consolidado após "
            "a transformação dos dados."
        )

        ordenada = tabela.sort_values(
            "faturamento"
        )

        fig = go.Figure(
            go.Bar(
                x=ordenada["faturamento"],
                y=ordenada["categoria"],
                orientation="h",

                marker=dict(
                    color=VERDE,
                    line=dict(width=0)
                ),

                customdata=[
                    moeda(v)
                    for v in ordenada["faturamento"]
                ],

                hovertemplate=(
                    "%{y}<br>"
                    "<b>%{customdata}</b>"
                    "<extra></extra>"
                )
            )
        )

        fig = configurar_grafico(
            fig,
            370
        )

        fig.update_xaxes(
            tickprefix="R$ ",
            tickformat=",.0f"
        )

        fig.update_yaxes(
            showgrid=False
        )

        mostrar_grafico(
            fig,
            "lab_faturamento"
        )

    st.subheader(
        "Dados consolidados"
    )

    tabela["faturamento"] = (
        tabela["faturamento"].apply(moeda)
    )

    tabela = tabela.rename(columns={
        "categoria": "Categoria",
        "unidades": "Unidades vendidas",
        "registros": "Registros válidos",
        "faturamento": "Faturamento simulado"
    })

    st.dataframe(
        tabela,
        hide_index=True,
        use_container_width=True
    )


# =========================================
# HISTORICO E BENCHMARK
# =========================================

def exibir_benchmark():

    historico = pd.DataFrame(
        st.session_state.get(
            "bigdata_historico",
            []
        )
    )

    if historico.empty:

        return

    secao("Análise de desempenho")

    st.subheader(
        "Benchmark de processamento"
    )

    st.caption(
        "Comparação entre os experimentos "
        "executados nesta sessão."
    )

    comparativo = (
        historico.groupby(
            "Registros",
            as_index=False
        )
        .agg({
            "Tempo ETL (s)": "mean",
            "Registros/s": "mean"
        })
        .sort_values("Registros")
    )

    comparativo["Volume"] = (
        comparativo["Registros"]
        .apply(numero)
    )

    esquerda, direita = st.columns(2)

    with esquerda:

        with st.container(border=True):

            st.subheader(
                "Tempo médio de ETL"
            )

            st.caption(
                "Tempo de processamento "
                "por volume de dados."
            )

            fig = go.Figure(
                go.Bar(
                    x=comparativo["Volume"],
                    y=comparativo["Tempo ETL (s)"],

                    marker_color=AZUL,

                    text=[
                        f"{decimal(v, 3)} s"
                        for v in comparativo[
                            "Tempo ETL (s)"
                        ]
                    ],

                    textposition="auto",

                    customdata=[
                        f"{decimal(v, 4)} s"
                        for v in comparativo[
                            "Tempo ETL (s)"
                        ]
                    ],

                    hovertemplate=(
                        "%{x} registros<br>"
                        "%{customdata}"
                        "<extra></extra>"
                    )
                )
            )

            fig = configurar_grafico(
                fig,
                320
            )

            fig.update_xaxes(
                title_text="Volume de registros",
                showgrid=False,
                type="category"
            )

            fig.update_yaxes(
                title_text="Tempo (s)",
                rangemode="tozero"
            )

            mostrar_grafico(
                fig,
                "lab_benchmark_tempo"
            )

    with direita:

        with st.container(border=True):

            st.subheader(
                "Taxa média de processamento"
            )

            st.caption(
                "Quantidade de registros "
                "processados por segundo."
            )

            fig = go.Figure(
                go.Bar(
                    x=comparativo["Volume"],
                    y=comparativo["Registros/s"],

                    marker_color=ROXO,

                    text=[
                        numero(v)
                        for v in comparativo[
                            "Registros/s"
                        ]
                    ],

                    textposition="auto",

                    customdata=[
                        numero(v)
                        for v in comparativo[
                            "Registros/s"
                        ]
                    ],

                    hovertemplate=(
                        "%{x} registros<br>"
                        "%{customdata} registros/s"
                        "<extra></extra>"
                    )
                )
            )

            fig = configurar_grafico(
                fig,
                320
            )

            fig.update_xaxes(
                title_text="Volume de registros",
                showgrid=False,
                type="category"
            )

            fig.update_yaxes(
                title_text="Registros/s",
                tickformat=",.0f",
                rangemode="tozero"
            )

            mostrar_grafico(
                fig,
                "lab_benchmark_velocidade"
            )

    maior_volume = int(
        historico["Registros"].max()
    )

    melhor_taxa = float(
        historico["Registros/s"].max()
    )

    quantidade_testes = len(historico)

    st.html(f"""
<div class="lab-resumo">

    <strong style="color:#34D399;">

        Resumo dos experimentos

    </strong>

    <div style="margin-top:7px;">

        Foram realizados
        {numero(quantidade_testes)} experimentos.

        O maior volume processado foi de
        <strong>
            {numero(maior_volume)} registros
        </strong>.

        A maior taxa observada foi de
        <strong>
            {numero(melhor_taxa)}
            registros por segundo
        </strong>.

    </div>

</div>
""")

    st.subheader(
        "Histórico de experimentos"
    )

    st.dataframe(
        historico.round(4),
        hide_index=True,
        use_container_width=True
    )

    st.download_button(
        "Exportar resultados dos testes",

        icon=":material/download:",

        data=historico.to_csv(
            index=False,
            sep=";",
            decimal=","
        ),

        file_name="benchmark_bigdata.csv",

        mime="text/csv",

        use_container_width=True
    )

    st.caption(
        "Os resultados podem variar conforme "
        "o hardware, o armazenamento, "
        "o cache e os processos em execução. "
        "Os gráficos exibem médias quando "
        "há testes repetidos do mesmo volume."
    )


# =========================================
# INTERFACE PRINCIPAL
# =========================================

def exibir_bigdata():

    st.html(ESTILO_LAB)

    st.html("""
<div class="lab-header">

    <div class="lab-tag">

        DATA ENGINEERING · AMBIENTE EXPERIMENTAL

    </div>

    <div class="lab-titulo">

        Laboratório de dados

    </div>

    <div class="lab-subtitulo">

        Explore o processamento, a qualidade
        e o desempenho de grandes volumes
        de dados comerciais.

    </div>

</div>
""")

    icone_ambiente = icone_svg(
        "outros",
        AZUL,
        30
    )

    st.html(f"""
<div class="lab-ambiente">

    {icone_ambiente}

    <div>

        <div class="lab-ambiente-titulo">

            Ambiente experimental isolado

        </div>

        <div class="lab-ambiente-texto">

            Os dados são simulados e armazenados
            em um banco independente.

            Nenhuma operação deste laboratório
            altera os registros comerciais
            do Gestão Avante.

        </div>

    </div>

</div>
""")

    secao("Configuração do experimento")

    with st.container(border=True):

        st.subheader(
            "Executar pipeline de dados"
        )

        esquerda, direita = st.columns(2)

        quantidade = esquerda.selectbox(
            "Volume de registros",
            [
                10000,
                100000,
                500000,
                1000000
            ],
            format_func=lambda x: (
                f"{numero(x)} registros"
            ),
            key="lab_volume"
        )

        with direita:

            st.text_input(
                "Tamanho dos lotes de processamento",
                value="50.000 registros por lote",
                disabled=True,
                key="lab_tamanho_lote"
            )
        
        lotes_previstos = (
            quantidade + TAMANHO_LOTE - 1
        ) // TAMANHO_LOTE

        st.caption(
            f"Volume selecionado: "
            f"{numero(quantidade)} registros"
            f" · {lotes_previstos} lotes previstos"
            " · aproximadamente 1% "
            "de registros inválidos simulados."
        )

        executar = st.button(
            "Executar processamento",

            icon=":material/play_arrow:",

            type="primary",

            use_container_width=True,

            key="lab_executar"
        )

        if executar:

            try:

                with st.status(
                    "Executando experimento...",
                    expanded=True
                ) as status:

                    st.write(
                        "Gerando registros "
                        "comerciais simulados."
                    )

                    tempo_geracao = gerar_dados(
                        quantidade
                    )

                    st.write(
                        "Base de dados criada."
                    )

                    st.write(
                        "Executando extração, "
                        "transformação e carregamento."
                    )

                    resultado = processar_dados()

                    resultado["tempo_geracao"] = (
                        tempo_geracao
                    )

                    resultado["data_experimento"] = (
                        datetime.now().strftime(
                            "%d/%m/%Y às %H:%M:%S"
                        )
                    )

                    st.session_state[
                        "bigdata_resultado"
                    ] = resultado

                    historico = (
                        st.session_state.setdefault(
                            "bigdata_historico",
                            []
                        )
                    )

                    historico.append({
                        "Registros": (
                            resultado["total"]
                        ),

                        "Tempo ETL (s)": (
                            resultado["duracao"]
                        ),

                        "Registros/s": (
                            resultado["velocidade"]
                        )
                    })

                    st.write(
                        "Resultados consolidados "
                        "e armazenados no SQLite."
                    )

                    status.update(
                        label=(
                            "Processamento "
                            "concluído com sucesso"
                        ),
                        state="complete",
                        expanded=False
                    )

            except Exception as erro:

                st.error(
                    f"Falha no processamento: {erro}"
                )

    resultado = st.session_state.get(
        "bigdata_resultado"
    )

    # =====================================
    # PIPELINE ETL
    # =====================================

    secao("Arquitetura de processamento")

    st.subheader(
        "Pipeline ETL"
    )

    st.caption(
        "Extração, transformação e carregamento "
        "de dados em ambiente local."
    )

    exibir_pipeline(resultado)

    if resultado is None:

        st.html("""
<div class="lab-nota">

    Selecione o volume desejado e execute
    um experimento para visualizar as métricas,
    os resultados consolidados e os gráficos
    comparativos de desempenho.

</div>
""")

        return

    st.caption(
        "Último experimento: "
        f"{resultado.get('data_experimento', 'Sessão atual')}"
    )

    # =====================================
    # INDICADORES PRINCIPAIS
    # =====================================

    secao("Métricas do processamento")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        cartao_lab(
            "Registros processados",
            numero(resultado["total"]),
            "outros",
            AZUL,
            "Registros brutos lidos"
        )

    with c2:

        cartao_lab(
            "Tempo de ETL",
            f"{decimal(resultado['duracao'], 3)} s",
            "calendario",
            VERDE,
            "Sem incluir a geração dos dados"
        )

    with c3:

        cartao_lab(
            "Registros por segundo",
            numero(resultado["velocidade"]),
            "vendas",
            ROXO,
            "Taxa de processamento do ETL"
        )

    with c4:

        cartao_lab(
            "Lotes processados",
            numero(resultado["lotes"]),
            "outros",
            DOURADO,
            "Até 50.000 registros por lote"
        )

    # =====================================
    # INDICADORES SECUNDARIOS
    # =====================================

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        cartao_lab(
            "Registros válidos",
            numero(resultado["validos"]),
            "outros",
            VERDE,
            "Aprovados na validação"
        )

    with c2:

        cartao_lab(
            "Registros descartados",
            numero(resultado["descartados"]),
            "outros",
            VERMELHO,
            "Excluídos da análise consolidada"
        )

    with c3:

        cartao_lab(
            "Tamanho do banco",
            f"{decimal(resultado['tamanho_mb'])} MiB",
            "outros",
            AZUL,
            "Arquivo SQLite do laboratório"
        )

    with c4:

        cartao_lab(
            "Tempo de geração",
            f"{decimal(resultado['tempo_geracao'])} s",
            "calendario",
            CINZA,
            "Criação e inserção dos dados"
        )

    # =====================================
    # ANALISE TECNICA
    # =====================================

    secao("Qualidade e eficiência")

    esquerda, direita = st.columns(2)

    with esquerda:

        with st.container(border=True):

            st.subheader(
                "Desempenho do ETL"
            )

            st.caption(
                "Tempo medido em cada etapa "
                "do processamento."
            )

            exibir_tempos_etl(resultado)

    with direita:

        with st.container(border=True):

            st.subheader(
                "Qualidade dos dados"
            )

            st.caption(
                "Registros aprovados e "
                "descartados na transformação."
            )

            exibir_qualidade(resultado)

    # =====================================
    # RESULTADOS COMERCIAIS SIMULADOS
    # =====================================

    secao("Resultado do processamento")

    st.subheader(
        "Análise dos dados consolidados"
    )

    st.caption(
        "Informações comerciais extraídas "
        "da base experimental."
    )

    exibir_resultado_analise(resultado)

    # =====================================
    # COMPARATIVO DE DESEMPENHO
    # =====================================

    exibir_benchmark()

    # =====================================
    # INFORMACOES METODOLOGICAS
    # =====================================

    secao("Metodologia")

    st.html("""
<div class="lab-nota">

    <strong style="color:#CBD5E1;">

        Informações técnicas

    </strong>

    <div style="margin-top:8px;">

        <strong>Geração:</strong>
        dados sintéticos com semente
        pseudoaleatória fixa.

        <br>

        <strong>Extração:</strong>
        leitura de registros SQLite
        em lotes de 50.000 linhas.

        <br>

        <strong>Transformação:</strong>
        validação de registros, tratamento
        de datas, cálculo de receita
        e agregação por categoria com Pandas.

        <br>

        <strong>Carregamento:</strong>
        armazenamento dos resultados
        consolidados no banco experimental.

        <br>

        <strong>Processamento:</strong>
        execução local, sem infraestrutura
        de computação distribuída.

        <br>

        <strong>Benchmark:</strong>
        medições experimentais de tempo
        e taxa de processamento,
        dependentes do ambiente de execução.

        <br>

        <strong>Histórico:</strong>
        mantido durante a sessão e
        exportável em formato CSV.

    </div>

</div>
""")

    st.caption(
        "Gestão Avante · Laboratório de dados "
        "e engenharia de dados aplicada "
        "à gestão empresarial."
    )
