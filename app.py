import streamlit as st
import plotly.express as px

from pdv import exibir_pdv

from sidebar import exibir_sidebar

from identidade import exibir_marca, FAVICON

from missoes_inteligentes import (
    sincronizar_missoes_inteligentes
)

from bigdata import exibir_bigdata

from dashboard import exibir_dashboard

from styles import aplicar_estilo

from styles_produtos import aplicar_estilo_produtos

from analytics import listar_clientes_analitico

from components import (
    cartao_missao,
    cartao_produto,
    cartao_cliente
)

from categorias import (
    CATEGORIAS,
    sugerir_categoria,
    obter_visual_categoria
)

from ranks import (
    exibir_classificacao,
    exibir_jornada
)

from metas import sincronizar_metas

from missions import (
    sincronizar_missoes,
    listar_missoes,
    obter_progresso
)

from database import criar_tabelas

from gestao import (
    listar_produtos,
    listar_clientes,
    cadastrar_produto,
    cadastrar_cliente,
    repor_estoque,
    registrar_venda,
    listar_vendas
)

from analytics import (
    indicadores,
    faturamento_diario,
    produtos_mais_vendidos,
    horarios_de_pico,
    faturamento_por_categoria,
    estoque_critico,
    produtos_menos_vendidos
)

st.set_page_config(
    page_title="Gestão Avante",
    page_icon=str(FAVICON),
    layout="wide"
)

aplicar_estilo()

aplicar_estilo_produtos()

criar_tabelas()

missoes_concluidas, xp_ganho = sincronizar_missoes()

sincronizar_metas()

sincronizar_missoes_inteligentes()

def moeda(valor):
    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


pagina = exibir_sidebar()


if pagina == "Dashboard":

    exibir_dashboard()


elif pagina == "Produtos":

    st.title("Gestão de produtos")

    st.caption(
        "Controle seu estoque com inteligência."
    )

    df = listar_produtos()

    criticos = df[
        df["estoque"] <= df["estoque_minimo"]
    ]

    valor_estoque = (
        df["estoque"] * df["custo"]
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Produtos cadastrados",
        len(df)
    )

    col2.metric(
        "Unidades em estoque",
        int(df["estoque"].sum())
    )

    col3.metric(
        "Produtos críticos",
        len(criticos)
    )

    col4.metric(
        "Valor em estoque (custo)",
        moeda(valor_estoque)
    )

    st.divider()

    aba1, aba2, aba3 = st.tabs([
        "Catálogo de produtos",
        "Cadastrar produto",
        "Repor estoque"
    ])

    with aba1:

        col1, col2, col3 = st.columns([2, 1, 1])

        pesquisa = col1.text_input(
            "Pesquisar produto",
            placeholder="Ex.: Arroz, leite, café..."
        )

        categoria = col2.selectbox(
            "Categoria",
            ["Todas"] + list(CATEGORIAS.keys())
        )

        situacao = col3.selectbox(
            "Situação do estoque",
            [
                "Todos",
                "Regular",
                "Crítico",
                "Sem estoque"
            ]
        )

        filtrados = df.copy()

        if pesquisa:

            filtrados = filtrados[
                filtrados["nome"].str.contains(
                    pesquisa,
                    case=False,
                    regex=False
                )
            ]

        if categoria != "Todas":

            filtrados = filtrados[
                filtrados["categoria"] == categoria
            ]

        if situacao == "Regular":

            filtrados = filtrados[
                filtrados["estoque"]
                > filtrados["estoque_minimo"]
            ]

        elif situacao == "Crítico":

            filtrados = filtrados[
                (filtrados["estoque"] > 0)
                &
                (
                    filtrados["estoque"]
                    <= filtrados["estoque_minimo"]
                )
            ]

        elif situacao == "Sem estoque":

            filtrados = filtrados[
                filtrados["estoque"] == 0
            ]

        st.caption(
            f"{len(filtrados)} produtos encontrados"
        )

        visualizacao = st.radio(
            "Modo de visualização",
            ["Cartões", "Tabela"],
            horizontal=True
        )

        if filtrados.empty:

            st.info("Nenhum produto encontrado.")

        elif visualizacao == "Cartões":

            colunas = st.columns(3)

            for indice, (_, produto) in enumerate(
                filtrados.iterrows()
            ):

                with colunas[indice % 3]:

                    cartao_produto(produto)

        else:

            tabela = filtrados.copy()

            tabela["preco"] = tabela["preco"].apply(moeda)
            tabela["custo"] = tabela["custo"].apply(moeda)

            tabela = tabela.rename(columns={
                "id": "Código",
                "nome": "Produto",
                "categoria": "Categoria",
                "preco": "Preço de venda",
                "custo": "Custo",
                "estoque": "Estoque",
                "estoque_minimo": "Estoque mínimo"
            })

            st.dataframe(
                tabela,
                hide_index=True,
                use_container_width=True
            )

    with aba2:

        st.subheader("Novo produto")

        st.caption(
            "Preencha os dados para adicionar "
            "um produto ao seu catálogo."
        )

        nome = st.text_input(
            "Nome do produto",
            placeholder="Ex.: Arroz integral 1kg",
            key="novo_produto_nome"
        )

        sugestao = sugerir_categoria(nome)

        if (
            st.session_state.get(
                "nome_categoria_anterior"
            ) != nome
        ):

            st.session_state["categoria_novo_produto"] = (
                sugestao
            )

            st.session_state["nome_categoria_anterior"] = (
                nome
            )

        categoria_nova = st.selectbox(
            "Categoria do produto",
            list(CATEGORIAS.keys()),
            key="categoria_novo_produto"
        )

        visual = obter_visual_categoria(
            categoria_nova
        )

        st.info(
            f"{visual['icone']} "
            f"Categoria selecionada: {categoria_nova}"
        )

        with st.form("form_produto"):

            col1, col2 = st.columns(2)

            preco = col1.number_input(
                "Preço de venda (R$)",
                min_value=0.0,
                step=0.10
            )

            custo = col2.number_input(
                "Preço de custo (R$)",
                min_value=0.0,
                step=0.10
            )

            estoque = col1.number_input(
                "Estoque inicial",
                min_value=0,
                step=1
            )

            estoque_minimo = col2.number_input(
                "Estoque mínimo",
                min_value=0,
                value=10,
                step=1
            )

            if st.form_submit_button(
                "Cadastrar produto",
                type="primary"
            ):

                try:

                    cadastrar_produto(
                        nome,
                        categoria_nova,
                        preco,
                        custo,
                        estoque,
                        estoque_minimo
                    )

                    st.success(
                        "Produto cadastrado com sucesso!"
                    )

                except Exception as erro:

                    st.error(str(erro))

    with aba3:

        st.subheader("Reposição de estoque")

        df_atualizado = listar_produtos()

        opcoes = {
            int(p["id"]): p.to_dict()
            for _, p in df_atualizado.iterrows()
        }

        if not opcoes:

            st.info("Cadastre um produto primeiro.")

        else:

            produto_id = st.selectbox(
                "Selecione o produto",
                options=list(opcoes.keys()),
                format_func=lambda x: (
                    f"{obter_visual_categoria(opcoes[x]['categoria'])['icone']} "
                    f"{opcoes[x]['nome']} — "
                    f"Estoque: {opcoes[x]['estoque']}"
                )
            )

            produto = opcoes[produto_id]

            cartao_produto(produto)

            quantidade = st.number_input(
                "Quantidade para reposição",
                min_value=1,
                step=1
            )

            st.metric(
                "Estoque após reposição",
                int(produto["estoque"]) + quantidade
            )

            if st.button(
                "Confirmar reposição",
                type="primary"
            ):

                try:

                    repor_estoque(
                        produto_id,
                        quantidade
                    )

                    st.success(
                        "Estoque atualizado com sucesso!"
                    )

                except Exception as erro:

                    st.error(str(erro))


elif pagina == "Clientes":

    st.title("Gestão de clientes")

    st.caption(
        "Conheça seus clientes e fortaleça "
        "seus relacionamentos."
    )

    df = listar_clientes_analitico()

    total_clientes = len(df)

    ativos = len(
        df[df["status"] == "Ativo"]
    )

    inativos = len(
        df[df["status"] == "Inativo"]
    )

    novos = len(
        df[df["status"] == "Novo"]
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total de clientes",
        total_clientes
    )

    col2.metric(
        "Clientes ativos",
        ativos
    )

    col3.metric(
        "Clientes inativos",
        inativos
    )

    col4.metric(
        "Novos clientes",
        novos
    )

    st.divider()

    aba1, aba2 = st.tabs([
        "Carteira de clientes",
        "Cadastrar cliente"
    ])

    with aba1:

        col1, col2, col3 = st.columns([2, 1, 1])

        pesquisa = col1.text_input(
            "Pesquisar cliente",
            placeholder="Nome ou telefone..."
        )

        situacao = col2.selectbox(
            "Classificação",
            [
                "Todos",
                "Ativo",
                "Inativo",
                "Novo",
                "Sem compras"
            ]
        )

        ordenacao = col3.selectbox(
            "Ordenar por",
            [
                "Nome",
                "Maior valor gasto",
                "Mais compras",
                "Maior ticket médio",
                "Compra mais recente"
            ]
        )

        filtrados = df.copy()

        if pesquisa:

            filtro_nome = (
                filtrados["nome"]
                .fillna("")
                .str.contains(
                    pesquisa,
                    case=False,
                    regex=False
                )
            )

            filtro_telefone = (
                filtrados["telefone"]
                .fillna("")
                .str.contains(
                    pesquisa,
                    case=False,
                    regex=False
                )
            )

            filtrados = filtrados[
                filtro_nome | filtro_telefone
            ]

        if situacao != "Todos":

            filtrados = filtrados[
                filtrados["status"] == situacao
            ]

        if ordenacao == "Maior valor gasto":

            filtrados = filtrados.sort_values(
                "total_gasto",
                ascending=False
            )

        elif ordenacao == "Mais compras":

            filtrados = filtrados.sort_values(
                "compras",
                ascending=False
            )

        elif ordenacao == "Maior ticket médio":

            filtrados = filtrados.sort_values(
                "ticket_medio",
                ascending=False
            )

        elif ordenacao == "Compra mais recente":

            filtrados = filtrados.sort_values(
                "ultima_compra",
                ascending=False
            )

        else:

            filtrados = filtrados.sort_values(
                "nome"
            )

        st.caption(
            f"{len(filtrados)} clientes encontrados"
        )

        visualizacao = st.radio(
            "Modo de visualização",
            ["Cartões", "Tabela"],
            horizontal=True
        )

        if filtrados.empty:

            st.info(
                "Nenhum cliente encontrado."
            )

        elif visualizacao == "Cartões":

            por_pagina = 12

            total_paginas = max(
                1,
                (
                    len(filtrados) +
                    por_pagina - 1
                ) // por_pagina
            )

            chave_filtros = (
                pesquisa,
                situacao,
                ordenacao
            )

            if (
                st.session_state.get(
                    "filtros_clientes"
                ) != chave_filtros
            ):

                st.session_state[
                    "pagina_clientes"
                ] = 1

                st.session_state[
                    "filtros_clientes"
                ] = chave_filtros

            pagina_atual = st.number_input(
                "Página",
                min_value=1,
                max_value=total_paginas,
                step=1,
                key="pagina_clientes"
            )

            inicio = (
                pagina_atual - 1
            ) * por_pagina

            fim = inicio + por_pagina

            clientes_pagina = filtrados.iloc[
                inicio:fim
            ]

            st.caption(
                f"Exibindo {inicio + 1} a "
                f"{min(fim, len(filtrados))} "
                f"de {len(filtrados)} clientes"
            )

            colunas = st.columns(3)

            for indice, (_, cliente) in enumerate(
                clientes_pagina.iterrows()
            ):

                with colunas[indice % 3]:

                    cartao_cliente(cliente)

        else:

            tabela = filtrados.copy()

            tabela["total_gasto"] = (
                tabela["total_gasto"].apply(moeda)
            )

            tabela["ticket_medio"] = (
                tabela["ticket_medio"].apply(moeda)
            )

            tabela = tabela.rename(columns={
                "id": "Código",
                "nome": "Cliente",
                "telefone": "Telefone",
                "data_cadastro": "Cadastro",
                "compras": "Compras",
                "total_gasto": "Total gasto",
                "ticket_medio": "Ticket médio",
                "ultima_compra": "Última compra",
                "status": "Classificação"
            })

            st.dataframe(
                tabela,
                hide_index=True,
                use_container_width=True
            )

    with aba2:

        st.subheader("Novo cliente")

        st.caption(
            "Amplie sua carteira de clientes "
            "e acompanhe sua evolução."
        )

        if st.session_state.pop(
            "cliente_cadastrado", False
        ):

            st.success(
                "Cliente cadastrado com sucesso!"
            )

        with st.form(
            "form_cliente",
            clear_on_submit=True
        ):

            nome = st.text_input(
                "Nome completo",
                placeholder="Digite o nome do cliente"
            )

            telefone = st.text_input(
                "Telefone",
                placeholder="(91) 99999-9999"
            )

            st.caption(
                "O telefone é opcional."
            )

            cadastrar = st.form_submit_button(
                "Cadastrar cliente",
                type="primary"
            )

            if cadastrar:

                try:

                    cadastrar_cliente(
                        nome,
                        telefone
                    )

                    st.session_state[
                        "cliente_cadastrado"
                    ] = True

                    st.rerun()

                except Exception as erro:

                    st.error(str(erro))



elif pagina == "Vendas":

    exibir_pdv()


elif pagina == "Missões":

    st.title("Central de Missões")

    st.caption(
    "Transforme desafios do seu negócio "
    "em oportunidades de evolução."
)

    pendentes = listar_missoes("Pendente")
    concluidas = listar_missoes("Concluída")
    progresso = obter_progresso()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Missões disponíveis",
        len(pendentes)
    )

    col2.metric(
        "Missões concluídas",
        len(concluidas)
    )

    col3.metric(
        "Experiência acumulada",
        f"{progresso['xp']} XP"
    )

    st.divider()

    aba1, aba2 = st.tabs([
        "Missões disponíveis",
        "Histórico de conquistas"
    ])

    with aba1:

        filtro = st.selectbox(
    "Categoria da missão",
    [
        "Todas",
        "Estoque",
        "Vendas",
        "Clientes",
        "Faturamento",
        "Ticket médio",
        "Fidelização"
    ]
)

        if filtro != "Todas":

            pendentes = pendentes[
                pendentes["tipo"] == filtro
            ]

        if pendentes.empty:

            st.success(
                "Nenhuma missão pendente."
            )

        for _, missao in pendentes.iterrows():

            cartao_missao(missao)

    with aba2:

        if concluidas.empty:

            st.info(
                "Nenhuma missão concluída ainda."
            )

        for _, missao in concluidas.iterrows():

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                col1.subheader(
                    f"✅ {missao['titulo']}"
                )

                col1.caption(
                    f"Categoria: {missao['tipo']}"
                )

                col2.metric(
                    "Recompensa",
                    f"+{missao['recompensa_xp']} XP"
                )

                st.caption(
                    f"Concluída em: "
                    f"{missao['data_conclusao']}"
                )



elif pagina == "Meu progresso":

    st.title("Minha evolução")

    st.caption(
        "Cada conquista transforma seu negócio."
    )

    progresso = obter_progresso()

    concluidas = listar_missoes("Concluída")

    nivel = progresso["nivel"]
    xp = progresso["xp"]

    exibir_classificacao(progresso)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Experiência total",
        f"{xp} XP"
    )

    col2.metric(
        "Missões concluídas",
        len(concluidas)
    )

    col3.metric(
        "Nível atual",
        nivel
    )

    st.divider()

    st.subheader("Jornada de evolução")

    st.caption(
        "Conquiste novas classificações "
        "ao melhorar a gestão do seu negócio."
    )

    exibir_jornada(nivel)

    st.divider()

    st.subheader("Minhas conquistas")

    if len(concluidas) >= 1:

        st.success(
            "🏅 Primeira missão concluída"
        )

    else:

        st.info(
            "🔒 Conclua sua primeira missão"
        )

    if len(concluidas) >= 5:

        st.success(
            "🏅 Gestor em ação"
        )

    else:

        st.info(
            "🔒 Conclua cinco missões"
        )

    if nivel >= 3:

        st.success(
            "🏅 Evolução empresarial"
        )

    else:

        st.info(
            "🔒 Alcance o nível 3"
        )
elif pagina == "Big Data":

    exibir_bigdata()