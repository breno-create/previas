"""Monta uma prévia a partir de uma ficha JSON (sistema de temas + dobras).

Uso:   python3 _sistema/montar.py fichas/<arquivo>.json
Gera:  <slug>/index.html (arquivo único, CSS do tema embutido) e imprime a mensagem de WhatsApp.
Requer: pip install jinja2 --break-system-packages

A ficha pode trazer "tema" e "dobras". Sem eles, vale o preset do nicho (presets.json).
Dobras sem dado são removidas automaticamente (ex.: galeria com menos de 3 fotos).
"""
import json, sys, os, re, unicodedata, datetime
from urllib.parse import quote
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
TEMAS = ("premium", "clinica", "tecnico", "moderno")


# ---------- utilidades ----------
def sem_acento(t):
    return unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()

def slugify(t):
    t = sem_acento(t)
    t = re.sub(r"\b(ltda|me|epp|eireli|s\.?a)\b\.?", " ", t)
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t[:50].rstrip("-")

def wa(numero, msg):
    return f"https://wa.me/{numero}?text={quote(msg)}"

def romano(n):
    tab = [(10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in tab:
        while n >= v:
            s += r; n -= v
    return s


# ---------- cores (contraste calculado) ----------
def _rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def _hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(c))) for c in rgb)

def _lum(h):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(h)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

def contraste(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

def misturar(a, b, t):
    """t=0 -> a ; t=1 -> b"""
    ra, rb = _rgb(a), _rgb(b)
    return _hex(tuple(x + (y - x) * t for x, y in zip(ra, rb)))

def ajustar(cor, fundo, alvo):
    """Escurece ou clareia `cor` até ter contraste `alvo` com `fundo`."""
    if contraste(cor, fundo) >= alvo:
        return _hex(_rgb(cor))
    destino = "#000000" if _lum(fundo) > 0.4 else "#FFFFFF"
    for i in range(1, 21):
        c = misturar(cor, destino, i / 20)
        if contraste(c, fundo) >= alvo:
            return c
    return destino

def texto_sobre(fundo):
    escuro = "#14181F"
    return escuro if contraste(escuro, fundo) >= contraste("#FFFFFF", fundo) else "#FFFFFF"

def paleta(c1, c2, esc):
    ac = ajustar(c1, "#FFFFFF", 4.5)          # cor da marca legível em fundo claro
    ac2 = ajustar(c2, "#FFFFFF", 4.5)
    acd = ajustar(c1, esc, 4.5)               # cor da marca legível em fundo escuro
    c1d = ajustar(c1, esc, 3.0)               # botão em fundo escuro (bordas visíveis)
    return {"c1": _hex(_rgb(c1)), "c2": _hex(_rgb(c2)), "bt": texto_sobre(c1), "ac": ac, "ac2": ac2,
            "acd": acd, "c1d": c1d, "btd": texto_sobre(c1d), "esc": esc, "bt2": texto_sobre(c2)}


# ---------- ícones (SVG em linha, traço 1.8) ----------
_I = {
    "wa": '<path fill="currentColor" stroke="none" d="M12 2.2A9.8 9.8 0 0 0 3.6 17l-1.4 4.9 5-1.3A9.8 9.8 0 1 0 12 2.2zm0 17.8a8 8 0 0 1-4.1-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 1 1 12 20zm4.4-6c-.2-.1-1.4-.7-1.7-.8s-.4-.1-.5.1l-.8 1c-.1.2-.3.2-.5.1a6.6 6.6 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.1 0-.3 0-.4l-.7-1.8c-.2-.5-.4-.4-.5-.4h-.5a.9.9 0 0 0-.7.3 2.8 2.8 0 0 0-.9 2.1 5 5 0 0 0 1 2.6 11.4 11.4 0 0 0 4.4 3.9c1.6.7 2.3.8 3.1.7.5-.1 1.4-.6 1.6-1.2s.2-1.1.1-1.2l-.3-.3z"/>',
    "tel": '<path d="M5 4h3.5l1.7 4.3-2.2 1.4a11 11 0 0 0 6.3 6.3l1.4-2.2L20 15.5V19a1.5 1.5 0 0 1-1.6 1.5A16.5 16.5 0 0 1 3.5 5.6 1.5 1.5 0 0 1 5 4z"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21z"/><circle cx="12" cy="10" r="2.4"/>',
    "relogio": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "ok": '<path d="M5 12.5l4.2 4.2L19 7"/>',
    "seta": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "seta_d": '<path d="M7 17L17 7M9 7h8v8"/>',
    "escudo": '<path d="M12 3l7 3v5.5c0 4.4-3 7.8-7 9.5-4-1.7-7-5.1-7-9.5V6z"/><path d="M9 12l2 2 4-4"/>',
    "estrela": '<path fill="currentColor" stroke="none" d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z"/>',
    "insta": '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>',
    "cartao": '<rect x="3" y="5.5" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h3"/>',
    "mais": '<path d="M12 5v14M5 12h14"/>',
    "lupa": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4 4"/>',
    "fechar": '<path d="M6 6l12 12M18 6L6 18"/>',
    "casa": '<path d="M4 11l8-6.5 8 6.5"/><path d="M6 9.5V20h12V9.5"/>',
    "usuario": '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/>',
    "calendario": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "ferramenta": '<path d="M14.5 6.5a4 4 0 0 0-5.3 5.3L4 17l3 3 5.2-5.2a4 4 0 0 0 5.3-5.3l-2.6 2.6-2.4-.6-.6-2.4z"/>',
    "brilho": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M18 6l-2.5 2.5M8.5 15.5L6 18"/>',
    "check_selo": '<path fill="currentColor" stroke="none" d="M12 2l2.3 1.7 2.8-.2.9 2.7 2.4 1.5-.8 2.7.8 2.7-2.4 1.5-.9 2.7-2.8-.2L12 22l-2.3-1.7-2.8.2-.9-2.7L3.6 16.3l.8-2.7-.8-2.7 2.4-1.5.9-2.7 2.8.2z"/><path d="M8.5 12.2l2.3 2.3 4.7-4.7" stroke="#fff" stroke-width="2"/>',
}
_G = ('<svg class="ic-g" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/>'
      '<path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/>'
      '<path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2A11.9 11.9 0 0 1 24 36c-5.2 0-9.6-3.3-11.3-7.9l-6.5 5C9.5 39.6 16.2 44 24 44z"/>'
      '<path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3a12 12 0 0 1-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>')

def ic(nome, cls=""):
    """Ícone por referência ao sprite (definido uma vez no base.html)."""
    if nome == "google":
        return Markup(_G)
    if nome not in _I:
        raise KeyError(f"Ícone desconhecido: {nome}")
    return Markup(f'<svg class="ic {cls}" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-{nome}"/></svg>')

def sprite():
    simbolos = "".join(f'<symbol id="i-{n}" viewBox="0 0 24 24">{p}</symbol>' for n, p in _I.items())
    return Markup('<svg width="0" height="0" style="position:absolute" aria-hidden="true" fill="none" stroke="currentColor" '
                  f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{simbolos}</svg>')

def estrelas(n=5, cls=""):
    n = int(round(float(str(n).replace(",", ".")))) if n else 5
    n = max(1, min(5, n))
    return Markup(f'<span class="estrelas {cls}" role="img" aria-label="{n} de 5 estrelas">' + str(ic("estrela")) * n + "</span>")


# ---------- presets e regras das dobras ----------
def carregar_presets():
    return json.load(open(os.path.join(AQUI, "presets.json"), encoding="utf-8"))

def escolher_preset(nicho, presets):
    n = sem_acento(nicho)
    for p in presets["presets"]:
        if any(sem_acento(k) in n for k in p["palavras"]):
            return p
    return presets["padrao"]

def _tem(d, k, minimo=1):
    v = d.get(k)
    return bool(v) and (len(v) >= minimo if isinstance(v, (list, tuple)) else True)

REGRAS = {
    "topo": lambda d: bool(d.get("titulo")),
    "prova": lambda d: bool(d.get("nota")),
    "numeros": lambda d: _tem(d, "numeros", 2),
    "servicos": lambda d: _tem(d, "servicos"),
    "catalogo": lambda d: any(a.get("itens") for a in d.get("catalogo") or []),
    "galeria": lambda d: _tem(d, "fotos", 3),
    "bairros": lambda d: _tem(d, "bairros", 2),
    "como_funciona": lambda d: _tem(d, "passos", 2),
    "avaliacoes": lambda d: _tem(d, "avaliacoes"),
    "equipe": lambda d: _tem(d, "equipe"),
    "sobre": lambda d: _tem(d, "sobre_texto"),
    "diferenciais": lambda d: _tem(d, "diferenciais", 2),
    "pagamento": lambda d: _tem(d, "pagamento"),
    "faq": lambda d: _tem(d, "faq"),
    "chamada": lambda d: True,
    "contato": lambda d: True,
}
MENU = {"servicos": "Serviços", "catalogo": "Tratamentos", "galeria": "Projetos", "bairros": "Regiões",
        "como_funciona": "Como funciona", "avaliacoes": "Avaliações", "equipe": "Equipe", "sobre": "Sobre",
        "faq": "Dúvidas", "contato": "Contato"}
PRIORIDADE_MENU = ["servicos", "catalogo", "galeria", "avaliacoes", "equipe", "sobre", "como_funciona", "bairros", "faq"]


# ---------- preparo dos dados ----------
def preparar(d, presets):
    num = re.sub(r"\D", "", d["whatsapp"])
    if not num.startswith("55"):
        num = "55" + num
    d["whatsapp"] = num
    artigo = d.get("artigo", "a")
    d["de"] = {"a": "da", "o": "do", "as": "das", "os": "dos"}.get(artigo, "de")
    msg = d.get("mensagem_padrao") or f"Olá! Vim pelo site {d['de']} {d['nome']} e gostaria de um orçamento."
    d["wa_link"] = wa(num, msg)
    d["nome_curto"] = d.get("nome_curto") or d["nome"]
    d["o_nome"] = f"{artigo} {d['nome_curto']}".strip()

    preset = escolher_preset(d.get("nicho", ""), presets)
    tema = d.get("tema") or preset["tema"]
    if tema not in TEMAS:
        raise SystemExit(f"Tema inválido: {tema}. Use: {', '.join(TEMAS)}")
    meta = presets["temas"][tema]
    d["tema"] = tema
    d["preset"] = preset["nome"]

    cor1 = d.get("cor1") or meta["cor1"]
    cor2 = d.get("cor2") or (meta["cor2"] if not d.get("cor1") else cor1)
    esc = d.get("fundo_escuro") or meta["fundo_escuro"]
    if tema == "tecnico" and not d.get("fundo_escuro"):
        # fundo escuro puxado da cor de apoio da marca (como na LP da RMA)
        base = cor2 if _lum(cor2) < 0.25 else cor1
        esc = misturar(base, "#0B0D12", 0.6)
    d["cor"] = paleta(cor1, cor2, esc)
    d["cor1"], d["cor2"] = cor1, cor2
    d["cor_texto_botao"] = d["cor"]["bt"]
    d["fontes"] = meta["fontes"]
    d["theme_color"] = esc if tema in ("premium", "tecnico") else "#FFFFFF"

    # links de WhatsApp por item
    for s in d.get("servicos") or []:
        s["link"] = wa(num, s.get("msg") or f"Olá! Vim pelo site e gostaria de um orçamento de {s['nome'].lower()}.")
    verbo = d.get("verbo_catalogo") or ("agendar" if tema == "clinica" else "saber mais sobre")
    for aba in d.get("catalogo") or []:
        itens = []
        for it in aba.get("itens") or []:
            it = {"nome": it} if isinstance(it, str) else dict(it)
            it["link"] = wa(num, it.get("msg") or f"Olá! Vim pelo site e gostaria de {verbo} {it['nome'].lower()}.")
            itens.append(it)
        aba["itens"] = itens
        aba["id"] = slugify(aba.get("aba", "aba"))
    fotos = []
    for f in d.get("fotos") or []:
        fotos.append({"src": f} if isinstance(f, str) else f)
    d["fotos"] = fotos[:6]
    for p in d.get("equipe") or []:
        partes = [x for x in re.split(r"\s+", re.sub(r"^(dra?|dr)\.?\s+", "", p.get("nome", ""), flags=re.I)) if x]
        p["iniciais"] = (partes[0][:1] + (partes[-1][:1] if len(partes) > 1 else "")).upper()
    if isinstance(d.get("sobre_texto"), str):
        d["sobre_texto"] = [d["sobre_texto"]]
    for i, r in enumerate(d.get("avaliacoes") or []):
        r["cor_av"] = ["#1A73E8", "#D93025", "#188038", "#E37400", "#8430CE", "#00897B", "#C2185B"][i % 7]
    if d.get("telefone"):
        d["tel_link"] = "tel:+55" + re.sub(r"\D", "", d["telefone"]).lstrip("0")[-11:]
    if d.get("instagram"):
        d["instagram"] = d["instagram"].lstrip("@").strip("/").split("/")[-1]

    # dobras: ficha > preset; remove as que não têm dado
    pedidas = d.get("dobras") or preset["dobras"]
    dobras, removidas = [], []
    for b in pedidas:
        if b not in REGRAS:
            raise SystemExit(f"Dobra desconhecida: {b}")
        (dobras if REGRAS[b](d) else removidas).append(b)
    # chamada + contato lado a lado quando vêm em sequência
    d["chamada_com_contato"] = False
    if "chamada" in dobras and "contato" in dobras and dobras.index("contato") == dobras.index("chamada") + 1:
        d["chamada_com_contato"] = True
        dobras.remove("contato")
    d["dobras_usadas"], d["dobras_removidas"] = dobras, removidas
    ancora_contato = "chamada" if d["chamada_com_contato"] else "contato"
    menu = [(b, MENU[b]) for b in PRIORIDADE_MENU if b in dobras][:4]
    menu.sort(key=lambda x: dobras.index(x[0]))
    d["menu"] = menu + [(ancora_contato, "Contato")]
    d["ancora_contato"] = ancora_contato
    # fundos alternados (branco / suave) para os temas claros; topo, faixas e chamada ficam de fora
    d["fundo"], alt = {}, False
    for b in dobras:
        if b in ("topo", "prova", "numeros", "chamada"):
            continue
        d["fundo"][b] = "alt" if alt else ""
        alt = not alt
    d["ano"] = datetime.date.today().year
    # evita quebra feia em palavras com hífen nos títulos (ex.: "ar-condicionado")
    for k in ("titulo", "cta_titulo", "servicos_titulo", "sobre_titulo", "passos_titulo"):
        if d.get(k):
            txt = d[k] if k == "titulo" else str(escape(d[k]))
            d[k] = Markup(re.sub(r"(?<![<\w/])(\w+(?:-\w+)+)(?![^<]*>)", r'<span class="nw">\1</span>', txt))
    d.setdefault("titulo_aba", d.get("nicho", ""))
    return d, dobras


def main(caminho):
    d = json.load(open(caminho, encoding="utf-8"))
    presets = carregar_presets()
    d, dobras = preparar(d, presets)
    slug = d.get("slug") or slugify(d["nome"])
    d["slug"] = slug

    css = open(os.path.join(AQUI, "temas", "_comum.css"), encoding="utf-8").read() + "\n" + \
          open(os.path.join(AQUI, "temas", f"{d['tema']}.css"), encoding="utf-8").read()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", "\n", css).strip()

    env = Environment(loader=FileSystemLoader(AQUI), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.globals.update(ic=ic, estrelas=estrelas, sprite=sprite)
    env.filters["romano"] = romano
    html = env.get_template("base.html").render(d=d, dobras=dobras, css=Markup(css))
    html = re.sub(r"\n\s*\n+", "\n", html)
    destino = os.path.join(RAIZ, slug)
    os.makedirs(destino, exist_ok=True)
    open(os.path.join(destino, "index.html"), "w", encoding="utf-8").write(html)

    url = f"https://previa.lexaquila.com.br/{slug}/"
    contato = d.get("contato_nome")
    saud = f"Oi, {contato}, tudo bem?" if contato else "Oi, tudo bem?"
    proposta = (f"{saud} Aqui é o Breno, da Lex Aquila. Vi o site {d['de']} {d['nome']} e montei, por conta própria, "
                f"uma prévia de como ele poderia ficar mais moderno e gerar mais pedidos de orçamento pelo WhatsApp: {url}\n\n"
                f"Se fizer sentido, deixo no ar no domínio de vocês por um valor bem acessível. Posso te explicar em 5 minutos?")
    saida = {"slug": slug, "url": url, "path": f"{slug}/index.html", "tema": d["tema"], "preset": d["preset"],
             "dobras": dobras + (["contato (junto da chamada)"] if d["chamada_com_contato"] else []),
             "dobras_removidas_sem_dado": d["dobras_removidas"],
             "whatsapp_empresa": d["whatsapp"], "link_envio": wa(d["whatsapp"], proposta), "mensagem": proposta}
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
