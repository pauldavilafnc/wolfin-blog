#!/usr/bin/env python3
"""Wolfin Insights — gerador do site estático.

Lê os artigos em content/artigos/*.md (Markdown com cabeçalho YAML),
valida os dados e gera o site completo na pasta _site/.

Uso:
    python build.py                 # gera o site
    python build.py --verificar     # só valida os artigos (não gera nada)

Variáveis opcionais (para testes):
    WB_BASE=""                       # troca o caminho base (ex.: servidor local)
    WB_AGORA="2026-12-02T10:00"      # simula outro "agora" (testar agendamento)
    WB_CONTEUDO / WB_SAIDA           # outras pastas de entrada e saída (usado nos testes)
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import os
import re
import shutil
import sys
import unicodedata
from datetime import date, datetime
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

RAIZ = Path(__file__).resolve().parent
CONTEUDO = Path(os.environ.get("WB_CONTEUDO", RAIZ / "content"))
SAIDA = Path(os.environ.get("WB_SAIDA", RAIZ / "_site"))
ESTATICO = RAIZ / "static"
MODELOS = RAIZ / "templates"

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

CAMPOS_OBRIGATORIOS = ["titulo", "data", "categoria", "resumo"]

CAIXAS = {
    "EVIDENCIA": ("evidencia", "O que a ciência mostra"),
    "DADOS": ("dados", "Dados oficiais"),
    "OPINIAO": ("opiniao", "Opinião"),
    "HIPOTESE": ("hipotese", "Hipótese ainda em debate"),
    "DICA": ("dica", "Na prática"),
    "ATENCAO": ("atencao", "Atenção"),
}

ICONES = {
    "carteira": '<path d="M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0 0 4h14a2 2 0 0 1 2 2v3"/><path d="M3 5v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-3"/><path d="M21 12h-4a2 2 0 0 0 0 4h4v-4z"/>',
    "mente": '<path d="M9.5 3A3.5 3.5 0 0 0 6 6.5v.2A3 3 0 0 0 4 9.5a3 3 0 0 0 .8 2A3.5 3.5 0 0 0 6.5 18 3 3 0 0 0 12 19.5V5a2 2 0 0 0-2.5-2z"/><path d="M14.5 3A3.5 3.5 0 0 1 18 6.5v.2a3 3 0 0 1 2 2.8 3 3 0 0 1-.8 2 3.5 3.5 0 0 1-1.7 6.5A3 3 0 0 1 12 19.5"/>',
    "neuro": '<circle cx="12" cy="12" r="2.5"/><circle cx="5" cy="5" r="1.6"/><circle cx="19" cy="5" r="1.6"/><circle cx="5" cy="19" r="1.6"/><circle cx="19" cy="19" r="1.6"/><path d="M6.2 6.2l4 4M17.8 6.2l-4 4M6.2 17.8l4-4M17.8 17.8l-4-4"/>',
    "brasil": '<path d="M3 21h18"/><path d="M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/><path d="M9 11h.01M15 11h.01"/>',
    "mundo": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "guia": '<path d="M9 11l2 2 4-4"/><rect x="4" y="3" width="16" height="18" rx="3"/><path d="M8 17h8"/>',
    "busca": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h10"/>',
    "fechar": '<path d="M6 6l12 12M18 6L6 18"/>',
    "relogio": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "calendario": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "seta": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "voltar": '<path d="M19 12H5M11 18l-6-6 6-6"/>',
    "rss": '<path d="M5 11a8 8 0 0 1 8 8M5 5a14 14 0 0 1 14 14"/><circle cx="6" cy="18" r="1.4"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "compartilhar": '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    "whatsapp": '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1.2-1.4-1.9-.9-.9.9a4 4 0 0 1-2.5-2.5l.9-.9-.9-1.9z"/>',
    "livro": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19a2 2 0 0 1 2-2h13v4H6a2 2 0 0 1-2-2z"/>',
    "escudo": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "app": '<rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M11 18.5h2"/>',
    "lista": '<path d="M9 6h11M9 12h11M9 18h11M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
    "ia": '<rect x="5" y="7" width="14" height="12" rx="3"/><path d="M12 3v4M9 12h.01M15 12h.01M9.5 15.5h5"/>',
}


def icone(nome: str, classe: str = "ico") -> str:
    return Markup(f'<svg class="{classe}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONES.get(nome, "")}</svg>')


class ErroConteudo(Exception):
    pass


def slugificar(texto: str) -> str:
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t or "artigo"


def carregar_config() -> dict:
    cfg = yaml.safe_load((RAIZ / "site.yml").read_text(encoding="utf-8"))
    if "WB_BASE" in os.environ:
        cfg["base"] = os.environ["WB_BASE"]
    cfg["base"] = (cfg.get("base") or "").rstrip("/")
    cfg["url"] = cfg["url"].rstrip("/")
    cfg["url_completa"] = cfg["url"] + cfg["base"]
    cfg["tz"] = ZoneInfo(cfg.get("fuso", "America/Sao_Paulo"))
    cfg["cat_por_slug"] = {c["slug"]: c for c in cfg["categorias"]}
    return cfg


def para_datahora(valor, tz: ZoneInfo, campo: str, arquivo: str) -> datetime:
    """Aceita data (2026-12-02), data e hora (2026-12-02T09:00) com ou sem fuso."""
    if isinstance(valor, datetime):
        d = valor
    elif isinstance(valor, date):
        d = datetime(valor.year, valor.month, valor.day, 0, 0)
    elif isinstance(valor, str) and valor.strip():
        s = valor.strip().replace("Z", "+00:00").replace(" ", "T", 1)
        try:
            d = datetime.fromisoformat(s)
        except ValueError:
            raise ErroConteudo(f"{arquivo}: campo '{campo}' com data inválida: {valor!r}")
    else:
        raise ErroConteudo(f"{arquivo}: campo '{campo}' vazio ou inválido")
    if d.tzinfo is None:
        d = d.replace(tzinfo=tz)
    return d.astimezone(tz)


def data_extenso(d: datetime) -> str:
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def separar_frontmatter(texto: str, arquivo: str):
    texto = texto.lstrip("﻿")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)(.*)$", texto, re.S)
    if not m:
        raise ErroConteudo(f"{arquivo}: cabeçalho (---) não encontrado no início do arquivo")
    try:
        dados = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        raise ErroConteudo(f"{arquivo}: erro no cabeçalho YAML: {e}")
    if not isinstance(dados, dict):
        raise ErroConteudo(f"{arquivo}: cabeçalho inválido")
    return dados, m.group(2)


# ---------------------------------------------------------------- Markdown

def _slug_titulo(valor, separador):
    return slugificar(valor)


def novo_markdown():
    return markdown.Markdown(
        extensions=["extra", "sane_lists", "toc"],
        extension_configs={"toc": {"slugify": _slug_titulo, "toc_depth": "2-3"}},
        output_format="html",
    )


RE_INICIO_CAIXA = re.compile(r"^>\s?\[!([A-Za-zÇçÃãÕõÉéÊêÍíÓóÚú]+)\][ \t]*(.*)$")


def _chave_caixa(bruta: str) -> str:
    return unicodedata.normalize("NFKD", bruta).encode("ascii", "ignore").decode().upper()


def converter_markdown(texto_md: str):
    """Converte Markdown em HTML, transformando "> [!EVIDENCIA] Título" em caixas destacadas.

    Cada caixa termina na primeira linha em branco (ou no início de outra caixa).
    Retorna (html, toc_tokens).
    """
    linhas = texto_md.replace("\r\n", "\n").split("\n")
    saida, caixas = [], []
    i = 0
    while i < len(linhas):
        m = RE_INICIO_CAIXA.match(linhas[i])
        if m and _chave_caixa(m.group(1)) in CAIXAS:
            classe, rotulo = CAIXAS[_chave_caixa(m.group(1))]
            titulo = m.group(2).strip()
            miolo = []
            i += 1
            while i < len(linhas) and linhas[i].startswith(">") and not RE_INICIO_CAIXA.match(linhas[i]):
                miolo.append(re.sub(r"^>\s?", "", linhas[i]))
                i += 1
            interno = markdown.markdown("\n".join(miolo), extensions=["extra", "sane_lists"])
            caixas.append(
                f'<aside class="caixa caixa-{classe}" role="note"><p class="caixa-titulo">'
                f'<span class="caixa-selo">{html.escape(rotulo)}</span>'
                + (f"<strong>{html.escape(titulo)}</strong>" if titulo else "")
                + f"</p>{interno}</aside>")
            saida += ["", f"WBCAIXA{len(caixas) - 1}FIM", ""]
            continue
        saida.append(linhas[i])
        i += 1
    md = novo_markdown()
    corpo = md.convert("\n".join(saida))
    for n, h in enumerate(caixas):
        corpo = corpo.replace(f"<p>WBCAIXA{n}FIM</p>", h)
    return corpo, getattr(md, "toc_tokens", [])


def ajustar_html(corpo: str, base: str) -> str:
    # caminhos absolutos internos (/img/...) recebem o caminho base do site
    corpo = re.sub(r'(src|href)="/(?!/)', lambda m: f'{m.group(1)}="{base}/', corpo)
    corpo = re.sub(r"<img (?![^>]*loading=)", '<img loading="lazy" decoding="async" ', corpo)
    corpo = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener noreferrer"', corpo)
    corpo = corpo.replace("<table>", '<div class="tabela"><table>').replace("</table>", "</table></div>")
    return corpo


def texto_puro(corpo_html: str) -> str:
    t = re.sub(r"<[^>]+>", " ", corpo_html)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


# ---------------------------------------------------------------- Conteúdo

def ler_artigos(cfg: dict, agora: datetime):
    pasta = CONTEUDO / "artigos"
    publicados, ocultos, erros, avisos = [], [], [], []
    slugs = set()
    for arq in sorted(pasta.glob("*.md")):
        nome = f"content/artigos/{arq.name}"
        try:
            dados, corpo_md = separar_frontmatter(arq.read_text(encoding="utf-8"), nome)
            faltando = [c for c in CAMPOS_OBRIGATORIOS if not dados.get(c)]
            if faltando:
                raise ErroConteudo(f"{nome}: faltam os campos: {', '.join(faltando)}")
            if dados["categoria"] not in cfg["cat_por_slug"]:
                raise ErroConteudo(f"{nome}: categoria '{dados['categoria']}' não existe em site.yml")
            tipo = dados.get("tipo") or "pratica"
            if tipo not in cfg["tipos"]:
                raise ErroConteudo(f"{nome}: tipo '{tipo}' inválido (use: {', '.join(cfg['tipos'])})")
            refs = dados.get("referencias") or []
            if not isinstance(refs, list):
                raise ErroConteudo(f"{nome}: 'referencias' precisa ser uma lista")
            refs_ok = []
            for i, r in enumerate(refs, 1):
                if not isinstance(r, dict) or not r.get("titulo"):
                    raise ErroConteudo(f"{nome}: referência {i} sem título")
                url = (r.get("url") or "").strip()
                if url and not re.match(r"^https?://", url):
                    raise ErroConteudo(f"{nome}: referência {i} com link inválido (precisa começar com https://)")
                refs_ok.append({k: (str(v).strip() if v is not None else "") for k, v in r.items()})
            rascunho = bool(dados.get("rascunho", False))
            if tipo in ("ciencia", "dados") and not refs_ok and not rascunho:
                raise ErroConteudo(f"{nome}: artigos do tipo '{tipo}' precisam de pelo menos uma referência")
            data = para_datahora(dados["data"], cfg["tz"], "data", nome)
            atualizado = None
            if dados.get("atualizado_em"):
                atualizado = para_datahora(dados["atualizado_em"], cfg["tz"], "atualizado_em", nome)
            slug = slugificar(dados.get("slug") or arq.stem)
            if slug in slugs:
                raise ErroConteudo(f"{nome}: endereço repetido ('{slug}')")
            slugs.add(slug)

            corpo, tokens = converter_markdown(corpo_md)
            corpo = ajustar_html(corpo, cfg["base"])
            toc = [{"id": t["id"], "nome": html.unescape(t["name"]), "sub": [
                {"id": s["id"], "nome": html.unescape(s["name"])} for s in t.get("children", [])]}
                for t in tokens]
            puro = texto_puro(corpo)
            palavras = len(puro.split())
            capa = (dados.get("capa") or "").strip()
            if not dados.get("capa_alt") and capa:
                avisos.append(f"{nome}: a capa não tem descrição (capa_alt) — importante para acessibilidade")
            tags = dados.get("tags") or []
            if isinstance(tags, str):
                tags = [t.strip() for t in tags.split(",") if t.strip()]
            art = {
                "arquivo": nome,
                "slug": slug,
                "titulo": str(dados["titulo"]).strip(),
                "resumo": str(dados["resumo"]).strip(),
                "categoria": cfg["cat_por_slug"][dados["categoria"]],
                "tipo_slug": tipo,
                "tipo": cfg["tipos"][tipo],
                "autor": str(dados.get("autor") or cfg["autor_padrao"]).strip(),
                "data": data,
                "data_txt": data_extenso(data),
                "atualizado": atualizado,
                "atualizado_txt": data_extenso(atualizado) if atualizado else "",
                "capa": capa,
                "capa_padrao": not capa,
                "capa_alt": str(dados.get("capa_alt") or "").strip(),
                "destaque": bool(dados.get("destaque", False)),
                "rascunho": rascunho,
                "assistido_por_ia": bool(dados.get("assistido_por_ia", False)),
                "tags": [str(t) for t in tags],
                "referencias": refs_ok,
                "corpo": corpo,
                "texto": puro,
                "toc": toc,
                "palavras": palavras,
                "leitura": max(1, math.ceil(palavras / 200)),
                "url": f"{cfg['base']}/artigos/{slug}/",
            }
            if rascunho:
                ocultos.append((art, "rascunho"))
            elif data > agora:
                ocultos.append((art, f"agendado para {data.strftime('%d/%m/%Y %H:%M')}"))
            else:
                publicados.append(art)
        except ErroConteudo as e:
            erros.append(str(e))
    publicados.sort(key=lambda a: a["data"], reverse=True)
    return publicados, ocultos, erros, avisos


def ler_pagina(nome: str, cfg: dict):
    arq = CONTEUDO / "paginas" / f"{nome}.md"
    dados, corpo_md = separar_frontmatter(arq.read_text(encoding="utf-8"), f"content/paginas/{nome}.md")
    corpo = ajustar_html(converter_markdown(corpo_md)[0], cfg["base"])
    return {"titulo": dados.get("titulo", nome.title()), "resumo": dados.get("resumo", ""), "corpo": corpo}


# ---------------------------------------------------------------- Saída

def escrever(caminho: str, conteudo: str):
    destino = SAIDA / caminho
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(conteudo, encoding="utf-8")


def versao_arquivo(rel: str) -> str:
    p = ESTATICO / rel
    return hashlib.sha1(p.read_bytes()).hexdigest()[:8] if p.exists() else "0"


def imagem_url(art: dict, cfg: dict, absoluta=False) -> str:
    if art["capa"]:
        caminho = art["capa"] if re.match(r"^https?://", art["capa"]) else cfg["base"] + "/" + art["capa"].lstrip("/")
    else:
        caminho = f"{cfg['base']}/assets/img/capas/{art['categoria']['slug']}.webp"
    if absoluta and not caminho.startswith("http"):
        return cfg["url"] + caminho
    return caminho


def gerar(cfg: dict, agora: datetime, publicados, ocultos):
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    shutil.copytree(ESTATICO, SAIDA)

    env = Environment(loader=FileSystemLoader(MODELOS), autoescape=select_autoescape(["html", "xml"]),
                      trim_blocks=True, lstrip_blocks=True)
    env.globals.update(
        site=cfg, icone=icone, ano=agora.year,
        v_css=versao_arquivo("assets/css/site.css"), v_js=versao_arquivo("assets/js/site.js"),
        imagem=lambda a, absoluta=False: imagem_url(a, cfg, absoluta),
    )
    env.filters["json"] = lambda v: json.dumps(v, ensure_ascii=False)

    def render(modelo, destino, **ctx):
        escrever(destino, env.get_template(modelo).render(**ctx))

    contagem = {c["slug"]: 0 for c in cfg["categorias"]}
    for a in publicados:
        contagem[a["categoria"]["slug"]] += 1

    destaques = [a for a in publicados if a["destaque"]][:3]
    if not destaques:
        destaques = publicados[:1]
    ids_dest = {a["slug"] for a in destaques}
    recentes = [a for a in publicados if a["slug"] not in ids_dest]

    render("inicio.html", "index.html", pagina="inicio", destaques=destaques, recentes=recentes,
           todos=publicados, contagem=contagem, canonico=f"{cfg['url_completa']}/")

    for c in cfg["categorias"]:
        lista = [a for a in publicados if a["categoria"]["slug"] == c["slug"]]
        render("categoria.html", f"categoria/{c['slug']}/index.html", pagina="categoria", cat=c,
               artigos=lista, contagem=contagem, canonico=f"{cfg['url_completa']}/categoria/{c['slug']}/")

    for a in publicados:
        mesma = [x for x in publicados if x["categoria"] is a["categoria"] and x is not a]
        outros = [x for x in publicados if x["categoria"] is not a["categoria"]]
        relacionados = (mesma + outros)[:3]
        ld = {
            "@context": "https://schema.org", "@type": "Article",
            "headline": a["titulo"], "description": a["resumo"],
            "image": [imagem_url(a, cfg, True)],
            "datePublished": a["data"].isoformat(),
            "dateModified": (a["atualizado"] or a["data"]).isoformat(),
            "author": {"@type": "Person", "name": a["autor"]},
            "publisher": {"@type": "Organization", "name": cfg["titulo"],
                          "logo": {"@type": "ImageObject", "url": cfg["url_completa"] + "/assets/img/logo-192.png"}},
            "mainEntityOfPage": cfg["url"] + a["url"], "inLanguage": cfg["idioma"],
            "articleSection": a["categoria"]["nome"],
        }
        if a["referencias"]:
            ld["citation"] = [r.get("url") or r["titulo"] for r in a["referencias"]]
        render("artigo.html", f"artigos/{a['slug']}/index.html", pagina="artigo", a=a,
               relacionados=relacionados, canonico=cfg["url"] + a["url"],
               json_ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"))

    sobre = ler_pagina("sobre", cfg)
    render("pagina.html", "sobre/index.html", pagina="sobre", p=sobre, canonico=f"{cfg['url_completa']}/sobre/")
    render("404.html", "404.html", pagina="404", canonico=None)

    # ---- índice de busca
    busca = [{
        "s": a["slug"], "t": a["titulo"], "r": a["resumo"], "c": a["categoria"]["slug"],
        "g": a["tags"], "x": a["texto"][:6000].lower(),
    } for a in publicados]
    escrever("busca.json", json.dumps(busca, ensure_ascii=False, separators=(",", ":")))

    # ---- feeds
    gerar_feeds(cfg, agora, publicados)

    # ---- sitemap e robots
    urls = [(f"{cfg['url_completa']}/", agora)]
    urls += [(f"{cfg['url_completa']}/categoria/{c['slug']}/", agora) for c in cfg["categorias"]]
    urls += [(f"{cfg['url_completa']}/sobre/", agora)]
    urls += [(cfg["url"] + a["url"], a["atualizado"] or a["data"]) for a in publicados]
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        linhas.append(f"  <url><loc>{html.escape(u)}</loc><lastmod>{d.date().isoformat()}</lastmod></url>")
    linhas.append("</urlset>")
    escrever("sitemap.xml", "\n".join(linhas) + "\n")
    escrever("robots.txt", f"User-agent: *\nDisallow: {cfg['base']}/admin/\nAllow: /\n\n"
                           f"Sitemap: {cfg['url_completa']}/sitemap.xml\n")
    (SAIDA / ".nojekyll").write_text("")

    # ---- lista do que está no ar (usada pela automação de agendamento; rascunhos não aparecem)
    rel = {"gerado_em": agora.isoformat(), "publicados": [a["slug"] for a in publicados]}
    escrever("publicacao.json", json.dumps(rel, ensure_ascii=False, indent=1))


def gerar_feeds(cfg, agora, publicados):
    ultimos = publicados[:30]
    base = cfg["url_completa"]
    # RSS 2.0
    itens = []
    for a in ultimos:
        itens.append(
            "  <item>\n"
            f"    <title>{html.escape(a['titulo'])}</title>\n"
            f"    <link>{html.escape(cfg['url'] + a['url'])}</link>\n"
            f"    <guid isPermaLink=\"true\">{html.escape(cfg['url'] + a['url'])}</guid>\n"
            f"    <pubDate>{format_datetime(a['data'])}</pubDate>\n"
            f"    <category>{html.escape(a['categoria']['nome'])}</category>\n"
            f"    <dc:creator>{html.escape(a['autor'])}</dc:creator>\n"
            f"    <description>{html.escape(a['resumo'])}</description>\n"
            f"    <enclosure url=\"{html.escape(imagem_url(a, cfg, True))}\" type=\"image/{'webp' if imagem_url(a, cfg).endswith('.webp') else 'jpeg'}\" length=\"0\"/>\n"
            "  </item>")
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
           "<channel>\n"
           f"  <title>{html.escape(cfg['titulo'])}</title>\n"
           f"  <link>{base}/</link>\n"
           f"  <description>{html.escape(cfg['slogan'])}</description>\n"
           f"  <language>{cfg['idioma']}</language>\n"
           f"  <lastBuildDate>{format_datetime(agora)}</lastBuildDate>\n"
           f"  <atom:link href=\"{base}/feed.xml\" rel=\"self\" type=\"application/rss+xml\"/>\n"
           + "\n".join(itens) + "\n</channel>\n</rss>\n")
    escrever("feed.xml", rss)

    # JSON Feed 1.1
    jf = {
        "version": "https://jsonfeed.org/version/1.1",
        "title": cfg["titulo"], "home_page_url": base + "/", "feed_url": base + "/feed.json",
        "description": cfg["slogan"], "language": cfg["idioma"],
        "icon": base + "/assets/img/logo-192.png", "favicon": base + "/assets/img/favicon-48.png",
        "items": [{
            "id": cfg["url"] + a["url"], "url": cfg["url"] + a["url"], "title": a["titulo"],
            "summary": a["resumo"], "image": imagem_url(a, cfg, True),
            "date_published": a["data"].isoformat(),
            "date_modified": (a["atualizado"] or a["data"]).isoformat(),
            "authors": [{"name": a["autor"]}], "tags": [a["categoria"]["nome"]] + a["tags"],
            "content_html": a["corpo"],
        } for a in ultimos],
    }
    escrever("feed.json", json.dumps(jf, ensure_ascii=False, indent=1))

    # Formato compacto, igual ao noticias.json do app Wolfin (integração futura com a aba Notícias)
    compacto = {"at": agora.strftime("%Y-%m-%dT%H:%M%z")[:-2] + ":" + agora.strftime("%z")[-2:],
                "items": [{
                    "c": "in", "cat": a["categoria"]["slug"], "t": a["titulo"], "f": cfg["titulo"],
                    "d": a["data"].strftime("%Y-%m-%d"), "h": a["data"].strftime("%H:%M"),
                    "u": cfg["url"] + a["url"], "s": a["resumo"], "img": imagem_url(a, cfg, True),
                } for a in ultimos]}
    escrever("wolfin.json", json.dumps(compacto, ensure_ascii=False, indent=1))


def main():
    cfg = carregar_config()
    agora = (para_datahora(os.environ["WB_AGORA"], cfg["tz"], "WB_AGORA", "ambiente")
             if os.environ.get("WB_AGORA") else datetime.now(cfg["tz"]))
    publicados, ocultos, erros, avisos = ler_artigos(cfg, agora)
    for a in avisos:
        print(f"AVISO: {a}")
    if erros:
        print("\nO site NÃO foi atualizado porque há problemas nos artigos:\n")
        for e in erros:
            print(f"  ✗ {e}")
        print("\nCorrija os itens acima (pelo painel ou no GitHub) e salve de novo.")
        sys.exit(1)
    print(f"Artigos publicados: {len(publicados)}")
    for a, motivo in ocultos:
        print(f"  (fora do ar) {a['slug']}: {motivo}")
    if "--verificar" in sys.argv:
        return
    gerar(cfg, agora, publicados, ocultos)
    print(f"Site gerado em {SAIDA}/")


if __name__ == "__main__":
    main()
