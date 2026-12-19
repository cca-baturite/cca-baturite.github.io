/* Guias da CCA — botão "Buscar" no cabeçalho e janela de busca em todos os guias.
   Usado pelas páginas do novo visual (portal-v2.css): o script procura o cabeçalho .pv2-header-in,
   acrescenta o botão e cria a janela. Sem JavaScript, nada aparece.

   De onde vêm os resultados:
   - assets/busca.json, o mesmo índice da busca da página inicial (t = título, u = endereço,
     s = sistema, d = descrição, k = palavras extras). Ao criar ou renomear uma orientação,
     atualize o busca.json.
   - na página do SEI, também os itens do "Índice de orientações" (#indice), para que todo
     assunto da página apareça mesmo sem entrada própria no busca.json.
   A pontuação é a mesma da página inicial: o título vale mais que as palavras extras e a
   descrição, e todas as palavras digitadas precisam aparecer (por isso a mensagem do SEI
   colada inteira encontra o item certo).
   Atalho: tecla "/" abre a busca (fora de campos de texto). */
(() => {
  const D = document;
  const cabecalho = D.querySelector('.pv2-header-in');
  if (!cabecalho || !window.HTMLDialogElement) return;

  const pagina = (location.pathname.split('/').pop() || 'index.html');
  const norm = t => (t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .replace(/e[\s-]+mail/g, 'email').replace(/[^a-z0-9\s]/g, ' ').replace(/\s+/g, ' ').trim();
  const VAZIAS = new Set(('a o e as os um uma de do da dos das em no na nos nas ao aos ou que por para pra com sem ser ter sou estou esta ja me se eu meu minha meus minhas vou quero queria preciso gostaria posso como faco fazer onde qual quais pelo pela').split(' '));
  const SUGESTOES = [
    ['Abrir um processo no SEI', 'abrir um processo no SEI'],
    ['Esqueci minha senha', 'esqueci minha senha'],
    ['O que posso solicitar?', 'o que posso solicitar'],
    ['Emitir documentos no Q-Acadêmico', 'emitir documentos no Q-Acadêmico'],
    ['Criar e-mail institucional', 'criar e-mail institucional']
  ];

  /* ---------- Botão no cabeçalho ---------- */
  const lupa = '<svg aria-hidden="true" fill="none" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.3" stroke="currentColor" stroke-width="1.9"/><path d="m15.3 15.3 4.6 4.6" stroke="currentColor" stroke-linecap="round" stroke-width="1.9"/></svg>';
  const botao = D.createElement('button');
  botao.type = 'button';
  botao.className = 'pv2-busca-btn';
  botao.id = 'pv2-busca-btn';
  botao.setAttribute('aria-haspopup', 'dialog');
  botao.title = 'Buscar nos guias (atalho: /)';
  botao.innerHTML = lupa + '<span>Buscar</span>';
  const a11y = cabecalho.querySelector('.pv2-a11y-btn');
  cabecalho.insertBefore(botao, a11y || null);

  /* ---------- Janela ---------- */
  const temIndice = !!D.querySelector('#indice .pv2-indice-grupo');
  const janela = D.createElement('dialog');
  janela.className = 'pv2-busca';
  janela.id = 'pv2-busca';
  janela.setAttribute('aria-labelledby', 'pv2-busca-titulo');
  janela.innerHTML =
    '<div class="pv2-busca-in">' +
      '<div class="pv2-busca-topo"><h2 id="pv2-busca-titulo">Buscar nos guias da CCA</h2>' +
        '<button class="pv2-busca-fechar" type="button">Fechar</button></div>' +
      '<div class="pv2-busca-campo">' + lupa +
        '<input aria-autocomplete="list" aria-controls="pv2-busca-lista" aria-describedby="pv2-busca-dica pv2-busca-status" aria-expanded="false" ' +
        'autocomplete="off" enterkeyhint="search" id="pv2-busca-campo" placeholder="Ex.: trancar matrícula, esqueci a senha, diploma…" role="combobox" spellcheck="false" type="search"/></div>' +
      '<p class="pv2-busca-dica" id="pv2-busca-dica">Digite com suas palavras ou cole a mensagem que apareceu na tela.</p>' +
      '<div aria-label="Mais procurados" class="pv2-busca-chips" role="group"><span>Mais procurados:</span>' +
        SUGESTOES.map(([rot, q]) => '<button data-q="' + q + '" type="button">' + rot + '</button>').join('') + '</div>' +
      '<ul aria-label="Resultados da busca" class="pv2-busca-lista" id="pv2-busca-lista" role="listbox"></ul>' +
      '<p aria-live="polite" class="pv2-sr" id="pv2-busca-status"></p>' +
      '<p class="pv2-busca-rodape">Não encontrou? ' +
        (temIndice ? '<a data-fecha href="#indice">Veja o índice de orientações do SEI</a> ou escreva' : 'Escreva') +
        ' para a CCA: <a href="mailto:cca.baturite@ifce.edu.br">cca.baturite@ifce.edu.br</a>.</p>' +
    '</div>';
  D.body.appendChild(janela);

  const campo = janela.querySelector('#pv2-busca-campo');
  const lista = janela.querySelector('#pv2-busca-lista');
  const status = janela.querySelector('#pv2-busca-status');
  const chips = janela.querySelector('.pv2-busca-chips');

  /* ---------- Dados ---------- */
  let dados = null, sel = -1, abridor = null;
  function local(u) {
    // "sei.html#x" vira "#x" quando a pessoa já está em sei.html (não recarrega a página)
    const [pag, frag] = u.split('#');
    return (frag !== undefined && (pag === pagina || pag === '')) ? '#' + frag : u;
  }
  async function carrega() {
    if (dados) return;
    let brutos = [];
    try {
      if (Array.isArray(window.GUIAS_BUSCA)) brutos = window.GUIAS_BUSCA;   // prévia offline
      else {
        const r = await fetch('assets/busca.json', { cache: 'no-cache' });
        if (!r.ok) throw new Error('busca.json');
        brutos = await r.json();
      }
    } catch (_) {
      status.textContent = 'A busca em todos os guias não pôde ser carregada.';
    }
    const vistos = new Set();
    dados = brutos.map(e => {
      const u = local(e.u); vistos.add(u);
      return { t: e.t, u, s: e.s, d: e.d || '', k: e.k || '' };
    });
    D.querySelectorAll('#indice .pv2-indice-grupo').forEach(g => {
      const grupo = (g.querySelector('h3') || {}).textContent || '';
      g.querySelectorAll('li a').forEach(a => {
        const u = local(a.getAttribute('href'));
        if (vistos.has(u)) return;
        vistos.add(u);
        // descrição: a frase de apoio do próprio item na página; nos casos do chamado, a pergunta da situação 2
        const href = a.getAttribute('href') || '';
        const alvo = href[0] === '#' ? D.getElementById(href.slice(1)) : null;
        const apoio = alvo && alvo.querySelector(':scope > summary .sei-sit-text > span, :scope > summary small');
        const pergunta = alvo && alvo.closest('.sei-test-result') && alvo.closest('.sei-sit-test').querySelector('legend');
        const d = apoio ? apoio.textContent : pergunta ? 'Situação 2 · ' + pergunta.textContent : grupo;
        dados.push({ t: a.textContent, u, s: 'SEI', d, k: a.parentElement.dataset.k || '' });
      });
    });
    dados.forEach(e => { e._t = norm(e.t); e._k = norm(e.k); e._d = norm(e.d); });
  }
  function pontua(e, termos, frase) {
    let p = 0;
    if (frase && e._t === frase) p += 20;
    else if (frase && e._t.startsWith(frase)) p += 10;
    else if (frase && e._t.includes(frase)) p += 6;
    for (const q of termos) {
      if (e._t === q) p += 8;
      else if (e._t.startsWith(q)) p += 5;
      else if (e._t.includes(q)) p += 4;
      else if (e._k.includes(q)) p += 2;
      else if (e._d.includes(q)) p += 1;
      else return 0;
    }
    return p;
  }

  /* ---------- Resultados ---------- */
  function limpaSelecao() { sel = -1; campo.removeAttribute('aria-activedescendant'); }
  function render(res, q) {
    lista.innerHTML = '';
    limpaSelecao();
    chips.hidden = !!q;
    if (!q) { campo.setAttribute('aria-expanded', 'false'); status.textContent = ''; return; }
    if (!res.length) {
      const li = D.createElement('li');
      li.className = 'pv2-busca-vazio';
      li.textContent = 'Nenhum resultado para “' + q + '”. Tente outra palavra ou uma palavra mais curta.';
      lista.appendChild(li);
      status.textContent = 'Nenhum resultado encontrado.';
    } else {
      res.forEach((e, i) => {
        const li = D.createElement('li');
        li.id = 'pv2-busca-opcao-' + i;
        li.setAttribute('role', 'option');
        li.setAttribute('aria-selected', 'false');
        const a = D.createElement('a');
        a.href = e.u;
        a.tabIndex = -1;
        const s = D.createElement('span'); s.className = 'pv2-busca-sistema'; s.textContent = e.s;
        const t = D.createElement('strong'); t.textContent = e.t;
        a.append(s, t);
        if (e.d) { const d = D.createElement('small'); d.textContent = e.d; a.append(d); }
        li.appendChild(a);
        li.addEventListener('mousemove', () => seleciona(i, false));
        lista.appendChild(li);
      });
      status.textContent = res.length + (res.length === 1 ? ' resultado encontrado.' : ' resultados encontrados.');
    }
    campo.setAttribute('aria-expanded', 'true');
  }
  function seleciona(i, rola) {
    const itens = lista.querySelectorAll('li[role="option"]');
    if (!itens.length) return;
    sel = (i + itens.length) % itens.length;
    itens.forEach((li, j) => li.setAttribute('aria-selected', j === sel ? 'true' : 'false'));
    campo.setAttribute('aria-activedescendant', itens[sel].id);
    if (rola !== false) itens[sel].scrollIntoView({ block: 'nearest' });
  }
  function busca() {
    const q = campo.value.trim();
    if (!q) { render([], ''); return; }
    const frase = norm(q);
    const termos = frase.split(' ').filter(t => t.length > 1 && !VAZIAS.has(t));
    if (!termos.length) { render([], ''); return; }
    const res = dados.map(e => [pontua(e, termos, frase), e]).filter(x => x[0] > 0)
      .sort((a, b) => b[0] - a[0] || (b[1].u[0] === '#') - (a[1].u[0] === '#') || a[1].t.localeCompare(b[1].t, 'pt-BR'))
      .map(x => x[1]);
    const titulos = new Set();   // mesmo título = mesmo assunto: fica o primeiro (nesta página, o desta página)
    const unicos = res.filter(e => !titulos.has(e._t) && titulos.add(e._t)).slice(0, 8);
    render(unicos, q);
  }

  /* ---------- Abrir e fechar ---------- */
  async function abre() {
    abridor = D.activeElement;
    if (!janela.open) janela.showModal();
    campo.focus();
    campo.select();
    await carrega();
    if (campo.value) busca();
  }
  function fecha() { if (janela.open) janela.close(); }
  janela.addEventListener('close', () => {
    const alvo = abridor && abridor !== D.body && D.contains(abridor) ? abridor : botao;
    if (!janela.dataset.navegando) alvo.focus();
    delete janela.dataset.navegando;
  });
  botao.addEventListener('click', abre);
  D.addEventListener('click', e => { if (e.target.closest('[data-abre-busca]')) { e.preventDefault(); abre(); } });
  janela.querySelector('.pv2-busca-fechar').addEventListener('click', fecha);
  janela.addEventListener('click', e => {
    if (e.target === janela) { fecha(); return; }               // clique fora do quadro
    const a = e.target.closest('a[href]');
    if (a && (a.closest('.pv2-busca-lista') || a.hasAttribute('data-fecha'))) {
      janela.dataset.navegando = '1';                           // o foco vai para o destino
      fecha();
    }
  });
  chips.addEventListener('click', async e => {
    const b = e.target.closest('button[data-q]');
    if (!b) return;
    campo.value = b.dataset.q;
    campo.focus();
    await carrega();
    busca();
  });
  campo.addEventListener('input', async () => { await carrega(); busca(); });
  campo.addEventListener('keydown', e => {
    const itens = lista.querySelectorAll('li[role="option"]');
    if (e.key === 'Escape') { e.preventDefault(); fecha(); return; }   // no campo de busca, Esc limparia o texto antes de fechar
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!itens.length) return;
      e.preventDefault();
      seleciona(e.key === 'ArrowDown' ? sel + 1 : sel - 1);
    } else if (e.key === 'Enter') {
      const alvo = itens[sel >= 0 ? sel : 0];
      if (alvo) { e.preventDefault(); alvo.querySelector('a').click(); }
    }
  });
  D.addEventListener('keydown', e => {
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey || janela.open) return;
    const t = e.target;
    if (t.closest && t.closest('input, textarea, select, [contenteditable="true"]')) return;
    e.preventDefault();
    abre();
  });
})();
