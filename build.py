#!/usr/bin/env python3
"""Gera o site estático Curas.me a partir de data/*.json para a pasta dist/."""
import json, re, shutil, datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
SITE_URL = "https://curas.me"
CONTACT_EMAIL = "contacto@curas.me"

env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())

cartoes = json.loads((ROOT / "data/cartoes.json").read_text(encoding="utf-8"))
especialidades = json.loads((ROOT / "data/especialidades.json").read_text(encoding="utf-8"))
esp_by_id = {e["id"]: e for e in especialidades}

# Liga cada cartão às especialidades (a partir do texto de serviços, salvo se já tiver lista manual)
for c in cartoes:
    if not c.get("especialidades"):
        txt = c["servicos_texto"] or ""
        c["especialidades"] = [e["id"] for e in especialidades if re.search(e["padrao"], txt, re.I)]
    c["completo"] = bool(c["especialidades"])
    c["verificado"] = c["estado"].startswith("confirmado")

def ordenar(lista):
    # Destaques pagos primeiro, depois informação verificada, depois alfabética
    return sorted(lista, key=lambda c: (not c.get("destaque"), not c["verificado"], c["nome"].lower()))

for e in especialidades:
    e["cartoes"] = ordenar([c for c in cartoes if e["id"] in c["especialidades"]])

setores = sorted({c["setor"].split(" (")[0] for c in cartoes})
hoje = datetime.date.today().isoformat()
ctx = dict(site_url=SITE_URL, email=CONTACT_EMAIL, especialidades=especialidades, esp_by_id=esp_by_id,
           total=len(cartoes), ano=datetime.date.today().year, atualizado=hoje)

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
shutil.copytree(ROOT / "static", DIST / "static")

paginas = []
def render(tpl, out, **kw):
    path = DIST / out
    path.parent.mkdir(parents=True, exist_ok=True)
    depth = out.count("/")
    path.write_text(env.get_template(tpl).render(**ctx, base="../" * depth, pagina=out, **kw), encoding="utf-8")
    paginas.append(out)

render("index.html", "index.html", cartoes=ordenar(cartoes), setores=setores)
for e in especialidades:
    render("especialidade.html", f"especialidade/{e['id']}.html", esp=e)
for c in cartoes:
    render("cartao.html", f"cartao/{c['id']}.html", c=c)
render("comparar.html", "comparar.html", cartoes=sorted(cartoes, key=lambda c: c["nome"].lower()))
for p in ["sobre", "parcerias", "contacto", "aviso-legal", "privacidade"]:
    render(f"{p}.html", f"{p}.html")
render("404.html", "404.html")

# Dados para a pesquisa no browser
(DIST / "static/cartoes.json").write_text(json.dumps(
    [{k: c[k] for k in ("id", "nome", "empresa", "setor", "preco", "especialidades", "destaque", "verificado")} for c in cartoes],
    ensure_ascii=False), encoding="utf-8")

# SEO
urls = "".join(f"<url><loc>{SITE_URL}/{p.replace('index.html', '')}</loc><lastmod>{hoje}</lastmod></url>"
               for p in paginas if p != "404.html")
(DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
(DIST / "CNAME").write_text("curas.me\n")
print(f"OK: {len(paginas)} páginas em {DIST}")
