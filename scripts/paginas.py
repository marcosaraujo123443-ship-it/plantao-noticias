#!/usr/bin/env python3
"""Gera páginas próprias (contas públicas, tabelas, cotações) a partir dos JSON do site.
Roda na publicação do Cloudflare: python3 scripts/paginas.py <pasta de saída>"""
import json, os, sys, html, unicodedata, re
from datetime import datetime, timedelta, timezone

SITE = os.environ.get("SITE_URL") or "https://plantaoinforma.com.br/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"
BRT = timezone(timedelta(hours=-3))
e = lambda s: html.escape(str(s), quote=True)
MESES = ["", "janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro",
         "novembro", "dezembro"]

def ler(nome):
    try: return json.load(open(nome, encoding="utf-8"))
    except Exception: return None

def slug(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in s if not unicodedata.combining(c))).strip("-")

def br(v, casas=2):
    if v is None: return "–"
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def rs(v, longo=False):
    if v is None: return "–"
    a, s = abs(v), "−" if v < 0 else ""
    if a >= 1e12: return f"{s}R$ {br(a / 1e12, 2)} {('trilhão' if a < 2e12 else 'trilhões') if longo else 'tri'}"
    if a >= 1e9: return f"{s}R$ {br(a / 1e9, 1)} {('bilhão' if a < 2e9 else 'bilhões') if longo else 'bi'}"
    if a >= 1e6: return f"{s}R$ {br(a / 1e6, 1)} {('milhão' if a < 2e6 else 'milhões') if longo else 'mi'}"
    return f"{s}R$ {br(a, 0)}"

def pc(a, b): return f"{br(a / b * 100, 1)}%" if a is not None and b else "–"

def var(v, sufixo="%"):
    if v is None: return '<td class="n">–</td>'
    c = "up" if v > 0.005 else "down" if v < -0.005 else ""
    return f'<td class="n {c}">{"+" if v > 0 else ""}{br(v)}{sufixo}</td>'

def quando(iso):
    try: d = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(BRT)
    except Exception: return ""
    return f"{d.day} de {MESES[d.month]} de {d.year}, às {d:%H:%M}"

CSS = """:root{--ink:#0a1d3d;--ink2:#4a5568;--paper:#f6f7fa;--card:#fff;--rule:#dde2ea;--brand:#8f0922;--band:#0b1f3a;--up:#0f7a3d;--down:#b3261e}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--ink:#e8ecf3;--ink2:#a7b0c0;--paper:#0d1420;--card:#141d2c;--rule:#26324a;--brand:#ef5a6f;--up:#4cc27e;--down:#ff6b6b;color-scheme:dark}}
:root[data-theme=dark]{--ink:#e8ecf3;--ink2:#a7b0c0;--paper:#0d1420;--card:#141d2c;--rule:#26324a;--brand:#ef5a6f;--up:#4cc27e;--down:#ff6b6b;color-scheme:dark}
.tema{display:inline-flex;align-items:center;gap:7px;font:600 13px system-ui;color:#eef2f8;background:none;border:1px solid color-mix(in srgb,#eef2f8 35%,transparent);padding:7px 12px;border-radius:999px;cursor:pointer}.tema:hover{border-color:#eef2f8}.tema svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}.tema .t-lua{fill:currentColor;stroke:none}.tema .t-sol{display:none}.tema[aria-pressed=true] .t-sol{display:block}.tema[aria-pressed=true] .t-lua{display:none}

*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
header{background:var(--band);padding:12px 16px}.hd{max-width:1000px;margin:0 auto;display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;justify-content:space-between}
header a.marca{color:#fff;text-decoration:none;font:700 20px Georgia,serif;display:inline-flex;gap:10px;align-items:center}header img{width:34px;height:34px;border-radius:50%}
nav.pg{display:flex;flex-wrap:wrap;gap:4px 16px}nav.pg a{color:#cfd8e6;text-decoration:none;font-size:14px}nav.pg a:hover,nav.pg a.on{color:#fff;text-decoration:underline}
main{max-width:1000px;margin:0 auto;padding:22px 16px 48px}.trilha{font-size:13px;color:var(--ink2);margin-bottom:6px}.trilha a{color:var(--ink2)}
h1{font:700 clamp(26px,4vw,34px)/1.2 Georgia,serif;margin:0 0 12px}h2{font:700 21px Georgia,serif;margin:30px 0 10px}
p{max-width:75ch}.lead{font-size:17px}a{color:var(--brand)}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:18px 0}
.card{background:var(--card);border:1px solid var(--rule);padding:12px 14px}.card span{display:block;font-size:13px;color:var(--ink2)}.card b{font-size:21px}.card i{display:block;font-style:normal;font-size:12.5px;color:var(--ink2)}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--rule)}table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{padding:8px 12px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}th{font-size:12.5px;color:var(--ink2);font-weight:600;white-space:nowrap}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}tr.tot td{font-weight:700}tr.sub td:first-child{padding-left:26px;color:var(--ink2)}
.up{color:var(--up)}.down{color:var(--down)}.esc{width:18px;height:18px;vertical-align:-4px;margin-right:6px}
.zona td:first-child{box-shadow:inset 4px 0 0 var(--z)}.leg{font-size:13px;color:var(--ink2);margin:8px 0 0}.leg i{display:inline-block;width:10px;height:10px;margin:0 5px 0 12px;vertical-align:0}
.lista{columns:3 220px;padding:0;list-style:none}.lista li{padding:3px 0}
.jogo td.pl{text-align:center;font-weight:800;white-space:nowrap}.jogo td.cs{text-align:right}.vivo{background:var(--down);color:#fff;font-size:11px;font-weight:700;padding:1px 5px;border-radius:3px}
.nota{color:var(--ink2);font-size:13.5px;margin-top:28px;border-top:1px solid var(--rule);padding-top:12px}
.art{max-width:72ch;font-size:17.5px;line-height:1.7}.art p{margin:0 0 1em}.art figure{margin:1.4em 0}.art img{width:100%;height:auto;border:1px solid var(--rule);border-radius:8px;background:#fff}.art figcaption{font-size:13px;color:var(--ink2);margin-top:6px}.art h3{font:700 19px Georgia,serif;margin:1.3em 0 .4em}.art h2{font-size:23px;margin:1.6em 0 .5em}.rot{display:inline-block;font:700 12px system-ui;letter-spacing:.06em;text-transform:uppercase;color:var(--brand);margin-bottom:6px}
.sub{font-size:19px;line-height:1.5;color:var(--ink2);max-width:70ch;margin:0 0 14px}.byl{font-size:14px;color:var(--ink2);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);padding:10px 0;margin:0 0 26px;max-width:none}
.comp{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 0}.comp a{font:600 14px system-ui;padding:8px 14px;border-radius:999px;text-decoration:none;border:1px solid var(--rule);color:var(--ink)}.comp a.zap{background:#1f8f4e;border-color:#1f8f4e;color:#fff}
.btn-ix{display:inline-block;font-weight:700;padding:8px 14px;border:1px solid var(--rule);border-radius:999px;text-decoration:none;color:var(--ink)}.btn-ix:hover{border-color:var(--ink)}.anl{list-style:none;padding:0;max-width:75ch}.anl li{padding:16px 0;border-bottom:1px solid var(--rule)}.anl a{font:700 21px/1.3 Georgia,serif;color:var(--ink);text-decoration:none}.anl a:hover{text-decoration:underline}.anl p{margin:6px 0 0;color:var(--ink2)}.anl small{color:var(--ink2)}
@media (max-width:600px){.art{font-size:17px}.sub{font-size:17px}}
@media (max-width:600px){th,td{padding:7px 8px}table{font-size:13.5px}td:first-child{min-width:150px}}
.prog{position:fixed;top:0;left:0;height:3px;width:100%;transform-origin:0 50%;transform:scaleX(0);background:var(--brand);z-index:50;pointer-events:none}
.r30{max-width:72ch;background:var(--card);border:1px solid var(--rule);border-radius:16px;padding:16px 20px 12px;margin:0 0 20px;box-shadow:inset 4px 0 0 var(--brand),0 6px 20px -10px rgba(10,29,61,.18)}
.r30 h2{font:800 12.5px system-ui;letter-spacing:.08em;text-transform:uppercase;color:var(--brand);margin:0 0 8px;display:flex;align-items:center;gap:8px}
.r30 ol{margin:0;padding-left:22px;font-size:16px;line-height:1.55}.r30 ol li{margin:0 0 10px}.r30 ul{margin:0;padding-left:20px;font-size:16px;line-height:1.55}.r30 li{margin:0 0 8px}.r30 li::marker{color:var(--brand)}
.sumario{max-width:72ch;border:1px solid var(--rule);border-radius:14px;margin:0 0 26px;background:var(--card)}
.sumario summary{cursor:pointer;font:700 14px system-ui;padding:12px 16px;list-style:none;display:flex;justify-content:space-between}.sumario summary::-webkit-details-marker{display:none}
.sumario summary::after{content:"▾";color:var(--ink2)}.sumario[open] summary::after{content:"▴"}
.sumario ul{margin:0;padding:0 16px 12px 34px;font-size:15px;line-height:1.45}.sumario li{margin:0 0 6px}.sumario li::marker{color:var(--brand)}.sumario a{color:var(--ink);text-decoration:none}.sumario a:hover{color:var(--brand);text-decoration:underline}
.art h2{scroll-margin-top:16px}
.comp button{font:600 14px system-ui;padding:8px 14px;border-radius:999px;border:1px solid var(--rule);background:var(--card);color:var(--ink);cursor:pointer}
.comp a,.comp button{transition:border-color .15s,background .15s}.comp a:hover,.comp button:hover{border-color:var(--ink)}
.relac-s{margin:34px 0 0}.relac-s h2{margin:0 0 10px}.relac{max-width:72ch;margin:0;padding:0;list-style:none;display:grid;gap:10px}.relac h2{margin:0 0 4px}
.relac li a{display:block;background:var(--card);border:1px solid var(--rule);border-radius:14px;padding:12px 16px;text-decoration:none;color:var(--ink);transition:transform .2s,box-shadow .2s}
.relac li a:hover{transform:translateY(-2px);box-shadow:0 10px 24px -14px rgba(10,29,61,.35)}.relac small{display:block;color:var(--ink2);font-size:12.5px}.relac b{font:700 17px/1.3 Georgia,serif}
@media (prefers-reduced-motion:reduce){.relac li a{transition:none}}"""

def leitura(m):
    """Barra de progresso, box "Em 30 segundos" e sumário da matéria."""
    tl = ("<section class=\"r30\" aria-label=\"Em 30 segundos\"><h2>⏱ Em 30 segundos</h2><ul>"
          + "".join(f"<li>{e(x)}</li>" for x in m.get("tldr", [])) + "</ul></section>") if m.get("tldr") else ""
    sm = ("<details class=\"sumario\" open><summary>Nesta matéria</summary><ul>"
          + "".join(f'<li><a href="#{a}">{e(t)}</a></li>' for a, t in m["sumario"]) + "</ul></details>") if len(m.get("sumario", [])) >= 3 else ""
    js = ("<div class=\"prog\" data-prog aria-hidden=\"true\"></div><script>(function(){var b=document.querySelector('[data-prog]'),a=document.querySelector('.art');"
          "if(!b||!a)return;function f(){var r=a.getBoundingClientRect(),t=r.height-innerHeight*.6;b.style.transform='scaleX('+Math.min(1,Math.max(0,-r.top/(t>0?t:1)))+')'}"
          "addEventListener('scroll',f,{passive:true});addEventListener('resize',f);f();"
          "var d=document.querySelector('.sumario');if(d&&innerWidth<700)d.open=false;"
          "document.querySelectorAll('[data-copia]').forEach(function(x){x.addEventListener('click',function(){var u=x.dataset.copia;"
          "if(navigator.share&&innerWidth<700){navigator.share({title:document.title,url:u}).catch(function(){});return}"
          "(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){x.textContent='Link copiado ✓'},function(){prompt('Copie o link:',u)})})})})();</script>")
    return js + tl + sm

NAV = [("analises/", "Análises"), ("explica/", "Explica"), ("contas/", "Contas públicas"), ("tabelas/", "Tabelas do futebol"), ("agro.html", "Cotações do agro"),
       ("acoes.html", "Ações"), ("fiis.html", "Fundos imobiliários"), ("indicadores.html", "Indicadores econômicos")]
PAGINAS = []
NOTICIAS_SM = []   # matérias próprias para o news-sitemap (Google Notícias: só as das últimas 48 horas)

def limpa_url(caminho):
    """O Cloudflare Pages serve /contas/sp.html como /contas/sp (e index.html como a pasta)."""
    return caminho[:-10] if caminho.endswith("index.html") else caminho[:-5] if caminho.endswith(".html") else caminho

def limpa_links(doc):
    """Links internos sem .html: o Cloudflare redireciona /x.html -> /x, e o Google reportava cada um como redirecionamento."""
    def troca(m):
        url = m.group(2)
        if re.match(r"[a-z]+:", url) or not re.search(r"\.html(#|$)", url): return m.group(0)
        base, _, ancora = url.partition("#")
        base = base[:-10] if base.endswith("index.html") else base[:-5]
        return f'{m.group(1)}"{(base or "./")}{"#" + ancora if ancora else ""}"'
    return re.sub(r'(href=)"([^"]+)"', troca, doc)

def pagina(caminho, titulo, descricao, corpo, trilha=None, atualizado=None, og_tipo="website", og_img=None, extra_head="", rodape=None):
    PAGINAS.append(caminho)
    raiz = "../" * caminho.count("/")
    url = SITE + limpa_url(caminho)
    nav = "".join(f'<a href="{raiz}{h}"{" class=on" if caminho.startswith(h.split(".")[0]) else ""}>{e(t)}</a>' for h, t in NAV)
    tr = '<div class="trilha"><a href="' + raiz + './">Início</a>' + "".join(
        f' › <a href="{raiz}{h}">{e(t)}</a>' for h, t in (trilha or [])) + "</div>"
    upd = f'<p class="nota">Atualizado em {quando(atualizado)} (horário de Brasília). ' if atualizado else '<p class="nota">'
    doc = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)} · Plantão Informa</title><meta name="description" content="{e(descricao)}">
<link rel="canonical" href="{e(url)}"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#0b1f3a"><script>try{{var t=localStorage.getItem('plantao-tema');if(t)document.documentElement.setAttribute('data-theme',t==='escuro'?'dark':'light')}}catch(e){{}}</script>
<meta property="og:type" content="{og_tipo}"><meta property="og:site_name" content="Plantão Informa"><meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(descricao)}"><meta property="og:url" content="{e(url)}"><meta property="og:image" content="{og_img or SITE + 'logo.jpg'}">{'<meta name="twitter:card" content="summary_large_image">' if og_img else ''}{extra_head}
<style>{CSS}</style></head><body>
<header><div class="hd"><a class="marca" href="{raiz}./"><img src="{raiz}apple-touch-icon.png" alt="">Plantão Informa</a><nav class="pg">{nav}</nav><button type="button" class="tema" data-tema aria-label="Alternar entre tema claro e escuro" title="Tema claro ou escuro"><svg class="t-sol" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></svg><svg class="t-lua" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.5 14.6A8.5 8.5 0 0 1 9.4 3.5a8.5 8.5 0 1 0 11.1 11.1z"/></svg><span>Tema</span></button></div></header>
<main>{tr}<h1>{e(titulo)}</h1>
{corpo}
{upd}{rodape if rodape is not None else "Dados com atraso, apenas informativos. "}<a href="{raiz}./">Notícias</a> · <a href="{raiz}sobre">Sobre</a> · <a href="{raiz}privacidade">Privacidade</a></p>
</main><script>(function(){{var b=document.querySelectorAll('[data-tema]');function escuro(){{var t=document.documentElement.getAttribute('data-theme');return t?t==='dark':window.matchMedia('(prefers-color-scheme: dark)').matches}}
function rot(){{var e=escuro();b.forEach(function(x){{x.setAttribute('aria-pressed',e);x.querySelector('span').textContent=e?'Claro':'Escuro';x.title=e?'Mudar para o tema claro':'Mudar para o tema escuro'}})}}
b.forEach(function(x){{x.addEventListener('click',function(){{var n=escuro()?'claro':'escuro';document.documentElement.setAttribute('data-theme',n==='escuro'?'dark':'light');try{{localStorage.setItem('plantao-tema',n)}}catch(e){{}}rot()}})}});rot();}})();</script></body></html>"""
    doc = limpa_links(doc)
    destino = os.path.join(OUT, caminho)
    os.makedirs(os.path.dirname(destino) or ".", exist_ok=True)
    open(destino, "w", encoding="utf-8").write(doc)

def tabela(cab, linhas):
    th = "".join(f'<th{" class=n" if n else ""}>{e(c)}</th>' for c, n in cab)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{"".join(linhas)}</tbody></table></div>'

# ---------------- Contas públicas ----------------
def periodo(b):
    return f"o ano de {b['ano']} completo" if b["periodo"] == 6 else f"janeiro a {MESES[b['periodo'] * 2]} de {b['ano']}"

def linha(L, n): return next((r for r in L or [] if r["n"] == n), {})

def contas(est):
    E = est["estados"]
    def nome_pg(s): return {"BR": "brasil", "UF": "estados"}.get(s, s.lower())
    def quem(x): return "o governo federal" if x["sigla"] == "BR" else "os 27 estados somados" if x["sigla"] == "UF" else f"o governo de {x['nome']}"
    ordem = sorted(E.values(), key=lambda x: ({"BR": 0, "UF": 1}.get(x["sigla"], 2), slug(x["nome"])))
    resumo = []
    for x in ordem:
        b = x.get("atual")
        if not b: continue
        rt, dt = linha(b["receitas"], "Total arrecadado"), linha(b["despesas"], "Total")
        saldo = (rt.get("realizado") or 0) - (dt.get("liquidado") or 0)
        resumo.append((x, b, rt, dt, saldo))
        inv = linha(b["despesas"], "Investimentos")
        func = [f for f in b.get("funcoes", []) if f["n"] != "Encargos Especiais"][:3]
        txt = (f"<p class=lead>De {periodo(b)}, {quem(x)} arrecadou <b>{rs(rt.get('realizado'), True)}</b>, "
               f"{pc(rt.get('realizado'), rt.get('previsto'))} do previsto para o ano, e gastou <b>{rs(dt.get('liquidado'), True)}</b> "
               f"(despesa liquidada). {'Sobraram' if saldo >= 0 else 'Faltaram'} {rs(abs(saldo), True)} no período")
        txt += (f". Os investimentos somaram {rs(inv.get('liquidado'), True)}, {pc(inv.get('liquidado'), dt.get('liquidado'))} do gasto." if inv.get("liquidado") else ".")
        if func: txt += " As áreas com mais gasto, fora a dívida e os repasses, foram " + ", ".join(f"{f['n'].lower()} ({rs(f['liquidado'])})" for f in func[:-1]) + f" e {func[-1]['n'].lower()} ({rs(func[-1]['liquidado'])})."
        ant = x.get("anterior")
        if ant:
            ra, da = linha(ant["receitas"], "Total arrecadado"), linha(ant["despesas"], "Total")
            txt += f" Em todo o ano de {ant['ano']}, arrecadou {rs(ra.get('realizado'), True)} e gastou {rs(da.get('liquidado'), True)}."
        txt += "</p>"
        if x["sigla"] == "UF": txt = txt.replace(" arrecadou ", " arrecadaram ").replace(" gastou ", " gastaram ").replace("Em todo o ano", "Em todo o ano")
        cards = (f'<div class="cards"><div class="card"><span>Arrecadado</span><b>{rs(rt.get("realizado"))}</b><i>{pc(rt.get("realizado"), rt.get("previsto"))} do previsto</i></div>'
                 f'<div class="card"><span>Gasto (liquidado)</span><b>{rs(dt.get("liquidado"))}</b><i>{rs(dt.get("pago"))} já pago</i></div>'
                 f'<div class="card"><span>Saldo</span><b class="{"up" if saldo >= 0 else "down"}">{rs(saldo)}</b><i>{"arrecadou mais do que gastou" if saldo >= 0 else "gastou mais do que arrecadou"}</i></div>'
                 + (f'<div class="card"><span>Arrecadado por habitante</span><b>{rs(rt["realizado"] / b["populacao"])}</b><i>{br(b["populacao"], 0)} habitantes</i></div>' if b.get("populacao") and rt.get("realizado") else "")
                 + "</div>")
        rec = [f'<tr{" class=tot" if r["n"] == "Total arrecadado" else " class=sub" if r["n"][0].islower() else ""}><td>{e(r["n"])}</td>'
               f'<td class="n">{rs(r.get("previsto"))}</td><td class="n">{rs(r.get("realizado"))}</td><td class="n">{pc(r.get("realizado"), r.get("previsto"))}</td></tr>'
               for r in b["receitas"] if r.get("realizado") and not (x["sigla"] == "BR" and r["n"].startswith("das quais"))]
        desp = [f'<tr{" class=tot" if r["n"] == "Total" else " class=sub" if r["n"][0].islower() else ""}><td>{e(r["n"])}</td>'
                f'<td class="n">{rs(r.get("dotacao"))}</td><td class="n">{rs(r.get("empenhado"))}</td><td class="n">{rs(r.get("liquidado"))}</td><td class="n">{rs(r.get("pago"))}</td></tr>'
                for r in b["despesas"] if r.get("empenhado") or r.get("pago")]
        fun = [f'<tr><td>{e("Encargos especiais (dívida, repasses e outros)" if f["n"] == "Encargos Especiais" else f["n"])}</td>'
               f'<td class="n">{rs(f["liquidado"])}</td><td class="n">{pc(f["liquidado"], dt.get("liquidado"))}</td></tr>' for f in b.get("funcoes", [])]
        outros = " · ".join(f'<a href="{nome_pg(o["sigla"])}.html">{e(o["sigla"] if o["sigla"] not in ("BR", "UF") else o["nome"])}</a>'
                            for o in ordem if o["sigla"] != x["sigla"])
        corpo = (txt + cards + "<h2>Receitas</h2>" + tabela([("Receita", 0), ("Previsto no ano", 1), ("Arrecadado", 1), ("% do previsto", 1)], rec)
                 + "<h2>Despesas por tipo</h2>" + tabela([("Despesa", 0), ("Orçamento do ano", 1), ("Empenhado", 1), ("Liquidado", 1), ("Pago", 1)], desp)
                 + ("<h2>Gasto por área</h2>" + tabela([("Área", 0), ("Liquidado", 1), ("% do gasto", 1)], fun) if fun else "")
                 + f'<h2>Outros governos</h2><p>{outros}</p>'
                 + f'<p class="nota">Fonte: Tesouro Nacional, Relatório Resumido da Execução Orçamentária (RREO) enviado ao SICONFI. '
                   f'Empenhado é o gasto contratado, liquidado é o serviço entregue e pago é o dinheiro que já saiu do caixa.</p>')
        alvo = "o governo federal" if x["sigla"] == "BR" else "os estados" if x["sigla"] == "UF" else x["nome"]
        tit = f"Contas públicas: {'Brasil (Governo Federal)' if x['sigla'] == 'BR' else 'todos os estados' if x['sigla'] == 'UF' else x['nome']} em {b['ano']}"
        pagina(f"contas/{nome_pg(x['sigla'])}.html", tit,
               f"Quanto {alvo} arrecadou e gastou em {b['ano']}: receitas, despesas, saldo e gasto por área (saúde, educação, segurança), com dados do Tesouro Nacional.",
               corpo, [("contas/", "Contas públicas")], est.get("atualizado_utc"))
    linhas = []
    for x, b, rt, dt, saldo in resumo:
        if x["sigla"] in ("BR", "UF"): continue
        pcap = rt["realizado"] / b["populacao"] if b.get("populacao") and rt.get("realizado") else None
        linhas.append(f'<tr><td><a href="{nome_pg(x["sigla"])}.html">{e(x["nome"])}</a></td><td class="n">{rs(rt.get("realizado"))}</td>'
                      f'<td class="n">{rs(dt.get("liquidado"))}</td><td class="n {"up" if saldo >= 0 else "down"}">{rs(saldo)}</td><td class="n">{rs(pcap)}</td>'
                      f'<td class="n">{b["periodo"] * 2 if b["periodo"] < 6 else 12}/{b["ano"]}</td></tr>')
    corpo = ('<p class=lead>Quanto cada governo arrecadou e gastou neste ano, com os dados que os próprios estados e a União enviam ao Tesouro Nacional. '
             'Clique em um estado para ver receitas, despesas e o gasto por área.</p>'
             '<p><a href="brasil.html"><b>Brasil (Governo Federal)</b></a> · <a href="estados.html"><b>Todos os estados somados</b></a></p>'
             + '<div data-mapa-contas></div>'
             + tabela([("Estado", 0), ("Arrecadado", 1), ("Gasto", 1), ("Saldo", 1), ("Por habitante", 1), ("Dados até", 1)], linhas))
    pagina("contas/index.html", "Contas públicas dos estados e da União",
           "Receitas, despesas e saldo do governo federal e dos 27 estados em 2026, com dados do Tesouro Nacional (SICONFI) atualizados diariamente.",
           corpo, None, est.get("atualizado_utc"), extra_head='<script src="/mapa-contas.js" defer></script>')

# ---------------- Tabelas do futebol ----------------
SLUG_LIGA = {"bra.1": "brasileirao-serie-a", "bra.2": "brasileirao-serie-b", "eng.1": "premier-league", "esp.1": "la-liga",
             "ita.1": "serie-a-italia", "ger.1": "bundesliga", "fra.1": "ligue-1", "por.1": "liga-portugal",
             "uefa.champions": "champions-league", "arg.1": "campeonato-argentino"}
ZONAS = {"bra.1": [(1, 6, "#2e7d32", "Zona da Libertadores"), (7, 12, "#1565c0", "Zona da Sul-Americana"),
                   (17, 20, "#c62828", "Zona de rebaixamento")],
         "bra.2": [(1, 4, "#2e7d32", "Zona de acesso"), (17, 20, "#c62828", "Zona de rebaixamento")]}

DIAS_SEM = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]

def tabela_jogos(lista):
    rows = []
    for j in lista:
        try: d = datetime.fromisoformat(j["data"].replace("Z", "+00:00")).astimezone(BRT)
        except Exception: continue
        c, f = j["casa"], j["fora"]
        if j["estado"] == "pre": pl = "×"
        else: pl = f'{"" if c.get("gols") is None else c["gols"]} × {"" if f.get("gols") is None else f["gols"]}'
        quando_txt = f"{DIAS_SEM[d.weekday()]} {d:%d/%m} · {d:%H:%M}" + (" <small>(adiado)</small>" if j.get("adiado") else "")
        if j["estado"] == "in": quando_txt = f'<span class="vivo">AO VIVO {e(j.get("detalhe") or "")}</span>'
        neg = lambda t, lado: f'<b>{e(t["nome"])}</b>' if j["estado"] == "post" and t.get("venceu") else e(t["nome"])
        rows.append(f'<tr class="jogo"><td>{quando_txt}</td><td class="cs">{neg(c, "c")}</td><td class="pl">{pl}</td>'
                    f'<td>{neg(f, "f")}</td><td>{e(j.get("local") or "")}</td></tr>')
    return tabela([("Data", 0), ("Mandante", 0), ("", 0), ("Visitante", 0), ("Estádio", 0)], rows)

def futebol(fut):
    itens = []
    for l in fut.get("ligas", []):
        sl = SLUG_LIGA.get(l["id"], slug(l["nome"]))
        itens.append((sl, l))
        blocos, z = [], ZONAS.get(l["id"], [])
        for g in l["grupos"]:
            rows = []
            for r in g["linhas"]:
                cor = next((c for a, b, c, _ in z if a <= (r["pos"] or 0) <= b), None) or (f'#{r["cor"]}' if r.get("cor") and not z else None)
                esc = f'<img class="esc" src="{e(r["escudo"])}" alt="" loading="lazy" onerror="this.remove()">' if r.get("escudo") else ""
                rows.append(f'<tr{f" class=zona style=--z:{cor}" if cor else ""}><td class="n">{r["pos"]}</td><td>{esc}{e(r["time"])}</td>'
                            + "".join(f'<td class="n">{"" if r[k] is None else r[k]}</td>' for k in ("pts", "j", "v", "e", "d", "gp", "gc", "sg")) + "</tr>")
            leg = " ".join(f'<i style="background:{c}"></i>{e(t)}' for _, _, c, t in z) or " ".join(
                f'<i style="background:#{c}"></i>{e(t)}' for t, c in dict((r["nota"], r["cor"]) for r in g["linhas"] if r.get("nota") and r.get("cor")).items())
            blocos.append((f"<h2>{e(g['nome'])}</h2>" if g["nome"] else "")
                          + tabela([("#", 1), ("Time", 0), ("P", 1), ("J", 1), ("V", 1), ("E", 1), ("D", 1), ("GP", 1), ("GC", 1), ("SG", 1)], rows)
                          + (f'<p class="leg">{leg}</p>' if leg else ""))
        lin = l["grupos"][0]["linhas"]
        txt = ""
        if len(l["grupos"]) == 1 and len(lin) >= 2 and lin[0].get("pts") is not None:
            a, b = lin[0], lin[1]
            dif = (a["pts"] or 0) - (b["pts"] or 0)
            txt = (f"<p class=lead>{e(a['time'])} lidera {e(l['nome'])} com {a['pts']} pontos em {a['j']} jogos"
                   + (f", {dif} {'ponto' if dif == 1 else 'pontos'} à frente do {e(b['time'])}" if dif else f", empatado em pontos com o {e(b['time'])}")
                   + f". {e(lin[-1]['time'])} é o último colocado, com {lin[-1]['pts']} pontos.</p>")
        outras = " · ".join(f'<a href="{SLUG_LIGA.get(o["id"], slug(o["nome"]))}.html">{e(o["nome"])}</a>' for o in fut["ligas"] if o["id"] != l["id"])
        jg = l.get("jogos") or {}
        jogos_html, R = "", {r["n"]: r["jogos"] for r in jg.get("rodadas", [])}
        at = jg.get("atual")
        for n, rot in ((at, "rodada atual"), ((at or 0) + 1, "próxima rodada"), ((at or 0) - 1, "rodada anterior")):
            if n in R: jogos_html += f"<h2>{n}ª rodada <small>({rot})</small></h2>" + tabela_jogos(R[n])
        ano = re.search(r"\d{4}(?:[-/]\d{2,4})?", l.get("temporada") or "")
        pagina(f"tabelas/{sl}.html", f"Tabela {l['nome']} {ano.group(0).replace("-", "/") if ano else ''}".strip(),
               f"Classificação atualizada de {l['nome']}: pontos, jogos, vitórias, saldo de gols e zonas de classificação e rebaixamento.",
               txt + "".join(blocos) + jogos_html + f"<h2>Outros campeonatos</h2><p>{outras}</p>"
               + '<p class="nota">P = pontos, J = jogos, V = vitórias, E = empates, D = derrotas, GP = gols pró, GC = gols contra, SG = saldo. Fonte: ESPN.</p>',
               [("tabelas/", "Tabelas do futebol")], fut.get("atualizado_utc"))
    lista = "".join(f'<li><a href="{sl}.html">{e(l["nome"])}</a> <small>· líder: {e(l["grupos"][0]["linhas"][0]["time"]) if len(l["grupos"]) == 1 else "fase de grupos"}</small></li>'
                    for sl, l in itens)
    pagina("tabelas/index.html", "Tabelas do futebol",
           "Classificação atualizada do Brasileirão Série A e B, Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Champions League e mais.",
           f'<p class=lead>Classificação dos principais campeonatos, atualizada de hora em hora.</p><ul class="lista">{lista}</ul>', None, fut.get("atualizado_utc"))

# ---------------- Indicadores econômicos ----------------
EXPLICA = {
    "ipca": "Inflação oficial do país, medida pelo IBGE para famílias com renda de 1 a 40 salários mínimos. É a referência da meta de inflação.",
    "ipca15": "Prévia da inflação oficial, com preços coletados de meados do mês anterior a meados do mês de referência.",
    "igpm": "Índice da FGV que combina preços no atacado, ao consumidor e da construção. É usado para reajustar muitos aluguéis.",
    "igpdi": "Índice Geral de Preços da FGV, com a mesma composição do IGP-M em outro período de coleta.",
    "inpc": "Inflação para famílias com renda de 1 a 5 salários mínimos. É a base do reajuste do salário mínimo e de benefícios do INSS.",
}
MES_CURTO = ["", "jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

def mes_txt(m, longo=False):
    a, mm = m.split("-")
    return f"{MESES[int(mm)]} de {a}" if longo else f"{MES_CURTO[int(mm)]}/{a[2:]}"

def indicadores(ind):
    S, cop = ind.get("series", {}), ind.get("copom") or []
    cards, txt = [], ""
    if cop:
        u = cop[-1]
        cards.append(("Selic", f"{br(u['taxa'])}% a.a.", f"Copom de {u['data'][8:10]}/{u['data'][5:7]}/{u['data'][:4]}"))
    if S.get("cdi"): cards.append(("CDI", f"{br(S['cdi']['atual'])}% a.a.", f"em {S['cdi']['data']}"))
    for k in ("ipca", "igpm", "inpc"):
        if S.get(k):
            u = S[k]["dados"][-1]
            cards.append((S[k]["nome"] + " 12 meses", f"{br(u.get('doze'))}%", f"até {mes_txt(u['mes'], True)}"))
    if S.get("desemprego"):
        u = S["desemprego"]["dados"][-1]
        cards.append(("Desemprego", f"{br(u['valor'], 1)}%", f"trimestre até {mes_txt(u['mes'], True)}"))
    corpo = '<div class="cards">' + "".join(f'<div class="card"><span>{e(a)}</span><b>{e(b)}</b><i>{e(c)}</i></div>' for a, b, c in cards) + "</div>"
    if cop and S.get("ipca"):
        u, ip = cop[-1], S["ipca"]["dados"][-1]
        txt = (f"<p class=lead>A Selic está em {br(u['taxa'])}% ao ano, segundo a última decisão do Copom. "
               f"O IPCA, inflação oficial, ficou em {br(ip['valor'])}% em {mes_txt(ip['mes'], True)} e acumula {br(ip.get('doze'))}% em 12 meses.</p>")
    if cop:
        rows = [f'<tr><td>{c["reuniao"]}ª</td><td>{c["data"][8:10]}/{c["data"][5:7]}/{c["data"][:4]}</td><td>{e(c["acao"].capitalize())}</td>'
                f'<td class="n">{br(c["taxa"])}%</td>{var(c.get("variacao"), " p.p.") if c.get("variacao") is not None else "<td class=n>–</td>"}</tr>'
                for c in reversed(cop)]
        corpo += ("<h2>Selic: decisões do Copom</h2><p>A Selic é a taxa básica de juros da economia. Ela influencia os juros de empréstimos e "
                  "financiamentos e o rendimento da renda fixa.</p>"
                  + tabela([("Reunião", 0), ("Data", 0), ("Decisão", 0), ("Selic", 1), ("Variação", 1)], rows))
    for k in ("ipca", "ipca15", "igpm", "igpdi", "inpc"):
        s = S.get(k)
        if not s: continue
        rows = [f'<tr><td>{mes_txt(d["mes"])}</td>{var(d["valor"])}<td class="n">{br(d.get("doze")) + "%" if d.get("doze") is not None else "–"}</td>'
                f'<td class="n">{br(d.get("ano")) + "%" if d.get("ano") is not None else "–"}</td></tr>' for d in reversed(s["dados"][-13:])]
        corpo += (f"<h2>{e(s['nome'])}</h2><p>{e(EXPLICA.get(k, ''))} Fonte: {e(s['fonte'])}.</p>"
                  + tabela([("Mês", 0), ("No mês", 1), ("12 meses", 1), ("No ano", 1)], rows))
    if S.get("desemprego"):
        rows = [f'<tr><td>Trimestre até {mes_txt(d["mes"])}</td><td class="n">{br(d["valor"], 1)}%</td></tr>' for d in reversed(S["desemprego"]["dados"][-13:])]
        corpo += ("<h2>Desemprego</h2><p>Taxa de desocupação da PNAD Contínua (IBGE): pessoas que procuraram trabalho e não encontraram, "
                  "em trimestres móveis.</p>" + tabela([("Período", 0), ("Taxa", 1)], rows))
    pagina("indicadores.html", "Indicadores econômicos: Selic, IPCA, IGP-M e desemprego",
           "Selic e decisões do Copom, IPCA, IPCA-15, IGP-M, IGP-DI, INPC, CDI e desemprego, com histórico mensal e acumulado em 12 meses.",
           txt + corpo + '<p class="nota">Fontes: IBGE, FGV e Banco Central (SGS e comunicados do Copom).</p>', None, ind.get("atualizado_utc"))

# ---------------- Agro ----------------
def agro(ag):
    ind = [f'<tr><td>{e(i["nome"])}</td><td class="n">{br(i["preco"])}</td>{var(i.get("var"))}<td>{e(i["un"])}</td><td>{e(i.get("data") or "")}</td><td>{e(i.get("fonte") or "")}</td></tr>'
           for i in ag.get("indicadores", [])]
    bol = [f'<tr><td>{e(b["nome"])}</td><td>{e(b["bolsa"])}</td><td>{e(b["venc"])}</td><td class="n">{br(b["preco"])}</td>{var(b.get("var"))}<td>{e(b["un"])}</td></tr>'
           for b in ag.get("bolsas", [])]
    pr = "".join(f"<h2>{e(p['nome'])} por praça <small>({e(p['un'])})</small></h2>"
                 + tabela([("Praça", 0), ("Preço", 1), ("Variação", 1)], [f'<tr><td>{e(l[0])}</td><td class="n">{br(l[1])}</td>{var(l[2])}</tr>' for l in p["linhas"]])
                 for p in ag.get("pracas", []))
    soja = next((i for i in ag.get("indicadores", []) if i["nome"].startswith("Soja")), None)
    boi = next((i for i in ag.get("indicadores", []) if i["nome"].startswith("Boi")), None)
    txt = "<p class=lead>Preços de referência das principais commodities agrícolas, contratos nas bolsas e cotações por praça."
    if soja and boi: txt += f" A saca de soja em Paranaguá está em R$ {br(soja['preco'])} e a arroba do boi gordo em São Paulo, R$ {br(boi['preco'])}."
    pagina("agro.html", "Cotações do agro hoje",
           "Preço da soja, milho, boi gordo, café, trigo, algodão, açúcar e etanol: indicadores Cepea/Esalq, contratos na B3, Chicago e Nova York e preços por praça.",
           txt + "</p><h2>Indicadores</h2>" + tabela([("Produto", 0), ("Preço", 1), ("Variação", 1), ("Unidade", 0), ("Data", 0), ("Fonte", 0)], ind)
           + "<h2>Bolsas</h2>" + tabela([("Produto", 0), ("Bolsa", 0), ("Vencimento", 0), ("Preço", 1), ("Variação", 1), ("Unidade", 0)], bol) + pr
           + '<p class="nota">Fontes: Cepea/Esalq, B3, CME Group, ICE e cooperativas, reunidos pelo Notícias Agrícolas.</p>',
           None, ag.get("atualizado_utc"))

# ---------------- Mercado ----------------
def mercado(m):
    ib = [a for a in m.get("ibov", []) if a.get("var") is not None]
    altas = sorted(ib, key=lambda a: a["var"], reverse=True)[:10]
    quedas = sorted(ib, key=lambda a: a["var"])[:10]
    lin = lambda L: [f'<tr><td><b>{e(a["ticker"])}</b> {e(a["nome"])}</td><td class="n">R$ {br(a["preco"])}</td>{var(a["var"])}</tr>' for a in L]
    cab = [("Ação", 0), ("Preço", 1), ("Dia", 1)]
    ibov = next((i for i in m.get("indicadores", []) if i["nome"] == "Ibovespa"), None)
    txt = "<p class=lead>Maiores altas e quedas do dia entre as ações do Ibovespa e as maiores empresas da bolsa por valor de mercado."
    if ibov and altas and quedas:
        txt += (f" O Ibovespa está em {br(ibov['valor'], 0)} pontos ({'+' if ibov['var'] > 0 else ''}{br(ibov['var'])}%). "
                f"A maior alta é {e(altas[0]['nome'])} ({e(altas[0]['ticker'])}, +{br(altas[0]['var'])}%) e a maior queda, {e(quedas[0]['nome'])} ({e(quedas[0]['ticker'])}, {br(quedas[0]['var'])}%).")
    mai = [f'<tr><td><b>{e(a["ticker"])}</b> {e(a["nome"])}</td><td class="n">R$ {br(a["preco"])}</td>{var(a.get("var"))}<td class="n">{rs(a.get("vm"))}</td></tr>' for a in m.get("maiores", [])]
    todas = sorted(ib, key=lambda a: a["ticker"])
    pagina("acoes.html", "Ações: maiores altas e quedas do Ibovespa hoje",
           "Maiores altas e quedas do Ibovespa hoje, cotação das ações e as maiores empresas da B3 por valor de mercado.",
           txt + "</p><h2>Maiores altas</h2>" + tabela(cab, lin(altas)) + "<h2>Maiores quedas</h2>" + tabela(cab, lin(quedas))
           + "<h2>Maiores empresas por valor de mercado</h2>" + tabela([("Ação", 0), ("Preço", 1), ("Dia", 1), ("Valor de mercado", 1)], mai)
           + "<h2>Todas as ações acompanhadas</h2>" + tabela(cab, lin(todas))
           + '<p class="nota">Fontes: Yahoo Finance e Fundamentus. Não é recomendação de investimento.</p>', None, m.get("atualizado_utc"))
    f = m.get("fiis", [])
    linf = [f'<tr><td><b>{e(x["papel"])}</b></td><td>{e(x.get("segmento") or "")}</td><td class="n">R$ {br(x.get("cotacao"))}</td>{var(x.get("var"))}'
            f'<td class="n">{br(x.get("dy"))}%</td><td class="n">{br(x.get("pvp"))}</td><td class="n">{rs(x.get("vm"))}</td></tr>'
            for x in sorted(f, key=lambda x: x.get("vm") or 0, reverse=True)]
    dy = sorted((x for x in f if x.get("dy")), key=lambda x: x["dy"], reverse=True)[:3]
    txt = "<p class=lead>Os maiores fundos imobiliários da bolsa com dividend yield (DY), preço sobre valor patrimonial (P/VP) e variação do dia."
    if dy: txt += " Maiores DY entre os listados: " + ", ".join(f"{e(x['papel'])} ({br(x['dy'])}%)" for x in dy) + "."
    pagina("fiis.html", "Fundos imobiliários (FIIs): dividend yield e P/VP",
           "Lista dos maiores fundos imobiliários da B3 com dividend yield, P/VP, valor de mercado, segmento e variação do dia.",
           txt + "</p>" + tabela([("Fundo", 0), ("Segmento", 0), ("Cotação", 1), ("Dia", 1), ("DY 12m", 1), ("P/VP", 1), ("Valor de mercado", 1)], linf)
           + '<p class="nota">Fundos com liquidez diária acima de R$ 500 mil. Fontes: Fundamentus e Yahoo Finance. Não é recomendação de investimento.</p>',
           None, m.get("atualizado_utc"))

# ---------------- Análises (matérias próprias, materias/*.md) ----------------
def guias():
    """Guias dos indicadores (guias/*.md) em guia/<slug>.html, com atalho a partir da aba Indicadores."""
    import urllib.parse
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from materias import ler_materias
    lista = sorted(ler_materias("guias"), key=lambda m: m["titulo"])
    if not lista: return
    os.makedirs(os.path.join(OUT, "guia"), exist_ok=True)
    for m in lista:
        url = f"{SITE}guia/{m['slug']}"
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": m["titulo"], "description": m.get("subtitulo", ""),
              "dateModified": m["dt"].isoformat(), "inLanguage": "pt-BR", "author": {"@type": "Organization", "name": "Redação Plantão Informa"},
              "publisher": {"@type": "Organization", "name": "Plantão Informa", "logo": {"@type": "ImageObject", "url": SITE + "logo.jpg"}},
              "mainEntityOfPage": url, "articleSection": "Guia dos indicadores"}
        txt_zap = urllib.parse.quote(f"*{m['titulo']}*\n\n{m.get('subtitulo', '')}\n\n{url}")
        corpo = (f'<span class="rot">Guia dos indicadores</span>' + (f'<p class="sub">{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "")
                 + f'<p class="byl">Redação Plantão Informa · {m["minutos"]} min de leitura</p>'
                 + f'<p><a class="btn-ix" href="../#indicadores">Ver o dado mais recente na aba Indicadores →</a></p>'
                 + leitura(m)
                 + f'<article class="art">{m["html"]}</article>'
                 + f'<div class="comp"><a class="zap" href="https://wa.me/?text={txt_zap}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a>'
                 + f'<button type="button" data-copia="{e(url)}">Copiar link</button><a href="index.html">Todos os guias</a></div>')
        head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
        pagina(f"guia/{m['slug']}.html", m["titulo"], m.get("subtitulo") or m["titulo"], corpo, [("guia/", "Guias dos indicadores")],
               None, "article", None, head, "Guia do Plantão Informa, com base em informações das instituições que calculam cada indicador. ")
    lis = "".join(f'<li><a href="{m["slug"]}.html">{e(m["titulo"])}</a>' + (f'<p>{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "") + "</li>" for m in lista)
    pagina("guia/index.html", "Guias dos indicadores", "Entenda cada indicador da economia: o que mede, como é calculado e onde afeta o seu bolso.",
           f'<p class="lead">O que mede cada indicador, quem divulga, o que faz ele subir ou cair e onde ele afeta o seu bolso.</p><ul class="anl">{lis}</ul>',
           [], None)

def analises():
    import shutil, urllib.parse
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from materias import ler_materias, RAIZ
    lista = ler_materias()
    if not lista: return
    MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    data = lambda dt: f"{dt.day} de {MES[dt.month - 1]} de {dt.year}"
    os.makedirs(os.path.join(OUT, "analises"), exist_ok=True)
    pasta_img = os.path.join(RAIZ, "materias", "img")
    for arq in os.listdir(pasta_img) if os.path.isdir(pasta_img) else []:   # imagens e gráficos das matérias
        shutil.copy(os.path.join(pasta_img, arq), os.path.join(OUT, "analises", arq))
    for m in lista:
        img = os.path.join(RAIZ, "materias", "img", m["slug"] + ".png")
        og = None
        if os.path.exists(img):
            shutil.copy(img, os.path.join(OUT, "analises", m["slug"] + ".png")); og = f"{SITE}analises/{m['slug']}.png"
        url = f"{SITE}analises/{m['slug']}"
        ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": m["titulo"][:110], "description": m.get("subtitulo", ""),
              "datePublished": m["dt"].isoformat(), "dateModified": m["dt"].isoformat(), "inLanguage": "pt-BR",
              "author": {"@type": "Organization" if m["autor"].startswith("Redação") else "Person", "name": m["autor"]},
              "publisher": {"@type": "Organization", "name": "Plantão Informa", "logo": {"@type": "ImageObject", "url": SITE + "logo.jpg"}},
              "mainEntityOfPage": url, "image": og or SITE + "logo.jpg", "articleSection": m["rotulo"]}
        txt_zap = urllib.parse.quote(f"*{m['titulo']}*\n\n{m.get('subtitulo', '')}\n\nLeia no Plantão Informa: {url}")
        corpo = (f'<span class="rot">{e(m["rotulo"])}{" · " + e(m["editoria"]) if m.get("editoria") else ""}</span>'
                 + (f'<p class="sub">{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "")
                 + f'<p class="byl">Por <b>{e(m["autor"])}</b> · {data(m["dt"])} · {m["minutos"]} min de leitura</p>'
                 + leitura(m)
                 + f'<article class="art">{m["html"]}</article>'
                 + f'<div class="comp"><a class="zap" href="https://wa.me/?text={txt_zap}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a>'
                 + f'<a href="https://www.facebook.com/sharer/sharer.php?u={urllib.parse.quote(url)}" target="_blank" rel="noopener">Facebook</a>'
                 + f'<a href="https://twitter.com/intent/tweet?url={urllib.parse.quote(url)}&text={urllib.parse.quote(m["titulo"])}" target="_blank" rel="noopener">X</a>'
                 + f'<button type="button" data-copia="{e(url)}">Copiar link</button></div>')
        outras = sorted((x for x in lista if x is not m), key=lambda x: (x.get("editoria") != m.get("editoria"), -x["dt"].timestamp()))[:3]
        if outras:
            corpo += ('<section class="relac-s"><h2>Leia também</h2><ul class="relac">' + "".join(
                f'<li><a href="{x["slug"]}.html"><small>{e(x["rotulo"])} · {data(x["dt"])} · {x["minutos"]} min</small><b>{e(x["titulo"])}</b></a></li>' for x in outras) + "</ul></section>")
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE},
              {"@type": "ListItem", "position": 2, "name": "Análises", "item": SITE + "analises/"},
              {"@type": "ListItem", "position": 3, "name": m["titulo"], "item": url}]}
        NOTICIAS_SM.append((url, m["titulo"], m["dt"]))
        head = '<script type="application/ld+json">' + json.dumps([ld, bc], ensure_ascii=False).replace("</", "<\\/") + "</script>" + \
               f'<meta property="article:published_time" content="{m["dt"].isoformat()}">'
        pagina(f"analises/{m['slug']}.html", m["titulo"], m.get("subtitulo") or m["titulo"], corpo, [("analises/", "Análises")],
               None, "article", og, head, f"{e(m['rotulo'])} do Plantão Informa. As opiniões e análises se baseiam em dados e fontes públicas. ")
    lis = ""
    for m in lista:
        sub = f'<p>{e(m["subtitulo"])}</p>' if m.get("subtitulo") else ""
        lis += f'<li><small>{e(m["rotulo"])} · {data(m["dt"])}</small><br><a href="{m["slug"]}.html">{e(m["titulo"])}</a>{sub}</li>'
    pagina("analises/index.html", "Análises do Plantão", "Análises e explicações do Plantão Informa sobre economia, política e os temas do dia.",
           f'<p class="lead">Textos do Plantão Informa que explicam, com calma, os temas por trás das manchetes.</p><ul class="anl">{lis}</ul>',
           rodape="")

def explica():
    """Guias do Explica Plantão (explica/*.md, escritos pelo explicador.py) em explica/<slug>.html, com FAQPage."""
    import urllib.parse
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from materias import ler_materias
    lista = ler_materias("explica")
    if not lista: return
    MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    data = lambda dt: f"{dt.day} de {MES[dt.month - 1]} de {dt.year}"
    os.makedirs(os.path.join(OUT, "explica"), exist_ok=True)
    for m in lista:
        url = f"{SITE}explica/{m['slug']}"
        perg = re.findall(r"^## (.+?)\n\n(.+?)(?=\n\n## |\n\nFonte oficial|\Z)", m["texto"], re.S | re.M)
        faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
               {"@type": "Question", "name": q.strip(), "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\s+", " ", r).strip()}}
               for q, r in perg if q.strip().endswith("?")]}
        ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": m["titulo"][:110], "description": m.get("subtitulo", ""),
              "datePublished": m["dt"].isoformat(), "dateModified": m["dt"].isoformat(), "inLanguage": "pt-BR",
              "author": {"@type": "Organization", "name": "Redação Plantão Informa"},
              "publisher": {"@type": "Organization", "name": "Plantão Informa", "logo": {"@type": "ImageObject", "url": SITE + "logo.jpg"}},
              "mainEntityOfPage": url, "image": SITE + "og.png", "articleSection": "Explica Plantão"}
        txt_zap = urllib.parse.quote(f"*{m['titulo']}*\n\n{m.get('subtitulo', '')}\n\nEntenda no Plantão Informa: {url}")
        corpo = (f'<span class="rot">Explica Plantão · {e(m.get("editoria", ""))}</span>'
                 + (f'<p class="sub">{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "")
                 + f'<p class="byl">{data(m["dt"])} · {m["minutos"]} min de leitura · <a href="{e(m.get("fonte", ""))}" target="_blank" rel="noopener">texto oficial</a></p>'
                 + leitura(m) + f'<article class="art">{m["html"]}</article>'
                 + f'<div class="comp"><a class="zap" href="https://wa.me/?text={txt_zap}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a>'
                 + f'<button type="button" data-copia="{e(url)}">Copiar link</button><a href="index.html">Todos os guias</a></div>')
        bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE},
              {"@type": "ListItem", "position": 2, "name": "Explica Plantão", "item": SITE + "explica/"},
              {"@type": "ListItem", "position": 3, "name": m["titulo"], "item": url}]}
        head = '<script type="application/ld+json">' + json.dumps([ld, bc] + ([faq] if faq["mainEntity"] else []), ensure_ascii=False).replace("</", "<\\/") + "</script>"
        NOTICIAS_SM.append((url, m["titulo"], m["dt"]))
        pagina(f"explica/{m['slug']}.html", m["titulo"], m.get("subtitulo") or m["titulo"], corpo, [("explica/", "Explica Plantão")],
               None, "article", None, head, "Guia gerado por inteligência artificial a partir do texto oficial, com conferência automática dos números. Não substitui orientação profissional. ")
    lis = "".join(f'<li><small>{e(m.get("editoria", ""))} · {data(m["dt"])}</small><br><a href="{m["slug"]}.html">{e(m["titulo"])}</a>'
                  + (f'<p>{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "") + "</li>" for m in lista)
    pagina("explica/index.html", "Explica Plantão", "Mudanças em leis, tributos, regras trabalhistas e benefícios explicadas em perguntas e respostas.",
           '<p class="lead">Mudanças em leis, tributos, regras trabalhistas, benefícios e direitos explicadas em perguntas e respostas, '
           'a partir do Diário Oficial, da Receita Federal, do Planalto e dos tribunais superiores.</p><ul class="anl">' + lis + "</ul>", rodape="")

def links():
    """Página do link na bio (plantaoinforma.com.br/links): atalhos grandes para o conteúdo próprio mais recente."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from materias import ler_materias
    MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    utm = "?utm_source=instagram&utm_medium=bio"
    def item(href, rot, tit, sub=""):
        return (f'<a class="lk" href="{href}"><small>{e(rot)}</small><b>{e(tit)}</b>' + (f'<span>{e(sub)}</span>' if sub else "") + "</a>")
    exp = ler_materias("explica")[:4]; anl = ler_materias("materias")[:4]
    atalhos = [("../" + utm + "#resumo", "🎧 Ouça", "Resumo do Plantão", "As principais notícias do dia em texto e áudio"),
               ("../" + utm + "#futebol", "⚽ Ao vivo", "Futebol: jogos de hoje", "Placar ao vivo de todos os campeonatos"),
               ("../" + utm + "#concursos", "📝 Concursos", "Inscrições abertas e próximos concursos", ""),
               ("../" + utm + "#indicadores", "📊 Economia", "Indicadores, Selic, inflação e dólar", "")]
    corpo = ('<p class="lead">Escolha o que quer ler. Tudo atualizado de hora em hora.</p><div class="lks">'
             + "".join(item(*a) for a in atalhos) + "</div>")
    if exp:
        corpo += '<h2>Explica Plantão</h2><div class="lks">' + "".join(
            item(f"../explica/{m['slug']}{utm}", f"{m['dt'].day} {MES[m['dt'].month - 1]} · perguntas e respostas", m["titulo"]) for m in exp) + "</div>"
    if anl:
        corpo += '<h2>Análises do Plantão</h2><div class="lks">' + "".join(
            item(f"../analises/{m['slug']}{utm}", f"{m['dt'].day} {MES[m['dt'].month - 1]} · {m['minutos']} min", m["titulo"]) for m in anl) + "</div>"
    corpo += ('<style>.lks{display:grid;gap:10px;margin:8px 0 24px}.lk{display:grid;gap:3px;padding:14px 18px;border:1px solid var(--rule);'
              'border-radius:16px;background:var(--card);text-decoration:none;color:var(--ink);transition:transform .15s,box-shadow .15s}'
              '.lk:hover{transform:translateY(-2px);box-shadow:0 10px 24px -14px rgba(10,29,61,.35)}.lk small{font:700 12px system-ui;'
              'letter-spacing:.04em;text-transform:uppercase;color:var(--brand)}.lk b{font:700 18px/1.3 Georgia,serif}.lk span{font-size:14px;color:var(--ink2)}</style>')
    pagina("links/index.html", "Links do Plantão", "Atalhos para o conteúdo do Plantão Informa: resumo em áudio, Explica, análises, futebol ao vivo e concursos.",
           corpo, rodape="")

def express_pag():
    """Edições do Plantão Express (express_historico.json) em express/index.html."""
    hist = ler("express_historico.json")
    if not hist: return
    blocos = ""
    for h in reversed(hist[-20:]):
        au = h.get("audio") or {}
        pl = f'<audio controls preload="none" src="{e(au["url"])}" style="width:100%;max-width:520px;margin:6px 0 4px"></audio>' if au.get("url") else ""
        lis = "".join(f'<li><b><a href="{e(x["link"])}" target="_blank" rel="noopener">{e(x["titulo"])}</a></b><br>{e(x["fato"])}'
                      + (f' <i>Por que importa:</i> {e(x["importa"])}' if x.get("importa") else "")
                      + f' <small>({e(x["fonte"])})</small></li>' for x in h["itens"])
        blocos += (f'<section class="r30" id="{e(h["chave"])}"><h2>⚡ {e(h["titulo"])}</h2>'
                   + (f'<p style="margin:0 0 8px;font-weight:600">{e(h["abertura"])}</p>' if h.get("abertura") else "") + pl + f'<ol>{lis}</ol></section>')
    pagina("express/index.html", "Plantão Express", "As 5 notícias mais relevantes das últimas 12 horas, de manhã e à noite, em texto e áudio.",
           '<p class="lead">As 5 notícias mais relevantes das últimas 12 horas, às 8h e às 21h, em texto e na voz do podcast do Plantão. '
           'Seleção e texto feitos por inteligência artificial a partir das manchetes do Plantão Informa; cada link leva à matéria original.</p>' + blocos,
           [], hist[-1]["gerado_utc"], rodape="")

def main():
    try: analises()
    except Exception as ex: print("ERRO análises", ex)
    try: guias()
    except Exception as ex: print("ERRO guias", ex)
    try: links()
    except Exception as ex: print("ERRO links", ex)
    try: explica()
    except Exception as ex: print("ERRO explica", ex)
    for nome, f in (("estados.json", contas), ("futebol.json", futebol), ("agro.json", agro), ("mercado.json", mercado),
                    ("indicadores.json", indicadores)):
        d = ler(nome)
        if d:
            try: f(d)
            except Exception as ex: print("ERRO", nome, ex)
    urls = [SITE + limpa_url(p) for p in ["", "sobre.html", "privacidade.html"] + PAGINAS]
    hoje = datetime.now(BRT).strftime("%Y-%m-%d")
    xml = "".join(f"  <url><loc>{e(u)}</loc><lastmod>{hoje}</lastmod></url>\n" for u in urls)
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{xml}</urlset>\n')
    agora = datetime.now(BRT)
    recentes = [(u, t, dt) for u, t, dt in NOTICIAS_SM if (agora - (dt if dt.tzinfo else dt.replace(tzinfo=BRT))).total_seconds() < 48 * 3600]
    nx = "".join(f'  <url><loc>{e(u)}</loc><news:news><news:publication><news:name>Plantão Informa</news:name><news:language>pt</news:language>'
                 f'</news:publication><news:publication_date>{dt.isoformat()}</news:publication_date><news:title>{e(t)}</news:title></news:news></url>\n'
                 for u, t, dt in recentes)
    open(os.path.join(OUT, "news-sitemap.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n{nx}</urlset>\n')
    print(len(PAGINAS), "páginas geradas;", len(recentes), "no news-sitemap")

if __name__ == "__main__":
    main()
