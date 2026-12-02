
import streamlit as st
import pandas as pd

from html import escape
from icones import icone_svg

from gestao import (
    listar_produtos,
    listar_clientes,
    listar_vendas,
    registrar_venda
)

from categorias import (
    CATEGORIAS,
    normalizar,
    obter_visual_categoria,
    icone_categoria
)


# =========================================
# FORMATACAO MONETARIA
# =========================================

def moeda(valor):

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# =========================================
# ESTILOS DO PDV
# =========================================

def aplicar_estilo_pdv():

    st.html("""
<style>

.avante-pdv-card {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 12px;
    padding: 14px;
    min-height: 112px;
    box-sizing: border-box;
    transition: border-color 0.2s ease,
                background 0.2s ease,
                box-shadow 0.2s ease;
}

.avante-pdv-card:hover {
    border-color: #475569;
    background: #192536;
    box-shadow: 0 4px 16px #00000020;
}

.avante-pdv-cabecalho {
    display: flex;
    align-items: center;
    gap: 12px;
}

.avante-pdv-icone {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    background: var(--categoria-cor)18;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.avante-pdv-nome {
    font-size: 14px;
    font-weight: 700;
    color: #F1F5F9;
    overflow-wrap: anywhere;
}

.avante-pdv-categoria {
    font-size: 11px;
    color: #94A3B8;
    margin-top: 4px;
}

.avante-pdv-detalhes {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    margin-top: 14px;
    gap: 8px;
}

.avante-pdv-preco {
    font-size: 19px;
    font-weight: 800;
    color: #34D399;
}

.avante-pdv-estoque {
    font-size: 11px;
    font-weight: 500;
}

.avante-carrinho-vazio {
    text-align: center;
    padding: 35px 10px;
    color: #94A3B8;
}

.avante-carrinho-vazio-icone {
    width: 64px;
    height: 64px;
    border-radius: 16px;
    background: #1E293B;
    border: 1px solid #334155;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 14px;
}

.avante-carrinho-titulo {
    font-size: 16px;
    font-weight: 700;
    color: #E2E8F0;
}

.avante-carrinho-descricao {
    font-size: 12px;
    margin-top: 6px;
}

.avante-carrinho-item {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #F1F5F9;
    font-size: 14px;
    font-weight: 700;
}

.avante-total-venda {
    background: linear-gradient(
        135deg,
        #10B98116,
        #10B98106
    );
    border: 1px solid #10B98135;
    border-radius: 12px;
    padding: 20px;
    margin: 10px 0;
}

.avante-total-legenda {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}

.avante-total-valor {
    font-size: 32px;
    font-weight: 800;
    color: #34D399;
    margin-top: 6px;
    letter-spacing: -1px;
}

</style>
""")


# =========================================
# CONTROLE DO CARRINHO
# =========================================

def adicionar_produto(produto_id, estoque):

    carrinho = st.session_state["pdv_carrinho"]

    quantidade = carrinho.get(produto_id, 0)

    if quantidade < estoque:

        carrinho[produto_id] = quantidade + 1


def remover_produto(produto_id):

    carrinho = st.session_state["pdv_carrinho"]

    if produto_id in carrinho:

        carrinho[produto_id] -= 1

        if carrinho[produto_id] <= 0:

            del carrinho[produto_id]


def limpar_carrinho():

    st.session_state["pdv_carrinho"] = {}


# =========================================
# CARTAO DE PRODUTO
# =========================================

def cartao_pdv(produto):

    nome = escape(str(produto["nome"]))

    categoria = escape(
        str(produto["categoria"])
    )

    visual = obter_visual_categoria(
        produto["categoria"]
    )

    icone = icone_categoria(
        produto["categoria"],
        26
    )

    cor = visual["cor"]

    preco = moeda(produto["preco"])

    estoque = int(produto["estoque"])

    estoque_minimo = int(
        produto["estoque_minimo"]
    )

    if estoque == 0:

        cor_estoque = "#F87171"

    elif estoque <= estoque_minimo:

        cor_estoque = "#FBBF24"

    else:

        cor_estoque = "#34D399"

    st.html(f"""
<div class="avante-pdv-card">

    <div class="avante-pdv-cabecalho">

        <div class="avante-pdv-icone"
             style="
                background:{cor}15;
                border:1px solid {cor}30;
             ">

            {icone}

        </div>

        <div style="min-width:0;">

            <div class="avante-pdv-nome">
                {nome}
            </div>

            <div class="avante-pdv-categoria">
                {categoria}
            </div>

        </div>

    </div>

    <div class="avante-pdv-detalhes">

        <span class="avante-pdv-preco">
            {preco}
        </span>

        <span class="avante-pdv-estoque"
              style="color:{cor_estoque};">

            {estoque} disponíveis

        </span>

    </div>

</div>
""")


# =========================================
# CARRINHO VAZIO
# =========================================

def exibir_carrinho_vazio():

    icone = icone_svg(
        "carrinho",
        "#94A3B8",
        32
    )

    st.html(f"""
<div class="avante-carrinho-vazio">

    <div class="avante-carrinho-vazio-icone">

        {icone}

    </div>

    <div class="avante-carrinho-titulo">

        Carrinho vazio

    </div>

    <div class="avante-carrinho-descricao">

        Adicione produtos do catálogo
        para iniciar uma venda.

    </div>

</div>
""")


# =========================================
# TOTAL DA VENDA
# =========================================

def exibir_total_venda(total):

    st.html(f"""
<div class="avante-total-venda">

    <div class="avante-total-legenda">

        TOTAL DA VENDA

    </div>

    <div class="avante-total-valor">

        {moeda(total)}

    </div>

</div>
""")


# =========================================
# CENTRAL DE VENDAS
# =========================================

def exibir_pdv():

    aplicar_estilo_pdv()

    if "pdv_carrinho" not in st.session_state:

        st.session_state["pdv_carrinho"] = {}

    st.title("Central de vendas")

    st.caption(
        "Registre vendas e acompanhe "
        "suas operações comerciais."
    )

    mensagem = st.session_state.pop(
        "pdv_mensagem",
        None
    )

    if mensagem:

        st.success(mensagem)

    produtos = listar_produtos()

    clientes = listar_clientes()

    catalogo = {
        int(produto["id"]): produto.to_dict()
        for _, produto in produtos.iterrows()
    }

    aba1, aba2 = st.tabs([
        "Nova venda",
        "Histórico de vendas"
    ])

    with aba1:

        coluna_catalogo, coluna_carrinho = (
            st.columns(
                [3, 2],
                gap="large"
            )
        )

        # =================================
        # CATALOGO
        # =================================

        with coluna_catalogo:

            st.subheader(
                "Catálogo de produtos"
            )

            col1, col2 = st.columns([2, 1])

            pesquisa = col1.text_input(
                "Buscar produto",
                placeholder="Nome do produto...",
                key="pdv_pesquisa"
            )

            categoria = col2.selectbox(
                "Categoria",
                ["Todas"] + list(
                    CATEGORIAS.keys()
                ),
                key="pdv_categoria"
            )

            filtrados = produtos.copy()

            if pesquisa:

                filtrados = filtrados[
                    filtrados["nome"]
                    .apply(normalizar)
                    .str.contains(
                        normalizar(pesquisa),
                        regex=False
                    )
                ]

            if categoria != "Todas":

                filtrados = filtrados[
                    filtrados["categoria"]
                    == categoria
                ]

            filtrados = filtrados[
                filtrados["estoque"] > 0
            ]

            st.caption(
                f"{len(filtrados)} "
                "produtos disponíveis"
            )

            if filtrados.empty:

                st.info(
                    "Nenhum produto disponível "
                    "com esses filtros."
                )

            colunas = st.columns(2)

            for indice, (_, produto) in enumerate(
                filtrados.iterrows()
            ):

                produto_id = int(
                    produto["id"]
                )

                estoque = int(
                    produto["estoque"]
                )

                quantidade_carrinho = (
                    st.session_state[
                        "pdv_carrinho"
                    ].get(produto_id, 0)
                )

                with colunas[indice % 2]:

                    cartao_pdv(produto)

                    st.button(
                        "Adicionar",
                        icon=":material/add:",
                        key=f"pdv_add_{produto_id}",
                        use_container_width=True,
                        disabled=(
                            quantidade_carrinho
                            >= estoque
                        ),
                        on_click=adicionar_produto,
                        args=(
                            produto_id,
                            estoque
                        )
                    )

        # =================================
        # CARRINHO
        # =================================

        with coluna_carrinho:

            st.subheader(
                "Carrinho de compras"
            )

            opcoes_clientes = {
                0: "Consumidor final"
            }

            for _, cliente in clientes.iterrows():

                opcoes_clientes[
                    int(cliente["id"])
                ] = (
                    f"{cliente['nome']} "
                    f"— #{cliente['id']}"
                )

            cliente_id = st.selectbox(
                "Cliente",
                options=list(
                    opcoes_clientes.keys()
                ),
                format_func=lambda x: (
                    opcoes_clientes[x]
                ),
                key="pdv_cliente"
            )

            carrinho = st.session_state[
                "pdv_carrinho"
            ]

            total = 0

            total_unidades = 0

            estoque_valido = True

            with st.container(border=True):

                if not carrinho:

                    exibir_carrinho_vazio()

                else:

                    for produto_id, quantidade in list(
                        carrinho.items()
                    ):

                        produto = catalogo.get(
                            produto_id
                        )

                        if produto is None:

                            estoque_valido = False

                            st.warning(
                                "Produto indisponível."
                            )

                            st.button(
                                "Remover produto",
                                key=(
                                    f"pdv_indisponivel_"
                                    f"{produto_id}"
                                ),
                                on_click=remover_produto,
                                args=(produto_id,)
                            )

                            continue

                        subtotal = (
                            produto["preco"]
                            * quantidade
                        )

                        total += subtotal

                        total_unidades += quantidade

                        if quantidade > produto["estoque"]:

                            estoque_valido = False

                            st.warning(
                                f"Estoque insuficiente: "
                                f"{produto['nome']}"
                            )

                        icone = icone_categoria(
                            produto["categoria"],
                            22
                        )

                        nome = escape(
                            str(produto["nome"])
                        )

                        st.html(f"""
<div class="avante-carrinho-item">

    {icone}

    <span>{nome}</span>

</div>
""")

                        st.caption(
                            f"{moeda(produto['preco'])}"
                            " por unidade"
                        )

                        c1, c2, c3, c4 = st.columns(
                            [1, 1, 1, 2]
                        )

                        c1.button(
                            "−",
                            key=f"pdv_menos_{produto_id}",
                            on_click=remover_produto,
                            args=(produto_id,),
                            use_container_width=True
                        )

                        c2.markdown(
                            f"**{quantidade}**"
                        )

                        c3.button(
                            "+",
                            key=f"pdv_mais_{produto_id}",
                            on_click=adicionar_produto,
                            args=(
                                produto_id,
                                int(produto["estoque"])
                            ),
                            disabled=(
                                quantidade
                                >= produto["estoque"]
                            ),
                            use_container_width=True
                        )

                        c4.markdown(
                            f"**{moeda(subtotal)}**"
                        )

                        st.divider()

                st.caption(
                    f"{total_unidades} unidades "
                    "no carrinho"
                )

                exibir_total_venda(total)

                finalizar = st.button(
                    "Finalizar venda",
                    icon=":material/check_circle:",
                    type="primary",
                    use_container_width=True,
                    disabled=(
                        not carrinho
                        or not estoque_valido
                    ),
                    key="pdv_finalizar"
                )

                if finalizar:

                    itens = [
                        {
                            "produto_id": produto_id,
                            "quantidade": quantidade
                        }
                        for produto_id, quantidade
                        in carrinho.items()
                    ]

                    try:

                        venda_id, valor = registrar_venda(
                            cliente_id
                            if cliente_id
                            else None,
                            itens
                        )

                    except Exception as erro:

                        st.error(str(erro))

                    else:

                        limpar_carrinho()

                        st.session_state[
                            "pdv_mensagem"
                        ] = (
                            f"Venda #{venda_id} registrada "
                            f"com sucesso! "
                            f"Total: {moeda(valor)}"
                        )

                        st.rerun()

                st.button(
                    "Limpar carrinho",
                    icon=":material/delete:",
                    use_container_width=True,
                    on_click=limpar_carrinho,
                    disabled=not carrinho,
                    key="pdv_limpar"
                )

    with aba2:

        exibir_historico()


# =========================================
# HISTORICO DE VENDAS
# =========================================

def exibir_historico():

    st.subheader("Histórico de vendas")

    vendas = listar_vendas()

    if vendas.empty:

        st.info(
            "Nenhuma venda registrada."
        )

        return

    vendas["data_hora"] = pd.to_datetime(
        vendas["data_hora"],
        errors="coerce"
    )

    col1, col2 = st.columns([2, 1])

    pesquisa = col1.text_input(
        "Buscar venda",
        placeholder="Nome do cliente ou código...",
        key="pdv_historico_busca"
    )

    periodo = col2.selectbox(
        "Período",
        [
            "Todo o histórico",
            "Hoje",
            "Últimos 7 dias",
            "Últimos 30 dias"
        ],
        key="pdv_historico_periodo"
    )

    filtrados = vendas.copy()

    hoje = pd.Timestamp.now().normalize()

    if periodo == "Hoje":

        inicio = hoje

    elif periodo == "Últimos 7 dias":

        inicio = hoje - pd.Timedelta(
            days=6
        )

    elif periodo == "Últimos 30 dias":

        inicio = hoje - pd.Timedelta(
            days=29
        )

    else:

        inicio = None

    if inicio is not None:

        filtrados = filtrados[
            (filtrados["data_hora"] >= inicio)
            &
            (
                filtrados["data_hora"]
                < hoje + pd.Timedelta(days=1)
            )
        ]

    if pesquisa:

        filtro_cliente = (
            filtrados["cliente"]
            .fillna("")
            .str.contains(
                pesquisa,
                case=False,
                regex=False
            )
        )

        filtro_codigo = (
            filtrados["id"]
            .astype(str)
            .str.contains(
                pesquisa,
                regex=False
            )
        )

        filtrados = filtrados[
            filtro_cliente | filtro_codigo
        ]

    total = filtrados["total"].sum()

    quantidade = len(filtrados)

    ticket = (
        total / quantidade
        if quantidade
        else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Vendas no período",
        quantidade
    )

    c2.metric(
        "Faturamento",
        moeda(total)
    )

    c3.metric(
        "Ticket médio",
        moeda(ticket)
    )

    if filtrados.empty:

        st.info(
            "Nenhuma venda encontrada."
        )

        return

    tabela = filtrados.copy()

    tabela["data_hora"] = (
        tabela["data_hora"]
        .dt.strftime("%d/%m/%Y %H:%M")
    )

    tabela["total"] = (
        tabela["total"].apply(moeda)
    )

    tabela = tabela.rename(columns={
        "id": "Venda",
        "data_hora": "Data e hora",
        "cliente": "Cliente",
        "unidades": "Unidades",
        "total": "Valor total"
    })

    st.dataframe(
        tabela,
        hide_index=True,
        use_container_width=True
    )
