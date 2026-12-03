# Publicar o Wolfin Insights (pelo celular, sem pagar nada)

Tempo estimado: 15 minutos. Dá para fazer tudo pelo navegador do celular.
Se alguma tela do GitHub ficar apertada, use "Versão para computador" no menu do navegador.

## Parte 1 — Colocar o site no ar (uma vez só)

1. **Crie o repositório**
   Abra github.com/new
   - Repository name: `wolfin-blog`
   - Marque **Public** (o GitHub Pages grátis precisa de repositório público)
   - Marque **Add a README file**
   - Toque em **Create repository**

2. **Ligue o GitHub Pages pelo Actions**
   No repositório: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

3. **Envie o pacote do site (sem extrair)**
   **Add file → Upload files** → escolha `wolfin-blog.zip` → **Commit changes**.
   Pode enviar o .zip inteiro: a automação vai abrir ele sozinha no próximo passo.

   **Se o upload travar em "Processing your files…"** (comum no celular), envie como Release:
   na página do repositório, **Releases → Create a new release** → em *Choose a tag* digite
   `pacote` e toque em *Create new tag* → título `pacote` → anexe o `wolfin-blog.zip` em
   *Attach binaries* → **Publish release**. A automação baixa o pacote, aplica e apaga essa
   Release sozinha.

4. **Crie a automação**
   **Add file → Create new file**
   - No nome, digite exatamente: `.github/workflows/publicar.yml`
     (ao digitar a `/`, o GitHub cria as pastas)
   - Cole todo o conteúdo do arquivo `publicar.yml` que veio junto
   - **Commit changes**

5. **Aguarde a publicação**
   Abra a aba **Actions**. Em cerca de 2 minutos o item "Publicar blog" fica verde ✓.
   O site estará em: **https://pauldavilafnc.github.io/wolfin-blog/**

   Se ficar vermelho ✗, toque nele → no passo que falhou aparece o motivo.

> Atualizações futuras que eu enviar virão também como `wolfin-blog-...zip`.
> É só repetir o passo 3: a automação aplica e publica sozinha.
> Esses pacotes não trazem seus artigos, então nada do que você escreveu é apagado.

## Parte 2 — Liberar o painel (uma vez por aparelho)

O painel usa um **token do GitHub** como senha. Ele fica guardado só no navegador do
seu aparelho, nunca no código do site.

1. Abra **github.com/settings/personal-access-tokens/new** (token *fine-grained*)
   - Token name: `Painel Wolfin Insights`
   - Expiration: 90 dias (ou o prazo que preferir; quando vencer, é só criar outro)
   - Repository access: **Only select repositories → wolfin-blog**
   - Permissions → Repository permissions → **Contents: Read and write**
   - **Generate token** e copie o código (começa com `github_pat_`)
2. Abra **https://pauldavilafnc.github.io/wolfin-blog/admin/**
3. Toque em **Sign In with Token**, cole o código e entre.

Segurança:
- Não compartilhe o token com ninguém e não cole em outros sites.
- Perdeu o celular ou desconfiou de algo? Em github.com/settings/personal-access-tokens
  apague o token. O painel para de funcionar na hora; depois crie outro.
- O painel em si aparece em inglês (é a interface do Sveltia CMS); os campos estão em português.

## Parte 3 — Seu primeiro artigo

1. No painel, abra **Artigos → New** (Novo).
2. Preencha:
   - **Título** e **Resumo** (o resumo aparece nos cartões, no Google e no WhatsApp)
   - **Categoria** e **Tipo de conteúdo**
   - **Data de publicação**: hoje para publicar já; uma data futura para agendar
   - **Imagem de capa** (opcional, formato paisagem). Sem capa, entra a capa da categoria
   - **Referências**: obrigatórias nos tipos *Evidência científica* e *Dados oficiais*
   - **Texto**: use títulos para organizar
3. Deixe **Rascunho** marcado enquanto estiver escrevendo e toque em **Save**.
   O rascunho fica salvo, mas não aparece no site.
4. Para revisar, use a pré-visualização do painel.
5. Para publicar: desmarque **Rascunho** e salve. Em 1 a 2 minutos o artigo está no ar.

### Caixas especiais no texto

Comece uma citação com um destes marcadores (pode ter um título depois):

```
> [!EVIDENCIA] O que os estudos mostram
> Texto da caixa.

> [!DADOS]  > [!HIPOTESE]  > [!OPINIAO]  > [!DICA]  > [!ATENCAO]
```

Cada caixa termina na primeira linha em branco. Para ter dois parágrafos na mesma
caixa, deixe uma linha só com `>` entre eles.

### Editar, atualizar ou excluir

- **Editar**: abra o artigo no painel, altere e salve.
- **Corrigir algo já publicado**: preencha também *Atualizado em*; a data aparece no topo.
- **Excluir**: abra o artigo → menu → *Delete*. Some do site na próxima publicação.

### Agendar

Coloque a data e a hora no futuro e desmarque *Rascunho*. A automação confere a cada
hora e publica quando chegar o horário (pode atrasar alguns minutos, porque o GitHub
enfileira as tarefas agendadas).

## Limitações conhecidas

- **Rascunhos ficam visíveis no repositório público** do GitHub (não no site). Não escreva
  nada privado em rascunhos.
- O agendamento tem precisão de cerca de 1 hora.
- O GitHub pausa tarefas agendadas em repositórios sem nenhuma atividade por 60 dias.
  Se isso acontecer, aparece um aviso na aba Actions com um botão para reativar.
- O token do painel expira no prazo escolhido; basta criar outro.
- A busca do site procura no título, resumo, palavras-chave e texto dos artigos.
