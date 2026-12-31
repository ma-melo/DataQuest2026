"""Desenha o pôster "A família encolheu" (versão com fotos) em A1 vertical, em português e em inglês.

Uso, na raiz do repositório: python3 posters/familia/gerar.py        (só um idioma: gerar.py pt  ou  gerar.py en)
Precisa de: Pillow (pip install pillow) e um navegador Edge, Chrome ou Chromium. Testado no Windows e no Linux (Colab).
Se o navegador não for encontrado, informe o caminho dele na variável de ambiente NAVEGADOR.
Os dados vêm das saídas salvas nos notebooks (ver posters/dados.py).
Os textos estão em textos.py e os resultados dos testes em resultados.json (feito por conferir.py).
Medidas: 1 unidade do desenho = 0,5 mm. Fonte mínima de 17 unidades = 24 pt. Margem lateral de 60 = 3 cm.
"""
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from statistics import median

AQUI = Path(__file__).absolute().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
from PIL import ImageFont
import dados as d
import mapa
import textos

W, H, M = 1188, 1682, 60
FIM = 1646                                                     # último y com texto
CD, LD = 692, W - 60 - 692                                     # coluna direita: início e largura
CE, LE = M, 604                                                # coluna esquerda
Y_FOTO, Y_FAIXA, Y_CTX, Y_RES, Y_FIM = 207, 394, 447, 698, 1390  # onde começa cada parte
CORPO, CAB = 'Barlow', 'Barlow Condensed'
MENOR = .42                                                    # tamanho da última letra do título em relação à primeira
MARINHO, AMARELO, TINTA, CINZA = '#10264D', '#FFC52E', '#14233F', '#51617D'
FUNDO, CLARO, GRADE, SEM_DADO = '#E9F0F8', '#F1F4F8', '#D3DCE8', '#D3D8DF'
GRUPOS = ['Advanced transition', 'Early transition', 'High fertility']
COR = ['#0E3D7E', '#3F8FD6', '#D9622B']                       # quem chegou cedo em azul, quem chega tarde em laranja
FAIXAS = [(1999, '#0B5D4E'), (2023, '#4FAF97'), (2100, '#C4E5DB'), (9999, '#C2477F')]    # chegada: verde; não chega: magenta
PROJ = '#7685A0'                                                # palavra "projeção", mais clara que as notas
VERDE_BR = '#00803C'
BRASIL = 76

grupo = {r['LocID']: r['nome'] for r in d.initial}
res = json.loads((AQUI / 'resultados.json').read_text(encoding='utf-8'))
geo = mapa.carregar(AQUI / 'mundo-110m.json')
serie = {}
serie = {}
for r in max(d.datasets(2, 22), key=len):                      # caderno 02: fecundidade ano a ano, 1950 a 2100
    serie.setdefault(r['LocID'], {})[r['Time']] = r['TFR']
chegada = {i: next((a for a in range(1950, 2101) if s[a] < 2.1), None) for i, s in serie.items()}
vizinhos = res['brasil']['vizinhos']

# Os textos fixos dependem destes resultados
assert set(serie) == d.ids and all(chegada[i] == d.crossed.get(i) for i in serie)
assert max(res['h1']['p'], res['h2']['p'], res['h2_so_observado']['p']) < .001
assert .45 < res['h3']['tfr']['hr'] < .55 and 1.7 < res['h3']['lex']['hr'] < 2                    # "metade", "quase o dobro"
assert [v['nome'] for v in vizinhos if (v['ano'] or 9999) < chegada[BRASIL]] == ['Thailand'] and len(vizinhos) == 20
assert [v['nome'] for v in vizinhos if v['ano'] is None] == ['Togo']
assert all(res['h2']['grupos'][g]['metade_ate'] == a for g, a in zip(GRUPOS, (1973, 1992, 2044)))
mediana = {g: {a: median(serie[i][a] for i in serie if grupo[i] == g) for a in range(1950, 2101)} for g in GRUPOS}
assert grupo[BRASIL] == GRUPOS[2] and all(serie[BRASIL][a] < mediana[GRUPOS[2]][a] for a in range(1950, 2101))
assert next(a for a in mediana[GRUPOS[2]] if mediana[GRUPOS[2]][a] < 2.1) > chegada[BRASIL]          # "caiu mais rápido"

o, caixas, lingua = [], [], 'pt'
ESTILO = {500: 'Medium', 600: 'SemiBold', 700: 'Bold', 800: 'ExtraBold', 900: 'Black'}


# ---------- texto ----------
_fontes = {}


def largura(s, tam, peso=500, fam=CORPO):
    chave = f"{fam.replace(' ', '')}-{ESTILO[peso]}.ttf"
    if chave not in _fontes:
        _fontes[chave] = ImageFont.truetype(str(AQUI / 'fontes' / chave), 1000, layout_engine=ImageFont.Layout.BASIC)  # mesma medida em todo sistema
    return _fontes[chave].getlength(s) / 1000 * tam


def num(v, casas=1):
    s = f'{v:.{casas}f}'
    return s.replace('.', ',') if lingua == 'pt' else s


def T(x, y, s, tam=17, peso=500, cor=TINTA, anc='start', fam=CORPO, halo=None):
    assert tam >= 17, s
    w = largura(s, tam, peso, fam)
    x0 = x - {'start': 0, 'middle': w / 2, 'end': w}[anc]
    caixas.append((x0, y - .72 * tam, x0 + w, y + .2 * tam, s))
    base = f'x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-weight="{peso}" font-size="{tam}" text-anchor="{anc}"'
    if halo:
        o.append(f'<text {base} fill="none" stroke="{halo}" stroke-width="5" stroke-linejoin="round">{html.escape(s)}</text>')
    o.append(f'<text {base} fill="{cor}">{html.escape(s)}</text>')
    return w


def P(x, y, w, s, tam=17.5, peso=500, forte=700, linha=1.2, fam=CORPO, cor=TINTA, recuo=0):
    """Parágrafo com quebra automática e **negrito**. Devolve o y da última linha."""
    assert tam >= 17, s
    s = re.sub(r'(p) (<) |(Fig\.|WPP|IC|CI:) ', lambda m: m[0].replace(' ', '\u00a0'), s)
    palavras, atual, b = [], [], False
    for parte in re.split(r'(\*\*| +)', s):
        if parte == '**':
            b = not b
        elif not parte.strip(' '):
            if atual and parte:
                palavras.append(atual)
                atual = []
        else:
            atual.append((parte, b))
    if atual:
        palavras.append(atual)
    esp = largura('a a', tam, peso, fam) - largura('aa', tam, peso, fam)
    linhas, lin, usado = [], [], recuo
    for p in palavras:
        lp = sum(largura(t, tam, forte if n else peso, fam) for t, n in p)
        if lin and usado + esp + lp > w:
            linhas.append((lin, usado))
            lin, usado = [], 0
        usado += lp + (esp if lin else 0)
        lin.append(p)
    linhas.append((lin, usado))
    for i, (lin, usado) in enumerate(linhas):
        x0, yy = x + (recuo if i == 0 else 0), y + i * tam * linha
        trechos = []
        for j, p in enumerate(lin):
            for k, (t, n) in enumerate(p):
                t = (' ' if j and k == 0 else '') + t
                if trechos and trechos[-1][1] == n:
                    trechos[-1][0] += t
                else:
                    trechos.append([t, n])
        larg = usado - (recuo if i == 0 else 0)
        caixas.append((x0, yy - .72 * tam, x0 + larg, yy + .2 * tam, ''.join(t for t, _ in trechos)))
        o.append(f'<text x="{x0:.1f}" y="{yy:.1f}" font-family="{fam}" font-size="{tam}" fill="{cor}" xml:space="preserve">'
                 + ''.join(f'<tspan font-weight="{forte if n else peso}">{html.escape(t)}</tspan>' for t, n in trechos) + '</text>')
    return y + (len(linhas) - 1) * tam * linha


# ---------- formas ----------
def ret(x, y, w, h, cor, r=0, extra=''):
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{cor}" {extra}/>')


def reta(x1, y1, x2, y2, cor=TINTA, w=1.5, extra=''):
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{cor}" stroke-width="{w}" {extra}/>')


def ponto(x, y, r, cor, borda='#fff', w=1.0):
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{cor}" stroke="{borda}" stroke-width="{w}"/>')


def linha(pts, cor, w, extra=''):
    o.append(f'<path d="M{"L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="{cor}" stroke-width="{w}" stroke-linejoin="round" {extra}/>')


def foto(nome, x, y, w, h, alinha='xMidYMid'):
    b = base64.b64encode((AQUI / 'fotos' / nome).read_bytes()).decode()
    o.append(f'<svg x="{x}" y="{y}" width="{w}" height="{h}"><image width="{w}" height="{h}" preserveAspectRatio="{alinha} slice" href="data:image/jpeg;base64,{b}"/></svg>')


def secao(n, x, y, s, cor=TINTA):
    ponto(x + 15, y - 9, 15, MARINHO if cor == TINTA else AMARELO, 'none', 0)
    o.append(f'<text x="{x + 15}" y="{y - 2.5}" font-family="{CAB}" font-weight="800" font-size="21" fill="{"#fff" if cor == TINTA else MARINHO}" text-anchor="middle">{n}</text>')
    T(x + 39, y, s.upper(), 26, 800, cor, fam=CAB)


def etiqueta_h(x, y, h, cor=MARINHO):
    """Plaquinha H1, H2, H3 ou BR. Devolve a largura usada."""
    ret(x, y - 16.500, 31, 21, cor, 4)
    o.append(f'<text x="{x + 15.5}" y="{y - .5}" font-family="{CORPO}" font-weight="700" font-size="17" fill="#fff" text-anchor="middle">{h}</text>')
    return 38


def confirmada(x, y):
    ponto(x + 10, y - 7, 10.5, '#1E8A4C', 'none', 0)
    o.append(f'<path d="M{x + 5},{y - 7} l3.6,4 l6.400,-8" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>')
    return 27


def titulo_fig(x, y, w, s, h=None, n=None, tam=23):
    """Título com o achado. Com hipótese: H1, sinal de confirmada e o número da figura."""
    if h:
        dx = etiqueta_h(x, y - 1, h)
        dx += confirmada(x + dx, y - 1)
        s = f'Fig. {n} · {s}'
        return P(x, y, w, s, tam, 700, 700, 1.08, CAB, recuo=dx)
    return P(x, y, w, s, tam, 700, 700, 1.08, CAB)


# ---------- partes ----------
def titulo(t, base):
    """As últimas letras do título encolhem, todas apoiadas na mesma linha."""
    s, n = t['titulo'], t['encolhe']
    medida = [largura(s[:i], 100, 900, CAB) / 100 for i in range(len(s) + 1)]                # posição de cada letra, com o ajuste entre pares
    escala = [1 - (1 - MENOR) * max(0, i - len(s) + n) / (n - 1) for i in range(len(s))]
    passos = [(medida[i + 1] - medida[i]) * e for i, e in enumerate(escala)]
    tam, x, letras = (W - 2 * M) / sum(passos), M, ''
    for ch, e, p in zip(s, escala, passos):
        letras += f'<tspan x="{x:.1f}" font-size="{tam * e:.1f}">{html.escape(ch)}</tspan>'
        x += tam * p
    caixas.append((M, base - .7 * tam, x, base + 3, s))
    o.append(f'<text y="{base}" font-family="{CAB}" font-weight="900" fill="#fff">{letras}</text>')


def topo(t):
    ret(0, 0, W, Y_CTX, MARINHO)
    base = 159
    titulo(t, base)
    T(M, base + 34, t['sub'], 28, 600, AMARELO, fam=CAB)
    y, h = Y_FOTO, Y_FAIXA - Y_FOTO
    l1, l2 = h * 1800 / 1189, h * 1400 / 1227                                  # largura das fotos inteiras, sem corte
    x2 = W - M - l2
    x1 = x2 - 6 - l1
    foto('familia-1945.jpg', x1, y, l1, h)
    foto('mae-e-filho-2017.jpg', x2, y, l2, h)
    for x, yf, s in [(x2 - 15, y + h, t['foto_antes']), (W - M - 9, y + 35, t['foto_hoje'])]:
        w = largura(s, 17, 600)
        ret(x - w - 7, yf - 29, w + 14, 23, MARINHO, 3, 'fill-opacity=".78"')
        T(x, yf - 12, s, 17, 600, '#fff', 'end')
    for x, v, s in [(x1 + 18, d.first[BRASIL]['TFR'], t['antes']), (x2, d.last[BRASIL]['TFR'], t['hoje'])]:
        w = T(x, Y_CTX - 9, num(v), 54, 800, AMARELO, fam=CAB)
        negrito = re.search(r'\*\*(.+?)\*\*', s)[1]
        larg = min(155, W - M - x - w - 8)
        tam = min(19, 19 * (larg - 1) / largura(negrito, 19, 700))                    # a parte em negrito cabe em uma linha
        yy = P(x + w + 8, Y_CTX - 33, larg, s, round(tam, 2), 500, 700, 1.15, cor='#fff')
        assert yy < Y_CTX - 6, f'legenda da foto com linhas demais: {s}'
    # a pergunta, com a borda curva por cima da foto
    o.append(f'<path d="M0,{y} H{x1 + 8:.1f} C{x1 - 6:.1f},{y + 75} {x1 + 18:.1f},{y + 160} {x1 + 3:.1f},{Y_CTX} H0Z" fill="{AMARELO}"/>')
    T(M, y + 33, t['rot_pergunta'].upper(), 23, 800, MARINHO, fam=CAB)
    yy = P(M, y + 65, x1 - M - 14, t['pergunta'], 30, 700, 700, 1.1, cor=MARINHO)
    yy = P(M, yy + 28, x1 - M - 22, t['objetivo'], 17.5, linha=1.15, cor=MARINHO)
    yy = P(M, yy + 24, x1 - M - 22, t['importa'], 17.5, linha=1.15, cor=MARINHO)
    assert yy < Y_CTX - 8, 'painel amarelo cheio'


def contexto(t):
    ret(0, Y_CTX, W, Y_RES - Y_CTX, FUNDO)
    y = Y_CTX + 35
    secao(1, CE, y, t['sec1'])
    T(CE, y + 27, t['h_base'], 17.5)
    yy = y + 54
    for n, s in enumerate(t['h'], 1):
        etiqueta_h(CE, yy, f'H{n}')
        yy = P(CE + 40, yy, 232, s, 17.5, 600, linha=1.14) + 27
    x2, larg = 364, 262
    yy = P(x2, y + 27, larg, t['por_que'], linha=1.17)
    P(x2, yy + 25, larg, t['por_que_h'], linha=1.17)
    x3, l3 = 652, W - M - 652
    secao(2, x3, y, t['sec2'])
    yy = P(x3, y + 27, l3, t['met_dados'], linha=1.12)
    yy = P(x3, yy + 24, l3, t['met_grupos'], linha=1.12)
    yy = P(x3, yy + 24, l3, t['met_testes'], linha=1.12)
    assert yy < Y_RES - 6, 'dados e método não cabem na faixa'


def fig1(t, x, y, w):
    """Dois mapas: o grupo de 1950 (cores das figuras 2 e 3) e o 1º ano abaixo de 2,1."""
    titulo_fig(x, y, w, t['f1'], tam=23)
    lm = (w - 24) / 2
    n = {g: sum(v == g for v in grupo.values()) for g in GRUPOS}
    classe = {i: next(k for k, (lim, _) in enumerate(FAIXAS) if (chegada[i] or 9999) <= lim) for i in chegada}
    m = Counter(classe.values())
    partes = [(lambda i: COR[GRUPOS.index(grupo[i])], [(COR[k], f"{t['grupos'][k]} ({n[GRUPOS[k]]})") for k in (2, 1, 0)], 1),
              (lambda i: FAIXAS[classe[i]][1], [(FAIXAS[k][1], f"{s} ({m[k]})") for k, s in enumerate(t['f1_leg'])], 1)]
    fim = 0
    for q, (cor, leg, _) in enumerate(partes):
        xx = x + q * (lm + 24)
        T(xx, y + 23, t['f1_rot'][q], 17.5, 700)
        def desenho(x0, larg):
            fs, alt = mapa.caminhos(geo, x0, y + 29, larg, lat0=-54, lat1=77, minarea=.3)
            xs = [float(v) for _, p in fs for v in re.findall(r'(-?[\d.]+)[ ,]-?[\d.]+', p)]
            return fs, alt, min(xs), max(xs)
        larg = 254 * 1.25
        _, _, a, b = desenho(0, larg)
        formas, h, a, b = desenho(xx + (lm - (b - a)) / 2 - a, larg)
        assert b - a <= lm + 8, 'mapa mais largo que a coluna'
        for i, p in formas:
            o.append(f'<path d="{p}" fill="{cor(i) if i in chegada else SEM_DADO}" stroke="#fff" stroke-width=".5" stroke-linejoin="round"/>')
        o.append(f'<path d="{next(p for i, p in formas if i == BRASIL)}" fill="none" stroke="{TINTA}" stroke-width="2" stroke-linejoin="round"/>')
        yl = y + 29 + h + 16
        for j, (k, s) in enumerate(leg):
            lado = 130 if len(leg) == 4 and j == 1 else 0  # os dois períodos observados na mesma linha
            yl -= 19.5 if lado else 0
            ret(xx + lado, yl - 13, 18, 15, k)
            T(xx + lado + 24, yl, s, 17, halo='#fff')
            yl += 19.5
        fim = max(fim, yl - 19.5)
    return fim


def fig2(t, x, y, w, h):
    """Mediana de cada grupo e o Brasil, ano a ano."""
    yt = titulo_fig(x, y, w, t['f2'], 'H1', 2)
    T(x, yt + 22, t['f2_y'], 17, 500, CINZA)
    xa, xb, ya, yb, fim = x + 40, x + w - 4, yt + 31, y + h - 40, 2050
    X, Y = (lambda a: xa + (a - 1950) / (fim - 1950) * (xb - xa)), (lambda v: yb - v / 7 * (yb - ya))
    ret(X(2023.5), ya, xb - X(2023.5), yb - ya, CLARO)
    for v in (0, 2, 4, 6):
        reta(xa, Y(v), xb, Y(v), GRADE if v else CINZA, 1)
        T(xa - 6, Y(v) + 6, str(v), 17, 500, CINZA, 'end')
    for a in (1950, 1975, 2000, 2023, 2050):
        T(X(a), yb + 18, str(a), 17, 500, CINZA, {1950: 'start', 2050: 'end'}.get(a, 'middle'))
    for g, cor in zip(GRUPOS, COR):
        linha([(X(a), Y(mediana[g][a])) for a in range(1950, 2024)], cor, 3.6)
        linha([(X(a), Y(mediana[g][a])) for a in range(2023, fim + 1)], cor, 3, 'stroke-dasharray="6 4"')
    for cor, esp in ((TINTA, 7), (AMARELO, 4)):
        linha([(X(a), Y(serie[BRASIL][a])) for a in range(1950, 2024)], cor, esp, 'stroke-linecap="round"')
    for k, a, v in ((2, 1992, 5.35), (1, 1951, 3.15), (0, 1951, .7)):
        T(X(a), Y(v), t['grupos'][k], 17, 700, COR[k], halo='#fff')
    T(X(1976), Y(4.3), t['brasil'], 19, 700, halo='#fff')
    T(xb - 5, ya + 17, t['projecao'], 17, 500, CINZA, 'end')
    P(x, yb + 40, w, t['f2_nota'], 17)


def fig3(t, x, y, w, h):
    """Quanto de cada grupo já ficou abaixo de 2,1, ano a ano."""
    titulo_fig(x, y, w, t['f3'], 'H2', 3, 21.8)
    T(x, y + 21, t['f3_y'], 17, 500, CINZA)
    xa, xb, ya, yb = x + 40, x + w - 4, y + 32, y + h - 40
    X, Y = (lambda a: xa + (a - 1950) / 150 * (xb - xa)), (lambda v: yb - v / 100 * (yb - ya))
    ret(X(2023.5), ya, xb - X(2023.5), yb - ya, CLARO)
    T(X(2024), yb - 7, t['projecao'], 17, 500, PROJ)
    for v in (0, 50, 100):
        reta(xa, Y(v), xb, Y(v), CINZA if v == 0 else GRADE, 1)
        T(xa - 6, Y(v) + 6, str(v), 17, 500, CINZA, 'end')
    for a in range(1950, 2101, 25):
        T(X(a), yb + 18, str(a), 17, 500, CINZA, {1950: 'start', 2100: 'end'}.get(a, 'middle'))
    curvas = []
    for g, cor in zip(GRUPOS, COR):
        ids = [i for i in serie if grupo[i] == g and chegada[i] != 1950]
        assert len(ids) == res['h2']['grupos'][g]['n']
        pts, ant = [], 0
        for a in range(1950, 2101):
            v = 100 * sum((chegada[i] or 9999) <= a for i in ids) / len(ids)
            pts += [(X(a), Y(ant)), (X(a), Y(v))]
            ant = v
        linha(pts, cor, 4.2)
        curvas.append(len(ids))
    anos = [res['h2']['grupos'][g]['metade_ate'] for g in GRUPOS]
    for a, cor in zip(anos, COR):
        ponto(X(a), Y(50), 7, cor, '#fff', 2)
    T(X(anos[0]) + 4, Y(50) + 22, str(anos[0]), 18, 700, halo='#fff')
    T(X(anos[1]) + 4, Y(50) + 22, str(anos[1]), 18, 700, halo='#fff')
    T(X(anos[2]), Y(50) + 22, str(anos[2]), 18, 700, anc='middle', halo=CLARO)
    P(x, yb + 40, w, t['f3_leia'], 17)
    n = [res['h2']['grupos'][g]['n'] for g in GRUPOS]
    for q, s in enumerate([*t['grupos'][0].split(), f'({n[0]})']):
        T(xa + 3, Y(100) + 17 + 17.5 * q, s, 17, 700, COR[0], halo='#fff')
    T(X(2024), Y(66), f"{t['grupos'][1]} ({n[1]})", 17, 700, COR[1])
    T(xb - 6, yb - 25, f"{t['grupos'][2]} ({n[2]})", 17, 700, COR[2], 'end')
    T(xb - 6, yb - 7, t['f3_fora'], 17, 500, CINZA, 'end')


def fig4(t, x, y, w):
    """Razões de risco do modelo de Cox, uma embaixo da outra."""
    yy = titulo_fig(x, y, w, t['f4'], 'H3', 4, 23) + 10
    for k in ('tfr', 'lex'):
        ret(x, yy, w, 65, FUNDO, 6)
        n = T(x + 8, yy + 50, '×' + num(res['h3'][k]['hr']), 48, 800, COR[2] if k == 'tfr' else COR[0], fam=CAB)
        fim = P(x + 98, yy + 19, w - 102, t['f4_' + k], 17, linha=1.13)
        assert fim < yy + 62, f'fig. 4 com linhas demais: {k}'
        yy += 69
    return P(x, yy + 13, w, t['f4_nota'], 17, linha=1.1, cor=CINZA)


def fig5(t, x, y, w, h):
    """O Brasil e os 20 mais parecidos: ano da chegada de cada um."""
    yt = P(x, y, w, t['f5'], 22.5, 700, 700, 1.08, CAB, recuo=etiqueta_h(x, y - 1, 'BR', VERDE_BR))
    lista = sorted([dict(id=BRASIL, ano=chegada[BRASIL]), *vizinhos], key=lambda v: (v['ano'] or 9999, v['id'] != BRASIL))
    T(x, yt + 21, t['f5_sub'], 17, 500, CINZA)
    y0, y1 = yt + 30, y + h
    passo = (y1 - y0) / len(lista)
    assert passo >= 16.5, f'lista apertada: {passo:.1f}'
    xa, xb = x + 136, x + w - 42
    X = lambda a: xa + (a - 1985) / 115 * (xb - xa)
    ret(X(2023.5), y0, x + w - X(2023.5), y1 - y0, CLARO)
    xbr = X(chegada[BRASIL])
    abaixo = y0 + passo * (1 + [v['id'] for v in lista].index(BRASIL))
    reta(xbr, abaixo, xbr, y1, TINTA, 1.5, 'stroke-dasharray="3 4"')
    for n, v in enumerate(lista):
        yy, br, a = y0 + (n + .5) * passo, v['id'] == BRASIL, v['ano']
        if br:
            ret(x, yy - passo / 2, X(2018) + 28 - x, passo, AMARELO, 3)
        assert a is None or a == chegada[v['id']]
        T(x + 126, yy + 6, t['nomes'][v['id']], 17, 700 if br else 500, anc='end')
        if a is None:
            T(x + w - 4, yy + 6, t['f5_nao'], 17, 600, anc='end')
            continue
        obs = a <= 2023
        ponto(X(a), yy, 5.6, COR[2] if obs else '#fff', TINTA if br else COR[2], 2 if br or not obs else 0)
        perto = X(a) + 11 + largura(str(a), 17) > x + w                     # sem espaço à direita: o ano vai à esquerda
        T(X(a) + (-11 if perto else 11), yy + 6, str(a), 17, 700 if br else 500, anc='end' if perto else 'start')
    # legenda no canto vazio de cima e nota no canto vazio de baixo
    xl = x + w - 104
    for k, s in enumerate(t['f5_leg']):
        yy = y0 + 18 + k * 21
        ponto(xl, yy - 6, 5.6, '#fff' if k else COR[2], COR[2], 2 if k else 0)
        T(xl + 12, yy, s, 17)


def conclusao(t):
    y = Y_FIM
    foto('avenida-paulista-2014.jpg', 0, y, W, H - y)
    ret(0, y, W, H - y, MARINHO, 0, 'fill-opacity=".8"')
    secao(4, CE, y + 37, t['sec4'], '#fff')
    T(CE + 39 + largura(t['sec4'].upper(), 26, 800, CAB) + 16, y + 38, t['fim'], 36, 800, AMARELO, fam=CAB)
    for x, larg, s in [(CE, 358, t['fim_texto']), (442, 388, t['limites']), (854, W - M - 854, t['proximo'])]:
        P(x, y + 66, larg, s, 17.8, linha=1.15, cor='#fff')
    # referências presas ao pé da folha
    marca = len(o), len(caixas)
    fim = P(M, 0, W - 2 * M, t['refs'], 17, linha=1.13, cor='#D8E2F0')
    del o[marca[0]:], caixas[marca[1]:]
    reta(M, FIM - 4 - fim - 21, W - M, FIM - 4 - fim - 21, '#7F93B5', 1)
    P(M, FIM - 4 - fim, W - 2 * M, t['refs'], 17, linha=1.13, cor='#D8E2F0')


# ---------- montagem ----------
def confere_layout():
    """Nada fora da margem nem por cima de outro texto."""
    erros = []
    for i, (a, b, e, f, s) in enumerate(caixas):
        if a < M - 2 or e > W - M + 2 or f > FIM + 2 or b < 40:
            erros.append(f'fora da margem: {s!r} ({a:.0f},{b:.0f},{e:.0f},{f:.0f})')
        for a2, b2, e2, f2, s2 in caixas[:i]:
            if min(e, e2) - max(a, a2) > 1 and min(f, f2) - max(b, b2) > 2:
                erros.append(f'sobreposto: {s!r} com {s2!r}')
    return erros


def desenha(lg):
    global lingua
    lingua = lg
    o.clear(), caixas.clear()
    h2, h3 = res['h2'], res['h3']
    m1, m2, m3 = (h2['grupos'][g]['metade_ate'] for g in GRUPOS)
    n = dict(paises=len(serie), caiu=res['h1']['caiu'], m50=num(res['h1']['mediana_1950']), m23=num(res['h1']['mediana_2023']), br=chegada[BRASIL],
             ate2023=sum((a or 9999) <= 2023 for a in chegada.values()), chegadas=h2['chegadas'], projetadas=h2['projetadas'],
             ja=len(res['ja_abaixo_em_1950']), dif=m3 - m1, nunca=sum(a is None for a in chegada.values()), m1=m1, m2=m2, m3=m3, africa=chegada[710], dp_tfr=num(res['h3_dp']['tfr']), dp_lex=num(res['h3_dp']['lex']),
             hr_tfr_a=num(h3['tfr']['ic'][0], 2), hr_tfr_b=num(h3['tfr']['ic'][1], 2), hr_lex_a=num(h3['lex']['ic'][0], 2), hr_lex_b=num(h3['lex']['ic'][1], 2))
    pre = lambda v: v if not isinstance(v, str) or '{}' in v else v.format(**n)
    t = {k: [pre(i) for i in v] if isinstance(v, list) else pre(v) for k, v in getattr(textos, lg.upper()).items()}
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="594mm" height="841mm" xml:lang="{"pt-BR" if lg == "pt" else "en"}">'
             f'<title>{html.escape(t["titulo"])}</title><desc>{html.escape(t["pergunta"] + " " + t["fim_texto"].replace("**", ""))}</desc>')
    ret(0, 0, W, H, '#fff')
    topo(t)
    contexto(t)
    y = Y_RES + 32
    secao(3, CE, y, t['sec3'])
    y1 = fig1(t, CE, y + 29, LE) + 29
    alto = (Y_FIM - 8 - y1 - 28) / 2 + 2
    # título da Fig. 2 em uma linha: os 25 que sobram viram respiro entre as figuras
    y1b, alto2 = y1 + 12, alto - 24
    fig2(t, CE, y1b, LE, alto2)
    fig3(t, CE, y1 + alto + 28, LE, alto - 4)
    fim4 = fig4(t, CD, y, LD)
    y4 = fim4 + 40
    fig5(t, CD, y4, LD, Y_FIM - 6 - y4)
    conclusao(t)
    o.append('</svg>')
    return ''.join(o)


def navegador():
    """Caminho do Edge, Chrome ou Chromium deste computador."""
    nomes = ['msedge', 'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'chrome']
    pastas = [os.environ.get(v, '') for v in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA')]
    fixos = [Path(p) / c for p in pastas if p for c in ('Microsoft/Edge/Application/msedge.exe', 'Google/Chrome/Application/chrome.exe')]
    fixos += [Path('/Applications') / c for c in ('Google Chrome.app/Contents/MacOS/Google Chrome', 'Microsoft Edge.app/Contents/MacOS/Microsoft Edge')]
    achado = os.environ.get('NAVEGADOR') or next((str(c) for c in fixos if c.exists()), None) or next(filter(None, map(shutil.which, nomes)), None)
    assert achado, 'instale o Edge, o Chrome ou o Chromium, ou informe o caminho em NAVEGADOR'
    return achado


def exporta(destino, svg):
    """SVG, PDF vetorial em A1 e PNG de conferência, feitos com o navegador."""
    destino.with_suffix('.svg').write_text(svg, encoding='utf-8', newline='\n')
    faces = ''.join(f"@font-face{{font-family:'{f}';font-weight:{p};src:url('{(AQUI / 'fontes' / (f.replace(' ', '') + '-' + n + '.ttf')).as_uri()}')}}"
                    for f in (CORPO, CAB) for p, n in ESTILO.items() if (AQUI / 'fontes' / f"{f.replace(' ', '')}-{n}.ttf").exists())
    programa = [navegador(), '--headless', '--disable-gpu']
    if hasattr(os, 'geteuid') and os.geteuid() == 0:            # no Colab o navegador roda como administrador
        programa.append('--no-sandbox')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        for tipo in ('pdf', 'png'):
            w, h = ('595mm', '841mm') if tipo == 'pdf' else (f'{W}px', f'{H}px')
            corpo = svg.replace('width="594mm" height="841mm"', f'width="{w}" height="{h}" preserveAspectRatio="none"', 1)
            pag = Path(tmp) / f'{tipo}.html'
            pag.write_text(f'<!doctype html><meta charset="utf-8"><title>{destino.name}</title><style>{faces}@page{{size:594mm 841mm;margin:0}}html,body{{margin:0}}svg{{display:block}}body{{width:{'594.2mm' if tipo == 'pdf' else w};height:{h};overflow:hidden}}</style>{corpo}', encoding='utf-8')
            arq = destino.with_suffix('.' + tipo)
            arq.unlink(missing_ok=True)
            acao = [f'--print-to-pdf={arq}', '--no-pdf-header-footer'] if tipo == 'pdf' else [f'--screenshot={arq}', f'--window-size={W},{H}', '--force-device-scale-factor=2']
            subprocess.run([*programa, '--allow-file-access-from-files', f'--user-data-dir={tmp}/edge', '--virtual-time-budget=5000', *acao, pag.as_uri()], check=True, capture_output=True, timeout=90)
            for _ in range(40):
                if arq.exists() and arq.stat().st_size:
                    break
                time.sleep(.25)
    pdf = destino.with_suffix('.pdf').read_bytes()
    assert len(pdf) < 10_000_000 and len(re.findall(rb'/Type /Page\b', pdf)) == 1, len(pdf)


if __name__ == '__main__':
    for lg, nome in [('pt', 'a-familia-encolheu'), ('en', 'the-family-shrank')]:
        if len(sys.argv) > 1 and lg not in sys.argv[1:]:                # gerar.py pt  ou  gerar.py en
            continue
        svg = desenha(lg)
        for erro in confere_layout():
            print(lg, '·', erro)
        (AQUI / lg).mkdir(exist_ok=True)
        exporta(AQUI / lg / nome, svg)
        palavras = re.findall(r'\w+', ' '.join(q[4] for q in caixas))
        print(lg, nome, (AQUI / lg / f'{nome}.pdf').stat().st_size // 1024, 'kB ·', len(palavras), 'palavras')
