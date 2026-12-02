
import streamlit as st
import base64

from html import escape
from pathlib import Path
from functools import lru_cache

from icones import icone_svg


PASTA_EMBLEMAS = (
    Path(__file__).resolve().parent
    / "assets"
    / "emblemas"
)


# =========================================
# CLASSIFICACOES
# =========================================

CLASSIFICACOES = {
    1: {
        "titulo": "Empreendedor iniciante",
        "cor": "#CD956B",
        "material": "Bronze"
    },
    2: {
        "titulo": "Gestor aprendiz",
        "cor": "#CBD5E1",
        "material": "Prata"
    },
    3: {
        "titulo": "Gestor organizado",
        "cor": "#FBBF24",
        "material": "Ouro"
    },
    4: {
        "titulo": "Gestor estratégico",
        "cor": "#34D399",
        "material": "Esmeralda"
    },
    5: {
        "titulo": "Especialista em gestão",
        "cor": "#60A5FA",
        "material": "Diamante"
    },
    6: {
        "titulo": "Mestre dos negócios",
        "cor": "#C084FC",
        "material": "Lendário"
    }
}


# =========================================
# CARREGAMENTO DOS EMBLEMAS
# =========================================

@lru_cache(maxsize=6)
def carregar_emblema(nivel):

    nivel = min(max(int(nivel), 1), 6)

    caminho = (
        PASTA_EMBLEMAS
        / f"nivel_{nivel}.png"
    )

    with open(caminho, "rb") as arquivo:

        imagem = base64.b64encode(
            arquivo.read()
        ).decode("utf-8")

    return f"data:image/png;base64,{imagem}"


# =========================================
# ESTILOS DA EVOLUCAO
# =========================================

ESTILO_EVOLUCAO = """
<style>

.avante-rank-card {
    position: relative;
    overflow: hidden;
    background: linear-gradient(
        130deg,
        #192332,
        #111925
    );
    border: 1px solid
        color-mix(
            in srgb,
            var(--rank-cor) 40%,
            #263244
        );
    border-radius: 18px;
    padding: 28px;
    margin: 10px 0 16px;
    box-sizing: border-box;
}

.avante-rank-card::before {
    content: "";
    position: absolute;
    width: 350px;
    height: 350px;
    top: -150px;
    left: -100px;
    border-radius: 50%;
    background: var(--rank-cor);
    filter: blur(110px);
    opacity: .07;
    pointer-events: none;
}

.avante-rank-principal {
    position: relative;
    display: flex;
    align-items: center;
    gap: 32px;
    flex-wrap: wrap;
    z-index: 1;
}

.avante-rank-emblema {
    position: relative;
    width: 180px;
    height: 180px;
    flex-shrink: 0;
    isolation: isolate;
}

.avante-rank-emblema img {
    position: relative;
    width: 100%;
    height: 100%;
    object-fit: contain;
    z-index: 2;
    mix-blend-mode: lighten;
    filter: none;
        )
    );
}

.avante-rank-aura {
    position: absolute;
    inset: -20%;
    background: radial-gradient(
        circle,
        color-mix(
            in srgb,
            var(--rank-cor) 35%,
            transparent
        ),
        transparent 65%
    );
    z-index: 0;
    pointer-events: none;
    animation: avanteRankAura
        3s ease-in-out infinite;
}

.avante-rank-reflexo {
    position: absolute;
    inset: 0;
    z-index: 3;
    pointer-events: none;

    -webkit-mask-image: var(--rank-img);
    mask-image: var(--rank-img);

    -webkit-mask-size: contain;
    mask-size: contain;

    -webkit-mask-position: center;
    mask-position: center;

    -webkit-mask-repeat: no-repeat;
    mask-repeat: no-repeat;

    background: linear-gradient(
        115deg,
        transparent 30%,
        rgba(255,255,255,.03) 42%,
        rgba(255,255,255,.35) 50%,
        rgba(255,255,255,.03) 58%,
        transparent 70%
    );

    background-size: 250% 100%;
    mix-blend-mode: screen;

    animation: avanteRankReflexo
        4s ease-in-out infinite;
}

.avante-rank-info {
    flex: 1;
    min-width: 180px;
}

.avante-rank-legenda {
    color: var(--rank-cor);
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 2px;
    margin-bottom: 10px;
}

.avante-rank-titulo {
    color: #F1F5F9;
    font-size: clamp(23px, 2.5vw, 36px);
    font-weight: 800;
    letter-spacing: -1px;
    line-height: 1.3;
}

.avante-rank-material {
    color: var(--rank-cor);
    font-size: 14px;
    font-weight: 600;
    margin-top: 8px;
}

.avante-rank-xp {
    color: #A78BFA;
    font-size: 34px;
    font-weight: 850;
    margin-top: 20px;
    text-shadow: 0 0 16px #8B5CF640;
}

.avante-rank-xp-legenda {
    font-size: 12px;
    color: #94A3B8;
    margin-top: 3px;
}

.avante-rank-divisor {
    height: 1px;
    background: #2A3547;
    margin: 24px 0;
}

.avante-rank-progresso-topo {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    color: #CBD5E1;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 12px;
}

.avante-rank-percentual {
    color: #C4B5FD;
    font-weight: 800;
}

.avante-rank-barra {
    width: 100%;
    height: 9px;
    background: #293648;
    border-radius: 20px;
    overflow: hidden;
}

.avante-rank-fill {
    height: 100%;
    border-radius: 20px;
    background: linear-gradient(
        90deg,
        #7C3AED,
        #A78BFA,
        #C084FC
    );
    box-shadow: 0 0 12px #A78BFA70;
    transition: width .5s ease;
}

.avante-rank-detalhes {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    color: #94A3B8;
    font-size: 12px;
    margin-top: 10px;
}

.avante-rank-objetivo {
    display: flex;
    align-items: center;
    gap: 10px;
    background: #8B5CF60B;
    border: 1px solid #8B5CF625;
    border-radius: 10px;
    padding: 12px 15px;
    margin-top: 18px;
    color: #CBD5E1;
    font-size: 12px;
}

/* =====================================
   JORNADA DE EVOLUCAO
   ===================================== */

.avante-jornada-card {
    position: relative;
    overflow: hidden;
    background: #151E2C;
    border: 1px solid #293648;
    border-radius: 15px;
    padding: 20px 14px;
    margin-bottom: 12px;
    min-height: 295px;
    text-align: center;
    box-sizing: border-box;
    transition: transform .2s ease,
                border-color .2s ease;
}

.avante-jornada-card:hover {
    transform: translateY(-3px);
}

.avante-jornada-card.conquistado {
    border-color: color-mix(
        in srgb,
        var(--rank-cor) 40%,
        #263244
    );
}

.avante-jornada-card.atual {
    background: linear-gradient(
        145deg,
        #1C2939,
        #151E2C
    );
    border-color: var(--rank-cor);
    box-shadow: 0 0 18px
        color-mix(
            in srgb,
            var(--rank-cor) 12%,
            transparent
        );
}

.avante-jornada-card.bloqueado {
    background: #121A26;
    border-color: #263244;
}

.avante-jornada-emblema {
    width: 125px;
    height: 125px;
    margin: 0 auto 14px;
    position: relative;
    isolation: isolate;
}

.avante-jornada-emblema img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    position: relative;
    z-index: 1;
    mix-blend-mode: lighten;
}

.avante-jornada-card.bloqueado
.avante-jornada-emblema img {
    filter: grayscale(1);
    opacity: .32;
}

.avante-jornada-card.atual
.avante-jornada-emblema img {
    filter: drop-shadow(
        0 0 10px
        color-mix(
            in srgb,
            var(--rank-cor) 45%,
            transparent
        )
    );
}

.avante-jornada-nivel {
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 1.5px;
    color: var(--rank-cor);
    margin-bottom: 7px;
}

.avante-jornada-titulo {
    font-size: 16px;
    line-height: 1.35;
    font-weight: 750;
    color: #F1F5F9;
    min-height: 44px;
}

.avante-jornada-meta {
    color: #94A3B8;
    font-size: 12px;
    margin: 6px 0 14px;
}

.avante-jornada-status {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: .4px;
    padding: 6px 11px;
    border-radius: 20px;
}

.avante-jornada-card.bloqueado
.avante-jornada-titulo,
.avante-jornada-card.bloqueado
.avante-jornada-nivel {
    color: #64748B;
}

/* =====================================
   ANIMACOES
   ===================================== */

@keyframes avanteRankAura {
    0%, 100% {
        opacity: .65;
        transform: scale(.96);
    }

    50% {
        opacity: 1;
        transform: scale(1.08);
    }
}

@keyframes avanteRankReflexo {
    0%, 15% {
        background-position: 150% center;
        opacity: 0;
    }

    25% {
        opacity: .8;
    }

    65% {
        background-position: -100% center;
        opacity: .8;
    }

    75%, 100% {
        background-position: -100% center;
        opacity: 0;
    }
}

@media (max-width: 600px) {

    .avante-rank-principal {
        justify-content: center;
        text-align: center;
        gap: 14px;
    }

    .avante-rank-emblema {
        width: 150px;
        height: 150px;
    }

    .avante-rank-card {
        padding: 18px;
    }

}

@media (prefers-reduced-motion: reduce) {

    .avante-rank-aura,
    .avante-rank-reflexo {
        animation: none;
    }

    .avante-rank-reflexo {
        opacity: 0;
    }

    .avante-jornada-card {
        transition: none;
    }

    .avante-jornada-card:hover {
        transform: none;
    }

}

</style>
"""


# =========================================
# CLASSIFICACAO ATUAL
# =========================================

def exibir_classificacao(progresso):

    nivel = int(progresso["nivel"])

    xp = int(progresso["xp"])

    xp_atual = int(
        progresso["xp_atual"]
    )

    classificacao = CLASSIFICACOES[
        min(max(nivel, 1), 6)
    ]

    cor = classificacao["cor"]

    titulo = classificacao["titulo"]

    material = classificacao["material"]

    imagem = carregar_emblema(nivel)

    percentual = min(
        max(xp_atual, 0),
        100
    )

    if nivel < 6:

        proximo_titulo = (
            CLASSIFICACOES[nivel + 1]
            ["titulo"]
        )

        texto_objetivo = (
            f"Faltam {100 - xp_atual} XP "
            f"para alcançar a classificação "
            f"{proximo_titulo}."
        )

    else:

        proximo_titulo = (
            "Classificação máxima"
        )

        texto_objetivo = (
            "Você alcançou a classificação "
            "máxima. Continue evoluindo "
            "e acumulando experiência."
        )

    icone_objetivo = icone_svg(
        "vendas",
        "#A78BFA",
        20
    )

    xp_formatado = (
        f"{xp:,}".replace(",", ".")
    )

    st.html(
        ESTILO_EVOLUCAO + f"""
<div class="avante-rank-card"
     style="--rank-cor:{cor};">

    <div class="avante-rank-principal">

        <div class="avante-rank-emblema"
             style="--rank-img:url('{imagem}');">

            <div class="avante-rank-aura"></div>

            <img
                src="{imagem}"
                alt="{escape(titulo)}"
            >

            <div class="avante-rank-reflexo"></div>

        </div>

        <div class="avante-rank-info">

            <div class="avante-rank-legenda">

                CLASSIFICAÇÃO ATUAL

            </div>

            <div class="avante-rank-titulo">

                {escape(titulo)}

            </div>

            <div class="avante-rank-material">

                {escape(material)}
                · Nível {nivel:02d}

            </div>

            <div class="avante-rank-xp">

                {xp_formatado} XP

            </div>

            <div class="avante-rank-xp-legenda">

                Experiência acumulada

            </div>

        </div>

    </div>

    <div class="avante-rank-divisor"></div>

    <div class="avante-rank-progresso-topo">

        <span>Próxima evolução</span>

        <span class="avante-rank-percentual">

            {percentual}%

        </span>

    </div>

    <div class="avante-rank-barra">

        <div class="avante-rank-fill"
             style="width:{percentual}%;">
        </div>

    </div>

    <div class="avante-rank-detalhes">

        <span>{xp_atual} / 100 XP</span>

        <span>

            Próximo nível: {nivel + 1}

        </span>

    </div>

    <div class="avante-rank-detalhes">

        <span>

            {escape(proximo_titulo)}

        </span>

    </div>

    <div class="avante-rank-objetivo">

        {icone_objetivo}

        <span>

            {escape(texto_objetivo)}

        </span>

    </div>

</div>
"""
    )


# =========================================
# JORNADA DE EVOLUCAO
# =========================================

def exibir_jornada(nivel_atual):

    nivel_atual = int(nivel_atual)

    st.html(ESTILO_EVOLUCAO)

    colunas = st.columns(3)

    for nivel, dados in CLASSIFICACOES.items():

        imagem = carregar_emblema(nivel)

        cor = dados["cor"]

        titulo = escape(dados["titulo"])

        material = escape(dados["material"])

        aura = ""

        if nivel == min(nivel_atual, 6):

            classe = "atual"

            status = "Classificação atual"

            cor_status = cor

            aura = """
<div class="avante-rank-aura"></div>
<div class="avante-rank-reflexo"></div>
"""

        elif nivel < nivel_atual:

            classe = "conquistado"

            status = "Conquistado"

            cor_status = "#34D399"

        else:

            classe = "bloqueado"

            status = "Bloqueado"

            cor_status = "#64748B"

        xp_necessario = (
            (nivel - 1) * 100
        )

        html = f"""
<div class="avante-jornada-card {classe}"
     style="--rank-cor:{cor};">

    <div class="avante-jornada-emblema"
         style="--rank-img:url('{imagem}');">

        {aura}

        <img
            src="{imagem}"
            alt="{titulo}"
        >

    </div>

    <div class="avante-jornada-nivel">

        {material.upper()}
        · NÍVEL {nivel:02d}

    </div>

    <div class="avante-jornada-titulo">

        {titulo}

    </div>

    <div class="avante-jornada-meta">

        {xp_necessario} XP necessários

    </div>

    <div class="avante-jornada-status"
         style="
            background:{cor_status}15;
            color:{cor_status};
            border:1px solid {cor_status}30;
         ">

        {escape(status)}

    </div>

</div>
"""

        with colunas[(nivel - 1) % 3]:

            st.html(html)
