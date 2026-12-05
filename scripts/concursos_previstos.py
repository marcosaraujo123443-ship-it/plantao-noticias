#!/usr/bin/env python3
"""Próximos concursos: as listas públicas de concursos autorizados e previstos do JC Concursos -> previstos.json.
Para cada concurso guarda nome, situação, a notícia mais recente (que indica a fase: pedido, autorização, banca,
edital iminente), escolaridade, salário e vagas quando informados. Atualiza no máximo uma vez a cada 6 horas.
    python3 scripts/concursos_previstos.py"""
import html, json, os, re, sys, time, urllib.request
from datetime import datetime, timezone

BASE = "https://jcconcursos.uol.com.br"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
UFS = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
FEDERAIS = re.compile(r"^(ABIN|AGU|ANA|ANAC|ANATEL|ANCINE|ANEEL|ANM|ANP|ANPD|ANS|ANTAQ|ANTT|ANVISA|BACEN|BANCO DO BRASIL|BB|BNDES|CAIXA|CGU|CNU|CVM|DPU|EBSERH|FUNAI|IBAMA|IBGE|ICMBIO|INCRA|INEP|INPI|INSS|IPEA|MPU|PF|PRF|RECEITA FEDERAL|SENADO|CÂMARA DOS DEPUTADOS|STF|STJ|STM|TCU|TSE|TST|CORREIOS|PETROBRAS|MARINHA|EXÉRCITO|AERONÁUTICA|POLÍCIA FEDERAL|MINISTÉRIO|CNJ|CNMP|AGÊNCIA|ENAP|FIOCRUZ|EMBRAPA|DNIT|CAPES|CNPQ|IFS?\b|UF[A-Z]{1,4}\b|UNIVERSIDADE FEDERAL|TRF|TRT|TRE|TJDFT)", re.I)

def txt(t): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t or ""))).strip()

def baixar(url):
    for t in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read().decode("utf-8", "ignore")
        except Exception:
            if t == 2: raise
            time.sleep(4)

def uf_de(nome):
    tokens = re.findall(r"\b[A-Z]{2}\b", nome)
    for t in reversed(tokens):
        if t in UFS: return t
    return "BR" if FEDERAIS.search(nome) else ""

def ler(h, situacao):
    out = []
    for b in h.split('<div class="row border-bottom py-3">')[1:]:
        a = re.search(r'<a href="(/concurso/[^"]+)"><h2[^>]*>(.*?)<span class="badge[^"]*">(.*?)</span>', b, re.S)
        if not a: continue
        n = re.search(r'<a href="(/noticia/[^"]+?-(\d+))" class="preview_concurso">(.*?)</a>', b, re.S)
        nome = txt(a.group(2)); badge = txt(a.group(3))
        bad = " ".join(txt(x) for x in re.findall(r'<span class="salario_vaga_badge[^"]*">(.*?)</span>', b, re.S))
        sal = re.search(r"Até\s*([\d.]+,\d{2})", bad); vag = re.search(r"([\d.]+)\s*vagas?", bad)
        esc = re.search(r'</h3><span class="">(.*?)</span>', b, re.S)
        out.append({"nome": nome, "situacao": badge or situacao, "uf": uf_de(nome),
                    "noticia": txt(n.group(3)) if n else "", "link": BASE + (n.group(1) if n else a.group(1)),
                    "id": int(n.group(2)) if n else 0, "nivel": txt(esc.group(1)) if esc else "",
                    "salario": float(sal.group(1).replace(".", "").replace(",", ".")) if sal else None,
                    "vagas": int(vag.group(1).replace(".", "")) if vag else None})
    paginas = [int(x) for x in re.findall(r'href="\?page=(\d+)"', h)]
    return out, max(paginas) if paginas else 1

def lista(tipo):
    url = f"{BASE}/concursos/{tipo}"
    itens, ult = ler(baixar(url), tipo)
    for p in range(2, min(ult, 12) + 1):
        time.sleep(1.5)
        mais, _ = ler(baixar(f"{url}?page={p}"), tipo); itens += mais
    return itens

def main():
    agora = datetime.now(timezone.utc)
    try:
        ant = json.load(open("previstos.json", encoding="utf-8"))
        idade = (agora - datetime.strptime(ant["atualizado_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)).total_seconds()
        if idade < 6 * 3600 and not os.environ.get("PREVISTOS_FORCAR"): print("Próximos concursos atualizados há menos de 6 horas."); return
    except Exception: pass
    todos, vistos = [], set()
    for tipo in ("autorizados", "previstos"):
        try:
            for c in lista(tipo):
                if c["link"] in vistos: continue
                vistos.add(c["link"]); todos.append(c)
        except Exception as ex: print(f"::warning::{tipo}: {ex!r}"[:200])
    if len(todos) < 20: sys.exit(f"Poucos concursos lidos ({len(todos)}); mantém o arquivo anterior.")
    todos.sort(key=lambda c: -c["id"])   # notícia mais recente primeiro (o id cresce com o tempo)
    json.dump({"atualizado_utc": agora.strftime("%Y-%m-%dT%H:%M:%SZ"), "fonte": "JC Concursos", "url": f"{BASE}/concursos/previstos",
               "total": len(todos), "concursos": todos}, open("previstos.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    print(len(todos), "próximos concursos;", Counter(c["situacao"] for c in todos).most_common(), "; sem UF:", sum(1 for c in todos if not c["uf"]))

if __name__ == "__main__":
    main()
