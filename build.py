#!/usr/bin/env python3
"""Gera o site estático Curas.me a partir de data/*.json para a pasta dist/."""
import json, re, shutil, datetime, unicodedata
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
SITE_URL = "https://curas.me"
CONTACT_EMAIL = "contacto@curas.me"

DISTRITOS = ["Aveiro", "Beja", "Braga", "Bragança", "Castelo Branco", "Coimbra", "Évora", "Faro", "Guarda", "Leiria",
             "Lisboa", "Portalegre", "Porto", "Santarém", "Setúbal", "Viana do Castelo", "Vila Real", "Viseu", "Açores", "Madeira"]

env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape())

cartoes = json.loads((ROOT / "data/cartoes.json").read_text(encoding="utf-8"))
especialidades = json.loads((ROOT / "data/especialidades.json").read_text(encoding="utf-8"))
esp_by_id = {e["id"]: e for e in especialidades}
redes = json.loads((ROOT / "data/redes.json").read_text(encoding="utf-8"))
rede_by_id = {r["id"]: r for r in redes}

def slug(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

# Especialidades indicativas por tipo de prestador (só para a pesquisa; a ficha remete para o site oficial)
ESP_TIPO = {"Hospital": ["especialidades", "exames", "internamento"], "Clínica": ["especialidades", "exames"],
            "Centro de saúde": ["medicina-geral"], "Clínica dentária": ["dentista"]}

def carregar_prestadores():
    """Lê data/redes/*.tsv (unidades de cada rede) e data/prestadores.json (registos manuais / 'Sou prestador')."""
    lista = []
    for r in redes:
        if not r.get("ficheiro"):
            continue
        linhas = (ROOT / "data/redes" / r["ficheiro"]).read_text(encoding="utf-8").strip().split("\n")
        cab = linhas[0].split("\t")
        for ln in linhas[1:]:
            v = dict(zip(cab, ln.split("\t")))
            if "moradacp" in v:  # morada e código postal juntos
                m = re.search(r"^(.*?),?\s*(\d{4}-\d{3})\s*(.*)$", v["moradacp"])
                v["morada"], v["cp"] = (m.group(1), f"{m.group(2)} {m.group(3)}".strip()) if m else (v["moradacp"], "")
            if v.get("latlon"):
                v["lat"], v["lon"] = v["latlon"].split(",")
            url = v.get("url", "")
            lista.append({"nome": v["nome"], "tipo": v["tipo"], "morada": v.get("morada", ""), "cp": v.get("cp", ""),
                          "concelho": v["concelho"], "distrito": v["distrito"], "telefone": v.get("telefone", ""),
                          "lat": v.get("lat", ""), "lon": v.get("lon", ""),
                          "url": url if url.startswith("http") else r["base_url"] + url,
                          "redes": [r["id"]], "cartoes_diretos": [], "especialidades": ESP_TIPO.get(v["tipo"], [])})
    manuais = ROOT / "data/prestadores.json"
    if manuais.exists():
        for v in json.loads(manuais.read_text(encoding="utf-8")):
            v.setdefault("redes", []); v.setdefault("especialidades", ESP_TIPO.get(v.get("tipo"), []))
            v["cartoes_diretos"] = v.pop("cartoes", [])
            lista.append(v)
    vistos = set()
    for p in lista:
        base = slug(p["nome"]); i = base; n = 2
        while i in vistos:
            i = f"{base}-{n}"; n += 1
        vistos.add(i); p["id"] = i
    return lista

prestadores = carregar_prestadores()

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

# Liga prestadores a cartões: pela rede do cartão ou por registo direto
for p in prestadores:
    p["cartoes"] = ordenar([c for c in cartoes if set(c.get("redes", [])) & set(p["redes"]) or c["id"] in p["cartoes_diretos"]])
    p["cartao_ids"] = [c["id"] for c in p["cartoes"]]
    p["destaque"] = p.get("destaque", False)
prestadores.sort(key=lambda p: (not p["destaque"], p["distrito"], p["concelho"], p["nome"]))
for c in cartoes:
    c["redes_info"] = [rede_by_id[r] for r in c.get("redes", [])]
    c["prestadores"] = [p for p in prestadores if c["id"] in p["cartao_ids"]]
distritos = sorted({p["distrito"] for p in prestadores})
tipos = sorted({p["tipo"] for p in prestadores})

for e in especialidades:
    e["n_prestadores"] = sum(1 for p in prestadores if e["id"] in p["especialidades"] and p["cartoes"])
    e["cartoes"] = ordenar([c for c in cartoes if e["id"] in c["especialidades"]])

setores = sorted({c["setor"].split(" (")[0] for c in cartoes})
hoje = datetime.date.today().isoformat()
ctx = dict(site_url=SITE_URL, email=CONTACT_EMAIL, especialidades=especialidades, esp_by_id=esp_by_id,
           total=len(cartoes), total_prestadores=len(prestadores), ano=datetime.date.today().year, atualizado=hoje)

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
render("prestadores.html", "prestadores.html", distritos=distritos, tipos=tipos,
       cartoes_com_rede=sorted([c for c in cartoes if c["prestadores"]], key=lambda c: c["nome"].lower()))
for p in prestadores:
    render("prestador.html", f"prestador/{p['id']}.html", p=p)
render("sou-prestador.html", "sou-prestador.html", cartoes=sorted(cartoes, key=lambda c: c["nome"].lower()), distritos=DISTRITOS)
render("comparar.html", "comparar.html", cartoes=sorted(cartoes, key=lambda c: c["nome"].lower()))
for p in ["sobre", "parcerias", "contacto", "aviso-legal", "privacidade"]:
    render(f"{p}.html", f"{p}.html")
render("404.html", "404.html")

# Dados para a pesquisa no browser
(DIST / "static/cartoes.json").write_text(json.dumps(
    [{k: c[k] for k in ("id", "nome", "empresa", "setor", "preco", "especialidades", "destaque", "verificado")} for c in cartoes],
    ensure_ascii=False), encoding="utf-8")

(DIST / "static/prestadores.json").write_text(json.dumps(
    [{"id": p["id"], "n": p["nome"], "t": p["tipo"], "c": p["concelho"], "d": p["distrito"], "m": p["morada"],
      "e": p["especialidades"], "k": p["cartao_ids"], "x": p["destaque"]} for p in prestadores],
    ensure_ascii=False), encoding="utf-8")

# SEO
urls = "".join(f"<url><loc>{SITE_URL}/{p.replace('index.html', '')}</loc><lastmod>{hoje}</lastmod></url>"
               for p in paginas if p != "404.html")
(DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
(DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
(DIST / "CNAME").write_text("curas.me\n")
print(f"OK: {len(paginas)} páginas em {DIST}")
