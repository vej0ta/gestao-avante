import streamlit as st
from html import escape
from identidade import exibir_marca
from missions import obter_progresso, listar_missoes
from ranks import CLASSIFICACOES, carregar_emblema


def estilo_sidebar(pendentes):
    pendentes = max(0, int(pendentes))
    contador = str(pendentes) if pendentes <= 99 else '99+'
    cor = '#C4B5FD' if pendentes else '#94A3B8'
    fundo = '#8B5CF625' if pendentes else '#334155'
    borda = '#8B5CF660' if pendentes else '#475569'
    brilho = '0 0 10px #8B5CF625' if pendentes else 'none'
    st.html('''
<style>
[data-testid="stSidebar"] {
    background: #101722 !important;
    border-right: 1px solid #263244;
}
[data-testid="stSidebar"] .st-key-nav_comercial,
[data-testid="stSidebar"] .st-key-nav_evolucao,
[data-testid="stSidebar"] .st-key-nav_tecnologia {
    gap: 3px !important;
}
[data-testid="stSidebar"] .stButton button {
    position: relative;
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px;
    min-height: 36px !important;
    padding: 8px 12px !important;
    color: #CBD5E1;
    transition: background .18s ease, border-color .18s ease, color .18s ease;
    justify-content: flex-start !important;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton button > div {
    justify-content: flex-start !important;
    text-align: left !important;
    flex: 1;
}
[data-testid="stSidebar"] .stButton button p {
    font-size: 14px !important;
    font-weight: 500;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: #1A2534;
    border-color: #263244;
    color: #F1F5F9;
}
[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background: #10B98115;
    color: #34D399;
    border: 1px solid #10B98125;
    border-left: 3px solid #10B981;
}
[data-testid="stSidebar"] .stButton button[kind="primary"] p {
    font-weight: 650;
}
[data-testid="stSidebar"] .st-key-nav_missoes button {
    padding-right: 64px !important;
}
[data-testid="stSidebar"] .st-key-nav_missoes button::after {
    content: "__CONTADOR__";
    position: absolute;
    right: 11px;
    top: 50%;
    transform: translateY(-50%);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 26px;
    height: 22px;
    padding: 0 7px;
    box-sizing: border-box;
    border-radius: 999px;
    background: __FUNDO__;
    border: 1px solid __BORDA__;
    color: __COR__;
    box-shadow: __BRILHO__;
    font-size: 11px;
    font-weight: 800;
    line-height: 1;
    font-variant-numeric: tabular-nums;
    pointer-events: none;
}
.sidebar-secao {
    color: #94A3B8;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.4px;
    padding: 6px 10px 3px;
}
.sidebar-perfil {
    background: linear-gradient(145deg, #192332, #131B27);
    border: 1px solid #2A3547;
    border-radius: 12px;
    padding: 12px;
    margin-top: 4px;
}
.sidebar-rank { display: flex; align-items: center; gap: 10px; }
.sidebar-emblema {
    width: 58px; height: 58px; object-fit: contain;
    mix-blend-mode: lighten; flex-shrink: 0;
}
.sidebar-material {
    color: var(--rank-cor); font-size: 10px;
    font-weight: 700; letter-spacing: 1px;
}
.sidebar-titulo-rank {
    color: #F1F5F9; font-size: 15px; font-weight: 700;
    margin-top: 4px; line-height: 1.4;
}
.sidebar-divisor { height: 1px; background: #263244; margin: 10px 0; }
.sidebar-xp-legenda {
    display: flex; justify-content: space-between;
    color: #94A3B8; font-size: 11px; margin-bottom: 9px;
}
.sidebar-xp-barra {
    height: 6px; background: #2A3547;
    border-radius: 20px; overflow: hidden;
}
.sidebar-xp-preenchimento {
    height: 100%; border-radius: 20px;
    background: linear-gradient(90deg, #8B5CF6, #C084FC);
    transition: width .4s ease;
}
.sidebar-xp-total {
    color: #A78BFA; font-size: 21px; font-weight: 800;
    letter-spacing: -.5px; margin-top: 4px;
}
.sidebar-rodape {
    display: flex; justify-content: center; align-items: center;
    gap: 7px; color: #94A3B8; font-size: 10px; padding: 15px 0 5px;
}
.sidebar-status {
    width: 6px; height: 6px; background: #10B981;
    border-radius: 50%; box-shadow: 0 0 8px #10B98150;
}
@media (prefers-reduced-motion: reduce) {
    [data-testid="stSidebar"] .stButton button,
    .sidebar-xp-preenchimento { transition: none; }
}
</style>
'''.replace('__CONTADOR__', contador).replace('__FUNDO__', fundo)
   .replace('__BORDA__', borda).replace('__COR__', cor).replace('__BRILHO__', brilho))


def exibir_perfil_sidebar():
    progresso = obter_progresso()
    nivel = int(progresso['nivel'])
    xp = int(progresso['xp'])
    xp_atual = min(100, max(0, int(progresso['xp_atual'])))
    classificacao = CLASSIFICACOES[min(max(nivel, 1), 6)]
    titulo = escape(classificacao['titulo'])
    material = escape(classificacao['material'])
    cor = classificacao['cor']
    try:
        imagem = carregar_emblema(nivel)
        emblema = f"""
<div class="sidebar-medalha" style="--medalha-img:url('{imagem}');">
    <div class="sidebar-medalha-aura" aria-hidden="true"></div>
    <img class="sidebar-emblema" src="{imagem}" alt="{titulo}">
    <div class="sidebar-medalha-reflexo" aria-hidden="true"></div>
</div>
"""
    except OSError:
        emblema = '<span style="font-size:32px;color:#A78BFA;">◆</span>'
    st.html(f'''
<div class="sidebar-perfil" style="--rank-cor:{cor};">
<div class="sidebar-rank">
{emblema}
<div>
<div class="sidebar-material">{material.upper()} · NÍVEL {nivel:02d}</div>
<div class="sidebar-titulo-rank">{titulo}</div>
</div>
</div>
<div class="sidebar-divisor"></div>
<div class="sidebar-xp-legenda"><span>Próxima evolução</span><span style="color:#A78BFA;">{xp_atual}%</span></div>
<div class="sidebar-xp-barra" role="progressbar" aria-label="Experiência para o próximo nível" aria-valuenow="{xp_atual}" aria-valuemin="0" aria-valuemax="100">
<div class="sidebar-xp-preenchimento" style="width:{xp_atual}%;"></div>
</div>
<div class="sidebar-xp-legenda" style="margin-top:9px;"><span>{xp_atual} / 100 XP</span><span>Nível {nivel+1}</span></div>
<div class="sidebar-divisor"></div>
<div style="font-size:11px;color:#94A3B8;">Experiência acumulada</div>
<div class="sidebar-xp-total">{xp:,} XP</div>
</div>
''')


def selecionar_pagina(pagina):
    st.session_state['pagina_atual'] = pagina


def botao_navegacao(pagina, titulo, icone, quantidade=None):
    selecionado = st.session_state['pagina_atual'] == pagina
    chave = 'nav_missoes' if pagina == 'Missões' else f'nav_{pagina}'
    st.button(
        titulo,
        icon=icone,
        key=chave,
        type='primary' if selecionado else 'secondary',
        use_container_width=True,
        help=f'{quantidade} missões disponíveis' if quantidade is not None else None,
        on_click=selecionar_pagina,
        args=(pagina,)
    )


def exibir_sidebar():
    if 'pagina_atual' not in st.session_state:
        st.session_state['pagina_atual'] = 'Dashboard'
    pendentes = len(listar_missoes('Pendente'))
    estilo_sidebar(pendentes)
    with st.sidebar:
        exibir_marca()
        st.html('<div class="sidebar-secao">GESTÃO COMERCIAL</div>')
        with st.container(key='nav_comercial'):
            botao_navegacao('Dashboard', 'Visão geral', ':material/dashboard:')
            botao_navegacao('Produtos', 'Produtos', ':material/inventory_2:')
            botao_navegacao('Clientes', 'Clientes', ':material/group:')
            botao_navegacao('Vendas', 'Vendas', ':material/shopping_cart:')
        st.html('<div class="sidebar-secao">EVOLUÇÃO EMPRESARIAL</div>')
        with st.container(key='nav_evolucao'):
            botao_navegacao('Missões', 'Missões', ':material/track_changes:', pendentes)
            botao_navegacao('Meu progresso', 'Meu progresso', ':material/military_tech:')
        st.html('<div class="sidebar-secao">TECNOLOGIA</div>')
        with st.container(key='nav_tecnologia'):
            botao_navegacao('Big Data', 'Laboratório de dados', ':material/database:')
        st.divider()
        exibir_perfil_sidebar()
        st.html('<div class="sidebar-rodape"><div class="sidebar-status"></div>Gestão Avante · v1.0</div>')
    return st.session_state['pagina_atual']
