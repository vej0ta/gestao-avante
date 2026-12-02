
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import date, timedelta
from html import escape
from icones import icone_svg

from analytics import (
    consultar,
    estoque_critico,
    listar_clientes_analitico
)


# =========================================
# IDENTIDADE VISUAL
# =========================================

VERDE = "#34D399"
AZUL = "#60A5FA"
ROXO = "#A78BFA"
DOURADO = "#FBBF24"
VERMELHO = "#F87171"
CINZA = "#94A3B8"

CORES_CLIENTES = {
    "Ativo": VERDE,
    "Inativo": DOURADO,
    "Novo": ROXO,
    "Sem compras": CINZA
}


def aplicar_estilo_dashboard():

    st.html("""
<style>

.dash-header {
    margin-bottom: 12px;
}

.dash-tag {
    color: #34D399;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.dash-titulo {
    color: #F1F5F9;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.3;
}

.dash-subtitulo {
    font-size: 13px;
    color: #94A3B8;
    margin-top: 6px;
}

.dash-periodo {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 10px;
    padding: 12px 16px;
    margin: 5px 0 12px;
}

.dash-periodo-titulo {
    color: #E2E8F0;
    font-size: 13px;
    font-weight: 600;
}

.dash-periodo-detalhe {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 4px;
}

.dash-kpi {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        135deg, #182332, #131B28
    );
    border: 1px solid #293648;
    border-radius: 14px;
    padding: 19px;
    min-height: 154px;
    box-sizing: border-box;
    transition: border-color .2s ease,
                transform .2s ease;
}

.dash-kpi:hover {
    border-color: var(--kpi-cor);
    transform: translateY(-2px);
}

.dash-kpi::before {
    content: "";
    position: absolute;
    top: 0;
    left: 15%;
    right: 15%;
    height: 1px;
    background: linear-gradient(
        90deg,
        transparent,
        var(--kpi-cor),
        transparent
    );
    opacity: .65;
}

.dash-kpi::after {
    content: "";
    position: absolute;
    width: 130px;
    height: 130px;
    top: -65px;
    right: -40px;
    border-radius: 50%;
    background: var(--kpi-cor);
    filter: blur(45px);
    opacity: .07;
    pointer-events: none;
}

.dash-kpi-topo {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}

.dash-kpi-titulo {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 600;
}

.dash-kpi-icone {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 39px;
    height: 39px;
    border-radius: 10px;
    flex-shrink: 0;
}

.dash-kpi-valor {
    color: #F1F5F9;
    font-size: clamp(19px, 1.8vw, 29px);
    font-weight: 800;
    letter-spacing: -.8px;
    margin-top: 12px;
    font-variant-numeric: tabular-nums;
    overflow-wrap: anywhere;
}

.dash-kpi-rodape {
    display: flex;
    align-items: center;
    gap: 7px;
    flex-wrap: wrap;
    margin-top: 12px;
}

.dash-variacao {
    display: inline-flex;
    padding: 4px 7px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
}

.dash-comparacao {
    font-size: 10px;
    color: #94A3B8;
}

.dash-secundario {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 12px;
    padding: 15px;
    display: flex;
    align-items: center;
    gap: 13px;
    min-height: 88px;
    box-sizing: border-box;
}

.dash-secundario-icone {
    width: 40px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.dash-secundario-titulo {
    font-size: 11px;
    color: #94A3B8;
}

.dash-secundario-valor {
    font-size: 21px;
    font-weight: 750;
    color: #E2E8F0;
    margin-top: 5px;
    overflow-wrap: anywhere;
}

.dash-secao {
    font-size: 10px;
    letter-spacing: 1.8px;
    font-weight: 700;
    color: #64748B;
    margin: 25px 0 10px;
}

.dash-insight {
    display: flex;
    align-items: flex-start;
    gap: 13px;
    background: #151E2C;
    border: 1px solid #263244;
    border-left: 3px solid var(--insight-cor);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 8px;
    min-height: 108px;
    box-sizing: border-box;
    transition: background .2s ease;
}

.dash-insight:hover {
    background: #1A2636;
}

.dash-insight-icone {
    width: 42px;
    height: 42px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    flex-shrink: 0;
}

.dash-insight-titulo {
    font-size: 14px;
    font-weight: 700;
    color: #F1F5F9;
    margin-top: 6px;
}

.dash-insight-texto {
    color: #94A3B8;
    font-size: 12px;
    line-height: 1.6;
    margin-top: 5px;
}

.dash-segmento {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 10px;
}

.dash-segmento-topo {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}

.dash-segmento-nome {
    color: #E2E8F0;
    font-size: 12px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 8px;
}

.dash-segmento-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    flex-shrink: 0;
}

.dash-segmento-valor {
    font-size: 13px;
    font-weight: 700;
    color: #F1F5F9;
}

.dash-segmento-barra {
    height: 5px;
    border-radius: 10px;
    background: #293648;
    margin-top: 10px;
    overflow: hidden;
}

.dash-segmento-fill {
    height: 100%;
    border-radius: 10px;
}

@media (prefers-reduced-motion: reduce) {
    .dash-kpi {
        transition: none;
    }

    .dash-kpi:hover {
        transform: none;
    }
}

</style>
""")


# =========================================
# FORMATACAO
# =========================================

def moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def numero(valor):

    return f"{valor:,.0f}".replace(",", ".")


def percentual_br(valor):

    return f"{valor:.1f}%".replace(".", ",")


# =========================================
# PROCESSAMENTO DOS DADOS
# =========================================

def carregar_dados():

    dados = consultar("""
        SELECT
            v.id AS venda_id,
            v.cliente_id,
            v.data_hora,
            p.id AS produto_id,
            p.nome AS produto,
            p.categoria,
            i.quantidade,
            i.preco_unitario,
            p.custo AS custo_unitario

        FROM itens_venda i

        JOIN vendas v
            ON i.venda_id = v.id

        JOIN produtos p
            ON i.produto_id = p.id
    """)

    dados["data_hora"] = pd.to_datetime(
        dados["data_hora"],
        errors="coerce"
    )

    dados = dados.dropna(
        subset=["data_hora"]
    ).copy()

    dados["data"] = (
        dados["data_hora"].dt.normalize()
    )

    dados["hora"] = (
        dados["data_hora"].dt.hour
    )

    dados["receita"] = (
        dados["quantidade"]
        * dados["preco_unitario"]
    )

    dados["custo_total"] = (
        dados["quantidade"]
        * dados["custo_unitario"]
    )

    dados["lucro"] = (
        dados["receita"]
        - dados["custo_total"]
    )

    return dados


def filtrar_periodo(dados, inicio, fim):

    return dados[
        (
            dados["data_hora"]
            >= pd.Timestamp(inicio)
        )
        &
        (
            dados["data_hora"]
            < pd.Timestamp(fim)
            + pd.Timedelta(days=1)
        )
    ].copy()


def calcular_indicadores(dados):

    faturamento = dados["receita"].sum()

    custo = dados["custo_total"].sum()

    lucro = faturamento - custo

    vendas = dados["venda_id"].nunique()

    ticket = (
        faturamento / vendas
        if vendas else 0
    )

    margem = (
        lucro / faturamento * 100
        if faturamento else 0
    )

    return {
        "faturamento": faturamento,
        "custo": custo,
        "lucro": lucro,
        "vendas": vendas,
        "ticket": ticket,
        "margem": margem,
        "unidades": dados["quantidade"].sum(),
        "clientes": dados["cliente_id"].nunique()
    }


def calcular_variacao(atual, anterior):

    if anterior <= 0:

        return None

    return (
        (atual - anterior)
        / anterior * 100
    )


# =========================================
# COMPONENTES VISUAIS
# =========================================

def secao(titulo):

    st.html(f"""
<div class="dash-secao">
    {escape(titulo.upper())}
</div>
""")


def cartao_indicador(
    titulo,
    valor,
    simbolo,
    cor,
    variacao=None,
    detalhe=None
):

    icone = icone_svg(
        simbolo,
        cor,
        23
    )

    if variacao is not None:

        if variacao > 0:

            cor_variacao = VERDE
            seta = "↗"

        elif variacao < 0:

            cor_variacao = VERMELHO
            seta = "↘"

        else:

            cor_variacao = CINZA
            seta = "—"

        texto = (
            f"{seta} {variacao:+.1f}%"
            .replace(".", ",")
        )

        rodape = f"""
<span class="dash-variacao"
      style="
        color:{cor_variacao};
        background:{cor_variacao}16;
      ">
    {escape(texto)}
</span>

<span class="dash-comparacao">
    vs. período anterior
</span>
"""

    else:

        rodape = f"""
<span class="dash-comparacao">
    {escape(detalhe or "Sem base de comparação")}
</span>
"""

    st.html(f"""
<div class="dash-kpi"
     style="--kpi-cor:{cor};">

    <div class="dash-kpi-topo">

        <div class="dash-kpi-titulo">
            {escape(titulo)}
        </div>

        <div class="dash-kpi-icone"
             style="
                background:{cor}15;
                border:1px solid {cor}25;
             ">
            {icone}
        </div>

    </div>

    <div class="dash-kpi-valor">
        {escape(str(valor))}
    </div>

    <div class="dash-kpi-rodape">
        {rodape}
    </div>

</div>
""")


def cartao_secundario(
    titulo,
    valor,
    simbolo,
    cor
):

    icone = icone_svg(
        simbolo, cor, 22
    )

    st.html(f"""
<div class="dash-secundario">

    <div class="dash-secundario-icone"
         style="
            background:{cor}12;
            border:1px solid {cor}25;
         ">
        {icone}
    </div>

    <div style="min-width:0;">

        <div class="dash-secundario-titulo">
            {escape(titulo)}
        </div>

        <div class="dash-secundario-valor">
            {escape(str(valor))}
        </div>

    </div>

</div>
""")


def cartao_insight(
    simbolo,
    titulo,
    texto,
    cor,
    classificacao
):

    icone = icone_svg(
        simbolo, cor, 24
    )

    st.html(f"""
<div class="dash-insight"
     style="--insight-cor:{cor};">

    <div class="dash-insight-icone"
         style="
            background:{cor}15;
            border:1px solid {cor}25;
         ">
        {icone}
    </div>

    <div>

        <div style="
            font-size:9px;
            font-weight:700;
            letter-spacing:1.2px;
            color:{cor};
        ">
            {escape(classificacao.upper())}
        </div>

        <div class="dash-insight-titulo">
            {escape(titulo)}
        </div>

        <div class="dash-insight-texto">
            {escape(texto)}
        </div>

    </div>

</div>
""")


def cartao_segmento(
    status,
    quantidade,
    total
):

    cor = CORES_CLIENTES.get(
        status,
        CINZA
    )

    percentual = (
        quantidade / total * 100
        if total else 0
    )

    st.html(f"""
<div class="dash-segmento">

    <div class="dash-segmento-topo">

        <div class="dash-segmento-nome">

            <span class="dash-segmento-dot"
                  style="background:{cor};">
            </span>

            {escape(status)}

        </div>

        <div class="dash-segmento-valor">
            {numero(quantidade)}
        </div>

    </div>

    <div class="dash-segmento-barra">

        <div class="dash-segmento-fill"
             style="
                width:{percentual}%;
                background:{cor};
             ">
        </div>

    </div>

    <div style="
        color:#94A3B8;
        font-size:10px;
        margin-top:6px;
        text-align:right;
    ">
        {percentual_br(percentual)} da carteira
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
            r=18,
            t=35,
            b=15
        ),

        separators=",.",

        bargap=0.35,

        legend=dict(
            orientation="h",
            y=1.12,
            x=0,
            font=dict(
                size=11,
                color="#CBD5E1"
            )
        ),

        hoverlabel=dict(
            bgcolor="#1E293B",
            bordercolor="#334155",
            font_color="#F1F5F9",
            font_size=12
        )
    )

    fig.update_xaxes(
        gridcolor="#263244",
        zeroline=False,
        showline=False,
        tickfont=dict(size=10),
        title_text=None,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#263244",
        zeroline=False,
        showline=False,
        tickfont=dict(size=11),
        title_text=None,
        automargin=True
    )

    return fig


def mostrar_grafico(fig, chave):

    st.plotly_chart(
        fig,
        use_container_width=True,
        key=chave,
        theme=None,
        config={
            "displayModeBar": False,
            "responsive": True,
            "scrollZoom": False
        }
    )


def grafico_ranking(
    dados,
    coluna_nome,
    coluna_valor,
    cor,
    chave,
    monetario=False
):

    if dados.empty:

        st.info(
            "Nenhum registro neste período."
        )

        return

    valores = dados[coluna_valor]

    textos = [
        moeda(v) if monetario
        else numero(v)
        for v in valores
    ]

    fig = go.Figure(
        go.Bar(
            x=valores,
            y=dados[coluna_nome],
            orientation="h",
            marker=dict(
                color=cor,
                line=dict(width=0)
            ),
            customdata=textos,
            hovertemplate=(
                "%{y}<br>"
                "<b>%{customdata}</b>"
                "<extra></extra>"
            )
        )
    )

    fig = configurar_grafico(
        fig, 340
    )

    fig.update_yaxes(
        showgrid=False
    )

    if monetario:

        fig.update_xaxes(
            tickprefix="R$ ",
            tickformat=",.0f"
        )

    else:

        fig.update_xaxes(
            tickformat=",.0f"
        )

    mostrar_grafico(
        fig, chave
    )


# =========================================
# DASHBOARD PRINCIPAL
# =========================================

def exibir_dashboard():

    aplicar_estilo_dashboard()

    st.html("""
<div class="dash-header">

    <div class="dash-tag">
        BUSINESS INTELLIGENCE
    </div>

    <div class="dash-titulo">
        Visão do negócio
    </div>

    <div class="dash-subtitulo">
        Acompanhe seus resultados e transforme
        informações em decisões inteligentes.
    </div>

</div>
""")

    dados = carregar_dados()

    if dados.empty:

        st.info(
            "Registre vendas para começar "
            "a analisar seu negócio."
        )

        return

    hoje = date.today()

    # =====================================
    # FILTROS TEMPORAIS
    # =====================================

    col1, col2 = st.columns([1, 2])

    periodo = col1.selectbox(
        "Período de análise",
        [
            "Hoje",
            "Últimos 7 dias",
            "Últimos 30 dias",
            "Últimos 90 dias",
            "Todo o histórico",
            "Personalizado"
        ],
        index=2,
        key="dashboard_periodo"
    )

    fim = hoje

    if periodo == "Hoje":

        inicio = hoje

    elif periodo == "Últimos 7 dias":

        inicio = hoje - timedelta(days=6)

    elif periodo == "Últimos 30 dias":

        inicio = hoje - timedelta(days=29)

    elif periodo == "Últimos 90 dias":

        inicio = hoje - timedelta(days=89)

    elif periodo == "Todo o histórico":

        inicio = dados["data"].min().date()
        fim = dados["data"].max().date()

    else:

        intervalo = col2.date_input(
            "Selecione o intervalo",
            value=(
                hoje - timedelta(days=29),
                hoje
            ),
            key="dashboard_intervalo"
        )

        if len(intervalo) != 2:

            st.info(
                "Selecione a data inicial e final."
            )

            return

        inicio, fim = intervalo

    quantidade_dias = (
        fim - inicio
    ).days + 1

    filtrados = filtrar_periodo(
        dados, inicio, fim
    )

    atual = calcular_indicadores(
        filtrados
    )

    anterior = None

    texto_comparacao = (
        "Todos os registros disponíveis"
    )

    if periodo != "Todo o histórico":

        fim_anterior = (
            inicio - timedelta(days=1)
        )

        inicio_anterior = (
            inicio
            - timedelta(days=quantidade_dias)
        )

        dados_anteriores = filtrar_periodo(
            dados,
            inicio_anterior,
            fim_anterior
        )

        anterior = calcular_indicadores(
            dados_anteriores
        )

        texto_comparacao = (
            f"Comparação: "
            f"{inicio_anterior:%d/%m/%Y} a "
            f"{fim_anterior:%d/%m/%Y}"
        )

    def variacao(chave):

        if anterior is None:

            return None

        return calcular_variacao(
            atual[chave],
            anterior[chave]
        )

    icone_calendario = icone_svg(
        "calendario",
        VERDE,
        23
    )

    st.html(f"""
<div class="dash-periodo">

    {icone_calendario}

    <div>

        <div class="dash-periodo-titulo">

            {inicio:%d/%m/%Y}
            — {fim:%d/%m/%Y}

            &nbsp;·&nbsp;

            {quantidade_dias} dias

        </div>

        <div class="dash-periodo-detalhe">

            {escape(texto_comparacao)}

            &nbsp;·&nbsp;

            {numero(atual['vendas'])} vendas

            &nbsp;·&nbsp;

            {numero(len(filtrados))}
            registros de itens

        </div>

    </div>

</div>
""")

    # =====================================
    # INDICADORES PRINCIPAIS
    # =====================================

    secao("Desempenho financeiro")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        cartao_indicador(
            "Faturamento",
            moeda(atual["faturamento"]),
            "vendas",
            VERDE,
            variacao("faturamento")
        )

    with c2:

        cartao_indicador(
            "Lucro bruto estimado",
            moeda(atual["lucro"]),
            "vendas",
            AZUL,
            detalhe=(
                "Margem estimada: "
                + percentual_br(atual["margem"])
            )
        )

    with c3:

        cartao_indicador(
            "Vendas realizadas",
            numero(atual["vendas"]),
            "carrinho",
            ROXO,
            variacao("vendas")
        )

    with c4:

        cartao_indicador(
            "Ticket médio",
            moeda(atual["ticket"]),
            "carrinho",
            DOURADO,
            variacao("ticket")
        )

    c1, c2, c3 = st.columns(3)

    with c1:

        cartao_secundario(
            "Custo estimado das mercadorias",
            moeda(atual["custo"]),
            "outros",
            AZUL
        )

    with c2:

        cartao_secundario(
            "Unidades vendidas",
            numero(atual["unidades"]),
            "outros",
            DOURADO
        )

    with c3:

        cartao_secundario(
            "Clientes compradores identificados",
            numero(atual["clientes"]),
            "clientes",
            ROXO
        )

    st.caption(
        "O lucro bruto é estimado com base "
        "nos custos atuais dos produtos, "
        "sem considerar despesas operacionais."
    )

    # =====================================
    # EVOLUCAO FINANCEIRA
    # =====================================

    secao("Análise financeira")

    with st.container(border=True):

        st.subheader(
            "Evolução financeira"
        )

        st.caption(
            "Comportamento diário do faturamento "
            "e do lucro bruto estimado."
        )

        if filtrados.empty:

            st.info(
                "Não existem vendas neste período."
            )

        else:

            diario = (
                filtrados.groupby("data")
                .agg(
                    faturamento=("receita", "sum"),
                    lucro=("lucro", "sum")
                )
                .reindex(
                    pd.date_range(
                        inicio, fim, freq="D"
                    ),
                    fill_value=0
                )
                .rename_axis("data")
                .reset_index()
            )

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=diario["data"],
                    y=diario["faturamento"],
                    name="Faturamento",
                    mode="lines+markers",
                    line=dict(
                        color=VERDE,
                        width=3
                    ),
                    marker=dict(
                        size=4,
                        color=VERDE
                    ),
                    fill="tozeroy",
                    fillcolor="rgba(16,185,129,0.10)",
                    customdata=[
                        moeda(v)
                        for v in diario["faturamento"]
                    ],
                    hovertemplate=(
                        "%{customdata}"
                        "<extra>Faturamento</extra>"
                    )
                )
            )

            fig.add_trace(
                go.Scatter(
                    x=diario["data"],
                    y=diario["lucro"],
                    name="Lucro bruto estimado",
                    mode="lines+markers",
                    line=dict(
                        color=AZUL,
                        width=2
                    ),
                    marker=dict(size=4),
                    customdata=[
                        moeda(v)
                        for v in diario["lucro"]
                    ],
                    hovertemplate=(
                        "%{customdata}"
                        "<extra>Lucro bruto</extra>"
                    )
                )
            )

            fig = configurar_grafico(
                fig, 370
            )

            fig.update_layout(
                hovermode="x unified"
            )

            fig.update_yaxes(
                tickprefix="R$ ",
                tickformat=",.0f"
            )

            fig.update_xaxes(
                tickformat="%d/%m",
                hoverformat="%d/%m/%Y",
                showgrid=False
            )

            mostrar_grafico(
                fig,
                "dashboard_financeiro"
            )

    # =====================================
    # CATEGORIAS E HORARIOS
    # =====================================

    secao("Comportamento comercial")

    esquerda, direita = st.columns(2)

    with esquerda:

        with st.container(border=True):

            st.subheader(
                "Receita por categoria"
            )

            st.caption(
                "Participação das categorias "
                "no faturamento."
            )

            categorias = (
                filtrados.groupby(
                    "categoria",
                    as_index=False
                )["receita"]
                .sum()
                .sort_values("receita")
            )

            grafico_ranking(
                categorias,
                "categoria",
                "receita",
                VERDE,
                "dashboard_categorias",
                monetario=True
            )

    with direita:

        with st.container(border=True):

            st.subheader(
                "Horários de pico"
            )

            st.caption(
                "Distribuição das vendas "
                "ao longo do dia."
            )

            horarios = (
                filtrados.groupby(
                    "hora"
                )["venda_id"]
                .nunique()
                .reindex(
                    range(24),
                    fill_value=0
                )
                .reset_index(name="vendas")
            )

            horarios["horario"] = (
                horarios["hora"].apply(
                    lambda h: f"{h:02d}h"
                )
            )

            maior = horarios["vendas"].max()

            fig = go.Figure(
                go.Bar(
                    x=horarios["horario"],
                    y=horarios["vendas"],
                    marker=dict(
                        color=[
                            VERDE
                            if v == maior and v > 0
                            else "#285B50"
                            for v in horarios["vendas"]
                        ],
                        line=dict(width=0)
                    ),
                    hovertemplate=(
                        "%{x}<br>"
                        "<b>%{y} vendas</b>"
                        "<extra></extra>"
                    )
                )
            )

            fig = configurar_grafico(
                fig, 310
            )

            fig.update_xaxes(
                showgrid=False,
                tickangle=-45
            )

            mostrar_grafico(
                fig,
                "dashboard_horarios"
            )

            if maior > 0:

                pico = horarios.loc[
                    horarios["vendas"].idxmax()
                ]

                st.caption(
                    f"Horário de maior movimento: "
                    f"{pico['horario']} · "
                    f"{numero(maior)} vendas."
                )

            else:

                st.caption(
                    "Sem vendas neste período."
                )

    # =====================================
    # DESEMPENHO DOS PRODUTOS
    # =====================================

    secao("Desempenho dos produtos")

    ranking = (
        filtrados.groupby(
            "produto",
            as_index=False
        )
        .agg(
            quantidade=("quantidade", "sum"),
            receita=("receita", "sum")
        )
    )

    esquerda, direita = st.columns(2)

    with esquerda:

        with st.container(border=True):

            st.subheader(
                "Produtos mais vendidos"
            )

            st.caption(
                "Ranking por quantidade "
                "de unidades comercializadas."
            )

            top = (
                ranking.nlargest(
                    8, "quantidade"
                )
                .sort_values("quantidade")
            )

            grafico_ranking(
                top,
                "produto",
                "quantidade",
                AZUL,
                "dashboard_produtos"
            )

    with direita:

        with st.container(border=True):

            st.subheader(
                "Produtos mais rentáveis"
            )

            st.caption(
                "Ranking por contribuição "
                "ao lucro bruto estimado."
            )

            lucro_produtos = (
                filtrados.groupby(
                    "produto",
                    as_index=False
                )["lucro"]
                .sum()
                .nlargest(8, "lucro")
                .sort_values("lucro")
            )

            grafico_ranking(
                lucro_produtos,
                "produto",
                "lucro",
                ROXO,
                "dashboard_rentabilidade",
                monetario=True
            )

    # =====================================
    # INTELIGENCIA DO NEGOCIO
    # =====================================

    secao("Inteligência comercial")

    st.subheader(
        "Recomendações para seu negócio"
    )

    st.caption(
        "Análises automáticas baseadas nos "
        "dados comerciais e na situação atual "
        "do seu negócio."
    )

    criticos = estoque_critico()

    carteira = listar_clientes_analitico()

    inativos = carteira[
        carteira["status"] == "Inativo"
    ]

    esquerda, direita = st.columns(2)

    with esquerda:

        if not criticos.empty:

            nomes = ", ".join(
                criticos["nome"].head(3)
            )

            cartao_insight(
                "outros",
                "Atenção ao estoque",
                f"{len(criticos)} produtos "
                f"em situação crítica. "
                f"Priorize: {nomes}.",
                VERMELHO,
                "Ação prioritária"
            )

        else:

            cartao_insight(
                "outros",
                "Estoque saudável",
                "Nenhum produto abaixo ou no "
                "limite mínimo de estoque.",
                VERDE,
                "Situação favorável"
            )

        if not ranking.empty:

            destaque = (
                ranking.sort_values(
                    "quantidade",
                    ascending=False
                ).iloc[0]
            )

            cartao_insight(
                "vendas",
                "Produto de alta demanda",
                f"{destaque['produto']} lidera "
                f"as vendas com "
                f"{numero(destaque['quantidade'])} "
                "unidades no período.",
                VERDE,
                "Oportunidade comercial"
            )

    with direita:

        if not inativos.empty:

            cartao_insight(
                "clientes",
                "Recuperação de clientes",
                f"{len(inativos)} clientes "
                "estão inativos. Considere "
                "ações de relacionamento "
                "e fidelização.",
                DOURADO,
                "Oportunidade de recuperação"
            )

        else:

            cartao_insight(
                "clientes",
                "Relacionamento com clientes",
                "Nenhum cliente classificado "
                "como inativo atualmente.",
                VERDE,
                "Situação favorável"
            )

        crescimento = variacao(
            "faturamento"
        )

        if crescimento is not None:

            if crescimento < 0:

                cartao_insight(
                    "vendas",
                    "Queda no faturamento",
                    "Redução de "
                    f"{percentual_br(abs(crescimento))} "
                    "em relação ao período anterior.",
                    VERMELHO,
                    "Atenção financeira"
                )

            elif crescimento > 0:

                cartao_insight(
                    "vendas",
                    "Crescimento financeiro",
                    "Aumento de "
                    f"{percentual_br(crescimento)} "
                    "em relação ao período anterior.",
                    VERDE,
                    "Evolução positiva"
                )

            else:

                cartao_insight(
                    "vendas",
                    "Faturamento estável",
                    "O faturamento permaneceu "
                    "no mesmo nível do período "
                    "anterior.",
                    AZUL,
                    "Desempenho estável"
                )

        else:

            cartao_insight(
                "vendas",
                "Comparação financeira",
                "Selecione um período com "
                "histórico anterior para "
                "analisar o crescimento.",
                CINZA,
                "Informação"
            )

    # =====================================
    # SEGMENTACAO DE CLIENTES
    # =====================================

    secao("Relacionamento com clientes")

    with st.container(border=True):

        st.subheader(
            "Carteira de clientes"
        )

        st.caption(
            "Classificação atual baseada "
            "no histórico de relacionamento, "
            "independentemente do período "
            "financeiro selecionado."
        )

        distribuicao = (
            carteira["status"]
            .value_counts()
            .rename_axis("status")
            .reset_index(name="quantidade")
        )

        esquerda, direita = st.columns(
            [1, 1]
        )

        with esquerda:

            if distribuicao.empty:

                st.info(
                    "Nenhum cliente cadastrado."
                )

            else:

                fig = px.pie(
                    distribuicao,
                    names="status",
                    values="quantidade",
                    hole=0.76,
                    color="status",
                    color_discrete_map=(
                        CORES_CLIENTES
                    )
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    marker=dict(
                        line=dict(
                            color="#151E2C",
                            width=3
                        )
                    ),
                    hovertemplate=(
                        "%{label}<br>"
                        "<b>%{value} clientes</b>"
                        "<br>%{percent}"
                        "<extra></extra>"
                    )
                )

                fig = configurar_grafico(
                    fig, 300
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
                                f"<b>{len(carteira)}</b>"
                            ),
                            x=0.5,
                            y=0.55,
                            font=dict(
                                size=30,
                                color="#F1F5F9"
                            ),
                            showarrow=False
                        ),
                        dict(
                            text="CLIENTES",
                            x=0.5,
                            y=0.42,
                            font=dict(
                                size=10,
                                color="#94A3B8"
                            ),
                            showarrow=False
                        )
                    ]
                )

                mostrar_grafico(
                    fig,
                    "dashboard_clientes"
                )

        with direita:

            for status in [
                "Ativo",
                "Inativo",
                "Novo",
                "Sem compras"
            ]:

                quantidade = len(
                    carteira[
                        carteira["status"] == status
                    ]
                )

                cartao_segmento(
                    status,
                    quantidade,
                    len(carteira)
                )

    st.caption(
        "Gestão Avante · Business Intelligence "
        "e gestão empresarial orientada por dados."
    )
