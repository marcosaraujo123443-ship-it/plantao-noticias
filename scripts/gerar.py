#!/usr/bin/env python3
"""Gera a página do Plantão Informa.
Uso: python3 gerar.py <dir-com-noticias.json> [caminho/mercado.json] [saida/index.html]
Com o 3º argumento, grava só o site nesse caminho (modo GitHub Actions)."""
import urllib.parse, json, os, sys, html
from datetime import datetime, timedelta, timezone
from pathlib import Path

d = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
merc_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/home/claude/plantao-noticias/mercado.json")
data = json.loads((d / "noticias.json").read_text(encoding="utf-8"))
mercado = json.loads(merc_path.read_text(encoding="utf-8")) if merc_path.exists() else {}
try: res = json.loads((d / "resumo.json").read_text(encoding="utf-8"))
except Exception: res = None
BRT = timezone(timedelta(hours=-3))
DIAS = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
MESES = ["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
SECOES = data.get("secoes", ["Política", "IA", "Futebol", "Agro", "Mercado"])
e = html.escape
# podcast "Resumo do Plantão" no Spotify (feed podcast.xml, gerado pelo podcast.py)
SPOTIFY = "https://open.spotify.com/show/5td62B4h3rU8rFQnyomgti"
INSTAGRAM = "https://www.instagram.com/plantao_informa_/"
_fb = (os.environ.get("FB_PAGE_ID") or "").strip()
FACEBOOK = f"https://www.facebook.com/{_fb}" if _fb else ""
TELEGRAM = "https://t.me/plantaodenoticias"
_IC = {"instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10Zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4ZM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4ZM12 2c-2.7 0-3 0-4.1.1-1 0-1.8.2-2.4.5-.7.3-1.3.6-1.8 1.2-.6.5-.9 1.1-1.2 1.8-.3.6-.4 1.4-.5 2.4C2 9 2 9.3 2 12s0 3 .1 4.1c0 1 .2 1.8.5 2.4.3.7.6 1.3 1.2 1.8.5.6 1.1.9 1.8 1.2.6.3 1.4.4 2.4.5 1.1.1 1.4.1 4.1.1s3 0 4.1-.1c1 0 1.8-.2 2.4-.5.7-.3 1.3-.6 1.8-1.2.6-.5.9-1.1 1.2-1.8.3-.6.4-1.4.5-2.4.1-1.1.1-1.4.1-4.1s0-3-.1-4.1c0-1-.2-1.8-.5-2.4-.3-.7-.6-1.3-1.2-1.8-.5-.6-1.1-.9-1.8-1.2-.6-.3-1.4-.4-2.4-.5C15 2 14.7 2 12 2Zm0 1.8c2.7 0 3 0 4 .1.9 0 1.5.2 1.8.3.5.2.8.4 1.1.7.4.4.6.7.8 1.2.1.3.3.9.3 1.8.1 1.1.1 1.4.1 4.1s0 3-.1 4c0 .9-.2 1.5-.3 1.8-.2.5-.4.8-.8 1.2-.3.3-.6.5-1.1.7-.3.1-.9.3-1.8.3-1.1.1-1.4.1-4 .1s-3 0-4.1-.1c-.9 0-1.5-.2-1.8-.3-.5-.2-.8-.4-1.2-.7-.3-.4-.5-.7-.7-1.2-.1-.3-.3-.9-.3-1.8-.1-1-.1-1.4-.1-4s0-3 .1-4.1c0-.9.2-1.5.3-1.8.2-.5.4-.8.7-1.2.4-.3.7-.5 1.2-.7.3-.1.9-.3 1.8-.3 1-.1 1.4-.1 4.1-.1Z"/></svg>',
       "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.5 2.9h-2.3v7A10 10 0 0 0 22 12Z"/></svg>',
       "spotify": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm4.6 14.4a.6.6 0 0 1-.9.2c-2.4-1.5-5.4-1.8-9-1a.6.6 0 1 1-.3-1.2c3.9-.9 7.2-.5 9.9 1.1.3.2.4.6.3.9Zm1.2-2.7a.8.8 0 0 1-1 .3c-2.7-1.7-6.9-2.2-10.2-1.2a.8.8 0 0 1-.5-1.5c3.7-1.1 8.3-.6 11.4 1.4.4.2.5.7.3 1Zm.1-2.8C14.6 9 9.2 8.8 6.1 9.8a.9.9 0 1 1-.6-1.8c3.6-1.1 9.5-.9 13.3 1.4a.9.9 0 0 1-.9 1.5Z"/></svg>'}
REDES = [(n, u, r) for n, u, r in (("Instagram", INSTAGRAM, "instagram"), ("Facebook", FACEBOOK, "facebook"), ("Spotify", SPOTIFY, "spotify")) if u]
REDES_TOPO = "".join(f'<a class="rede" href="{u}" target="_blank" rel="noopener" aria-label="Plantão Informa no {n}" title="{n}">{_IC[r]}</a>' for n, u, r in REDES)
REDES_ROD = " · ".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u, _ in REDES + [("Telegram", TELEGRAM, "")])
def slug(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(c if c.isalnum() else "-" for c in s).strip("-")
def parse(s): return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(BRT)

upd = parse(data["atualizado_utc"])
def rel(dt):
    h = int((upd - dt).total_seconds() // 3600)
    if h < 1: return "há menos de 1 h"
    if h < 24: return f"há {h} h"
    return f"{dt.day:02d}/{dt.month:02d}"

itens = sorted(data["itens"], key=lambda i: i["data"], reverse=True)
por_sec = {s: [i for i in itens if i["secao"] == s] for s in SECOES}
fontes = list(dict.fromkeys(i["fonte"] for i in itens))

def meta(i, sec=False):
    s = f'<span class="sec s-{slug(i["secao"])}">{e(i["secao"])}</span>' if sec else ""
    return (f'<div class="meta">{s}<span class="fonte">{e(i["fonte"])}</span>'
            f'<time datetime="{e(i["data"])}">{rel(parse(i["data"]))}</time>{tambem(i)}</div>')
def tambem(i):
    """Outros veículos que deram o mesmo assunto (agrupados pelo noticias.py)."""
    if not i.get("tambem"): return ""
    links = ", ".join(f'<a href="{e(t["link"])}" target="_blank" rel="noopener">{e(t["fonte"])}</a>' for t in i["tambem"][:3])
    return f'<span class="tb">também em {links}</span>'
def a(i, cls=""):
    return f'<a{cls} href="{e(i["link"])}" target="_blank" rel="noopener">{e(i["titulo"])}</a>'

def resumo(i): return f'<p>{e(i["resumo"])}</p>' if i.get("resumo") else ""

# Foto da notícia (a do próprio veículo, com link para a matéria). Passa pelo wsrv.nl, que redimensiona e entrega
# em WebP leve; se falhar, tenta o endereço original; se também falhar, a moldura some.
def foto(i, w, h, cls="th", eager=False):
    u = i.get("img")
    if not u: return ""
    q = urllib.parse.quote(u, safe="")
    src = f"https://wsrv.nl/?url={q}&w={w}&h={h}&fit=cover&a=attention&output=webp&q=72"
    src2 = f"https://wsrv.nl/?url={q}&w={w*2}&h={h*2}&fit=cover&a=attention&output=webp&q=62"
    lz = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<a class="{cls}" href="{e(i["link"])}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">'
            f'<img src="{e(src)}" srcset="{e(src)} 1x, {e(src2)} 2x" width="{w}" height="{h}" alt="" {lz} referrerpolicy="no-referrer" '
            f'data-o="{e(u)}" onerror="if(this.dataset.o){{this.srcset=\'\';this.src=this.dataset.o;this.dataset.o=\'\'}}else{{this.parentNode.remove()}}"></a>')

# Manchete: entre as 8 mais recentes, a primeira de editoria jornalística com foto e resumo (Concursos fica de fora:
# as fotos costumam ser peças de divulgação dos cursinhos); senão a mais recente
lead = next((i for i in itens[:8] if i.get("img") and i.get("resumo") and i["secao"] != "Concursos"), None) or \
       next((i for i in itens[:8] if i.get("img") and i["secao"] != "Concursos"), itens[0])
# Resumo do Plantão (escrito por IA no resumo.py); some se tiver mais de 14 horas
resumo_html = ""
if res and (upd - parse(res["gerado_utc"])).total_seconds() < 14 * 3600:
    hr = parse(res["gerado_utc"])
    pars = "".join(f'<p><a href="#{slug(x["secao"])}" data-tab="{slug(x["secao"])}" class="s-{slug(x["secao"])}">{e(x["secao"])}</a> {e(x["texto"])}</p>' for x in res["secoes"])
    resumo_html = (f'<section class="resumo" id="resumo" aria-label="Resumo do Plantão"><h2>Resumo do Plantão <time datetime="{e(res["gerado_utc"])}">{hr:%H}h{hr:%M}</time></h2>'
                   f'<p class="abre">{e(res["abertura"])}</p>{pars}'
                   '<p class="ia">Resumo escrito automaticamente por inteligência artificial a partir das notícias desta página. '
                   'Confira os detalhes nas matérias originais.</p>' + "{{COMPARTILHAR}}" + '</section>')
    # Compartilhar: texto pronto (formatação do WhatsApp) com o link do site no fim
    _txt = (f"*Resumo do Plantão* · {hr.day:02d}/{hr.month:02d}, {hr:%H}h{hr:%M}\n\n{res['abertura']}\n\n"
            + "\n\n".join(f"*{x['secao']}*: {x['texto']}" for x in res["secoes"])
            + "\n\nLeia mais em plantaoinforma.com.br\nhttps://plantaoinforma.com.br/")
    resumo_html = resumo_html.replace("{{COMPARTILHAR}}",
        '<div class="partilha" aria-label="Compartilhar o resumo">'
        f'<a class="zap" href="https://wa.me/?text={urllib.parse.quote(_txt)}" target="_blank" rel="noopener" data-zap>'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.3.8 3.2.7.5-.1 1.5-.6 1.7-1.2s.2-1.1.2-1.2-.2-.2-.4-.3Z"/></svg>'
        'Compartilhar no WhatsApp</a>'
        '<button type="button" data-copiar>Copiar resumo</button>'
        '<button type="button" data-partilhar hidden>Mais opções</button>'
        f'<script type="text/plain" id="resumo-txt">{e(_txt)}</script></div>')
    # Ouça o Plantão: narração do mesmo resumo (audio.py); só aparece se o áudio for deste resumo
    try: aud = json.loads((d / "audio.json").read_text(encoding="utf-8"))
    except Exception: aud = {}
    if aud.get("resumo") == res["gerado_utc"]:
        dur = aud.get("duracao") or 0
        dur_txt = f" · {dur // 60} min {dur % 60:02d} s" if dur else ""
        player = (f'<div class="ouca"><span class="ouca-t">&#9654; Ouça o Plantão<small>{dur_txt}</small></span>'
                  f'<audio controls preload="none" src="plantao.mp3?v={e(res["gerado_utc"].replace(":", ""))}" '
                  f'aria-label="Ouça o Resumo do Plantão das {hr:%H}h"></audio>'
                  '<small class="ouca-ia">Voz gerada por inteligência artificial</small>'
                  f'<a class="spot" href="{SPOTIFY}" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm4.6 14.4a.6.6 0 0 1-.9.2c-2.4-1.5-5.4-1.8-9-1a.6.6 0 1 1-.3-1.2c3.9-.9 7.2-.5 9.9 1.1.3.2.4.6.3.9Zm1.2-2.7a.8.8 0 0 1-1 .3c-2.7-1.7-6.9-2.2-10.2-1.2a.8.8 0 0 1-.5-1.5c3.7-1.1 8.3-.6 11.4 1.4.4.2.5.7.3 1Zm.1-2.8C14.6 9 9.2 8.8 6.1 9.8a.9.9 0 1 1-.6-1.8c3.6-1.1 9.5-.9 13.3 1.4a.9.9 0 0 1-.9 1.5Z"/></svg>Ouça no Spotify</a></div>')
        resumo_html = resumo_html.replace("</h2>", "</h2>" + player, 1)

# Plantão Express (express.py): as 5 notícias mais relevantes das últimas 12 h; some depois de 14 horas
express_html = ""
try: exq = json.loads((d / "express.json").read_text(encoding="utf-8"))
except Exception: exq = None
if exq and (datetime.now(timezone.utc) - datetime.strptime(exq["gerado_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)) < timedelta(hours=14):
    _ed = "da manhã" if exq["edicao"] == "manha" else "da noite"
    _au = exq.get("audio") or {}
    _dur = _au.get("duracao") or 0
    _pl = (f'<div class="ouca exp-a"><span class="ouca-t">&#9654; Ouça em {max(1, round(_dur / 60))} min</span>'
           f'<audio controls preload="none" src="express.mp3?v={e(exq["chave"])}" data-alt="{e(_au["url"])}" '
           f'onerror="if(this.dataset.alt){{this.src=this.dataset.alt;this.dataset.alt=\'\'}}" aria-label="Ouça o Plantão Express {_ed}"></audio>'
           '<small class="ouca-ia">Voz gerada por inteligência artificial</small></div>') if _au.get("url") else ""
    _lis = ""
    for k, x in enumerate(exq["itens"], 1):
        _tb = f' · também em {e(", ".join(x["tambem"]))}' if x.get("tambem") else ""
        _imp = f'<p class="imp"><b>Por que importa:</b> {e(x["importa"])}</p>' if x.get("importa") else ""
        _lis += (f'<li class="s-{slug(x["secao"])}"><span class="exp-n">{k}</span><div class="exp-t"><span class="sec">{e(x["secao"])}</span>'
                 f'<h3><a href="{e(x["link"])}" target="_blank" rel="noopener">{e(x["titulo"])}</a></h3><p>{e(x["fato"])}</p>{_imp}'
                 f'<small>Fonte: {e(x["fonte"])}{_tb}</small></div>{foto(x, 200, 200, "th th-x")}</li>')
    _hr = parse(exq["gerado_utc"])
    express_html = (f'<section class="exp" id="express" aria-label="Plantão Express"><header><span class="exp-tag">⚡ Plantão Express</span>'
                    f'<h2>As 5 notícias das últimas 12 horas <small>edição {_ed} · {_hr:%H}h{_hr:%M}</small></h2></header>'
                    + (f'<p class="exp-ab">{e(exq["abertura"])}</p>' if exq.get("abertura") else "") + _pl +
                    f'<ol class="exp-l">{_lis}</ol><p class="exp-rod"><a href="express/">Edições anteriores →</a> '
                    '<span>Seleção e texto feitos por inteligência artificial a partir das manchetes do Plantão; cada link leva à matéria original.</span></p></section>')

# O que acompanhar hoje (agenda.py): plenários, Copom e jogos do dia
agenda_html = ""
try: ag = json.loads((d / "agenda.json").read_text(encoding="utf-8"))
except Exception: ag = {}
if ag.get("data") == f"{upd:%Y-%m-%d}" and ag.get("itens"):
    def _estado(t):
        t = (t or "").lower()
        if "vivo" in t or "andamento" in t: return '<span class="ag-st viv">ao vivo</span>'
        if "encerr" in t or "realiz" in t: return '<span class="ag-st fim">encerrado</span>'
        return ""
    lis = []
    for it in ag["itens"][:9]:
        det = "".join(f"<li>{e(x)}</li>" for x in it.get("detalhe", [])[:3])
        link = it.get("link") or ""
        tit = e(it["titulo"])
        if link.startswith("http"): tit = f'<a href="{e(link)}" target="_blank" rel="noopener">{tit}</a>'
        elif link:
            aba = link[1:] if link.startswith("#") else "futebol"
            tit = f'<a href="#{aba}" data-tab="{aba}">{tit}</a>'
        lis.append(f'<li class="ag-{e(it["tipo"])}"><time>{e(it.get("hora") or "dia todo")}</time>'
                   f'<div><span class="ag-rot">{e(it["rotulo"])}</span>{_estado(it.get("estado"))}<b>{tit}</b>'
                   f'{f"<ul>{det}</ul>" if det else ""}</div></li>')
    extra = (f'<p class="ag-mais">Mais {ag["outros_jogos"]} jogo{"s" if ag["outros_jogos"] > 1 else ""} de outras ligas hoje: '
             '<a href="#futebol" data-tab="futebol">ver no Futebol</a>.</p>') if ag.get("outros_jogos") else ""
    agenda_html = (f'<section class="agenda" aria-label="O que acompanhar hoje"><h2>O que acompanhar hoje '
                   f'<small>{upd.day} de {MESES[upd.month-1]}</small></h2><ol>{"".join(lis)}</ol>{extra}'
                   '<p class="ag-fonte">Fontes: Câmara dos Deputados, Senado Federal, Banco Central, INMET e ESPN. Horários de Brasília.</p></section>')

lead_html = f'''<article class="lead{' com-foto' if lead.get('img') else ''}">
  {foto(lead, 800, 450, "th th-lead", True)}
  {meta(lead, True)}
  <h2>{a(lead)}</h2>
  {f'<p>{e(lead["resumo"])}</p>' if lead.get("resumo") else ""}
</article>'''
# Destaques: a mais recente de cada seção (exceto a da manchete)
dest = [por_sec[s][0] for s in SECOES if por_sec[s] and por_sec[s][0]["link"] != lead["link"]][:4]
dest_html = "".join(f'<article class="dest">{foto(i, 220, 220, "th th-q")}<div>{meta(i, True)}<h3>{a(i)}</h3></div></article>' for i in dest)

blocos = ""
for s in SECOES:
    usados = {lead["link"]} | {i["link"] for i in dest}
    lst = [i for i in por_sec[s] if i["link"] not in usados][:5]
    if not lst: continue
    extra = '<div class="mini-ind" data-mini></div>' if s == "Mercado" else ""
    li = "".join(f'<li>{foto(i, 640, 360, "th th-b") if k == 0 else ""}{meta(i)}<h4>{a(i)}</h4></li>' for k, i in enumerate(lst))
    blocos += f'''<section class="bloco s-{slug(s)}">
  <header><h2>{e(s)}</h2><a class="ver" href="#{slug(s)}" data-tab="{slug(s)}">Ver tudo →</a></header>
  {extra}<ol>{li}</ol>
</section>'''

def _data_br(iso):
    try: return f"{iso[8:10]}/{iso[5:7]}"
    except Exception: return ""
# Votações recentes no Congresso (congresso.py)
congresso_html = ""
try: cg = json.loads((d / "congresso.json").read_text(encoding="utf-8"))
except Exception: cg = {}
if cg.get("votacoes"):
    lis = []
    for v in cg["votacoes"][:8]:
        resv = v.get("resultado") or ""
        pl = (f'<span class="cg-pl"><b>Sim {v["sim"]}</b> × <b class="n">Não {v["nao"] or 0}</b></span>' if v.get("sim")
              else '<span class="cg-pl">Votação simbólica</span>' if v["casa"] == "Câmara" else "")
        res_html = ('<span class="cg-r' + (" rej" if resv == "Rejeitado" else "") + '">' + e(resv) + '</span>') if resv else ""
        lis.append(f'<li><span class="cg-t">{_data_br(v.get("data") or "")}<span class="cg-casa">{e(v["casa"])}</span>'
                   f'{res_html}</span>'
                   f'<a href="{e(v["link"])}" target="_blank" rel="noopener">{e(v["materia"])}{(" · " + e(v["tipo"])) if v.get("tipo") else ""}</a>'
                   f'<p>{e(v.get("ementa") or v.get("descricao") or "")}</p>{pl}</li>')
    congresso_html = ('<section class="quadro" data-cg><header><h3>Votações no Congresso</h3>'
                      '<p class="per">Últimos projetos votados no Plenário da Câmara e do Senado.</p></header>'
                      f'<ul class="cg-l">{"".join(lis)}</ul><p class="nota">Fontes: dados abertos da Câmara dos Deputados e do Senado Federal. '
                      'No Senado entram as votações nominais; o placar mostra os votos Sim e Não.</p></section>')
# Lançamentos de IA da semana (ia_lancamentos.py)
ia_html = ""
try: il = json.loads((d / "ia_lancamentos.json").read_text(encoding="utf-8"))
except Exception: il = {}
if il.get("itens"):
    lis = "".join(f'<li><b>{e(x["nome"])}</b>' + ('<span class="ial-e">' + e(x["empresa"]) + '</span>' if x.get("empresa") else "") +
                  f'<p>{e(x["resumo"])}</p><a href="{e(x["link"])}" target="_blank" rel="noopener">Ler no {e(x["fonte"])} →</a></li>'
                  for x in il["itens"])
    ia_html = ('<section class="quadro" data-ial><header><h3>Lançamentos da semana</h3>'
               '<p class="per">Novas ferramentas e modelos de IA que apareceram nas manchetes dos últimos 7 dias.</p></header>'
               f'<ol class="ial">{lis}</ol><p class="nota">Seleção feita automaticamente por inteligência artificial a partir das notícias desta aba.</p></section>')

def sk_txt(rotulo, larg="70%"):
    return f'<span class="sk" style="width:{larg}" aria-hidden="true"></span><span class="sr">{rotulo}</span>'
def sk_linhas(n, cols):
    return "".join("<tr>" + "".join(f'<td><span class="sk" style="width:{90 - (i * 13 + k * 7) % 40}%"></span></td>' for k in range(cols)) + "</tr>" for i in range(n))
SK_CARTOES = "".join('<span class="sk c" aria-hidden="true"></span>' for _ in range(4))
SK_LISTA = lambda n: "".join(f'<li aria-hidden="true" style="display:block"><span class="sk g" style="width:{75 - i * 9 % 30}%"></span><span class="sk" style="width:{50 + i * 13 % 40}%"></span></li>' for i in range(n))

# Agro: preço médio por estado (quadro fixo, montado a partir do agro.json)
agro_uf_html = ""
try: _ag = json.loads((d / "agro.json").read_text(encoding="utf-8")).get("estados") or {}
except Exception: _ag = {}
if _ag.get("linhas"):
    _ps = sorted([p for p in _ag["produtos"] if p["id"] in ("soja", "milho", "boi", "cafe")], key=lambda p: ["soja", "milho", "boi", "cafe"].index(p["id"]))
    _br = lambda v: f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    _linhas = "".join("<tr><td><b>" + e(l["uf"]) + "</b></td>" + "".join(
        (f'<td class="n">{_br(l[p["id"]]["media"])}<span class="un" title="média de {l[p["id"]]["pracas"]} praça(s)">({l[p["id"]]["pracas"]})</span></td>'
         if p["id"] in l else '<td class="n"><span class="un">–</span></td>') for p in _ps) + "</tr>"
        for l in sorted(_ag["linhas"], key=lambda l: l["uf"]) if sum(1 for p in _ps if p["id"] in l) >= 1)
    agro_uf_html = ('<section class="quadro" data-aguf><header><h3>Preço médio por estado</h3>'
                    '<p class="per">Média das praças de cada estado, preço pago ao produtor. Entre parênteses, o número de praças.</p></header>'
                    '<div class="tw"><table class="tab-m agm"><thead><tr><th>UF</th>' +
                    "".join(f'<th class="n">{e(p["nome"])}<span class="un">{e(p["un"])}</span></th>' for p in _ps) +
                    f'</tr></thead><tbody>{_linhas}</tbody></table></div>'
                    '<p class="nota">Fontes: Cepea/Esalq, IMEA, Scot Consultoria e cooperativas, reunidos pelo Notícias Agrícolas. Valores com atraso; apenas informativo.</p></section>')

# Análises do Plantão (matérias próprias, materias/*.md)
analises_html = ""
try:
    sys.path.insert(0, str(Path(__file__).parent)); from materias import ler_materias
    _mat = ler_materias()[:3]
except Exception: _mat = []
if _mat:
    _MS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    _it = "".join(f'<article class="anl-i"><span class="anl-r">{e(m["rotulo"])} · {m["dt"].day} {_MS[m["dt"].month - 1]}</span>'
                  f'<h3><a href="analises/{m["slug"]}">{e(m["titulo"])}</a></h3>'
                  + (f'<p>{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "") +
                  f'<span class="anl-m">{e(m["autor"])} · {m["minutos"]} min de leitura</span></article>' for m in _mat)
    analises_html = (f'<section class="anl-b" aria-label="Análises do Plantão"><header><h2>Análises do Plantão</h2>'
                     f'<a class="ver" href="analises/">Ver todas →</a></header><div class="anl-g">{_it}</div></section>')
# Explica Plantão (explicador.py): últimos guias de perguntas e respostas sobre leis, tributos e direitos
explica_html = ""
try: _exp = ler_materias("explica")[:4]
except Exception: _exp = []
if _exp:
    _MS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
    _it = "".join(f'<article class="anl-i"><span class="anl-r">{e(m.get("editoria", ""))} · {m["dt"].day} {_MS[m["dt"].month - 1]}</span>'
                  f'<h3><a href="explica/{m["slug"]}">{e(m["titulo"])}</a></h3>' + (f'<p>{e(m["subtitulo"])}</p>' if m.get("subtitulo") else "") +
                  f'<span class="anl-m">Perguntas e respostas · {m["minutos"]} min</span></article>' for m in _exp)
    explica_html = (f'<section class="anl-b exb" aria-label="Explica Plantão"><header><h2>Explica Plantão <small>leis, tributos e direitos em perguntas e respostas</small></h2>'
                      f'<a class="ver" href="explica/">Ver todos →</a></header><div class="anl-g">{_it}</div></section>')

# As 20 maiores economias (economias.py, Banco Mundial)
economias_html = ""
try: _ec = json.loads((d / "economias.json").read_text(encoding="utf-8")).get("paises") or []
except Exception: _ec = []
if _ec:
    def _us(v):
        if v is None: return "–"
        a = abs(v); s_ = "−" if v < 0 else ""
        t = f"{a / 1e12:.2f} tri".replace(".", ",") if a >= 1e12 else f"{a / 1e9:.0f} bi"
        return f"{s_}{t}"
    _lin = ""
    for i, p in enumerate(_ec, 1):
        sal = p.get("saldo"); cls = "up" if (sal or 0) > 0 else "down" if (sal or 0) < 0 else ""
        cr = p.get("cresc")
        _lin += (f'<tr{" class=\"ec-br\"" if p["iso"] == "BRA" else ""}><td class="n">{i}</td><td>{p.get("bandeira", "")} {e(p["nome"])}</td>'
                 f'<td class="n">{_us(p.get("pib"))}</td><td class="n {"up" if (cr or 0) > 0 else "down" if (cr or 0) < 0 else ""}">'
                 f'{"–" if cr is None else f"{cr:+.1f}%".replace(".", ",")}</td>'
                 f'<td class="n nm">{_us(p.get("exp"))}</td><td class="n nm">{_us(p.get("imp"))}</td><td class="n {cls}">{_us(sal)}</td></tr>')
    _ano = max(p["anos"].get("pib", "") for p in _ec)
    economias_html = ('<section class="quadro" aria-label="As 20 maiores economias do mundo"><header><h3>As 20 maiores economias do mundo</h3>'
                      f'<p class="per">PIB em dólares de {_ano}, crescimento real no ano e balança comercial de bens e serviços (exportações menos importações).</p></header>'
                      '<div class="tw"><table class="tab-m ec-t"><thead><tr><th class="n">#</th><th>País</th><th class="n">PIB (US$)</th><th class="n">Cresc.</th>'
                      '<th class="n nm">Export.</th><th class="n nm">Import.</th><th class="n">Saldo (US$)</th></tr></thead>'
                      f'<tbody>{_lin}</tbody></table></div><p class="nota" style="padding:8px 16px 16px">Fonte: Banco Mundial (World Development Indicators). '
                      'Alguns países ainda não publicaram o comércio exterior do último ano; nesses casos vale o ano anterior. Taiwan não entra nas estatísticas do Banco Mundial.</p></section>')

paginas = ""
for s in SECOES:
    li = "".join(f'<li class="{"cf" if i.get("img") else ""}"><div class="lt">{meta(i)}<h4>{a(i)}</h4>{resumo(i)}</div>{foto(i, 240, 160, "th th-l")}</li>' for i in por_sec[s])
    painel = ""
    if s == "Política":
        painel = '''<div class="painel contas" data-contas>''' + congresso_html + '''<div data-mapa-contas></div>
  <section class="quadro">
    <header><h3>Contas públicas</h3>
      <div class="filtros-uf">
        <label>Governo <select data-uf aria-label="Escolher o Brasil ou um estado"></select></label>
        <div class="seg" role="group" aria-label="Período"><button class="on" data-ep="atual" aria-pressed="true">Ano atual</button><button data-ep="anterior" aria-pressed="false">Ano passado</button></div>
      </div>
      <p class="per" data-per>''' + sk_txt("Carregando dados do Tesouro Nacional…", "55%") + '''</p></header>
    <div class="ind-grid" data-uc>''' + SK_CARTOES + '''</div>
    <div class="quadros">
      <div class="tw"><table class="tab-m"><thead><tr><th>Receitas</th><th class="n">Arrecadado</th><th class="n">% do previsto</th></tr></thead><tbody data-ur>''' + sk_linhas(4, 3) + '''</tbody></table></div>
      <div class="tw"><table class="tab-m"><thead><tr><th>Despesas por tipo</th><th class="n">Empenhado</th><th class="n">Pago</th></tr></thead><tbody data-ud>''' + sk_linhas(4, 3) + '''</tbody></table></div>
      <div class="tw"><table class="tab-m"><thead><tr><th>Para onde vai o dinheiro</th><th class="n">Liquidado</th><th class="n">% do total</th></tr></thead><tbody data-uf2>''' + sk_linhas(4, 3) + '''</tbody></table></div>
    </div>
    <a class="mais" data-ulink href="contas/">Ver todas as contas públicas →</a>
    <p class="nota">Fonte: Tesouro Nacional, SICONFI (Relatório Resumido da Execução Orçamentária, enviado pelos próprios estados a cada bimestre). Valores acumulados no ano, sem as operações intraorçamentárias.</p>
  </section>
  <section data-contas-mes></section>
  <section data-contas-bim></section>
</div>'''
    if s == "Agro":
        painel = '''<div class="painel" data-agro>
  <section class="quadro">
    <header><h3>Cotações do agro</h3>
      <div class="seg" role="group" aria-label="Tipo de cotação"><button class="on" data-ag="ind" aria-pressed="true">Indicadores</button><button data-ag="bol" aria-pressed="false">Bolsas</button><button data-ag="pra" aria-pressed="false">Por praça</button><button data-ag="ten" aria-pressed="false">Tendência</button></div>
      <label class="ag-pr" hidden>Produto <select data-agp aria-label="Escolher produto"></select></label>
      <p class="per" data-agt>''' + sk_txt("Carregando cotações…", "60%") + '''</p></header>
    <div class="tw" data-agb><table class="tab-m"><tbody>''' + sk_linhas(6, 3) + '''</tbody></table></div>
    <a class="mais" href="agro">Ver todas as cotações do agro →</a>
    <p class="nota" data-agn></p>
  </section>
''' + agro_uf_html + '''
  <div data-mapa-agro></div>
  <section class="quadro" data-agclima>
    <header><h3>Clima nas regiões produtoras</h3></header>
    <p class="agc-res" data-agcr>''' + sk_txt("Carregando a previsão…", "80%") + '''</p>
    <ul class="agc" data-agcl>''' + SK_LISTA(4) + '''</ul>
    <p class="nota">Previsão do INMET para os próximos dias nas cidades-polo. Risco de geada: mínima de 3 °C ou menos ou geada na previsão. <a href="#tempo" data-tab="tempo">Ver o mapa do tempo →</a></p>
  </section>
</div>'''
    if s == "Futebol":
        painel = '''<div class="painel" data-fut>
  <section class="quadro av" data-av aria-live="polite">
    <header><h3><i class="av-dot" aria-hidden="true"></i>Acontecendo agora</h3>
      <div class="seg av-seg" role="group" aria-label="Jogos de hoje"><button class="on" data-avs="in" aria-pressed="true">Ao vivo</button><button data-avs="pre" aria-pressed="false">Mais tarde</button><button data-avs="post" aria-pressed="false">Encerrados</button></div>
      <p class="per" data-avt>Carregando os jogos de hoje em todos os campeonatos…</p></header>
    <div class="av-g" data-avl></div>
    <p class="nota">Jogos de hoje em todos os campeonatos cobertos pela ESPN, atualizados a cada 30 segundos enquanto houver bola rolando. Toque em um jogo para abrir o lance a lance na ESPN.</p>
  </section>
  <div class="filtros-uf fut-sel"><label>Campeonato <select data-liga aria-label="Escolher campeonato"></select></label></div>
  <div class="fut-g2">
  <section class="quadro" data-jogos>
    <header><h3>Central de jogos</h3>
      <div class="rd-nav"><button data-rd="-1" aria-label="Rodada anterior">‹</button><b data-rdt>Rodada</b><button data-rd="1" aria-label="Próxima rodada">›</button></div></header>
    <div class="seg jg-st" role="group" aria-label="Filtrar jogos" data-fst><button class="on" data-st="todos" aria-pressed="true">Todos</button><button data-st="vivo" aria-pressed="false"><i class="pul"></i>Ao vivo</button><button data-st="prox" aria-pressed="false">Próximos</button><button data-st="fim" aria-pressed="false">Encerrados</button></div>
    <ul class="jg" data-jgl>''' + SK_LISTA(5) + '''</ul>
    <p class="nota">Toque em um jogo para abrir o Raio-X: lances, estatísticas, análise pré-jogo, confronto direto e escalações. Nos próximos jogos, os percentuais mostram o histórico recente dos dois times (mandante em casa e visitante fora).</p>
  </section>
  <div class="fut-col">
  <section class="quadro">
    <header><h3>Classificação</h3>
      <p class="per" data-ftemp>''' + sk_txt("Carregando a tabela…", "40%") + '''</p></header>
    <div class="seg fut-tv" role="group" aria-label="Tipo de tabela" data-ftv hidden><button class="on" data-tv="geral" aria-pressed="true">Geral</button><button data-tv="casa" aria-pressed="false">Mandante</button><button data-tv="fora" aria-pressed="false">Visitante</button></div>
    <div data-ftab><table class="tab-m"><tbody>''' + sk_linhas(8, 4) + '''</tbody></table></div>
    <a class="mais" data-flink href="tabelas/">Ver todas as tabelas →</a>
    <p class="nota" data-fnota></p>
  </section>
  <section class="quadro" data-lid>
    <header><h3>Artilharia e assistências</h3>
      <div class="seg" role="group" aria-label="Ranking"><button class="on" data-lk="gols" aria-pressed="true">Gols</button><button data-lk="assistencias" aria-pressed="false">Assistências</button></div></header>
    <ol class="lid" data-lidl>''' + SK_LISTA(4) + '''</ol>
  </section>
  </div>
  </div>
  <p class="nota fut-aviso">Conteúdo de caráter exclusivamente jornalístico e estatístico. Os percentuais (ambos marcam, mais de 1,5 e de 2,5 gols, jogos sem sofrer gol) descrevem o desempenho passado dos times, calculados pelo Plantão Informa a partir dos dados públicos da ESPN, e não são palpites nem incentivo a apostas.</p>
</div>'''
    if s == "Mercado":
        def grupo(gid, titulo, desc, corpo, cls="quadros"):
            return (f'  <section class="mk-g" id="mk-{gid}" aria-labelledby="mk-{gid}-t"><header class="mk-gh"><h2 id="mk-{gid}-t">{titulo}</h2><p>{desc}</p></header>\n'
                    f'  <div class="{cls}">\n{corpo}  </div></section>\n')
        painel = ('<div class="painel mk">\n'
          '  <nav class="mk-nav" aria-label="Seções do mercado"><button data-mkgo="hoje">Hoje</button><button data-mkgo="bolsa">Ações e FIIs</button>'
          '<button data-mkgo="empresas">Balanços</button><button data-mkgo="dinheiro">Seu dinheiro</button><button data-tab="indicadores">Indicadores →</button></nav>\n'
          + grupo("hoje", "Hoje no mercado", "Bolsa, moedas e juros agora", '    <div class="ind-grid" data-ind></div>\n    <section data-forex></section>\n', cls="mk-c")
          + grupo("bolsa", "Ações e fundos imobiliários", "O que mais subiu, caiu e as maiores da B3", '''    <section class="quadro" aria-label="Ações">
      <header><h3>Ações</h3>
        <div class="seg" role="group" aria-label="Filtrar ações">
          <button class="on" data-af="altas" aria-pressed="true">Maiores altas</button><button data-af="quedas" aria-pressed="false">Maiores quedas</button><button data-af="maiores" aria-pressed="false">Maiores empresas</button>
        </div></header>
      <div class="tw"><table class="tab-m"><thead data-ah></thead><tbody data-ab></tbody></table></div>
      <a class="mais" href="acoes">Ver todas as ações →</a>
    </section>
    <section class="quadro" aria-label="Fundos imobiliários">
      <header><h3>Fundos imobiliários</h3>
        <div class="seg" role="group" aria-label="Ordenar FIIs">
          <button class="on" data-ff="vm" aria-pressed="true">Valor de mercado</button><button data-ff="dy" aria-pressed="false">Maior DY</button><button data-ff="pvp" aria-pressed="false">Menor P/VP</button><button data-ff="altas" aria-pressed="false">Maiores altas</button><button data-ff="baixas" aria-pressed="false">Maiores baixas</button>
        </div></header>
      <div class="tw"><table class="tab-m"><thead><tr><th>Fundo</th><th class="seg-col">Segmento</th><th class="n">Cotação</th><th class="n">Dia</th><th class="n">DY 12m</th><th class="n">P/VP</th><th class="n">Valor merc.</th></tr></thead><tbody data-fb></tbody></table></div>
      <a class="mais" href="fiis">Ver todos os fundos imobiliários →</a>
    </section>
''')
          + grupo("empresas", "Balanços das empresas", "Resultados entregues à CVM, atualizados sozinhos", '    <section data-balancos></section>\n')
          + grupo("dinheiro", "Seu dinheiro", "Quanto rende cada aplicação com os juros de hoje", '''    <section class="quadro" aria-label="Calculadora de rendimento" data-calc>
      <header><h3>Quanto rende seu dinheiro?</h3>
        <div class="calc-in"><label>Valor <span class="calc-rs">R$<input type="number" inputmode="decimal" data-cv value="1000" min="1" step="100" aria-label="Valor aplicado em reais"></span></label>
          <label>Prazo <select data-cp aria-label="Prazo da aplicação"><option value="6">6 meses</option><option value="12" selected>1 ano</option><option value="24">2 anos</option><option value="36">3 anos</option></select></label></div>
        <p class="per" data-ct>''' + sk_txt("Carregando as taxas de hoje…", "55%") + '''</p></header>
      <div class="tw"><table class="tab-m"><thead><tr><th>Aplicação</th><th class="n">Rende (líquido)</th><th class="n">Você terá</th></tr></thead><tbody data-cb>''' + sk_linhas(4, 3) + '''</tbody></table></div>
      <p class="nota" data-cn></p>
    </section>
''')
          + '  <a class="mk-ix" href="#indicadores" data-tab="indicadores"><b>Indicadores da economia</b><span>Inflação, juros, emprego, Focus, indústria, varejo, Fed, BCE e as maiores economias do mundo, em uma aba só</span><i>Abrir →</i></a>\n'
          + '  <p class="nota" data-nota></p>\n</div>')
    if s == "IA" and ia_html:
        painel = f'<div class="painel">{ia_html}</div>'
    if s == "Concursos":
        painel = '''<div class="painel" data-conc>
  <section class="quadro">
    <header><h3>Inscrições abertas</h3>
      <div class="filtros-uf cc-f">
        <label>Onde <select data-cuf aria-label="Escolher a abrangência ou o estado"><option value="">Todo o Brasil</option></select></label>
        <label>Nível <select data-cnv aria-label="Escolher o nível de escolaridade"><option value="">Todos</option><option>Fundamental</option><option>Médio</option><option>Técnico</option><option>Superior</option></select></label>
      </div>
      <div class="seg" role="group" aria-label="Ordenar concursos"><button class="on" data-co="prazo" aria-pressed="true">Encerram antes</button><button data-co="salario" aria-pressed="false">Maior salário</button><button data-co="vagas" aria-pressed="false">Mais vagas</button></div>
      <p class="per" data-ct2>''' + sk_txt("Carregando os concursos…", "55%") + '''</p></header>
    <ul class="cc-l" data-cl>''' + SK_LISTA(5) + '''</ul>
    <button type="button" class="cc-mais" data-cmais hidden>Mostrar mais</button>
    <p class="nota">Fonte: PCI Concursos. Confira sempre o edital oficial antes de se inscrever; prazos podem ser prorrogados ou alterados.</p>
  </section>
  <section class="quadro" data-prev>
    <header><h3>Próximos concursos</h3>
      <div class="filtros-uf cc-f">
        <label>Onde <select data-puf aria-label="Escolher a abrangência ou o estado dos próximos concursos"><option value="">Todo o Brasil</option></select></label>
        <label>Fase <select data-pfa aria-label="Escolher a fase"><option value="">Todas</option><option value="edital">Edital próximo</option><option value="banca">Banca definida</option><option value="autorizado">Autorizado</option><option value="pedido">Em preparação</option></select></label>
      </div>
      <input type="search" class="pv-q" data-pq placeholder="Buscar órgão ou cargo (ex.: INSS, PM, tribunal)" aria-label="Buscar nos próximos concursos">
      <p class="per" data-pt>''' + sk_txt("Carregando os próximos concursos…", "55%") + '''</p></header>
    <ul class="cc-l pv-l" data-pl>''' + SK_LISTA(5) + '''</ul>
    <button type="button" class="cc-mais" data-pmais hidden>Mostrar mais</button>
    <p class="nota">Concursos autorizados ou previstos, ainda sem inscrições abertas, ordenados pela novidade mais recente. Fonte: JC Concursos. A fase é uma leitura da última notícia de cada concurso; datas e números só valem quando o edital sair.</p>
  </section>
</div>'''
    lista = f'<ol class="lista">{li or "<li><p>Sem notícias nesta atualização.</p></li>"}</ol>'
    if s == "Futebol":   # "Acontecendo agora" no topo; abaixo, notícias à esquerda e central de jogos/tabelas à direita
        i = painel.index('<section class="quadro av"'); j = painel.index("</section>", i) + len("</section>")
        corpo = painel[i:j] + f'<div class="dupla fut-d">{painel[:i] + painel[j:]}{lista}</div>'
    else:
        corpo = f'<div class="dupla">{painel}{lista}</div>' if s in ("Política", "Agro", "Mercado", "Concursos") or (s == "IA" and painel) else painel + lista
    paginas += f'''<section class="pagina" id="pg-{slug(s)}" data-pg="{slug(s)}" hidden>
  <div class="sec-t s-{slug(s)}"><h2>{e(s)}</h2><span>{len(por_sec[s])} notícias</span></div>
  {corpo}
</section>'''

# Indicadores: aba própria com o último dado de cada indicador (aba_indicadores.py)
import aba_indicadores
paginas += aba_indicadores.aba(d, economias_html)

# Tempo: previsão nas capitais e alertas do INMET (tempo.py); o mapa é SVG com os contornos de scripts/brasil_mapa.json
_mapa = json.loads((Path(__file__).parent / "brasil_mapa.json").read_text(encoding="utf-8"))
_ufs = "".join(f'<path class="tp-uf" data-uf="{u}" d="{dd}"/>' for u, dd in sorted(_mapa["ufs"].items()))
paginas += f'''<section class="pagina" id="pg-tempo" data-pg="tempo" hidden>
  <div class="sec-t s-tempo"><h2>Tempo</h2><span data-tpa>Previsão do INMET</span></div>
  <div class="painel tempo" data-tempo>
    <div class="seg tp-dias" role="group" aria-label="Escolher o dia" data-tpd></div>
    <div class="tp-grade">
      <section class="quadro tp-mapa"><header><h3>Mapa do Brasil</h3><div class="seg" role="group" aria-label="Tipo de mapa"><button class="on" data-tmo="calor" aria-pressed="true">🌡️ Calor</button><button data-tmo="chuva" aria-pressed="false">🌧️ Chuva</button></div><p class="per" data-tpm>{sk_txt("Carregando a previsão…", "70%")}</p></header>
        <svg viewBox="0 0 {_mapa["w"]} {_mapa["h"]}" role="img" aria-label="Mapa do Brasil com a temperatura máxima nas capitais e as áreas de alerta do INMET">
          <g class="tp-ufs">{_ufs}</g><g class="tp-mesos" data-tpmeso></g><g class="tp-bordas">{_ufs.replace('class="tp-uf"', 'class="tp-bd"')}</g><g data-tpal></g><g data-tpcap></g></svg>
        <ul class="tp-leg" data-tpleg></ul>
      </section>
      <section class="quadro tp-cid" data-tpc>
        <header><h3>Previsão por capital</h3><label class="tp-sel">Capital <select data-tps aria-label="Escolher a capital"></select></label></header>
        <div data-tpcb><div style="padding:16px">{SK_LISTA(3).replace("<li","<div").replace("</li>","</div>")}</div></div>
      </section>
    </div>
    <section class="quadro"><header><h3>Alertas meteorológicos</h3><p class="per" data-tpat></p></header><ul class="tp-al" data-tpl></ul></section>
    <section class="quadro"><header><h3>Capitais</h3></header><div class="tw"><table class="tab-m tp-tab"><thead><tr><th>Capital</th><th>Previsão</th><th class="n">Mín.</th><th class="n">Máx.</th></tr></thead><tbody data-tpt></tbody></table></div></section>
    <p class="nota">Fonte: Instituto Nacional de Meteorologia (INMET), previsões e avisos oficiais. Atualizado a cada 2 horas.</p>
  </div>
</section>'''

tabs = '<button class="tab on" data-tab="inicio" aria-pressed="true">Início</button>' + "".join(
    f'<button class="tab" data-tab="{slug(s)}" aria-pressed="false">{e(s)}</button>'
    + ('<button class="tab" data-tab="indicadores" aria-pressed="false">Indicadores</button>' if s == "Mercado" else "") for s in SECOES) + \
    '<button class="tab" data-tab="tempo" aria-pressed="false">Tempo</button>'
fontes_txt = ", ".join(e(f) for f in fontes)
_hs = [f"{h}h" for h in (1, 5, 9, 13, 17, 21)]
horarios = ", ".join(_hs[:-1]) + " e " + _hs[-1]
merc_json = json.dumps(mercado, ensure_ascii=False).replace("</", "<\\/")

tpl = (Path(__file__).parent / "modelo.html").read_text(encoding="utf-8")
out = tpl
for k, v in {"DATA": f"{DIAS[upd.weekday()]}, {upd.day} de {MESES[upd.month-1]} de {upd.year}",
             "HORA": f"{upd:%H:%M}", "REDES_TOPO": REDES_TOPO, "REDES_ROD": REDES_ROD, "UPD_ISO": data["atualizado_utc"], "LEAD": lead_html, "RESUMO": resumo_html, "AGENDA": agenda_html, "DESTAQUES": dest_html, "ANALISES": analises_html, "EXPLICA": explica_html, "BLOCOS": blocos,
             "PAGINAS": paginas, "TABS": tabs, "HORARIOS": horarios, "FONTES": fontes_txt,
             "TOTAL": str(len(itens)), "NFONTES": str(len(fontes)), "MERCADO": merc_json,
             "FONTES_OPT": "".join(f'<option value="{e(f)}">{e(f)}</option>' for f in sorted(fontes, key=str.lower))}.items():
    out = out.replace("{{" + k + "}}", v)
saida_site = Path(sys.argv[3]) if len(sys.argv) > 3 else None
if not saida_site:
    (d / "noticias.html").write_text(out, encoding="utf-8")
    site = d / "site"; site.mkdir(exist_ok=True)
    saida_site = site / "index.html"
SITE = os.environ.get("SITE_URL") or "https://plantaoinforma.com.br/"
_host = urllib.parse.urlsplit(SITE).hostname or ""
# Visitantes do github.io, do .com, do www e do pages.dev vão para o endereço oficial
redir = ("<script>(function(h){if(h!==" + json.dumps(_host) + "&&!/^(localhost|127\\.|\\[|$)/.test(h))location.replace("
         + json.dumps(SITE) + "+location.hash)})(location.hostname)</script>\n" if "github.io" not in SITE else "")
saida_site.write_text(
    '<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="description" content="Política, IA, futebol, agro e mercado: manchetes de fontes confiáveis, atualizadas de hora em hora, com cotações, contas públicas e tabelas.">\n'
    '<link rel="icon" href="/favicon.ico" sizes="any">\n'
    '<link rel="icon" href="/favicon.png" type="image/png">\n'
    '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
    '<link rel="manifest" href="/site.webmanifest">\n'
    '<meta name="theme-color" content="#0b1f3a">\n'
    '<script>try{var t=localStorage.getItem(\'plantao-tema\');if(t)document.documentElement.setAttribute(\'data-theme\',t===\'escuro\'?\'dark\':\'light\')}catch(e){}</script>\n'
    f'<link rel="canonical" href="{SITE}">\n' + redir +
    f'<meta name="atualizado" content="{e(data["atualizado_utc"])}">\n' +
    (f'<meta property="og:image" content="{SITE}og.png?v={upd:%Y%m%d%H}">\n<meta property="og:image:width" content="1200">\n'
     '<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">\n'
     if (d / "og.png").exists() else f'<meta property="og:image" content="{SITE}logo.jpg">\n<meta name="twitter:card" content="summary">\n') +
    f'<meta property="og:url" content="{SITE}">\n'
    '<meta property="og:type" content="website">\n<meta property="og:site_name" content="Plantão Informa">\n'
    '<script type="application/ld+json">' + json.dumps([
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Plantão Informa", "url": SITE, "inLanguage": "pt-BR",
         "potentialAction": {"@type": "SearchAction", "target": {"@type": "EntryPoint", "urlTemplate": SITE + "?q={search_term_string}"},
                             "query-input": "required name=search_term_string"}},
        {"@context": "https://schema.org", "@type": "Organization", "name": "Plantão Informa", "url": SITE, "logo": SITE + "logo.jpg",
         "sameAs": [u for _, u, _ in REDES] + [TELEGRAM]}],
        ensure_ascii=False) + '</script>\n' +
    '<meta property="og:title" content="Plantão Informa">\n'
    '<meta property="og:description" content="Manchetes de fontes confiáveis, atualizadas de hora em hora.">\n'
    '</head>\n<body>\n' + out + '\n</body>\n</html>\n', encoding="utf-8")
print("ok", len(itens), "itens", {s: len(v) for s, v in por_sec.items()}, "mercado:", bool(mercado))
