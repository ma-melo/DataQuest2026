"""Desenha o pôster "A família encolheu" (versão com fotos) em A1 vertical, em português e em inglês.

Uso, na raiz do repositório: python3 posters/familia/gerar.py
Dependencias: libcairo2; librsvg2-2; libpangocairo-1.0-0; libfontconfig1
Os textos estão em textos.py e os resultados dos testes em resultados.json (feito por conferir.py).
Medidas: 1 unidade do desenho = 0,5 mm. Fonte mínima de 17 unidades = 24 pt. Margem lateral de 60 = 3 cm.
"""
import base64
import itertools
import ctypes as c
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from statistics import median

AQUI = Path(__file__).absolute().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent)]
fontconfig = c.CDLL('libfontconfig.so.1')
fontconfig.FcConfigAppFontAddFile.argtypes = [c.c_void_p, c.c_char_p]
for arquivo in sorted((AQUI / 'fontes').glob('*.ttf')):      # vale só para este processo
    assert fontconfig.FcConfigAppFontAddFile(None, str(arquivo).encode()), arquivo
import dados as d
import mapa
import render as R
import textos

W, H, M = 1188, 1682, 60
FIM = 1634                                                     # último y com texto
CD, LD = 744, W - 60 - 744                                     # coluna direita: início e largura
CE, LE = M, 656                                                # coluna esquerda
Y_FOTO, Y_FAIXA, Y_CTX, Y_RES, Y_FIM = 212, 448, 501, 728, 1427  # onde começa cada parte
CORPO, CAB = 'Barlow', 'Barlow Condensed'
MENOR = .42                                                    # tamanho da última letra do título em relação à primeira
MARINHO, AMARELO, TINTA, CINZA = '#10264D', '#FFC52E', '#14233F', '#51617D'
FUNDO, CLARO, GRADE, SEM_DADO = '#E9F0F8', '#F1F4F8', '#D3DCE8', '#D3D8DF'
GRUPOS = ['Advanced transition', 'Early transition', 'High fertility']
COR = ['#0E3D7E', '#3F8FD6', '#D9622B']                       # quem chegou cedo em azul, quem chega tarde em laranja
FAIXAS = [(1974, '#0E3D7E'), (1999, '#3F8FD6'), (2023, '#A6CDEE'), (2050, '#FBCFA0'), (2100, '#EC8F45'), (9999, '#9A3A10')]
BRASIL = 76

grupo = {r['LocID']: r['nome'] for r in d.initial}
res = json.loads((AQUI / 'resultados.json').read_text(encoding='utf-8'))
geo = mapa.carregar(AQUI / 'mundo-110m.json')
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
def largura(s, tam, peso=500, fam=CORPO):
    f = R.font(f'{fam}, {ESTILO[peso]} 100px'.encode())      # a vírgula separa família e estilo
    R.setfont(R.layout, f)
    R.freefont(f)
    R.settext(R.layout, s.encode(), -1)
    w = R.I()
    R.measure(R.layout, c.byref(w), None)
    return w.value / 102400 * tam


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


def etiqueta_h(x, y, h):
    """Plaquinha H1, H2, H3. Devolve a largura usada."""
    ret(x, y - 16.500, 31, 21, MARINHO, 4)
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
    x1, x2 = 532, 906                                                          # começo de cada foto
    foto('familia-1945.jpg', x1, y, x2 - x1 - 5, h)
    foto('mae-e-filho-2017.jpg', x2, y, W - x2, h, 'xMidYMin')
    for x, s in [(x2 - 14, t['foto_antes']), (W - M, t['foto_hoje'])]:
        w = largura(s, 17, 600)
        ret(x - w - 7, y + h - 29, w + 14, 23, MARINHO, 3, 'fill-opacity=".78"')
        T(x, y + h - 12, s, 17, 600, '#fff', 'end')
    for x, v, s in [(x1 + 38, d.first[BRASIL]['TFR'], t['antes']), (x2, d.last[BRASIL]['TFR'], t['hoje'])]:
        w = T(x, Y_CTX - 9, num(v), 58, 800, AMARELO, fam=CAB)
        negrito = re.search(r'\*\*(.+?)\*\*', s)[1]
        tam = min(19, 19 * 150 / largura(negrito, 19, 700))                    # a parte em negrito cabe em uma linha
        yy = P(x + w + 10, Y_CTX - 33, 151, s, round(tam, 2), 500, 700, 1.15, cor='#fff')
        assert yy < Y_CTX - 6, f'legenda da foto com linhas demais: {s}'
    # a pergunta, com a borda curva por cima da foto
    o.append(f'<path d="M0,{y} H{x1 + 30} C{x1 - 6},{y + 90} {x1 + 48},{y + 190} {x1 + 8},{Y_CTX} H0Z" fill="{AMARELO}"/>')
    T(M, y + 37, t['rot_pergunta'].upper(), 23, 800, MARINHO, fam=CAB)
    yy = P(M, y + 76, x1 - M - 14, t['pergunta'], 34, 700, 700, 1.1, cor=MARINHO)
    P(M, yy + 38, x1 - M - 22, t['objetivo'], 18.3, linha=1.17, cor=MARINHO)


def contexto(t):
    ret(0, Y_CTX, W, Y_RES - Y_CTX, FUNDO)
    y = Y_CTX + 35
    secao(1, CE, y, t['sec1'])
    T(CE, y + 27, t['h_base'], 17.5)
    yy = y + 54
    for n, s in enumerate(t['h'], 1):
        etiqueta_h(CE, yy, f'H{n}')
        yy = P(CE + 40, yy, 296, s, 17.5, 600, linha=1.14) + 27
    x2, larg = 432, 284
    yy = P(x2, y + 27, larg, t['por_que'], linha=1.17)
    P(x2, yy + 25, larg, t['por_que_h'], linha=1.17)
    secao(2, CD, y, t['sec2'])
    yy = P(CD, y + 27, LD, t['met_dados'], linha=1.17)
    yy = P(CD, yy + 25, LD, t['met_grupos'], linha=1.17)
    P(CD, yy + 25, LD, t['met_testes'], linha=1.17)


def fig1(t, x, y, w):
    """Mapa: 1º ano abaixo de 2,1. Azul = observado, laranja = projeção."""
    titulo_fig(x, y, w, t['f1'], tam=24)
    formas, h = mapa.caminhos(geo, x + 36, y + 11, w - 36, lat0=-54, lat1=77, minarea=.3)
    for i, p in formas:
        cor = next(k for lim, k in FAIXAS if (chegada[i] or 9999) <= lim) if i in chegada else SEM_DADO
        o.append(f'<path d="{p}" fill="{cor}" stroke="#fff" stroke-width=".8" stroke-linejoin="round"/>')
    contorno = next(p for i, p in formas if i == BRASIL)
    o.append(f'<path d="{contorno}" fill="none" stroke="{TINTA}" stroke-width="2.4" stroke-linejoin="round"/>')
    T(x + w * .43, y + h * .86, t['f1_br'], 18, 700, halo='#fff')
    # legenda no Pacífico
    yl = y + h - 122
    T(x, yl, t['f1_rot'], 17, 700)
    for (lim, k), s in zip(FAIXAS, t['f1_leg']):
        yl += 20.500
        ret(x, yl - 13, 20, 15, k)
        T(x + 27, yl, s, 17)
    return y + h + 11


def fig2(t, x, y, w, h):
    """Mediana de cada grupo e o Brasil, ano a ano."""
    yt = titulo_fig(x, y, w, t['f2'], 'H1', 2)
    T(x, yt + 22, t['f2_y'], 17, 500, CINZA)
    xa, xb, ya, yb, fim = x + 18, x + w, yt + 32, y + h - 42, 2050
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
    for k in range(3):
        yy = ya + 10 + 19 * k
        reta(X(1999), yy, X(1999) + 22, yy, COR[2 - k], 4)
        T(X(1999) + 28, yy + 6, t['grupos'][2 - k], 17, 600)
    T(X(1980), Y(4.35), t['brasil'], 19, 700, halo='#fff')
    T(xb - 5, yb - 6, t['projecao'], 17, 500, CINZA, 'end')
    P(x, yb + 40, w, t['f2_nota'], 17)


def fig3(t, x, y, w, h):
    """Quanto de cada grupo já ficou abaixo de 2,1, ano a ano."""
    titulo_fig(x, y, w, t['f3'], 'H2', 3, 24)
    T(x, y + 23, t['f3_y'], 17, 500, CINZA)
    xa, xb, ya, yb = x + 40, x + w - 4, y + 36, y + h - 20
    X, Y = (lambda a: xa + (a - 1950) / 150 * (xb - xa)), (lambda v: yb - v / 100 * (yb - ya))
    ret(X(2023.5), ya, xb - X(2023.5), yb - ya, CLARO)
    T(X(2025), yb - 7, t['projecao'], 17, 500, CINZA)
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
    reta(X(anos[0]) + 8, Y(50), X(anos[2]) - 14, Y(50), TINTA, 2)
    o.append(f'<path d="M{X(anos[2]) - 18:.1f},{Y(50) - 5.5:.1f}l11,5.500l-11,5.500Z" fill="{TINTA}"/>')
    for a, cor in zip(anos, COR):
        ponto(X(a), Y(50), 7, cor, '#fff', 2)
    T(X(anos[0]) + 4, Y(50) + 23, str(anos[0]), 19, 700, halo='#fff')
    T(X(anos[1]) + 6, Y(50) + 23, str(anos[1]), 19, 700, halo='#fff')
    T(X(anos[2]) + 6, Y(50) + 23, str(anos[2]), 19, 700, halo=CLARO)
    T(X(2012.5), Y(50) + 20, t['f3_dif'], 22, 800, anc='middle', fam=CAB)
    for k, (px, py) in enumerate([(xa + 3, Y(90)), (X(2010), Y(63)), (X(2060), Y(29))]):
        n = t['f3_n'].format(res['h2']['grupos'][GRUPOS[k]]['n'])
        if k == 1:
            P(px, py, 300, f"**{t['grupos'][k]}:** {n}", 18)
        else:
            yy = P(px, py, 200 if k else 108, f"**{t['grupos'][k]}:**", 18, linha=1.05)
            T(px, yy + 18.5, n, 17)
    T(xb - 6, yb - 7, t['f3_fora'], 17, 500, CINZA, 'end')


def fig4(t, x, y, w):
    """Razões de risco do modelo de Cox."""
    titulo_fig(x, y, w, t['f4'], 'H3', 4, 24)
    esp = largura('a a', 17) - largura('aa', 17)
    for k, xx, larg in (('tfr', x, w - 350), ('lex', x + w - 338, 338)):  # a frase do segundo quadro é mais longa
        ret(xx, y + 9, larg, 84, FUNDO, 6)
        n = T(xx + 8, y + 45, '×' + num(res['h3'][k]['hr']), 42, 800, COR[2] if k == 'tfr' else COR[0], fam=CAB)
        # as duas primeiras linhas ficam ao lado do número; as outras usam a largura toda
        linhas, usado, forte = [[]], 0, False
        for p in re.split(r'(\*\*| +)', t['f4_' + k]):
            if p == '**':
                forte = not forte
            elif p.strip(' '):
                lp = largura(p, 17, 700 if forte else 500)
                if linhas[-1] and usado + esp + lp > (larg - 16 if len(linhas) > 2 else larg - n - 23):
                    linhas.append([])
                    usado = 0
                usado += lp + (esp if linhas[-1] else 0)
                linhas[-1].append((p, forte))
        assert len(linhas) <= 4, t['f4_' + k]
        for i, lin in enumerate(linhas):
            partes = [(b, ' '.join(p for p, _ in g)) for b, g in itertools.groupby(lin, key=lambda q: q[1])]
            s = ' '.join(f'**{p}**' if b else p for b, p in partes)
            P(xx + 8 + (n + 9 if i < 2 else 0), y + 27 + i * 19.2, larg, s, 17)


def fig5(t, x, y, w, h):
    """O Brasil e os 20 mais parecidos: ano da chegada de cada um."""
    yt = titulo_fig(x, y, w, t['f5'], tam=22.5)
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
    for x, larg, s in [(CE, 420, t['fim_texto']), (510, 318, t['limites']), (856, W - M - 856, t['proximo'])]:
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
    m1, _, m3 = (h2['grupos'][g]['metade_ate'] for g in GRUPOS)
    n = dict(paises=len(serie), caiu=res['h1']['caiu'], m50=num(res['h1']['mediana_1950']), m23=num(res['h1']['mediana_2023']), br=chegada[BRASIL],
             ate2023=sum((a or 9999) <= 2023 for a in chegada.values()), chegadas=h2['chegadas'], projetadas=h2['projetadas'],
             ja=len(res['ja_abaixo_em_1950']), dif=m3 - m1, m1=m1, m3=m3, africa=chegada[710], dp_tfr=num(res['h3_dp']['tfr']), dp_lex=num(res['h3_dp']['lex']),
             hr_tfr_a=num(h3['tfr']['ic'][0], 2), hr_tfr_b=num(h3['tfr']['ic'][1], 2), hr_lex_a=num(h3['lex']['ic'][0], 2), hr_lex_b=num(h3['lex']['ic'][1], 2))
    pre = lambda v: v if not isinstance(v, str) or '{}' in v else v.format(**n)
    t = {k: [pre(i) for i in v] if isinstance(v, list) else pre(v) for k, v in getattr(textos, lg.upper()).items()}
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="594mm" height="841mm" xml:lang="{"pt-BR" if lg == "pt" else "en"}">'
             f'<title>{html.escape(t["titulo"])}</title><desc>{html.escape(t["pergunta"] + " " + t["fim_texto"].replace("**", ""))}</desc>')
    ret(0, 0, W, H, '#fff')
    topo(t)
    contexto(t)
    y = Y_RES + 34
    secao(3, CE, y, t['sec3'])
    y1 = fig1(t, CE, y + 30, LE)
    fig3(t, CE, y1 + 24, LE, 206)
    fig4(t, CE, y1 + 24 + 206 + 31, LE)
    fig2(t, CD, y, LD, 220)
    fig5(t, CD, y + 220 + 30, LD, Y_FIM - 10 - (y + 250))
    conclusao(t)
    o.append('</svg>')
    return ''.join(o)


def exporta(destino, svg):
    """SVG, PDF vetorial (com as fotos em JPEG) e PNG de conferência."""
    dado = svg.encode()
    destino.with_suffix('.svg').write_bytes(dado)
    novo = R.bind(R.rsvg, 'rsvg_handle_new_with_flags', R.P, R.I)
    escreve = R.bind(R.rsvg, 'rsvg_handle_write', R.I, R.P, R.S, c.c_size_t, R.P)
    fecha = R.bind(R.rsvg, 'rsvg_handle_close', R.I, R.P, R.P)
    h = novo(3)                                                # aceita SVG grande e guarda o JPEG original das fotos
    assert h and escreve(h, dado, len(dado), None) and fecha(h, None)
    for tipo in ('pdf', 'png'):
        arq = destino.with_suffix('.' + tipo)
        w, alt = (594 * 72 / 25.4, 841 * 72 / 25.4) if tipo == 'pdf' else (W, H)
        sup = R.pdf(str(arq).encode(), w, alt) if tipo == 'pdf' else R.bitmap(0, w, alt)
        if tipo == 'pdf':
            R.bind(R.cairo, 'cairo_pdf_surface_restrict_to_version', None, R.P, R.I)(sup, 0)
        ctx = R.context(sup)
        assert R.draw(h, ctx, (R.D * 4)(0, 0, w, alt), None)
        R.destroy(ctx)
        if tipo == 'png':
            assert R.png(sup, str(arq).encode()) == 0
        R.finish(sup)
        assert R.status(sup) == 0
        R.release(sup)
    pdf = destino.with_suffix('.pdf').read_bytes()
    assert len(pdf) < 10_000_000 and len(re.findall(rb'/Type /Page\b', pdf)) == 1, len(pdf)
    R.unref(h)


if __name__ == '__main__':
    for lg, nome in [('pt', 'a-familia-encolheu'), ('en', 'the-family-shrank')]:
        svg = desenha(lg)
        for erro in confere_layout():
            print(lg, '·', erro)
        (AQUI / lg).mkdir(exist_ok=True)
        exporta(AQUI / lg / nome, svg)
        palavras = re.findall(r'\w+', ' '.join(q[4] for q in caixas))
        print(lg, nome, (AQUI / lg / f'{nome}.pdf').stat().st_size // 1024, 'kB ·', len(palavras), 'palavras')
