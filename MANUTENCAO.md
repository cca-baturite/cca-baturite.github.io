# Manutenção do Portal de Guias da CCA

Checklist para manter o site coerente ao longo do tempo.

## Quando o SEI mudar uma tela ou fluxo

Atualizar **as quatro páginas juntas** (nunca só uma):

1. `guias/sei-abrir-solicitacao-celular.html`
2. `guias/sei-abrir-solicitacao-computador.html`
3. `guias/sei-resumo-visual-celular.html`
4. `guias/sei-resumo-visual-computador.html`

Se a mudança afetar cadastro ou senha, conferir também:
- `guias/sei-cadastro-inicial.html`
- `guias/sei-recuperacao-de-senha.html`
- `guias/sei-reajuste-matricula.html` (usa as mesmas telas de peticionamento)
- `guias/sei.html`, bloco `#problemas-de-acesso` (triagem de acesso — ver abaixo)

## Triagem de acesso ao SEI

A triagem fica em `guias/sei.html`, em três seções seguidas. Cada item tem uma âncora fixa,
usada nos e-mails da CCA, nos guias e na busca.

**“Qual é a sua situação no SEI?”** (`#problemas-de-acesso`): começa com duas entradas
(“Pela minha situação” → `#situacoes`; “Pela mensagem que apareceu” → `#mensagens`).

| Item | Âncora |
|---|---|
| Atalho: Já consigo entrar no SEI | `sei.html#situacao-com-acesso` |
| 1. Nunca fiz cadastro no SEI | `sei.html#situacao-sem-cadastro` |
| 2. Já fiz o cadastro, mas nunca consegui entrar | `sei.html#situacao-aguardando` |
| 3. Já entrei no SEI antes, mas esqueci a senha | `sei.html#situacao-senha` |
| 4. Não lembro se já fiz cadastro | `sei.html#situacao-nao-sei` |
| 5. Nenhuma dessas descreve o meu caso | `sei.html#situacao-outra` |

**“O SEI mostrou uma mensagem?”** (`#mensagens`): `#mensagem-ativacao`, `#mensagem-pendente`,
`#mensagem-usuario-cadastrado`, `#mensagem-duplicado`, `#mensagem-nova-senha`,
`#problema-email-cadastro`, `#problema-senha-nao-chegou`, `#problema-senha-nao-funciona`,
`#problema-nao-lembra-email`, `#problema-sem-acesso-email`, `#problema-sem-suap`.

**“Como abrir o chamado no SUAP”** (`#como-abrir-chamado`).

- **Não renomeie as âncoras**: links já enviados por e-mail deixariam de abrir o item certo.
- A triagem **só encaminha**: cada item diz em poucas linhas o que fazer e aponta para o trecho
  do guia com a explicação completa. Não copie procedimentos inteiros para cá.
- Os guias de cadastro e de senha têm só a lista compacta (`.sei-route-list`) apontando para cá.
- Estilo compartilhado: `guias/assets/css/sei-triagem.css`.
- Cada problema técnico fica em **um só guia**: mensagens do cadastro no guia de cadastro;
  senha e e-mail cadastrado no guia de senha. O outro guia apenas aponta.
- Canal do lado do SEI (liberação, conferência ou troca de e-mail, duplicidade, análise de
  acesso, casos que não se encaixam): chamado no SUAP “Solicitar acesso externo para discente”.
  E-mail no Q-Acadêmico: CCA. Na primeira tela do serviço, orientar a clicar em
  “Não encontrei nenhuma solução. Desejo abrir um novo chamado mesmo assim.”
- Ao mudar uma situação ou mensagem do SEI, revisar também as entradas correspondentes em
  `guias/assets/busca.json`.
- **Modelo de liberação em dois lugares:** o texto do chamado de liberação aparece no passo 5 de
  `sei-cadastro-inicial.html` e na situação 2 de `sei.html` (botão “Copiar modelo de liberação”).
  Ao mudar um, mudar o outro.
- **Link direto para os e-mails:** ao abrir qualquer item da triagem, o endereço da página passa a
  terminar com a âncora dele (ex.: `sei.html#situacao-aguardando`). Basta copiar da barra de endereço.
- Os avisos do SEI são citados literalmente (conferidos nas capturas dos guias):
  “Uma nova senha foi gerada e enviada para o e-mail informado” e
  “IMPORTANTE: As instruções para ativar o seu cadastro foram encaminhadas para o seu e-mail”.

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
- [ ] Conferir as datas citadas em `guias/sei-reajuste-matricula.html`.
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
- [ ] Se for uma solicitação nova em `sei-solicitacoes-disponiveis.html`, dar um `id`
      ao `<h3>` para permitir link direto da busca.

## Ao alterar qualquer página

- [ ] A data de "Última atualização" da página foi atualizada?
- [ ] As imagens novas têm `alt`, `loading="lazy"` e `width`/`height`?
- [ ] Testou no celular (Firefox e Chrome)?
- [ ] Os links internos continuam funcionando?

## Estatísticas de acesso

Painel do GoatCounter: https://cca-baturite.goatcounter.com
(login com a conta criada pela CCA — ver instruções no histórico do repositório).
