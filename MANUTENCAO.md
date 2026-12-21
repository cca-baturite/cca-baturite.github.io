# Manutenção do Portal de Guias da CCA

Checklist para manter o site coerente ao longo do tempo.

## Quando o SEI mudar uma tela ou fluxo

Atualizar **as quatro páginas juntas** (nunca só uma):

1. `guias/sei-abrir-solicitacao-celular.html`
2. `guias/sei-abrir-solicitacao-computador.html`
3. `guias/sei-resumo-visual-celular.html`
4. `guias/sei-resumo-visual-computador.html`

Para saber em que páginas e passos cada captura aparece, rode `python3 ferramentas/mapa_imagens.py`
(ou `--pagina reajuste`, `--csv mapa.csv` para abrir numa planilha). A mesma imagem costuma estar no guia
detalhado e no resumo visual: mantendo o mesmo nome de arquivo, as duas páginas mudam juntas. Ao trocar uma
captura, atualize `width`/`height` do `<img>` e revise o `alt` e a legenda.

E também os **guias específicos** (como o Reajuste): eles usam as mesmas telas, escritas uma vez só em
`ferramentas/guias-especificos/modelo/passos.html`. Ajuste o modelo e gere todas as páginas de novo com
`python3 ferramentas/guias-especificos/gerar.py` (ver “Guias específicos: o gerador”).

Se a mudança afetar cadastro ou senha, conferir também:
- `guias/sei-cadastro-inicial.html`
- `guias/sei-recuperacao-de-senha.html`
- `guias/sei.html`, bloco `#problemas-de-acesso` (triagem de acesso — ver abaixo)

## Área do SEI (`guias/sei.html`) — novo visual piloto

A página do SEI é o piloto do novo visual do portal (`guias/assets/css/portal-v2.css`):
uma cor de ação (azul do SEI), fundos claros e cores só com significado (amarelo = atenção,
vermelho = perigo, verde = “já consigo entrar”). Os componentes da triagem vêm de
`guias/assets/css/sei-triagem.css`, que também atende à lista compacta dos guias.

**Mostrar: Tudo de uma vez / Uma parte por vez.** No início da página, ao lado de
“Precisa de ajuda para entrar?”, a pessoa escolhe como ver a ajuda de acesso:

- **Tudo de uma vez:** situações e mensagens já aparecem no início (duas colunas no computador).
  É o padrão em telas com 960 px de largura ou mais (computador, tablet deitado).
- **Uma parte por vez:** o início mostra as perguntas (abaixo) e a linha “Já sabe qual é o seu caso?”,
  com links para as situações e as mensagens; cada um abre o seu compartimento. É o padrão no celular
  e no tablet em pé.
- A escolha fica guardada no aparelho (`localStorage`, chave `guias-cca:sei-mostrar`).
  A largura só decide ao abrir a página; girar o celular não troca o modo.
- **Os links com âncora funcionam nos dois modos** e abrem o mesmo item. Nas respostas por
  e-mail, mande o link do item (botão “Copiar link desta orientação”) e cite o nome do item
  (ex.: “situação 2 – Já fiz o cadastro, mas nunca consegui entrar”), nunca “clique em…”.

**Perguntas do início** (`#perguntas`, v9): nos dois modos, a ajuda começa por
“Você já conseguiu entrar no SEI alguma vez?”. São quatro telas, uma por vez (sem JavaScript, empilhadas):

| Tela | Âncora | Respostas levam a |
|---|---|---|
| Você já conseguiu entrar no SEI alguma vez? | `#pergunta-entrou` | `#pergunta-agora` (Sim) ou `#pergunta-cadastro` (Não / Não lembro) |
| O que acontece quando você tenta entrar agora? | `#pergunta-agora` | `#situacao-senha`, `#problema-senha-nao-chegou`, `#problema-senha-nao-funciona`, `#problema-nao-lembra-email`, `#problema-sem-acesso-email`, `#situacao-outra` |
| Você preencheu o cadastro de usuário externo no SEI? (“Sobre o seu cadastro”: quem respondeu “Não lembro” também chega aqui) | `#pergunta-cadastro` | `#situacao-aguardando` (Sim: abre a pergunta do chamado), `#situacao-sem-cadastro` (Não), `#situacao-nao-sei` (Não tenho certeza) |
| O que você fez antes de esperar o e-mail? | `#pergunta-email` | `#situacao-aguardando` (enviei o cadastro: abre a pergunta do chamado), `#problema-senha-nao-chegou`, `#pergunta-entrou` (Não lembro: a pergunta 1 decide o caso) |

- Em toda tela há os atalhos “Apareceu uma mensagem na tela” (`#mensagens`) e “Estou esperando um e-mail”.
- **As perguntas só encaminham:** cada resposta é um link para um item que já existe. Não escreva orientação
  dentro das perguntas; se faltar um destino, crie o item na situação ou nas mensagens e aponte para ele.
- Quem chega a um item pelas perguntas vê no topo dele “← Voltar à pergunta anterior” (criado pelo script).
- Ao renomear ou remover um item, confira se alguma resposta das perguntas aponta para ele
  (`python3 ferramentas/conferir_links.py` mostra os links quebrados).
- No modo “Uma parte por vez”, abaixo das perguntas fica o botão “Prefiro ver a lista de situações” e o link
  “Ver as mensagens do SEI” (no outro modo, a lista já aparece logo abaixo).
- **E-mail de ativação** (mensagem `#mensagem-ativacao` e problema `#problema-email-cadastro`): o botão leva à
  pergunta “Como está o seu chamado de liberação?”, não direto à abertura do chamado, para quem não lembra se
  já abriu não duplicar o pedido.
- **No celular, a primeira resposta da pergunta 1 deve caber na primeira tela** (390 × 844 px: hoje termina a
  774 px). Ao acrescentar algo acima da ajuda de acesso, confira essa medida.

**Linha das etapas** (Cadastro no SEI → Chamado no SUAP → Liberação → Primeiro acesso): nas situações 1 e 2.
Na situação 2, a resposta escolhida marca a etapa atual pelo atributo `data-etapa` das respostas
(`#chamado-nao-abri` e `#chamado-nao-lembro` = 2; `#chamado-aguardando` e `#chamado-encerrado` = 3;
`#chamado-confirmado` = 4).

**“Meu chamado foi encerrado”** tem uma pergunta interna, “O que a resposta do atendimento diz?”, com quatro
casos de link próprio: `#encerrado-confirmou`, `#encerrado-providencia`, `#encerrado-nao-claro` (modelo de
esclarecimento) e `#encerrado-nao-li` (ler a resposta antes de qualquer coisa).

No modo “Uma parte por vez”, a página mostra **um compartimento por vez** (sem JavaScript,
todos aparecem empilhados e o seletor não aparece):

| Compartimento | Âncora |
|---|---|
| Início (“Já consigo entrar”, ajuda de acesso, outros caminhos) | `sei.html#inicio` |
| Qual é a sua situação no SEI? | `sei.html#problemas-de-acesso` |
| O SEI mostrou uma mensagem? | `sei.html#mensagens` |
| Como abrir o chamado no SUAP (com os modelos) | `sei.html#como-abrir-chamado` |
| Abrir um processo (guias, procedimentos, depois de protocolar) | `sei.html#guias` |

Qualquer âncora de item abre o compartimento certo (no modo “Tudo de uma vez”, o trecho certo do início) e o item já aberto:
situações `#situacao-sem-cadastro`, `#situacao-aguardando`, `#situacao-senha`, `#situacao-nao-sei`,
`#situacao-outra`; casos da pergunta “Como está o seu chamado de liberação?” (situação 2, abrem com a
opção já marcada) `#chamado-nao-abri`, `#chamado-nao-lembro`, `#chamado-aguardando`, `#chamado-encerrado`,
`#chamado-confirmado` (e, dentro de “encerrado”, `#encerrado-*`); perguntas `#perguntas` e `#pergunta-*`; regra do e-mail do Q-Acadêmico `#email-q-academico`; mensagens `#mensagem-*` e
`#problema-*`; modelos `#modelo-liberacao`, `#modelo-esclarecimento`, `#modelo-duplicado`, `#modelo-conferencia`,
`#modelo-troca-email`, `#modelo-acesso`; índice `#indice`;
âncoras antigas mantidas: `#situacao-com-acesso`, `#especificos`, `#acompanhar`, `#comece`.

- **Não renomeie as âncoras**: links já enviados por e-mail deixariam de abrir o item certo.
- **Link direto para os e-mails:** ao abrir um item, o endereço passa a apontar para ele; cada item
  também tem o botão “Copiar link desta orientação”.
- A triagem **só encaminha**: cada item diz em poucas linhas o que fazer e aponta para o trecho
  do guia com a explicação completa.
- **Modelos de chamado (6):** na página do SEI, cada texto existe uma vez (compartimento do chamado);
  os botões das situações 2 e 5 copiam de lá. O de esclarecimento existe só na página do SEI (o passo 6
  do guia de cadastro aponta para ele). Os guias têm suas próprias cópias
  (liberação e duplicidade no guia de cadastro; conferência e troca de e-mail no guia de senha):
  ao mudar um modelo, mudar também no guia.
- Os guias de cadastro e de senha têm só a lista compacta (`.sei-route-list`) apontando para cá.
- Canal do lado do SEI (liberação, conferência ou troca de e-mail, duplicidade, análise de
  acesso, casos que não se encaixam): chamado no SUAP “Solicitar acesso externo para discente”.
  E-mail no Q-Acadêmico: CCA (só se ainda estiver com o endereço antigo).
- Avisos do SEI citados literalmente (conferidos nas capturas dos guias):
  “Se o e-mail informado possuir uma conta no sistema, você receberá em breve uma nova senha.” (o “Esqueci minha senha”; mudou em dezembro de 2026 — o texto antigo, “Uma nova
  senha foi gerada e enviada para o e-mail informado”, ficou só nas palavras-chave da busca e do índice) e
  “IMPORTANTE: As instruções para ativar o seu cadastro foram encaminhadas para o seu e-mail”.
- **Acessibilidade** (botão no cabeçalho, criado por `guias/assets/js/acessibilidade.js`):
  tema Automático/Claro/Escuro e tamanho do texto Normal/Grande/Muito grande, guardados no
  aparelho (`guias-cca:tema`, `guias-cca:texto`). O trecho curto no `<head>` de `sei.html` aplica
  as escolhas antes do CSS (sem “piscar”); copie esse trecho e o `<script src=…acessibilidade.js>`
  em cada página que receber o novo visual. Sem botão, a página também segue o aparelho em
  “menos movimento” (sem rolagem animada) e “mais contraste” (textos secundários e bordas mais fortes).
- **Cores só nas variáveis `--pv-*`** de `portal-v2.css` (claro em `:root`, escuro em
  `:root[data-tema="escuro"]`). Componente novo com cor fixa fica errado no tema escuro.
  Ao mudar cores, conferir o contraste nos dois temas (texto ≥ 4,5:1).
- Tamanhos em `rem` (o tamanho do texto muda a base em `<html>`); evite `px` em textos.
- **Busca no cabeçalho** (`guias/assets/js/busca.js`): botão com lupa no topo (atalho “/”) que abre a
  janela “Buscar nos guias da CCA”. Usa o `guias/assets/busca.json` — o mesmo índice e a mesma pontuação
  da busca da página inicial — e, na página do SEI, também os itens do índice de orientações. Ao criar ou
  renomear uma orientação, atualize o `busca.json`. Em cada página que receber o novo visual, inclua
  `<script src="assets/js/busca.js"></script>` antes do `acessibilidade.js`.
- **Índice de orientações** (`#indice`, fim do início): lista fixa no HTML, com o campo “Filtrar esta lista”
  (só filtra a lista do SEI e aceita a mensagem do SEI colada inteira; a busca do topo procura em todos os guias). Ao criar, renomear ou remover um item, mude também a linha
  dele no índice; `data-k` guarda palavras extras para a busca (ex.: “duplicidade”).
- Lista de links para as respostas da CCA: documento “Links da triagem do SEI para as respostas da CCA”.
- Ao mudar uma situação ou mensagem do SEI, revisar também as entradas em `guias/assets/busca.json`.

## Guias do SEI no novo visual (`sei-cadastro-inicial.html` e `sei-recuperacao-de-senha.html`)

Os dois guias usam o mesmo cabeçalho, rodapé, busca do topo e botão “Acessibilidade” da página do SEI
(`portal-v2.css`, `busca.js`, `acessibilidade.js`), mais `guias/assets/css/guia-v2.css` e `guias/assets/js/guia.js`.
O texto dos guias não foi reescrito: as classes antigas do conteúdo (`hero`, `article-section`, `callout`,
`figure-*`, `copy-box`, `faq`, `sei-route-list`) recebem o visual novo pelo `guia-v2.css`.

- **Passo a passo** (`#passos`): cada passo é
  `<section class="article-section pv2-passo" data-passo="N" id="passo-N">` com
  `<h3 id="t-passo-N"><span class="step-number">N</span><span>Título</span></h3>`.
  “Mostrar: Tudo de uma vez / Uma parte por vez”, como na página do SEI: padrão pela largura da tela
  (≥ 960 px: tudo; menor: uma parte por vez), escolha guardada no aparelho (`guias-cca:passos-mostrar`).
  Em “Uma parte por vez”, o `guia.js` cria a barra “Passo X de N”, os números dos passos e os botões
  “Passo anterior” / “Próximo: <título do próximo passo>”. Na impressão, todos os passos aparecem.
- **Não renomeie `#passo-N`**: esses links estão nos e-mails da CCA, na triagem do SEI, na busca e no índice.
  Para acrescentar um passo, crie a seção com o número seguinte e acrescente a linha no índice.
- **Imagens que ampliam:** `<figure>` com `<a class="image-zoom-trigger" href="(a imagem)">` em volta do `<img>`;
  o script abre a imagem numa janela com a legenda (`figcaption`). Sem JavaScript, o link abre a imagem.
- **Modelos para copiar:** o texto fica no `<pre>` e repetido no `data-copy` do botão; mude os dois juntos
  (e a cópia correspondente na página do SEI, se houver).
- **“Algo deu errado?”** (`#problemas`): faixa de fundo próprio; cada problema é um cartão que abre e fecha,
  com o mesmo componente das mensagens da página do SEI:
  `<details class="sei-sit sei-msg pv2-problema" id="(id antigo)" name="problema-guia"><summary><span class="sei-sit-text">`
  `<strong>Título</strong><span>Linha de explicação</span></span></summary><div class="sei-sit-body">…</div></details>`.
  O `id` fica no `<details>` (os links antigos, como `#duplicado`, abrem o cartão certo). Um aberto por vez; ao abrir,
  o endereço passa a apontar para ele; na impressão, todos abrem. No guia de cadastro há dois grupos
  (“Mensagens do SEI” e “Sem mensagem na tela”). A linha de explicação segue a da mensagem equivalente na página
  do SEI: ao mudar uma, revise a outra.
- **Segurança e Atendimento** ficam juntos num cartão no fim (`.pv2-cartao-final`).
- **Índice desta página** (`#indice`, no fim): lista fixa no HTML. Ao criar, renomear ou remover uma seção,
  um passo ou um problema (`h3` com `id`), mude também a linha do índice. A busca do topo também lê esse índice.
- No novo visual, use **meia-risca (–)** em vez de travessão (—) em títulos, rodapé e separadores visíveis:
  com a fonte Inter, o travessão fica longo demais (pedido do Max, dez/2026). No texto corrido, prefira
  vírgula, dois-pontos ou parênteses.
- O **rodapé** do novo visual é escuro, na cor do cabeçalho (como no resto do site).

## Guias de abertura de solicitação e resumos visuais no novo visual

`sei-abrir-solicitacao-celular.html`, `sei-abrir-solicitacao-computador.html`, `sei-resumo-visual-celular.html` e
`sei-resumo-visual-computador.html` usam o mesmo casco dos guias de cadastro e senha (`portal-v2.css`, `guia-v2.css`,
`guia.js`, `busca.js`, `acessibilidade.js`), com `<body class="pv2 pv2-guia pv2-procedimento pv2-ap-celular">`
(ou `pv2-ap-computador`). As regras próprias ficam em `guia-v2.css`, na seção “body.pv2-procedimento”.

- **As quatro páginas têm os mesmos dez passos** (`#passo-1` a `#passo-10`): o passo 8 do guia detalhado é o passo 8
  do resumo visual, no celular e no computador. Cada passo do guia tem o link “Ver as telas deste passo no resumo
  visual”, e cada passo do resumo tem “Ver a explicação deste passo no guia detalhado”. Ao acrescentar ou tirar um
  passo, mude as quatro páginas e os índices.
- No topo, “Celular | Computador” e “Guia detalhado | Resumo visual” (`.pv2-versoes`) levam às outras três páginas;
  quem está num passo (endereço com `#passo-N`) vai para o mesmo passo na outra versão.
- **Nomes antigos dos passos continuam valendo** (`#login`/`#entrar`, `#processo-novo`, `#tipo-processo`,
  `#dados-iniciais`, `#requerimento`, `#salvar-voltar`/`#salvar-fechar`, `#acesso-principal`/`#nivel-principal`,
  `#anexos`, `#adicionar-documento`, `#peticionar`): ficam num `<span class="pv2-ancora">` no começo de cada passo.
  O guia do Reajuste usa vários deles. Não apague esses `span`.
- As fases (“Fase 2 de 4 · Abra e preencha”) ficam no começo do primeiro passo de cada fase (`#guia-fase-N`);
  em “Uma parte por vez”, todo passo mostra a fase em que está.
- **Conferência final** (`.pv2-conclusao`): cartão verde depois dos passos; em “Uma parte por vez”, aparece junto do
  último passo.
- **“Algo deu errado?”** usa os cartões dos guias de cadastro e senha. Os problemas que valem nos dois aparelhos ficam
  nos dois guias, com o mesmo id e o mesmo texto: `#problema-arquivo`, `#problema-foto`, `#problema-pdf-grande`
  (ao mudar um, mude o outro). `#problema-requerimento-em-branco` (aviso “O documento principal deste tipo de
  peticionamento possui modelo previamente definido…”, que aparece ao peticionar sem o requerimento salvo) também está nos
  dois, com “Clique”/“Toque” e o retorno de cada aparelho; o passo 10 aponta para ele. Só de um aparelho:
  `#problema-voltar` (celular), `#problema-requerimento-nao-abriu` e `#problema-retornar` (computador). Alguns estão na
  busca do topo (`busca.json`).
- **Ordem dos passos 5 a 7 = ordem da tela do SEI** (dez/2026): 5 nível de acesso do documento principal (o campo fica
  antes do requerimento), 6 Requerimento Geral Discente, 7 salvar e voltar ao peticionamento (com conferência do nível).
  Os nomes antigos acompanham o conteúdo, não o número.
- **Imagens:** as legendas não repetem “Toque na imagem para ampliar”. As telas do computador foram trocadas pelas do
  SEI novo (dez/2026): arquivos `sei-pc-NN-*.webp` (NN = passo; ao mudar a ordem dos passos, renomeie), mostradas no tamanho natural (sem esticar). Enquanto o
  celular tiver telas do visual anterior, o aviso antes do passo a passo do celular diz isso. Telas de celular ficam com no máximo 21rem de largura.

## Solicitações disponíveis e guias específicos (novo visual)

`sei-solicitacoes-disponiveis.html` é o catálogo dos procedimentos. Cada procedimento terá um guia específico
completo (uma página por procedimento, valendo para celular e computador), montado pelo gerador a partir dos
passos comuns (ver “Guias específicos: o gerador”, abaixo); o primeiro é o Reajuste (`sei-reajuste-matricula.html`,
dez/2026). O catálogo usa o casco do novo visual (`<body class="pv2 pv2-guia pv2-procedimento">`,
`guia-v2.css`, `guia.js`).

- **“Você vai usar: Celular | Computador”** (`.pv2-aparelho`): a escolha fica guardada no aparelho
  (`guias-cca:aparelho`; padrão pela largura da tela: ≥ 960 px = computador). O trecho no `<head>` dessas páginas
  aplica `data-aparelho` no `<html>` antes do CSS. Tudo o que é de um aparelho só leva `data-aparelho="celular"` ou
  `data-aparelho="computador"` e some no outro; sem JavaScript, os dois aparecem. Use isso para links para o guia
  geral (um de cada aparelho, lado a lado) e para frases como “No celular… / No computador…”.
- **Catálogo:** cada solicitação é um cartão que abre e fecha:
  `<details class="pv2-pedido" id="(id antigo)" data-busca="(palavras da busca)"><summary><span class="pv2-pedido-titulo">Nome</span>`
  `<span class="pv2-etiquetas">…</span></summary><div class="pv2-pedido-corpo">…</div></details>`.
  Etiquetas: `is-guia` (“Guia específico disponível”), `is-ok` (sem documentos), `is-info` (documentos obrigatórios),
  `is-warn` (documentos variam), `is-neutro` (consultar setor). Um aberto por vez; o endereço passa a apontar para o
  aberto. “Filtrar esta lista” procura no texto do cartão e no `data-busca` (as mesmas palavras do `busca.json`).
  O botão “Como abrir no SEI pelo celular/computador” aparece conforme o aparelho escolhido.
- **Ao publicar um guia específico novo:** no cartão do catálogo, acrescente a etiqueta
  `<span class="pv2-etiqueta is-guia">Guia específico disponível</span>` e troque os dois botões “Como abrir no SEI…”
  por `<a class="button button-primary" href="(guia novo)">Abrir guia específico</a>`. Acrescente o guia ao `busca.json`.
- **Guias específicos:** cada um tem o passo a passo completo do procedimento (sem mandar o aluno para o guia
  geral), com o texto e as imagens do aparelho escolhido em cada passo. Os passos comuns ficam escritos uma vez só
  no gerador (seção seguinte).

## Guias específicos: o gerador (`ferramentas/guias-especificos/`)

As páginas dos guias específicos são **geradas**. Não edite `guias/sei-reajuste-matricula.html` (nem outra página
gerada; elas trazem um aviso no começo do código): edite a fonte e gere de novo.

- `modelo/passos.html`: os passos comuns (entrar, processo novo, tipo, especificação e cidade, nível de acesso,
  requerimento, salvar, anexar, peticionar), com as telas dos dois aparelhos. O que é de um aparelho só fica em
  `<div class="pv2-no-aparelho" data-aparelho="celular|computador">`. **Quando o SEI mudar uma tela, é aqui.**
- `modelo/problemas.html`: os cartões comuns de “Algo deu errado?” (um aparelho só = `data-aparelho` no `<details>`).
- `modelo/pagina.html`: o casco da página (cabeçalho, topo, passo a passo, índice, rodapé).
- `procedimentos/<nome>.toml`: os dados do procedimento — nome, especificação, opção de “Solicito” (`"Outro"` +
  `solicito_texto`, ou o nome da opção da lista), modelo de texto da especificação detalhada, anexos (complemento,
  descrição, orientação de formato), período, botões do topo, nomes das fases, passos próprios e links antigos
  (`[ancoras]`). **Sem `[[anexos]]`, o passo de anexar sai sozinho** e a numeração se ajusta.
- `procedimentos/<nome>.html`: as partes próprias em HTML — `destaque` (logo abaixo do topo), `contexto` (antes dos
  passos, ex.: “Antes de começar”), passos próprios (`passo: chave | Título | fase`), `depois` (depois da conferência),
  `sobre`, `faq` e `contatos`.
- **Ordem da página:** topo → destaque → fases → contexto → passo a passo → conferência → “Depois de enviar” →
  “Algo deu errado?” → “Sobre o …” → cartão final (contatos) → índice. O passo a passo fica perto do começo; o que
  complementa o procedimento fica depois, em “Sobre”.
- **“Sobre o …”** (`#sobre`): complemento do passo a passo — quando usar (casos de uso), o que diz o ROD, exceções e
  como o pedido é analisado — mais as perguntas frequentes. As partes `sobre` e `faq` entram ali; cada item é um
  `<section class="pv2-sobre-item" id="…">` com `<h3>`. Título e frase em `sobre_titulo` e `sobre_lead` do .toml.
  O filtro essencial (“É esta a sua etapa?”, ficha do topo) continua antes dos passos.
- **“Depois de enviar”** (`#tramitacao`): por onde o pedido passa, desenhado pelo gerador a partir de `[[tramitacao]]`
  (`quem`, `titulo`, `texto`) e `[tramitacao_resultado]` (`deferido`, `indeferido`). Fluxo do Reajuste confirmado pela
  CCA: PROTOCOLO-BAT (recepção do campus) → Coordenação de Curso → se deferido, CCA executa no sistema. Não citar o
  art. 87 do ROD (decisão da CCA). Como consultar o andamento fica numa página só, `guias/sei-acompanhar-processo.html`
  (ver abaixo); os guias apontam para ela em vez de repetir.
- **Simulador** (`guias/simulador-sei.html`): cópia de treino do SEI, num arquivo só (HTML, CSS e JavaScript juntos;
  nada é enviado; `noindex`). Com `[simulador]` no .toml (`exemplo_detalhada`; nos `[[anexos]]`, `arquivo_exemplo`),
  a página do procedimento ganha “Praticar no simulador” e o gerador escreve o caso dele no simulador, entre os
  comentários `cenarios:inicio` e `cenarios:fim` (não edite esse trecho à mão). O endereço
  `simulador-sei.html?procedimento=<nome>` abre o treino com o exemplo do requerimento, o nome do anexo e um roteiro
  que cita os números dos passos do guia. Sem `?procedimento=`, é o treino geral. **Quando o SEI mudar uma tela,
  confira também o simulador** (ele imita as telas em HTML; não usa as capturas).
  Comportamentos combinados com a CCA: no computador, o requerimento abre como janela separada que **só fecha pelo X**;
  no celular, abre numa **segunda guia** (navegador simulado no alto, com o contador de guias) e só se volta pelo
  seletor de guias. O **botão Voltar** (o do celular de verdade ou a seta do navegador simulado) no peticionamento ou no
  requerimento **apaga o pedido no celular** (única penalidade, porque acontece na prática); no computador, só avisa.
  Cidade diferente de Baturité, tipo diferente de “Aluno: Requerimento Geral”, nível Público e hipótese diferente de
  Informação Pessoal geram **avisos que não impedem** de continuar (e uma conferência antes de assinar); cada aviso diz
  que é do simulador, porque o SEI de verdade não avisa.
- Lacunas: `{{chave}}` (valor do .toml), `{{passo:chave}}` (número do passo), `{{#se cond}}…{{/se}}` e
  `{{#se nao cond}}…{{/se}}` (condições: `anexos`, `um_anexo`, `varios_anexos`, `outro`). O gerador para com erro se
  faltar um valor, se um passo citado não existir ou se um id se repetir.
- Gerar: `python3 ferramentas/guias-especificos/gerar.py` (todas) ou `… gerar.py reajuste-matricula`. Precisa de
  Python 3.11 ou mais novo, sem instalar nada. **Antes de publicar:** `python3 ferramentas/guias-especificos/gerar.py
  --conferir` (diz se alguma página gerada ficou desatualizada) e `python3 ferramentas/conferir_links.py`.
- Cada passo tem `#passo-N` e também `#<chave>` (ex.: `#requerimento`, `#anexar`); os nomes antigos de cada página
  ficam em `[ancoras]` do .toml (no Reajuste: `#abrir-processo`, `#assinar`). As fases têm `#fase-1`…`#fase-4`.
- **Topo da página de procedimento:** aba “Procedimento acadêmico” sobre um cartão com título, `lead`, ficha e
  botões. A ficha vem de `[[ficha]]` no .toml (`icone`: pessoas, calendario, documento ou analise; `titulo`,
  `texto`, `nota` opcional, `id` opcional — no Reajuste, `#periodo` fica no item do prazo). Logo abaixo entra a parte
  `destaque` do .html, com a dúvida principal do procedimento (no Reajuste, “É esta a sua etapa?”, `#entenda`).
- **Cor dos procedimentos:** verde-petróleo (`--pv-proc*` em `guia-v2.css`, com valores para o tema escuro) significa
  “procedimento acadêmico”. Aparece só na aba, na ficha, em “É esta a sua etapa?”, nas fases e, no catálogo, no selo
  “Guia específico disponível” e na borda do cartão. Botões e links continuam no azul do site.
- **Texto por cima das telas:** as capturas comuns mostram valores neutros (“Nome do procedimento”, “Nome do
  documento”). Nas imagens listadas em `modelo/campos.json`, o gerador escreve por cima, na mesma posição, letra e cor,
  a especificação, o “Outro” do Solicito e o complemento do anexo (só quando há um anexo). A imagem é a mesma em todos
  os guias; a janela ampliada mostra o texto junto. `campos.json` é gerado por
  `python3 ferramentas/guias-especificos/medir_campos.py` (precisa de numpy, Pillow e opencv-python): **rode de novo
  quando trocar uma dessas capturas**, gere as páginas e confira as telas. Ficam com o valor neutro: as tabelas de
  anexos do celular (texto quebrado em três linhas), a tela do celular com a lista de Conferência aberta e o texto de
  exemplo da Especificação detalhada. Atenção: num procedimento que marca uma opção da lista em Solicito (não
  “Outro”), a tela da Especificação detalhada do computador ainda mostra “(X) Outro”; capture uma tela própria antes de
  publicar um guia assim.
- **Novo procedimento:** copie `reajuste-matricula.toml` e `.html` com o nome novo, troque os dados e as partes
  próprias, gere, confira a página e, no catálogo, marque “Guia específico disponível” (seção anterior).
- Os guias gerais (`sei-abrir-solicitacao-*`) ainda são escritos à mão: ao mudar um passo comum, mude nos dois
  lugares (ou, numa próxima etapa, passe os guias gerais também para o gerador).

## Acompanhar um processo (`guias/sei-acompanhar-processo.html`)

Página única sobre o que fazer depois de protocolar: caminho geral (PROTOCOLO-BAT → setor que analisa → CCA, se
deferido, no Q-Acadêmico ou no SuapEdu), número do processo e recibo, acesso integral enviado por e-mail pelo
PROTOCOLO-BAT, Lista de Andamentos (de baixo para cima, com exemplo fictício), resultado, Pesquisa Pública e o que
fazer se o processo não andar. Apontam para ela: o passo 10 dos guias gerais, `sei.html#acompanhar`, o último passo,
a tramitação e as perguntas dos guias específicos e a busca. Ao mudar algo sobre acompanhamento, mude aqui.

## Quando o Q-Acadêmico mudar (emissão de documentos)

Família de páginas com CSS compartilhado em `guias/assets/q-academico/documentos.css`:
- `guias/q-academico-documentos.html` (hub)
- `guias/q-academico-documentos-aluno.html`
- `guias/q-academico-aguardando-colacao.html`
- `guias/q-academico-egresso-tecnico.html`
- `guias/q-academico-egresso-superior.html`
- `guias/q-academico-especializacao.html`

Mudanças de layout/estilo dessa família: editar apenas o CSS compartilhado.

## Quando o SUAP/e-mail institucional mudar

- `guias/suapedu-primeiro-acesso.html`
- `guias/suapedu-principais-funcoes.html`
- `guias/suapedu-email-institucional.html`
- `guias/suapedu-email-celular.html`
- `guias/suapedu-email-senha.html`
- Os dois tutoriais em PDF (ver abaixo)

Pontos que precisam dizer a mesma coisa em todas essas páginas e nos PDFs:
- Prazo de **3 horas** depois de escolher o endereço (é o que o SUAP mostra; o portal do IFCE ainda cita 4 horas).
- A troca de senha depois desse prazo é **obrigatória, mesmo para quem já trocou a senha padrão**: a conta de
  e-mail é criada sem senha e só a troca posterior sincroniza.
- A conta é **desativada quando a matrícula deixa de estar ativa** (Ofício-Circular nº 4/2024/DGTI/REITORIA-IFCE).
  Com matrícula ativa, a reativação é por chamado no SUAP (`/centralservicos/abrir_chamado/345/`), com Campus
  "Reitoria" e Centro de Atendimento "Suporte e-mail" (orientação da CTI do Campus Baturité).
- Público do SuapEdu: ingressantes a partir de 2027.1, em qualquer curso, e os de 2026.2 de Administração e Eventos.

### Tutoriais em PDF do SuapEdu

Ficam em `guias/assets/suapedu/documentos/`; os textos editáveis, na subpasta `fonte/`:

| PDF | Fonte |
|---|---|
| `Tutorial_Primeiro_Acesso_SuapEdu.pdf` | `fonte/primeiro-acesso.html` |
| `Tutorial_Email_Institucional_Estudante.pdf` | `fonte/email-institucional.html` |

Para gerar de novo: edite a fonte, atualize a "Versão de ..." no topo, abra o arquivo no Chrome e use
Imprimir › Salvar como PDF (A4, margens "Nenhuma", "Gráficos de plano de fundo" ativado, sem cabeçalhos e rodapés).
Confira se continuam 3 páginas e salve com o mesmo nome, para não quebrar os botões "Baixar em PDF".

## A cada semestre (início do período letivo)

- [ ] Atualizar/remover o destaque temporário do Reajuste na `guias/index.html`
      (bloco `.temporary-reajuste-highlight` — há comentário no CSS indicando o trecho).
- [ ] Atualizar o Reajuste em `ferramentas/guias-especificos/procedimentos/reajuste-matricula.toml`
      (`periodo_letivo`, o prazo na `[[ficha]]` e `atualizacao`; os exemplos de texto e o exemplo do simulador
      usam `periodo_letivo`) e gerar de novo (a página e o caso do simulador mudam juntos).
- [ ] Revisar os links dos formulários (bit.ly) — testar se ainda apontam para o destino certo.
- [ ] Atualizar a linha "Última atualização: ..." no rodapé e nas notas das páginas alteradas.

## A cada renovação de matrícula do Técnico Integrado

Página: `guias/q-academico-renovacao-integrado.html` (endereço fixo — pode ser reutilizado
nas mensagens de todo semestre).

Público: veteranos do **Integrado em Comércio**, todos no Q-Acadêmico. O curso não terá novas
turmas. A partir de 2027.1, os ingressantes (inclusive o Integrado em Informática para Internet)
são matriculados no SuapEdu, e a renovação deles **não** segue esta página. Os veteranos que
ingressaram antes continuam no Q-Acadêmico.

A seção "Se você não renovar no prazo" cita o abandono (ROD, art. 163, III e parágrafo único) e
deixa claro que a CCA só o lança ao final do período letivo. Se essa prática mudar, revise o texto.

- [ ] Trocar período, prazo e início das aulas conforme o calendário do curso. Para achar
      todos os pontos: `grep -nE "20[0-9]{2}[./][12]|dezembro|janeiro|junho|julho" guias/q-academico-renovacao-integrado.html`
      (título, `<meta>`, hero, passo 3, passo 4, "Se você não renovar" e as duas telas reproduzidas).
- [ ] As telas de confirmação e o modelo de comprovante são **reproduções em HTML**
      (`.qa-tela` e `.qa-comprovante`): basta trocar o texto do período — não é preciso tirar prints novos.
- [ ] Regenerar o PDF `guias/assets/q-academico/documentos/Tutorial_Renovacao_Matricula_Integrado.pdf`
      imprimindo a própria página (Chrome › Imprimir › Salvar como PDF, com "Gráficos de plano de fundo" ativado).
- [ ] Na `guias/index.html`, atualizar o destaque e o atalho "Renovar matrícula (Integrado)" da linha
      "Mais procurados" (os dois têm `data-temporary-period-link="renovacao-integrado-..."`) no início
      do prazo e removê-los quando o prazo terminar. Os botões "Renovação de Matrícula (Integrado)"
      do card da home e do topo do hub do Q-Acadêmico são permanentes.
      Se os dois já tiverem sido removidos, copie o HTML da versão anterior da página (retirados depois de
      20/12/2026; o modelo está em `git show f4bcf45:guias/index.html`). O CSS deles foi mantido.
- [ ] As entradas da busca e o card do hub do Q-Acadêmico não têm datas: não precisam de ajuste.

## Botão "Pedido de Matrícula" em construção

Em `guias/index.html` e `guias/q-academico.html`, o botão "Pedido de Matrícula 2027.1/2026.2
(em construção)" está **sem link** (`<span class="... button-em-construcao">`). Quando o guia
ficar pronto, troque o `<span>` por `<a href="...">` e retire a classe `button-em-construcao`.

No SuapEdu (ingressantes de 2026.2 de Administração e Eventos), o mesmo padrão está no card
`#pedido-matricula` e no topo de `guias/suapedu.html`, e no card do SuapEdu da `guias/index.html`
("Pedido de Matrícula 2027.1 (em construção)"). A entrada da busca aponta para `suapedu.html#pedido-matricula`.

## Selo "Versão 2.0 (em construção)"

Fica ao lado do "Versão 1.0" no topo da `guias/index.html` e leva à página "Em breve"
(`o-que-vem-por-ai.html`). Quando a versão 2.0 sair, troque o "Versão 1.0" e retire o selo `.version-badge-next`.

## Ao adicionar página ou solicitação nova

- [ ] Incluir uma entrada em `guias/assets/busca.json` (título, url, sistema, descrição
      e palavras-chave em linguagem de estudante — inclua sinônimos e erros comuns).
- [ ] Se for uma solicitação nova em `sei-solicitacoes-disponiveis.html`, criar o cartão
      `<details class="pv2-pedido" id="...">` (o `id` fica no `<details>`, para o link direto da busca)
      — ver “Solicitações disponíveis e guias específicos”.

## Ao alterar qualquer página

- [ ] A data de "Última atualização" da página foi atualizada?
- [ ] As imagens novas têm `alt`, `loading="lazy"` e `width`/`height`?
- [ ] Testou no celular (Firefox e Chrome)?
- [ ] Os links internos continuam funcionando? Rode `python3 ferramentas/conferir_links.py` na raiz do
  repositório: ele confere links, imagens, trechos depois do “#” e os endereços do `busca.json`.

## Estatísticas de acesso

Painel do GoatCounter: https://cca-baturite.goatcounter.com
(login com a conta criada pela CCA — ver instruções no histórico do repositório).
