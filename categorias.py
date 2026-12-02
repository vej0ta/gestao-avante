import unicodedata
import re
from icones import icone_svg

# Mantém os emojis legados para consumidores antigos de visual['icone'].
CATEGORIAS = {
    'Grãos e secos': {'icone':'🌾','cor':'#F59E0B','vetor':'graos','palavras':['arroz','feijao','macarrao','farinha','lentilha','grao','aveia','milho','tapioca','cuscuz','ervilha','fuba','grao de bico']},
    'Mercearia': {'icone':'☕','cor':'#D97706','vetor':'mercearia','palavras':['cafe','acucar','sal','oleo','azeite','tempero','molho','extrato de tomate','ketchup','maionese','mostarda','vinagre','cha','fermento']},
    'Carnes e proteínas': {'icone':'🥩','cor':'#F87171','vetor':'carnes','palavras':['carne','frango','ovo','ovos','peixe','linguica','presunto','bacon','file','camarao','salsicha','calabresa']},
    'Bebidas': {'icone':'🥤','cor':'#60A5FA','vetor':'bebidas','palavras':['refrigerante','suco','energetico','agua mineral','agua com gas','agua','cerveja','vinho','isotonico','agua de coco']},
    'Laticínios': {'icone':'🥛','cor':'#CBD5E1','vetor':'laticinios','palavras':['leite','queijo','iogurte','manteiga','requeijao','coalhada','creme de leite','leite condensado','margarina']},
    'Padaria': {'icone':'🥖','cor':'#FB923C','vetor':'padaria','palavras':['pao','torrada','croissant','baguete','bolo','brioche','pao de forma','pao frances']},
    'Limpeza': {'icone':'🧴','cor':'#34D399','vetor':'limpeza','palavras':['desinfetante','detergente','sabao','agua sanitaria','amaciante','esponja','limpador','alvejante','alcool','multiuso','sabao em po','lustra moveis']},
    'Higiene pessoal': {'icone':'🪥','cor':'#A78BFA','vetor':'higiene','palavras':['sabonete','shampoo','creme dental','papel higienico','desodorante','condicionador','escova dental','absorvente','fralda','fio dental']},
    'Doces e lanches': {'icone':'🍬','cor':'#F472B6','vetor':'doces','palavras':['chocolate','biscoito','bolacha','bombom','bala','salgadinho','pacoca','chiclete','wafer','doce']},
    'Hortifrúti': {'icone':'🥬','cor':'#84CC16','vetor':'hortifruti','palavras':['banana','maca','laranja','tomate','batata','cebola','alface','cenoura','limao','mamao','melancia','abacaxi','pepino','repolho','alho','uva','manga','beterraba']},
    'Congelados': {'icone':'🧊','cor':'#22D3EE','vetor':'congelados','palavras':['pizza','sorvete','lasanha','nuggets','hamburguer','batata congelada','polpa de fruta']},
    'Outros': {'icone':'📦','cor':'#94A3B8','vetor':'outros','palavras':[]},
}

def normalizar(texto):
    return ''.join(c for c in unicodedata.normalize('NFD', str(texto).lower().strip()) if unicodedata.category(c) != 'Mn')

def sugerir_categoria(nome):
    nome = normalizar(nome)
    correspondencias = []
    for categoria, dados in CATEGORIAS.items():
        for palavra in dados['palavras']:
            if re.search(r'\b' + re.escape(palavra) + r'\b', nome):
                correspondencias.append((len(palavra), categoria))
    return max(correspondencias, key=lambda item: item[0])[1] if correspondencias else 'Outros'

def obter_categoria(nome, categoria_original=None):
    if categoria_original in CATEGORIAS:
        return categoria_original
    categoria = sugerir_categoria(nome)
    if categoria != 'Outros':
        return categoria
    antigas = {'Alimentos':'Mercearia','Alimentos básicos':'Mercearia','Carnes':'Carnes e proteínas','Higiene':'Higiene pessoal','Padaria e café da manhã':'Padaria'}
    return antigas.get(categoria_original, 'Outros')

def obter_visual_categoria(categoria):
    return CATEGORIAS.get(categoria, CATEGORIAS['Outros'])

def icone_categoria(categoria, tamanho=28):
    visual = obter_visual_categoria(categoria)
    return icone_svg(visual['vetor'], visual['cor'], tamanho)
