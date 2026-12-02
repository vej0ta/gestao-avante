import streamlit as st


def aplicar_estilo():

    st.html("""
<style>

/* =========================================
   ESTILO GERAL - GESTAO AVANTE
   ========================================= */

.stApp {
    background-color: #090E17;
}

[data-testid="stSidebar"] {
    background-color: #101722;
    border-right: 1px solid #263244;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    font-weight: 700;
    letter-spacing: -0.5px;
}


/* =========================================
   INDICADORES DO DASHBOARD
   ========================================= */

[data-testid="stMetric"] {
    background-color: #151E2C;
    border: 1px solid #263244;
    border-radius: 14px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    color: #F1F5F9;
    font-size: 28px;
    font-weight: 700;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 14px;
}


/* =========================================
   BOTOES E BARRAS DE PROGRESSO
   ========================================= */

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    border-color: #10B981;
    color: #10B981;
}

.stProgress > div > div > div > div {
    background: linear-gradient(
        90deg, #8B5CF6, #A78BFA
    );
}


/* =========================================
   IDENTIDADE DA MARCA
   ========================================= */

.marca {
    font-size: 30px;
    font-weight: 800;
    color: #F1F5F9;
    letter-spacing: -1.5px;
}

.marca-avante {
    color: #10B981;
}

.slogan {
    color: #94A3B8;
    font-size: 13px;
    margin-bottom: 25px;
}


/* =========================================
   PERFIL DO EMPREENDEDOR
   ========================================= */

.perfil {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 12px;
    padding: 15px;
    margin-top: 15px;
}

.perfil-titulo {
    color: #94A3B8;
    font-size: 11px;
    letter-spacing: 1px;
}

.perfil-nivel {
    color: #A78BFA;
    font-size: 25px;
    font-weight: 800;
}


/* =========================================
   CARTOES DE MISSOES
   ========================================= */

.missao-card {
    background: #151E2C;
    border: 1px solid #263244;
    border-left: 4px solid var(--cor);
    border-radius: 14px;
    padding: 24px;
    margin-bottom: 18px;
    transition: all 0.2s ease;
}

.missao-card:hover {
    border-color: var(--cor);
    transform: translateY(-2px);
}

.missao-cabecalho {
    display: flex;
    align-items: center;
    gap: 16px;
}

.missao-icone {
    background: #263244;
    border-radius: 12px;
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 25px;
    flex-shrink: 0;
}

.missao-categoria {
    color: var(--cor);
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
}

.missao-titulo {
    color: #F1F5F9;
    font-size: 21px;
    font-weight: 700;
}

.missao-descricao {
    color: #CBD5E1;
    font-size: 14px;
    margin-top: 18px;
    margin-bottom: 18px;
}

.missao-barra {
    height: 9px;
    background: #263244;
    border-radius: 20px;
    overflow: hidden;
}

.missao-preenchimento {
    height: 100%;
    background: var(--cor);
    border-radius: 20px;
}

.missao-progresso {
    display: flex;
    justify-content: space-between;
    color: #94A3B8;
    font-size: 12px;
    margin-top: 8px;
}

.missao-validacao {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 16px;
}


/* =========================================
   ANIMACOES - XP PIXELADO FLUIDO
   ========================================= */

@keyframes auraXP {

    0%, 100% {
        box-shadow:
            0 0 10px rgba(251, 191, 36, 0.20),
            0 0 18px rgba(245, 158, 11, 0.08);
    }

    50% {
        box-shadow:
            0 0 16px rgba(251, 191, 36, 0.38),
            0 0 28px rgba(245, 158, 11, 0.18),
            0 0 42px rgba(245, 158, 11, 0.08);
    }
}

@keyframes brilhoEstrela {

    0%, 100% {
        transform: scale(0.85);
        opacity: 0.55;
    }

    50% {
        transform: scale(1.15);
        opacity: 1;
    }
}

@keyframes reflexoFluido {

    0%, 15% {
        transform: translateX(-160%) skewX(-18deg);
    }

    70%, 100% {
        transform: translateX(330%) skewX(-18deg);
    }
}


/* =========================================
   RECOMPENSA DE EXPERIENCIA
   ========================================= */

.missao-xp {
    position: relative;
    overflow: hidden;
    isolation: isolate;

    display: inline-flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;

    background: linear-gradient(
        135deg,
        #48300D,
        #251D14
    );

    color: #FCD34D;

    border: 1px solid #C58A26;
    border-radius: 7px;

    padding: 11px 16px;

    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.4px;

    white-space: nowrap;
    margin-left: auto;

    text-shadow:
        0 0 8px rgba(251, 191, 36, 0.35);

    animation:
        auraXP 2.6s ease-in-out infinite;
}


/* ESTRELA PIXELADA */

.missao-xp::before {
    content: "";

    width: 5px;
    height: 5px;

    display: inline-block;
    flex-shrink: 0;

    background: #FEF3C7;

    box-shadow:
        5px 0 #FBBF24,
        -5px 0 #FBBF24,
        0 5px #FBBF24,
        0 -5px #FBBF24;

    animation:
        brilhoEstrela 2.4s ease-in-out infinite;

    will-change: transform, opacity;
}


/* REFLEXO LUMINOSO FLUIDO */

.missao-xp::after {
    content: "";

    position: absolute;

    top: 0;
    bottom: 0;
    left: 0;

    width: 50%;

    pointer-events: none;

    background: linear-gradient(
        90deg,
        transparent,
        rgba(255, 255, 255, 0.08),
        rgba(255, 255, 255, 0.34),
        rgba(255, 255, 255, 0.08),
        transparent
    );

    transform: translateX(-160%) skewX(-18deg);

    animation:
        reflexoFluido 3s linear infinite;

    will-change: transform;
}


/* =========================================
   ACESSIBILIDADE
   ========================================= */

@media (prefers-reduced-motion: reduce) {

    .missao-xp,
    .missao-xp::before,
    .missao-xp::after {
        animation: none;
    }

    .missao-card {
        transition: none;
    }

    .missao-card:hover {
        transform: none;
    }
}

/* =========================================
   SISTEMA DE CLASSIFICACAO - GESTAO AVANTE
   ========================================= */

.rank-card {
    background: linear-gradient(
        135deg,
        #151E2C,
        #101722
    );

    border: 1px solid #263244;
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
}

.rank-principal {
    display: flex;
    align-items: center;
    gap: 35px;
    flex-wrap: wrap;
}

.rank-emblema {
    position: relative;
    width: 250px;
    flex-shrink: 0;
    isolation: isolate;
}

.rank-emblema img {
    position: relative;
    width: 100%;
    display: block;
    z-index: 1;

    filter: drop-shadow(
        0 0 12px var(--rank-cor)
    );
}


/* AURA LUMINOSA */

@keyframes auraRank {

    0%, 100% {
        opacity: 0.25;
        transform: scale(0.95);
    }

    50% {
        opacity: 0.65;
        transform: scale(1.1);
    }
}

.rank-aura {
    position: absolute;
    inset: -10%;

    background: radial-gradient(
        ellipse,
        var(--rank-cor),
        transparent 68%
    );

    pointer-events: none;

    animation:
        auraRank 3.5s ease-in-out infinite;

    will-change: transform, opacity;
}


/* REFLEXO METALICO FLUIDO - V2 */

@keyframes reflexoRank {

    0% {
        transform: translateX(-180%) skewX(-20deg);
        opacity: 0;
    }

    15% {
        opacity: 0;
    }

    30% {
        opacity: 0.8;
    }

    55% {
        opacity: 0.8;
    }

    75%, 100% {
        transform: translateX(450%) skewX(-20deg);
        opacity: 0;
    }
}

.rank-reflexo {

    position: absolute;
    inset: 0;

    z-index: 2;

    overflow: hidden;
    pointer-events: none;

    border-radius: 15px;

    mix-blend-mode: screen;
}

.rank-reflexo::after {

    content: "";

    position: absolute;

    top: -20%;
    left: 0;

    width: 35%;
    height: 140%;

    background: linear-gradient(
        90deg,
        transparent,
        rgba(255, 255, 255, 0.05),
        rgba(255, 255, 255, 0.45),
        rgba(255, 255, 255, 0.75),
        rgba(255, 255, 255, 0.45),
        rgba(255, 255, 255, 0.05),
        transparent
    );

    animation: reflexoRank 3.5s linear infinite;

    will-change: transform, opacity;

    pointer-events: none;
}

@media (prefers-reduced-motion: reduce) {

    .rank-reflexo::after {
        animation: none;
        opacity: 0;
    }
}

/* PARTICULAS LUMINOSAS */

@keyframes particulaRank {

    0%, 100% {
        opacity: 0.15;
        transform: scale(0.5);
    }

    50% {
        opacity: 1;
        transform: scale(1.1);
    }
}

.rank-particula {
    position: absolute;
    z-index: 3;

    width: 4px;
    height: 4px;

    background: #FFFFFF;

    box-shadow:
        4px 0 var(--rank-cor),
        -4px 0 var(--rank-cor),
        0 4px var(--rank-cor),
        0 -4px var(--rank-cor);

    animation:
        particulaRank 2.8s ease-in-out infinite;

    pointer-events: none;

    will-change: transform, opacity;
}

.rank-particula.p1 {
    top: 17%;
    left: 22%;
}

.rank-particula.p2 {
    top: 28%;
    right: 15%;
    animation-delay: -0.8s;
}

.rank-particula.p3 {
    bottom: 24%;
    left: 16%;
    animation-delay: -1.5s;
}

.rank-particula.p4 {
    bottom: 20%;
    right: 22%;
    animation-delay: -2.1s;
}


/* INFORMACOES DO NIVEL */

.rank-informacoes {
    flex: 1;
    min-width: 180px;
}

.rank-legenda {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.rank-titulo {
    color: var(--rank-cor);
    font-size: 32px;
    font-weight: 800;
    margin-top: 12px;
}

.rank-material {
    color: #CBD5E1;
    font-size: 17px;
    margin-top: 8px;
}

.rank-experiencia {
    color: #A78BFA;
    font-size: 18px;
    font-weight: 700;
    margin-top: 18px;
}


/* BARRA DE EXPERIENCIA */

.rank-barra {
    height: 12px;
    background: #263244;
    border-radius: 20px;
    margin-top: 25px;
}

.rank-barra-preenchimento {
    height: 100%;
    border-radius: 20px;

    background: linear-gradient(
        90deg,
        #7C3AED,
        #C084FC
    );

    box-shadow:
        0 0 12px #8B5CF680;

    transition: width 0.6s ease;
}

.rank-detalhes {
    display: flex;
    justify-content: space-between;

    color: #94A3B8;
    font-size: 13px;
    margin-top: 10px;
}

.rank-restante {
    color: #CBD5E1;
    font-size: 13px;
    margin-top: 16px;
}


/* JORNADA DE CLASSIFICACAO */

.jornada-card {
    background: #151E2C;
    border: 1px solid #263244;
    border-radius: 16px;

    text-align: center;
    padding: 22px;
    margin-bottom: 20px;

    transition:
        transform 0.25s ease,
        border-color 0.25s ease;
}

.jornada-card:hover {
    transform: translateY(-4px);
}

.jornada-card.atual {
    border-color: var(--rank-cor);

    box-shadow:
        0 0 20px #94A3B825;
}

.jornada-imagem img {
    width: 100%;
    max-width: 180px;
}

.jornada-nivel {
    color: var(--rank-cor);
    font-size: 20px;
    font-weight: 800;
}

.jornada-titulo {
    color: #F1F5F9;
    font-size: 14px;
    font-weight: 600;
    min-height: 44px;
    margin-top: 6px;
}

.jornada-xp {
    color: #94A3B8;
    font-size: 13px;
}

.jornada-status {
    color: var(--rank-cor);
    font-size: 12px;
    font-weight: 700;
    margin-top: 12px;
}

.jornada-card.bloqueado img {
    filter: grayscale(100%);
    opacity: 0.35;
}

.jornada-card.bloqueado
.jornada-nivel,

.jornada-card.bloqueado
.jornada-titulo,

.jornada-card.bloqueado
.jornada-status {
    color: #64748B;
}


/* ACESSIBILIDADE */

@media (prefers-reduced-motion: reduce) {

    .rank-aura,
    .rank-reflexo::after,
    .rank-particula {
        animation: none;
    }

    .jornada-card {
        transition: none;
    }

    .jornada-card:hover {
        transform: none;
    }
}

/* CORRECAO DO FUNDO DOS EMBLEMAS */

.rank-emblema img {
    filter: none;
    mix-blend-mode: lighten;
}

.rank-aura {
    inset: 5%;

    background: radial-gradient(
        circle,
        var(--rank-cor) 0%,
        transparent 65%
    );

    opacity: 0.3;
}

.rank-reflexo {
    border-radius: 50%;
    inset: 12%;
}

.rank-reflexo::after {
    opacity: 0.5;
}

/* EMBLEMAS CONQUISTADOS */

.jornada-imagem {
    position: relative;
    isolation: isolate;
}

.jornada-imagem img {
    position: relative;
    z-index: 1;
    mix-blend-mode: lighten;
}


/* AURA DOS EMBLEMAS DESBLOQUEADOS */

.jornada-card.conquistado .jornada-imagem::before,
.jornada-card.atual .jornada-imagem::before {

    content: "";

    position: absolute;
    inset: 5%;

    background: radial-gradient(
        circle,
        var(--rank-cor),
        transparent 65%
    );

    animation:
        auraRank 3.5s ease-in-out infinite;

    pointer-events: none;

    will-change: transform, opacity;
}


/* REFLEXO DOS EMBLEMAS DESBLOQUEADOS */

.jornada-card.conquistado .jornada-imagem::after,
.jornada-card.atual .jornada-imagem::after {

    content: "";

    position: absolute;

    inset: 10% 20%;

    z-index: 2;

    border-radius: 50%;

    background: linear-gradient(
        115deg,
        transparent 30%,
        rgba(255,255,255,0.25) 50%,
        transparent 70%
    );

    animation:
        brilhoJornada 3.5s ease-in-out infinite;

    mix-blend-mode: screen;

    pointer-events: none;

    will-change: transform, opacity;
}


@keyframes brilhoJornada {

    0%, 100% {
        opacity: 0;
        transform: translateX(-10%);
    }

    50% {
        opacity: 0.8;
        transform: translateX(10%);
    }
}


/* DESTAQUE DA CLASSIFICACAO ATUAL */

.jornada-card.atual {
    border-color: var(--rank-cor);

    box-shadow:
        0 0 18px #CBD5E120;
}


/* EMBLEMAS BLOQUEADOS */

.jornada-card.bloqueado img {
    filter: grayscale(100%);
    opacity: 0.35;
}


/* ACESSIBILIDADE */

@media (prefers-reduced-motion: reduce) {

    .jornada-imagem::before,
    .jornada-imagem::after {
        animation: none !important;
    }
}




/* ACABAMENTO GLOBAL — AVANTE */
.stApp, [data-testid="stSidebar"] {
    font-family: "Inter", "Segoe UI", Arial, sans-serif;
    color: #F1F5F9;
}
[data-testid="stHeader"] { background: #090E17; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }
[data-testid="stSidebarContent"] { padding-top: 0.4rem; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.65rem; }
[data-testid="stSidebar"] hr { margin: 0.55rem 0; border-color: #263244; }
h1 { font-size: 2rem !important; letter-spacing: -1px; line-height: 1.2; }
h2 { font-size: 1.35rem !important; }
h3 { font-size: 1.12rem !important; }
[data-testid="stMetric"] { padding: 15px 17px; border-radius: 10px; min-width: 0; }
[data-testid="stMetricValue"] { font-size: 25px; font-variant-numeric: tabular-nums; }
[data-testid="stMetricLabel"] { font-size: 12px; }
[data-testid="stVerticalBlockBorderWrapper"] { border-color: #263244; border-radius: 12px; }
[data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { font-size: 14px; }
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-baseweb="select"] > div { background-color: #151E2C; border-radius: 8px; }
.stButton > button, [data-testid="stFormSubmitButton"] button, [data-testid="stDownloadButton"] button { border-radius: 8px; font-weight: 600; }
.stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] button[kind="primary"]:hover { color: #FFFFFF; background-color: #059669; }
[data-baseweb="tab-list"] { gap: 18px; }
[data-baseweb="tab"] { font-weight: 600; }
.perfil { padding: 13px; margin-top: 0; border-radius: 10px; }
.perfil-nivel { font-size: 22px; }
.missao-card { padding: 18px 20px; margin-bottom: 12px; border-radius: 12px; border-left-width: 3px; }
.missao-cabecalho { gap: 12px; }
.missao-icone { width: 42px; height: 42px; font-size: 22px; }
.missao-titulo { font-size: 18px; }
.missao-descricao { margin: 12px 0; font-size: 13px; }
.missao-barra { height: 7px; }
.missao-validacao { margin-top: 8px; }
.rank-card { padding: 24px; border-radius: 14px; }
.jornada-card { padding: 18px; border-radius: 12px; }
@media (max-width: 640px) {
    .missao-cabecalho { flex-wrap: wrap; }
    .rank-emblema { width: min(180px, 100%); }
    .rank-principal { gap: 16px; }
}


/* MEDALHA ORIGINAL DO PERFIL LATERAL */
.sidebar-perfil .sidebar-rank {
    gap: 9px;
}
.sidebar-perfil .sidebar-medalha {
    position: relative;
    width: 76px;
    height: 76px;
    flex: 0 0 76px;
    isolation: isolate;
}
.sidebar-perfil .sidebar-medalha .sidebar-emblema {
    position: relative;
    display: block;
    width: 100%;
    height: 100%;
    object-fit: contain;
    z-index: 1;
    mix-blend-mode: normal;
}
.sidebar-medalha-aura {
    position: absolute;
    inset: 0;
    z-index: 0;
    background: radial-gradient(circle, var(--rank-cor), transparent 70%);
    opacity: .26;
    pointer-events: none;
    animation: avanteMedalhaAura 3.5s ease-in-out infinite;
}
/* A mascara usa o alpha do PNG original: o reflexo nao invade o fundo. */
.sidebar-medalha-reflexo {
    position: absolute;
    inset: 0;
    z-index: 2;
    overflow: hidden;
    pointer-events: none;
    -webkit-mask-image: var(--medalha-img);
    mask-image: var(--medalha-img);
    -webkit-mask-size: contain;
    mask-size: contain;
    -webkit-mask-position: center;
    mask-position: center;
    -webkit-mask-repeat: no-repeat;
    mask-repeat: no-repeat;
    mask-mode: alpha;
    mix-blend-mode: screen;
}
.sidebar-medalha-reflexo::after {
    content: "";
    position: absolute;
    top: -20%;
    left: 0;
    width: 38%;
    height: 140%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,.12), rgba(255,255,255,.72), rgba(255,255,255,.12), transparent);
    transform: translateX(-180%) skewX(-20deg);
    animation: avanteMedalhaReflexo 3.5s linear infinite;
    will-change: transform, opacity;
}
@keyframes avanteMedalhaAura {
    0%, 100% { opacity: .18; transform: scale(.92); }
    50% { opacity: .46; transform: scale(1.12); }
}
@keyframes avanteMedalhaReflexo {
    0%, 12% { transform: translateX(-180%) skewX(-20deg); opacity: 0; }
    22% { opacity: .8; }
    60% { opacity: .8; }
    75%, 100% { transform: translateX(420%) skewX(-20deg); opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
    .sidebar-medalha-aura { animation: none; opacity: .25; }
    .sidebar-medalha-reflexo::after { animation: none; opacity: 0; }
}

</style>
    """)
