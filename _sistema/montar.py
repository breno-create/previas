"""Monta uma prévia a partir de uma ficha JSON.
Uso: python3 montar.py fichas/<arquivo>.json  -> gera p/<slug>/index.html e imprime a mensagem de WhatsApp.
Requer: pip install jinja2
"""
import json, sys, os, re, hashlib, unicodedata, datetime
from urllib.parse import quote
from jinja2 import Environment, FileSystemLoader, select_autoescape

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)

def slugify(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40]

def texto_botao(hexcor):
    h = hexcor.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    lin = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    lum = 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
    return "#14181f" if lum > 0.45 else "#ffffff"

def wa(numero, msg):
    return f"https://wa.me/{numero}?text={quote(msg)}"

def main(caminho):
    d = json.load(open(caminho, encoding="utf-8"))
    num = re.sub(r"\D", "", d["whatsapp"])
    if not num.startswith("55"):
        num = "55" + num
    d["whatsapp"] = num
    msg = d.get("mensagem_padrao") or f"Olá! Vim pelo site da {d['nome']} e gostaria de um orçamento."
    d["wa_link"] = wa(num, msg)
    for s in d.get("servicos", []):
        s["link"] = wa(num, s.get("msg") or f"Olá! Gostaria de um orçamento de {s['nome'].lower()}.")
    d.setdefault("cor2", d["cor1"])
    d["cor_texto_botao"] = texto_botao(d["cor1"])
    d["ano"] = datetime.date.today().year
    d.setdefault("titulo_aba", d.get("nicho", ""))
    cod = hashlib.sha1((d["nome"] + str(datetime.date.today())).encode()).hexdigest()[:4]
    slug = d.get("slug") or f"{slugify(d['nome'])}-{cod}"
    d["slug"] = slug

    env = Environment(loader=FileSystemLoader(AQUI), autoescape=select_autoescape(["html"]))
    html = env.get_template("molde.html").render(d=d)
    destino = os.path.join(RAIZ, "p", slug)
    os.makedirs(destino, exist_ok=True)
    open(os.path.join(destino, "index.html"), "w", encoding="utf-8").write(html)

    url = f"https://previa.lexaquila.com.br/p/{slug}/"
    contato = d.get("contato_nome")
    saud = f"Oi, {contato}, tudo bem?" if contato else "Oi, tudo bem?"
    proposta = (f"{saud} Aqui é o Breno, da Lex Aquila. Vi o site da {d['nome']} e montei, por conta própria, "
                f"uma prévia de como ele poderia ficar mais moderno e gerar mais pedidos de orçamento pelo WhatsApp: {url}\n\n"
                f"Se fizer sentido, deixo no ar no domínio de vocês por um valor bem acessível. Posso te explicar em 5 minutos?")
    saida = {"slug": slug, "url": url, "path": f"p/{slug}/index.html",
             "whatsapp_empresa": num, "link_envio": wa(num, proposta), "mensagem": proposta}
    print(json.dumps(saida, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main(sys.argv[1])
