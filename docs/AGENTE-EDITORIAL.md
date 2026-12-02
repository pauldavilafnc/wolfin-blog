# Preparação para um agente editorial (futuro)

Nesta etapa **não existe publicação automática por IA**. Este documento define as regras
para quando um agente for criado, de modo que ele só produza rascunhos para revisão humana.

## O que o agente pode fazer

1. Pesquisar temas e fontes.
2. Criar arquivos em `content/artigos/<slug>.md` seguindo `schemas/artigo.schema.json`.
3. Organizar as referências no campo `referencias` (título, autores, onde foi publicado, ano, link).
4. Abrir um *pull request* ou salvar no repositório **sempre com `rascunho: true`**.

## O que o agente nunca pode fazer

- Marcar `rascunho: false` (publicar). Só uma pessoa publica, pelo painel.
- Citar um estudo, número ou notícia que ele não abriu e conferiu na fonte original.
- Apresentar hipótese ou opinião como evidência.
- Alterar `site.yml`, `templates/`, `static/`, `.github/` ou o app Wolfin.

## Campos obrigatórios em textos do agente

```yaml
rascunho: true
assistido_por_ia: true     # gera o aviso de transparência no artigo
tipo: ciencia | dados | pratica | opiniao
referencias: [...]         # obrigatório em ciencia e dados; o build recusa sem
```

## Como separar evidência de opinião no texto

| Marcador | Quando usar |
|---|---|
| `> [!EVIDENCIA]` | Resultado de estudo publicado, citado nas referências |
| `> [!DADOS]` | Estatística de fonte oficial (IBGE, Banco Central, etc.) |
| `> [!HIPOTESE]` | Ideia em debate, resultado preliminar ou contestado |
| `> [!OPINIAO]` | Ponto de vista ou regra de bolso sem comprovação |
| `> [!DICA]` | Aplicação prática |
| `> [!ATENCAO]` | Limitações, riscos e cuidados |

## Checagem antes de entregar

```
python build.py --verificar
```

Esse comando valida todos os artigos sem gerar o site e mostra o que precisa ser corrigido.

## Sugestão de pastas para o futuro

- `content/pautas/`: ideias de temas (um arquivo por pauta), escritas por pessoas ou pelo agente.
- O agente poderia rodar no GitHub Actions em um horário fixo, abrindo *pull requests*
  com rascunhos. A decisão de publicar continua sendo humana.

## Integração futura com o app Wolfin

O arquivo `https://pauldavilafnc.github.io/wolfin-blog/wolfin.json` usa o mesmo formato
do `noticias.json` do app (`c`, `t`, `f`, `d`, `h`, `u`, `s`), com dois campos a mais
(`cat` e `img`). A aba Notícias poderá ler esse arquivo sem mudanças no formato.
Os itens do blog usam `"c": "in"` (Insights) para ganharem um filtro próprio no app.
