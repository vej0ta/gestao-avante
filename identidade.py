
import streamlit as st
import base64

from pathlib import Path


PASTA_MARCA = (
    Path(__file__).resolve().parent
    / "assets"
    / "marca"
)

FAVICON = PASTA_MARCA / "favicon.png"


def imagem_base64(nome):

    caminho = PASTA_MARCA / nome

    if not caminho.exists():
        return ""

    return base64.b64encode(
        caminho.read_bytes()
    ).decode("utf-8")


def exibir_marca():

    simbolo = imagem_base64("simbolo.png")

    html = f"""
<div style="
    padding: 6px 0 12px 0;
">

<div style="
    display: flex;
    align-items: center;
    gap: 10px;
">

<img
    src="data:image/png;base64,{simbolo}"
    style="
        width: 58px;
        height: 58px;
        object-fit: contain;
        flex-shrink: 0;
    "
>

<div>

<div style="
    font-size: 21px;
    font-weight: 800;
    letter-spacing: -0.8px;
    line-height: 1.1;
    color: #F1F5F9;
">
Gestão<span style="color:#10B981;">Avante</span>
</div>

<div style="
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 1.6px;
    color: #94A3B8;
    margin-top: 6px;
">
BUSINESS INTELLIGENCE
</div>

</div>

</div>

<div style="
    font-size: 11px;
    color: #94A3B8;
    margin-top: 14px;
">
Transforme dados em evolução.
</div>

</div>
"""

    st.html(html)
