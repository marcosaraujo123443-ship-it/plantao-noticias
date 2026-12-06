#!/usr/bin/env python3
"""Story de chamada para o conteúdo próprio do site (Explica Plantão e Análises): título, os pontos do
"Em 30 segundos" e o convite para ler no site pelo link na bio (que aponta para plantaoinforma.com.br/links).
    python3 scripts/instagram_chamada.py [pasta_saida]   (gera o story do conteúdo mais recente, para conferir)"""
import os, sys
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import instagram_cards as c
from materias import ler_materias

BRT = timezone(timedelta(hours=-3))
W, H = 1080, 1920
SITE = "https://plantaoinforma.com.br/"

def conteudos(dias=3):
    """Matérias próprias recentes, da mais nova para a mais antiga, com o endereço no site."""
    out = []
    for pasta, base, rot in (("explica", "explica/", "EXPLICA PLANTÃO"), ("materias", "analises/", "ANÁLISE DO PLANTÃO")):
        for m in ler_materias(pasta):
            out.append({**m, "url": SITE + base + m["slug"], "rot": rot, "chave": f"{pasta}/{m['slug']}"})
    limite = datetime.now(BRT) - timedelta(days=dias)
    return sorted((m for m in out if m["dt"] >= limite), key=lambda m: m["dt"], reverse=True)

def story(m):
    img = Image.new("RGB", (W, H), c.FAIXA)
    d = ImageDraw.Draw(img)
    # cabeçalho
    d.text((c.M, 120), "PLANTÃO INFORMA", font=c.fonte("bold", 34), fill="#ffffff")
    f = c.fonte("bold", 30); tw = d.textlength(m["rot"], font=f)
    d.rounded_rectangle([c.M, 190, c.M + tw + 44, 246], radius=28, fill=c.MARCA)
    d.text((c.M + 22, 201), m["rot"], font=f, fill="#ffffff")
    # cartão branco com título e pontos
    x0, x1, y = c.M - 12, W - c.M + 12, 300
    cart = Image.new("RGB", (x1 - x0, 1240), c.CARTAO); dc = ImageDraw.Draw(cart)
    yy = 50
    yy += c.bloco(dc, (48, yy), m["titulo"], "serif", 66, c.TINTA, x1 - x0 - 96, 420, 1.12, 44) + 34
    pontos = m.get("tldr") or ([m["subtitulo"]] if m.get("subtitulo") else [])
    if pontos:
        dc.text((48, yy), "EM 30 SEGUNDOS", font=c.fonte("bold", 26), fill=c.MARCA); yy += 52
        for p in pontos[:4]:
            if yy > 1080: break
            dc.rounded_rectangle([48, yy + 14, 64, yy + 30], radius=4, fill=c.MARCA)
            yy += c.bloco(dc, (88, yy), p, "reg", 34, c.TINTA2, x1 - x0 - 140, 1180 - yy, 1.3, 24) + 22
    cart = cart.crop((0, 0, cart.width, min(cart.height, yy + 40)))
    y = max(300, 300 + (1560 - 300 - cart.height) // 2)        # centraliza o cartão entre o cabeçalho e a chamada
    mask = Image.new("L", cart.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, cart.width - 1, cart.height - 1], radius=36, fill=255)
    img.paste(cart, (x0, y), mask)
    # chamada
    f = c.fonte("bold", 50); t = "Leia completo no site"
    d.rounded_rectangle([c.M, 1600, W - c.M, 1720], radius=60, fill=c.MARCA)
    d.text(((W - d.textlength(t, font=f)) / 2, 1630), t, font=f, fill="#ffffff")
    f = c.fonte("semi", 34); t = "Link na bio  ·  plantaoinforma.com.br"
    d.text(((W - d.textlength(t, font=f)) / 2, 1760), t, font=f, fill="#ffffff")
    return img

def proxima(reg):
    """Conteúdo mais recente que ainda não teve story (o registro guarda as chaves já divulgadas)."""
    feitos = set(reg.get("chamadas_feitas", [])) | {reg.get("story_chamada")}
    for m in conteudos():
        if m["chave"] not in feitos: return m
    return None

if __name__ == "__main__":
    saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(c.RAIZ, "instagram")
    lst = conteudos(dias=30)
    if not lst: sys.exit("Nenhum conteúdo próprio recente.")
    print(c.salvar(story(lst[0]), saida, "chamada-story.png"), lst[0]["chave"])
