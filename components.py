import streamlit as st
from html import escape
import pandas as pd
from missoes_inteligentes import cartao_missao_inteligente, TIPOS_INTELIGENTES
from categorias import obter_categoria, obter_visual_categoria, icone_categoria
from icones import icone_svg


def cartao_missao(missao):
    tipo = missao['tipo']
    if tipo in TIPOS_INTELIGENTES:
        cartao_missao_inteligente(missao)
        return
    if tipo == 'Estoque':
        cor, simbolo, categoria = '#F87171', 'outros', 'ESTOQUE CRÍTICO'
        atual, objetivo, unidade = int(missao['estoque']), int(missao['estoque_minimo']) + 1, 'unidades'
    elif tipo == 'Vendas':
        cor, simbolo, categoria = '#60A5FA', 'vendas', 'DESEMPENHO COMERCIAL'
        atual, objetivo, unidade = int(missao['progresso_atual']), int(missao['meta']), 'vendas'
    else:
        cor, simbolo, categoria = '#A78BFA', 'clientes', 'EXPANSÃO DE CLIENTES'
        atual, objetivo, unidade = int(missao['progresso_atual']), int(missao['meta']), 'clientes'
    percentual = min(max(atual / max(objetivo, 1) * 100, 0), 100)
    titulo = escape(str(missao['titulo']))
    descricao = escape(str(missao['descricao']))
    xp = int(missao['recompensa_xp'])
    faltam = max(objetivo - atual, 0)
    icone = icone_svg(simbolo, cor, 26)
    html = f"""
<div class="missao-card" style="--cor: {cor};">
<div class="missao-cabecalho">
<div class="missao-icone">{icone}</div>
<div><div class="missao-categoria">{categoria}</div><div class="missao-titulo">{titulo}</div></div>
<div class="missao-xp">+{xp} XP</div>
</div>
<div class="missao-descricao">{descricao}</div>
<div class="missao-barra"><div class="missao-preenchimento" style="width:{percentual}%;"></div></div>
<div class="missao-progresso"><span>{atual} / {objetivo} {unidade}</span><span>{percentual:.0f}%</span></div>
<div class="missao-validacao">Restam {faltam} {unidade}.</div>
<div class="missao-validacao">✓ Validação automática pelo sistema</div>
</div>
"""
    st.markdown(html, unsafe_allow_html=True)


def moeda(valor):
    return 'R$ ' + f'{valor:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


ESTILO_CARTAO = """<style>
.avante-card{background:#151E2C;border:1px solid #263244;border-radius:14px;padding:17px;box-sizing:border-box;margin-bottom:8px;transition:border-color .2s,background .2s,transform .2s;min-width:0}
.avante-card:hover{border-color:var(--accent,#475569);background:#192435;transform:translateY(-2px)}
.avante-head{display:flex;align-items:center;gap:12px;min-height:56px}
.avante-icon{width:48px;height:48px;display:flex;align-items:center;justify-content:center;flex-shrink:0;border-radius:11px;background:color-mix(in srgb,var(--accent) 12%,transparent);border:1px solid color-mix(in srgb,var(--accent) 25%,transparent);color:var(--accent);font-size:18px;font-weight:750}
.avante-name{font-size:16px;font-weight:700;line-height:1.35;color:#F1F5F9;overflow-wrap:anywhere}
.avante-sub{font-size:11px;color:#94A3B8;margin-top:4px;overflow-wrap:anywhere}
.avante-label{font-size:11px;color:#94A3B8;margin-bottom:3px}
.avante-price{font-size:23px;color:#34D399;font-weight:800;line-height:1.3;font-variant-numeric:tabular-nums}
.avante-secondary{font-size:16px;font-weight:650;color:#E2E8F0;font-variant-numeric:tabular-nums}
.avante-values{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:18px 0 14px}
.avante-footer{border-top:1px solid #263244;padding-top:12px;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;color:#CBD5E1;font-size:11px}
.avante-status{display:inline-flex;align-items:center;gap:5px;color:var(--status);background:color-mix(in srgb,var(--status) 11%,transparent);border:1px solid color-mix(in srgb,var(--status) 20%,transparent);padding:4px 8px;border-radius:20px;font-size:10px;font-weight:650}
.avante-dot{width:6px;height:6px;border-radius:50%;background:currentColor;flex-shrink:0}
.avante-client .avante-icon{border-radius:50%}
.avante-client .avante-price{font-size:25px}
@media(prefers-reduced-motion:reduce){.avante-card{transition:none}.avante-card:hover{transform:none}}
</style>"""


def cartao_produto(produto):
    categoria = obter_categoria(produto['nome'], produto['categoria'])
    visual = obter_visual_categoria(categoria)
    cor = visual['cor']
    icone = icone_categoria(categoria, 27)
    nome = escape(str(produto['nome']))
    estoque, minimo = int(produto['estoque']), int(produto['estoque_minimo'])
    if estoque == 0:
        status, cor_status = 'Sem estoque', '#F87171'
    elif estoque <= minimo:
        status, cor_status = 'Estoque crítico', '#FBBF24'
    else:
        status, cor_status = 'Estoque regular', '#34D399'
    st.html(ESTILO_CARTAO + f"""
<div class="avante-card" style="--accent:{cor};--status:{cor_status}">
<div class="avante-head"><div class="avante-icon">{icone}</div><div style="min-width:0"><div class="avante-name">{nome}</div><div class="avante-sub">{escape(categoria)}</div></div></div>
<div class="avante-values"><div><div class="avante-label">Preço de venda</div><div class="avante-price">{moeda(produto['preco'])}</div></div><div><div class="avante-label">Custo</div><div class="avante-secondary">{moeda(produto['custo'])}</div></div></div>
<div class="avante-footer"><span>{estoque} unidades</span><span class="avante-status"><span class="avante-dot"></span>{status}</span></div>
</div>""")


def cartao_cliente(cliente):
    nome = escape(str(cliente['nome']))
    telefone = cliente['telefone']
    if pd.isna(telefone) or not str(telefone).strip():
        telefone = 'Telefone não informado'
    telefone = escape(str(telefone))
    status = str(cliente['status'])
    compras = int(cliente['compras'])
    cores = {'Ativo':'#34D399','Inativo':'#FBBF24','Novo':'#A78BFA','Sem compras':'#94A3B8'}
    cor = cores.get(status, '#94A3B8')
    iniciais = ''.join(p[0].upper() for p in str(cliente['nome']).split()[:2])
    avatar = icone_svg('usuario', cor, 24) if not iniciais or str(cliente['nome']).startswith('Cliente ') else escape(iniciais)
    ultima = pd.to_datetime(cliente['ultima_compra'], errors='coerce')
    ultima = 'Nenhuma compra' if pd.isna(ultima) else ultima.strftime('%d/%m/%Y')
    calendario = icone_svg('calendario', '#94A3B8', 14)
    st.html(ESTILO_CARTAO + f"""
<div class="avante-card avante-client" style="--accent:{cor};--status:{cor}">
<div class="avante-head"><div class="avante-icon">{avatar}</div><div style="min-width:0"><div class="avante-name">{nome}</div><div class="avante-sub">{telefone}</div></div></div>
<div style="margin-top:12px"><span class="avante-status"><span class="avante-dot"></span>{escape(status)}</span></div>
<div style="margin-top:16px"><div class="avante-label">Total em compras</div><div class="avante-price">{moeda(cliente['total_gasto'])}</div></div>
<div class="avante-values" style="border-top:1px solid #263244;padding-top:12px"><div><div class="avante-label">Compras realizadas</div><div class="avante-secondary">{compras}</div></div><div><div class="avante-label">Ticket médio</div><div class="avante-secondary">{moeda(cliente['ticket_medio'])}</div></div></div>
<div class="avante-footer"><span>{calendario} &nbsp;Última compra: {escape(ultima)}</span></div>
</div>""")
