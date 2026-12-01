# Curas.me

Diretório independente de cartões e planos de desconto de saúde em Portugal.

## Como funciona
- `data/cartoes.json`: lista de cartões (nome, empresa, setor, preço, rede, serviços, url, estado, `destaque`).
- `data/especialidades.json`: especialidades e as palavras que as ligam aos serviços de cada cartão.
- `templates/`: páginas (Jinja2). `static/`: CSS e JavaScript.
- `python3 build.py` gera o site estático em `dist/`.

## Publicação (Cloudflare Workers)
O site é servido por um Worker com ficheiros estáticos (`wrangler.jsonc` → pasta `dist/`).
A pasta `dist/` está no repositório: **depois de alterar dados ou templates, corra `python3 build.py` e faça commit de `dist/`**. Cada push para `main` publica automaticamente.

## Destaques pagos
Pôr `"destaque": true` num cartão faz com que apareça primeiro, com selo "Destaque", em todas as listas.

## Rede de prestadores
- `data/redes.json`: redes de prestadores (CUF, Luz, Lusíadas, Trofa, Medicare, Future Healthcare, AdvanceCare, Multicare), com ligação para a pesquisa oficial.
- `data/redes/*.tsv`: unidades de cada rede (nome, tipo, morada, concelho, distrito, telefone). Recolhidas das listas públicas dos grupos hospitalares.
- Cada cartão em `cartoes.json` tem `"redes": [...]`. Um prestador fica ligado a todos os cartões das redes a que pertence.
- `data/prestadores.json` (opcional): prestadores registados à mão (ex.: pelo formulário "Sou prestador"), com `"cartoes": [ids]` e `"destaque": true` para destaque pago.
- Páginas geradas: `prestadores.html` (pesquisa por especialidade, distrito, concelho, tipo e cartão), `prestador/<id>.html` e `sou-prestador.html`.
