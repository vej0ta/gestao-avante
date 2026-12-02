"""Biblioteca local de ícones vetoriais, sem dependências externas."""

import base64
from html import escape

CAMINHOS = {
    'graos': '<path d="M3 21 19 5M8 16C2 16 3 10 3 10s6-1 6 5M12 12C6 12 7 6 7 6s6-1 6 5M16 8C10 8 11 2 11 2s6-1 6 5M8 16c0 6 6 5 6 5s1-6-5-6M12 12c0 6 6 5 6 5s1-6-5-6M16 8c0 6 6 5 6 5s1-6-5-6"/>',
    'mercearia': '<path d="M3 8h14v6a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6zM17 9h2a3 3 0 0 1 0 6h-2M2 22h20M7 2v3m5-3v3"/>',
    'carnes': '<path d="M20 4c4 4 1 11-4 13-3 1-5-1-7 1l-2 2a2 2 0 1 1-3-3l2-2c2-2 0-4 1-7 2-5 9-8 13-4Z"/><ellipse cx="15" cy="9" rx="3" ry="2" transform="rotate(-35 15 9)"/>',
    'bebidas': '<path d="M5 8h14l-2 14H7L5 8ZM3 8h18M12 8l2-6 5-1M7 13h10"/>',
    'laticinios': '<path d="M9 2h6v4l3 5v10a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1V11l3-5V2ZM9 6h6M6 12h12M9 16h6"/>',
    'padaria': '<path d="M3 20c-3-3 1-9 6-14s10-5 12-3 1 7-4 12-11 9-14 5ZM7 9l4 4m0-8 4 4m0-6 4 4"/>',
    'limpeza': '<path d="M9 7h6l3 5v9H6v-9l3-5ZM10 7V3h7v3M17 3h3M9 15h6M20 9h2m-2-3 2-1"/>',
    'higiene': '<path d="M12 2C9 7 5 10 5 15a7 7 0 0 0 14 0c0-5-4-8-7-13Z M8 15a4 4 0 0 0 4 4"/>',
    'doces': '<rect x="7" y="7" width="10" height="10" rx="3" transform="rotate(-45 12 12)"/><path d="m5 9-3-6 6 2m7 14 6 3-2-6M10 9l5 5"/>',
    'hortifruti': '<path d="M12 7c-6-5-12 2-8 10 2 4 5 5 8 3 3 2 6 1 8-3 4-8-2-15-8-10ZM12 7c0-4 2-5 5-5M12 7 9 3"/>',
    'congelados': '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M8 4l4 4 4-4M8 20l4-4 4 4M3 11l5-1-1-5M21 13l-5 1 1 5M3 13l5 1-1 5M21 11l-5-1 1-5"/>',
    'outros': '<path d="m12 2 10 5v10l-10 5-10-5V7l10-5ZM2 7l10 5 10-5M12 12v10M7 4.5l10 5"/>',
    'usuario': '<circle cx="12" cy="8" r="4"/><path d="M4 22v-3a8 8 0 0 1 16 0v3"/>',
    'clientes': '<circle cx="9" cy="7" r="4"/><path d="M2 21v-3a7 7 0 0 1 14 0v3M17 3a4 4 0 0 1 0 8m2 3a5 5 0 0 1 3 5v2"/>',
    'calendario': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6m10-6v6M3 10h18"/>',
    'vendas': '<path d="M3 3v18h18M6 15l5-5 4 3 6-8m-5 0h5v5"/>',
    'carrinho': '<path d="M2 3h3l3 13h12l2-10H6"/><circle cx="9" cy="21" r="1"/><circle cx="19" cy="21" r="1"/>',
}

def icone_svg(nome, cor="#CBD5E1", tamanho=24):

    tamanho = int(tamanho)

    caminho = CAMINHOS.get(
        nome,
        CAMINHOS["outros"]
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="{tamanho}"
     height="{tamanho}"
     viewBox="0 0 24 24"
     fill="none"
     stroke="{escape(str(cor), quote=True)}"
     stroke-width="1.65"
     stroke-linecap="round"
     stroke-linejoin="round">

    {caminho}

</svg>
"""

    imagem = base64.b64encode(
        svg.encode("utf-8")
    ).decode("utf-8")

    return f"""
<img
    src="data:image/svg+xml;base64,{imagem}"
    width="{tamanho}"
    height="{tamanho}"
    alt=""
    style="
        display:inline-block;
        vertical-align:middle;
        object-fit:contain;
        flex-shrink:0;
    "
>
"""