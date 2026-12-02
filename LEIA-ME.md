# Wolfin Insights

Portal de educação financeira, neurociência e comportamento financeiro do **Wolfin**.
*Entenda sua mente. Domine seu dinheiro.*

- Site: https://pauldavilafnc.github.io/wolfin-blog/
- Painel: https://pauldavilafnc.github.io/wolfin-blog/admin/
- App Wolfin: https://pauldavilafnc.github.io/wolfin/

Projeto independente do app. Nada aqui altera o Wolfin, os dados financeiros ou os backups dele.

## Como funciona

1. Os artigos ficam em `content/artigos/` como arquivos de texto (Markdown).
2. Você escreve e edita pelo **painel** (`/admin/`), que salva direto neste repositório.
3. A cada alteração, o GitHub Actions **testa**, **gera o site** (`build.py`) e **publica** no GitHub Pages.
4. De hora em hora ele confere se algum artigo agendado chegou no horário e publica.

Tudo gratuito: GitHub Pages + GitHub Actions + Sveltia CMS (painel de código aberto).

## Estrutura

```
wolfin-blog/
├── .github/workflows/publicar.yml   automação: testa, gera, publica e agenda
├── build.py                          gerador do site (Python)
├── site.yml                          nome, slogan, endereço e categorias
├── requirements.txt                  dependências do gerador
├── content/
│   ├── artigos/                      um arquivo .md por artigo
│   └── paginas/sobre.md              página Sobre e política editorial
├── templates/                        modelos HTML (início, categoria, artigo…)
├── static/
│   ├── admin/                        painel (index.html + config.yml)
│   ├── assets/css · js · img         visual Liquid Glass, scripts e marca
│   └── img/uploads/                  imagens enviadas pelo painel
├── schemas/artigo.schema.json        formato dos artigos (para ferramentas e IA)
├── docs/                             guias: publicar e agente editorial
└── tests/test_site.py                testes automáticos
```

## O que o site gera

| Endereço | Para quê |
|---|---|
| `/` | Início: destaques, categorias, busca e filtros |
| `/categoria/<nome>/` | Artigos de cada categoria |
| `/artigos/<nome>/` | Artigo com índice, referências e compartilhamento |
| `/sobre/` | Sobre e política editorial |
| `/feed.xml` · `/feed.json` | Feeds RSS e JSON Feed |
| `/wolfin.json` | Mesmo formato do `noticias.json` do app (integração futura com a aba Notícias) |
| `/sitemap.xml` · `/robots.txt` | SEO |

## Regras automáticas de qualidade

O site **não é atualizado** (e o anterior continua no ar) se algum artigo tiver:
- título, resumo, data ou categoria faltando;
- categoria ou tipo inexistente;
- tipo *Evidência científica* ou *Dados oficiais* **sem referência**;
- link de referência sem `https://`.

O motivo aparece na aba **Actions** do GitHub.

## Testar no computador (opcional)

```
pip install -r requirements.txt
python build.py
python -m unittest discover -s tests
```

Guia completo: [docs/PUBLICAR.md](docs/PUBLICAR.md).
