"""Gera as ilustrações SVG usadas só pelas fichas de teste. Uso: python3 _sistema/teste/gerar.py"""
import os, random
OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

def svg(w, h, corpo, defs=""):
    selo = (f'<g transform="translate({w-182},{h-40})"><rect width="166" height="26" rx="13" fill="#000" fill-opacity=".38"/>'
            f'<text x="83" y="17.5" text-anchor="middle" font-family="Arial,sans-serif" font-size="12" fill="#fff" fill-opacity=".9">Imagem ilustrativa · teste</text></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{defs}</defs>{corpo}{selo}</svg>')

DEFS_MADEIRA = '''
<linearGradient id="parede" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EDE3D4"/><stop offset="1" stop-color="#E2D4C0"/></linearGradient>
<linearGradient id="mad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B98B5B"/><stop offset="1" stop-color="#94673D"/></linearGradient>
<linearGradient id="mad2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A57749"/><stop offset=".5" stop-color="#B8895A"/><stop offset="1" stop-color="#A27447"/></linearGradient>
<linearGradient id="laca" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2E3A46"/><stop offset="1" stop-color="#232C36"/></linearGradient>
<linearGradient id="pedra" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#F6F2EC"/><stop offset="1" stop-color="#E9E2D8"/></linearGradient>
<linearGradient id="piso" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CDB99F"/><stop offset="1" stop-color="#B9A285"/></linearGradient>
<radialGradient id="luz" cx=".5" cy="0" r="1"><stop offset="0" stop-color="#FFF6E2" stop-opacity=".9"/><stop offset="1" stop-color="#FFF6E2" stop-opacity="0"/></radialGradient>
<linearGradient id="sombra" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".22"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>
'''

def portas(x, y, w, h, n, fill="url(#mad)", puxador="h", cor_p="#3A2A1C", veio=True):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>'
    pw = w / n
    for i in range(n):
        px = x + i * pw
        s += f'<rect x="{px+3}" y="{y+3}" width="{pw-6}" height="{h-6}" fill="{fill}" stroke="#000" stroke-opacity=".12" stroke-width="2"/>'
        if veio:
            for k in range(3):
                vx = px + pw * (0.25 + 0.25 * k)
                s += f'<path d="M{vx} {y+8} C {vx+6} {y+h*.35}, {vx-6} {y+h*.65}, {vx} {y+h-8}" stroke="#fff" stroke-opacity=".07" stroke-width="3" fill="none"/>'
        if puxador == "h":
            s += f'<rect x="{px+pw*.3}" y="{y+14}" width="{pw*.4}" height="5" rx="2.5" fill="{cor_p}" opacity=".75"/>'
        elif puxador == "v":
            hx = px + (pw - 16 if i % 2 == 0 else 10)
            s += f'<rect x="{hx}" y="{y+h*.38}" width="5" height="{h*.24}" rx="2.5" fill="{cor_p}" opacity=".75"/>'
    return s

def pendente(x, y0, y1, cor="#2B2B2B"):
    return (f'<line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}" stroke="#2B2B2B" stroke-width="2"/>'
            f'<path d="M{x-34} {y1+40} Q {x} {y1-6} {x+34} {y1+40} Z" fill="{cor}"/>'
            f'<ellipse cx="{x}" cy="{y1+40}" rx="34" ry="6" fill="#FFE8B0"/>'
            f'<ellipse cx="{x}" cy="{y1+120}" rx="120" ry="90" fill="url(#luz)" opacity=".55"/>')

def planta(x, y, s=1.0):
    folhas = ""
    random.seed(int(x + y))
    for i in range(9):
        a = -70 + i * 17
        folhas += f'<ellipse cx="0" cy="-60" rx="13" ry="46" fill="{random.choice(["#5E7D4E","#6F8F5C","#4E6B41"])}" transform="rotate({a})"/>'
    return (f'<g transform="translate({x},{y}) scale({s})">{folhas}'
            f'<path d="M-34 0 h68 l-8 60 h-52 z" fill="#E7DED1"/><path d="M-34 0 h68" stroke="#000" stroke-opacity=".1" stroke-width="3"/></g>')

def cozinha(w=880, h=1040):
    c = f'<rect width="{w}" height="{h}" fill="url(#parede)"/>'
    c += f'<rect y="{h*.82}" width="{w}" height="{h*.18}" fill="url(#piso)"/>'
    c += portas(60, 120, 760, 230, 5, puxador="v")
    c += f'<rect x="60" y="350" width="760" height="14" fill="url(#sombra)"/>'
    c += f'<rect x="60" y="364" width="760" height="190" fill="#F3EEE6"/>'
    for i in range(12):
        c += f'<line x1="{60+i*64}" y1="364" x2="{60+i*64}" y2="554" stroke="#000" stroke-opacity=".05" stroke-width="2"/>'
    c += pendente(250, 0, 300) + pendente(440, 0, 300) + pendente(630, 0, 300)
    c += f'<rect x="40" y="554" width="800" height="26" fill="url(#pedra)"/><rect x="40" y="580" width="800" height="8" fill="#000" opacity=".08"/>'
    c += portas(60, 588, 760, 266, 4, fill="url(#laca)", puxador="h", cor_p="#C9A45C", veio=False)
    c += planta(160, 554, .8)
    c += f'<rect x="520" y="500" width="120" height="54" rx="6" fill="#fff" opacity=".85"/><circle cx="560" cy="527" r="14" fill="#C9A45C" opacity=".6"/>'
    return svg(w, h, c, DEFS_MADEIRA)

def closet(w=1200, h=900):
    c = f'<rect width="{w}" height="{h}" fill="url(#parede)"/><rect y="{h*.86}" width="{w}" height="{h*.14}" fill="url(#piso)"/>'
    c += f'<rect x="80" y="60" width="1040" height="714" fill="url(#mad)"/>'
    for i in range(5):
        x = 100 + i * 204
        c += f'<rect x="{x}" y="80" width="190" height="674" fill="#3B2A1C" opacity=".55"/>'
        c += f'<rect x="{x+8}" y="94" width="174" height="10" fill="#FFE8B0" opacity=".8"/>'
        if i % 2 == 0:
            c += f'<line x1="{x+10}" y1="150" x2="{x+180}" y2="150" stroke="#C9A45C" stroke-width="4"/>'
            for k in range(7):
                col = ["#E9E1D4", "#2F3B47", "#B7A58C", "#F4F1EC", "#8C6B4F", "#D7CBB8", "#4A5562"][k]
                c += f'<path d="M{x+20+k*23} 150 l-8 14 v220 h24 v-220 z" fill="{col}"/>'
            c += portas(x + 4, 560, 182, 190, 1, puxador="h", veio=False)
        else:
            for k in range(5):
                c += f'<rect x="{x+12}" y="{140+k*88}" width="166" height="6" fill="url(#mad2)"/>'
                c += f'<rect x="{x+26}" y="{106+k*88}" width="40" height="34" rx="4" fill="#E9E1D4"/><rect x="{x+76}" y="{112+k*88}" width="60" height="28" rx="4" fill="#B7A58C"/>'
            c += portas(x + 4, 600, 182, 150, 1, puxador="h", veio=False)
    return svg(w, h, c, DEFS_MADEIRA)

def home_office(w=1200, h=900):
    c = f'<rect width="{w}" height="{h}" fill="url(#parede)"/><rect y="{h*.84}" width="{w}" height="{h*.16}" fill="url(#piso)"/>'
    c += f'<rect x="120" y="90" width="960" height="360" fill="url(#mad)"/>'
    for i in range(4):
        c += f'<rect x="140" y="{110+i*86}" width="920" height="8" fill="#000" opacity=".15"/>'
        for k in range(8):
            if (i + k) % 3 == 0:
                continue
            col = ["#2F3B47", "#E9E1D4", "#B7A58C", "#6E4F33"][(i * k) % 4]
            c += f'<rect x="{170+k*108}" y="{60+i*86+60}" width="{18+(k%3)*8}" height="{58}" fill="{col}"/>'
    c += f'<rect x="120" y="520" width="960" height="30" fill="url(#mad2)"/><rect x="120" y="550" width="960" height="10" fill="#000" opacity=".1"/>'
    c += portas(780, 560, 300, 200, 2, fill="url(#laca)", puxador="h", cor_p="#C9A45C", veio=False)
    c += f'<rect x="420" y="390" width="230" height="130" rx="8" fill="#1F262E"/><rect x="430" y="400" width="210" height="104" rx="4" fill="#3A4A5A"/><rect x="520" y="520" width="30" height="0" fill="#000"/>'
    c += f'<rect x="510" y="505" width="50" height="16" fill="#1F262E"/>'
    c += planta(250, 520, .7)
    return svg(w, h, c, DEFS_MADEIRA)

def painel_tv(w=1200, h=900):
    c = f'<rect width="{w}" height="{h}" fill="url(#parede)"/><rect y="{h*.84}" width="{w}" height="{h*.16}" fill="url(#piso)"/>'
    for i in range(14):
        c += f'<rect x="{240+i*52}" y="70" width="46" height="610" fill="url(#mad2)"/>'
    c += f'<rect x="430" y="250" width="340" height="196" rx="6" fill="#171C22"/><rect x="438" y="258" width="324" height="180" rx="3" fill="#232B34"/>'
    c += f'<rect x="160" y="620" width="880" height="110" fill="url(#laca)"/><rect x="160" y="730" width="880" height="14" fill="#000" opacity=".15"/>'
    for i in range(4):
        c += f'<rect x="{180+i*215}" y="640" width="195" height="70" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="2"/>'
    c += f'<rect x="240" y="64" width="728" height="8" fill="#FFE8B0" opacity=".8"/><rect x="240" y="72" width="728" height="120" fill="url(#luz)" opacity=".5"/>'
    c += planta(1080, 744, .9)
    return svg(w, h, c, DEFS_MADEIRA)

def banheiro(w=1200, h=900):
    c = f'<rect width="{w}" height="{h}" fill="#E9E4DC"/>'
    for i in range(8):
        for k in range(6):
            c += f'<rect x="{i*150}" y="{k*150}" width="150" height="150" fill="none" stroke="#000" stroke-opacity=".05"/>'
    c += f'<rect x="300" y="110" width="600" height="300" rx="150" fill="#D9E2E6" stroke="#B9A285" stroke-width="10"/>'
    c += f'<rect x="200" y="470" width="800" height="34" fill="url(#pedra)"/><ellipse cx="600" cy="474" rx="120" ry="16" fill="#fff"/>'
    c += portas(220, 504, 760, 220, 3, puxador="h")
    c += f'<rect x="586" y="430" width="10" height="44" fill="#C9A45C"/><rect x="586" y="430" width="40" height="8" fill="#C9A45C"/>'
    c += planta(1020, 760, .7)
    return svg(w, h, c, DEFS_MADEIRA)

DEFS_AR = '''
<linearGradient id="pw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8EEF5"/><stop offset="1" stop-color="#D6E0EB"/></linearGradient>
<linearGradient id="un" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E9EDF2"/></linearGradient>
<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FC3F2"/><stop offset="1" stop-color="#CFE6FA"/></linearGradient>
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FB4FF" stop-opacity=".55"/><stop offset="1" stop-color="#5FB4FF" stop-opacity="0"/></linearGradient>
<linearGradient id="sofa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3D4B5C"/><stop offset="1" stop-color="#2C3846"/></linearGradient>
'''

def split(w=880, h=1040):
    c = f'<rect width="{w}" height="{h}" fill="url(#pw)"/><rect y="{h*.8}" width="{w}" height="{h*.2}" fill="#C9B79C"/>'
    c += f'<rect x="520" y="300" width="280" height="380" fill="url(#ceu)" stroke="#fff" stroke-width="16"/><line x1="660" y1="300" x2="660" y2="680" stroke="#fff" stroke-width="10"/>'
    c += f'<rect x="120" y="150" width="560" height="170" rx="28" fill="url(#un)" stroke="#CBD5E1" stroke-width="2"/>'
    c += f'<rect x="150" y="270" width="500" height="22" rx="11" fill="#DDE4EC"/><rect x="170" y="276" width="460" height="10" rx="5" fill="#A9B6C5"/>'
    c += f'<circle cx="612" cy="196" r="9" fill="#2F80ED"/><text x="560" y="203" font-family="Arial" font-size="22" font-weight="700" fill="#2F80ED">22°</text>'
    c += f'<rect x="150" y="300" width="500" height="250" fill="url(#ar)"/>'
    for i in range(4):
        y = 340 + i * 50
        c += f'<path d="M{180+i*10} {y} q 60 -18 120 0 t 120 0 t 120 0" stroke="#5FB4FF" stroke-opacity="{.7-i*.13}" stroke-width="5" fill="none" stroke-linecap="round"/>'
    c += f'<rect x="80" y="690" width="420" height="140" rx="26" fill="url(#sofa)"/><rect x="60" y="650" width="60" height="180" rx="22" fill="#2C3846"/><rect x="460" y="650" width="60" height="180" rx="22" fill="#2C3846"/>'
    c += f'<rect x="130" y="660" width="140" height="70" rx="18" fill="#5E7187"/><rect x="290" y="660" width="140" height="70" rx="18" fill="#5E7187"/>'
    c += f'<g transform="translate(620,760)"><rect x="-90" y="-60" width="180" height="96" rx="18" fill="#fff" stroke="#CBD5E1"/><text x="0" y="-16" text-anchor="middle" font-family="Arial" font-size="15" fill="#64748B">Ambiente</text><text x="0" y="22" text-anchor="middle" font-family="Arial" font-size="34" font-weight="700" fill="#0F172A">22 °C</text></g>'
    return svg(w, h, c, DEFS_AR)

arquivos = {"madeira-cozinha.svg": cozinha(), "madeira-closet.svg": closet(), "madeira-home-office.svg": home_office(),
            "madeira-painel-tv.svg": painel_tv(), "madeira-banheiro.svg": banheiro(), "ar-split.svg": split()}
for n, s in arquivos.items():
    open(os.path.join(OUT, n), "w").write(s)
print({n: len(s) for n, s in arquivos.items()})
