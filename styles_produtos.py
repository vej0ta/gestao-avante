import streamlit as st


def aplicar_estilo_produtos():

    st.html("""
<style>

.produto-card {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 20px;
    margin-bottom: 12px;
    box-sizing: border-box;
    transition: border-color 0.2s ease,
                transform 0.2s ease;
}

.produto-card:hover {
    border-color: #10B981;
    transform: translateY(-3px);
}

.produto-cabecalho {
    display: flex;
    align-items: center;
    gap: 14px;
    min-height: 65px;
}

.produto-icone {
    width: 58px;
    height: 58px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30px;
    flex-shrink: 0;
}

.produto-nome {
    color: #F1F5F9;
    font-size: 17px;
    font-weight: 700;
}

.produto-categoria {
    color: #94A3B8;
    font-size: 12px;
    margin-top: 4px;
}

.produto-detalhes {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    margin-top: 22px;
    margin-bottom: 18px;
}

.produto-legenda {
    font-size: 11px;
    color: #94A3B8;
}

.produto-preco {
    font-size: 23px;
    font-weight: 800;
    color: #34D399;
}

.produto-custo {
    font-size: 17px;
    color: #CBD5E1;
    font-weight: 600;
}

.produto-rodape {
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    border-top: 1px solid #334155;
    padding-top: 14px;
    font-size: 12px;
    color: #CBD5E1;
}

@media (prefers-reduced-motion: reduce) {

    .produto-card {
        transition: none;
    }

    .produto-card:hover {
        transform: none;
    }
}

</style>
""")
