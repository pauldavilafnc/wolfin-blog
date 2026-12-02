"""Testes automáticos do Wolfin Insights (rodam no GitHub Actions antes de publicar)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def gerar(conteudo: Path, saida: Path, agora="2026-12-02T12:00", base=None):
    env = dict(os.environ, WB_CONTEUDO=str(conteudo), WB_SAIDA=str(saida), WB_AGORA=agora)
    if base is not None:
        env["WB_BASE"] = base
    return subprocess.run([sys.executable, str(RAIZ / "build.py")], env=env, capture_output=True, text=True)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.links.append(a[k])


ARTIGO = """---
titulo: "{titulo}"
resumo: "Resumo de teste."
data: {data}
categoria: {categoria}
tipo: {tipo}
rascunho: {rascunho}
referencias: {refs}
---

## Seção

Texto de teste.

> [!DICA] Uma dica
> Conteúdo da dica.
"""


class TesteSite(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.cont = self.tmp / "content"
        shutil.copytree(RAIZ / "content", self.cont)
        self.saida = self.tmp / "_site"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def novo(self, nome, **kw):
        d = dict(titulo="Teste", data="2026-12-01T10:00", categoria="financas-pessoais",
                 tipo="pratica", rascunho="false", refs="[]")
        d.update(kw)
        (self.cont / "artigos" / f"{nome}.md").write_text(ARTIGO.format(**d), encoding="utf-8")

    def test_conteudo_real_gera_sem_erros(self):
        r = gerar(RAIZ / "content", self.saida)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for f in ["index.html", "404.html", "sobre/index.html", "feed.xml", "feed.json", "wolfin.json",
                  "sitemap.xml", "robots.txt", "busca.json", "admin/index.html", "admin/config.yml"]:
            self.assertTrue((self.saida / f).exists(), f)
        json.loads((self.saida / "feed.json").read_text())
        json.loads((self.saida / "wolfin.json").read_text())

    def test_links_internos_existem(self):
        gerar(RAIZ / "content", self.saida, base="/wolfin-blog")
        problemas = []
        for pagina in self.saida.rglob("*.html"):
            if "admin" in pagina.parts:
                continue
            p = Links()
            p.feed(pagina.read_text(encoding="utf-8"))
            for link in p.links:
                if link.startswith(("http", "mailto:", "data:")) or link.startswith("#"):
                    if link.startswith("#") and len(link) > 1 and link[1:] not in p.ids:
                        problemas.append(f"{pagina}: âncora {link}")
                    continue
                caminho = link.split("#")[0].split("?")[0]
                self.assertTrue(caminho.startswith("/wolfin-blog/"), f"{pagina}: {link}")
                alvo = self.saida / caminho[len("/wolfin-blog/"):]
                if caminho.endswith("/"):
                    alvo = alvo / "index.html"
                if not alvo.exists():
                    problemas.append(f"{pagina}: {link}")
        self.assertEqual(problemas, [])

    def test_rascunho_e_agendado_ficam_fora(self):
        self.novo("rascunho-x", titulo="Rascunho X", rascunho="true")
        self.novo("futuro-x", titulo="Futuro X", data="2026-12-02T15:00")
        r = gerar(self.cont, self.saida, agora="2026-12-02T12:00")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse((self.saida / "artigos/rascunho-x").exists())
        self.assertFalse((self.saida / "artigos/futuro-x").exists())
        busca = (self.saida / "busca.json").read_text()
        self.assertNotIn("Rascunho X", busca)
        self.assertNotIn("rascunho-x", (self.saida / "publicacao.json").read_text())
        # no horário agendado, entra no ar
        r = gerar(self.cont, self.saida, agora="2026-12-02T15:00")
        self.assertTrue((self.saida / "artigos/futuro-x/index.html").exists())

    def test_ciencia_sem_referencia_bloqueia(self):
        self.novo("sem-fonte", tipo="ciencia")
        r = gerar(self.cont, self.saida)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("pelo menos uma referência", r.stdout)

    def test_categoria_invalida_bloqueia(self):
        self.novo("cat-errada", categoria="nao-existe")
        r = gerar(self.cont, self.saida)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("não existe", r.stdout)

    def test_caixas_e_escape(self):
        self.novo("caixa", titulo="Teste <b>escape</b>")
        r = gerar(self.cont, self.saida)
        self.assertEqual(r.returncode, 0, r.stdout)
        html = (self.saida / "artigos/caixa/index.html").read_text()
        self.assertIn('class="caixa caixa-dica"', html)
        self.assertIn("&lt;b&gt;escape&lt;/b&gt;", html)
        self.assertNotIn("[!DICA]", html)


if __name__ == "__main__":
    unittest.main()
