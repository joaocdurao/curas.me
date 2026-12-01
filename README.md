# Curas.me

Diretório independente de cartões e planos de desconto de saúde em Portugal.

## Como funciona
- `data/cartoes.json`: lista de cartões (nome, empresa, setor, preço, rede, serviços, url, estado, `destaque`).
- `data/especialidades.json`: especialidades e as palavras que as ligam aos serviços de cada cartão.
- `templates/`: páginas (Jinja2). `static/`: CSS e JavaScript.
- `python3 build.py` gera o site estático em `dist/`.

## Publicação (Cloudflare Pages)
- Build command: `pip install -r requirements.txt && python3 build.py`
- Output directory: `dist`

## Destaques pagos
Pôr `"destaque": true` num cartão faz com que apareça primeiro, com selo "Destaque", em todas as listas.
