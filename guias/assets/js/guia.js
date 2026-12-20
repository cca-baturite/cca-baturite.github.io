/* Guias da CCA — guias passo a passo no novo visual (sei-cadastro-inicial.html, sei-recuperacao-de-senha.html,
   guias de abertura de solicitação e resumos visuais).
   - "Passo a passo" com "Mostrar: Tudo de uma vez / Uma parte por vez". O padrão vem da largura da tela
     (computador e tablet deitado: tudo; celular: uma parte por vez) e a escolha fica guardada neste aparelho
     (localStorage guias-cca:passos-mostrar; o trecho no <head> aplica antes do CSS).
     Em "Uma parte por vez" aparece um passo de cada vez, com "Passo X de N", os números dos passos e os
     botões "Passo anterior" / "Próximo". Os links #passo-N (inclusive os já enviados por e-mail e os do
     índice e da busca) abrem o passo certo nos dois modos. Os nomes antigos dos passos (ex.: #login, #anexos)
     ficam num <span class="pv2-ancora"> no começo do passo e também abrem o passo inteiro.
   - Conferência final (.pv2-conclusao): em "Uma parte por vez" aparece junto do último passo.
   - "Celular | Computador" e "Guia detalhado | Resumo visual" (.pv2-versoes): quem está num passo
     (endereço com #passo-N ou um nome antigo) vai para o mesmo passo na outra versão.
   - Imagens que ampliam: o link da imagem abre uma janela com a imagem e a legenda; "Fechar", Esc ou um
     toque fora da imagem fecham. Nas telas com o valor do procedimento escrito por cima (.pv2-tela-viva),
     a janela amplia a imagem junto com o texto.
   - "Algo deu errado?": cada problema é um cartão que abre e fecha (um aberto por vez). Ao abrir, o endereço
     da página passa a apontar para ele; um link com o id do problema (ex.: #duplicado) abre o cartão certo.
     Na impressão, todos saem abertos.
   - Botões "Copiar modelo" (atributo data-copy).
   - "Você vai usar: Celular | Computador" (.pv2-aparelho, em Solicitações disponíveis e nos guias específicos):
     guarda a escolha neste aparelho (localStorage guias-cca:aparelho; o trecho no <head> aplica antes do CSS).
     O que é de um aparelho só leva data-aparelho="celular" ou "computador" e o CSS esconde o do outro.
   - Solicitações disponíveis: cada pedido é um cartão que abre e fecha (como os problemas) e o campo
     "Filtrar esta lista" esconde os pedidos e as categorias que não combinam com as palavras digitadas.
   Sem JavaScript, todos os passos aparecem em sequência, os cartões abrem com um toque e cada imagem abre
   em outra página. */
(() => {
  const D = document, H = D.documentElement, CHAVE = 'guias-cca:passos-mostrar';
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const guarda = v => { try { localStorage.setItem(CHAVE, v); } catch (_) { /* navegação privada: vale só nesta visita */ } };
  /* Foco levado pelo script (leitores de tela anunciam o passo), sem o contorno de foco do teclado */
  function foca(el) {
    if (!el) return;
    el.setAttribute('tabindex', '-1');
    el.setAttribute('data-foco-programado', '');
    el.addEventListener('blur', () => el.removeAttribute('data-foco-programado'), { once: true });
    el.focus({ preventScroll: true });
  }

  /* ---------- Passo a passo ---------- */
  const caixa = D.getElementById('passos');
  const passos = caixa ? Array.from(caixa.querySelectorAll('.pv2-passo')) : [];
  const total = passos.length;
  if (total) {
    let atual = 1;
    /* A conferência final (.pv2-conclusao) conta como parte do último passo: em "Uma parte por vez" ela só aparece com ele. */
    const conclusao = D.querySelector('.pv2-conclusao');
    const numero = el => {
      if (!el || !el.closest) return 0;
      if (conclusao && conclusao.contains(el)) return total;
      const s = el.closest('.pv2-passo'); return s ? +s.dataset.passo : 0;
    };
    const titulo = n => { const t = passos[n - 1].querySelector('h3 > span:last-child'); return t ? t.textContent.trim() : 'Passo ' + n; };
    const partes = () => H.dataset.passos === 'partes';

    const barra = D.createElement('div');
    barra.className = 'pv2-passos-barra';
    barra.innerHTML = '<p aria-live="polite" class="pv2-passos-conta"></p><ol aria-label="Ir para o passo" class="pv2-passos-pontos">' +
      passos.map((p, i) => '<li><a href="#passo-' + (i + 1) + '" title="' + esc(titulo(i + 1)) + '"><span class="pv2-sr">Passo </span>' + (i + 1) + '</a></li>').join('') +
      '</ol>';
    (caixa.querySelector('.pv2-passos-intro') || caixa.querySelector('.pv2-comece-topo')).after(barra);
    const conta = barra.querySelector('.pv2-passos-conta'), pontos = Array.from(barra.querySelectorAll('a'));
    const nav = D.createElement('nav');
    nav.className = 'pv2-passos-nav';
    nav.setAttribute('aria-label', 'Navegação entre os passos');
    caixa.appendChild(nav);

    function mostraPasso(n) {
      atual = Math.min(Math.max(1, n || 1), total);
      const p = partes();
      passos.forEach((s, i) => { s.hidden = p && i + 1 !== atual; });
      if (conclusao) conclusao.hidden = p && atual !== total;
      barra.hidden = !p; nav.hidden = !p;
      conta.textContent = 'Passo ' + atual + ' de ' + total;
      pontos.forEach((a, i) => { if (i + 1 === atual) a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current'); });
      let h = '';
      if (atual > 1) h += '<a class="button button-secondary" href="#passo-' + (atual - 1) + '">← Passo anterior</a>';
      if (atual < total) h += '<a class="button button-primary" href="#passo-' + (atual + 1) + '">Próximo: ' + esc(titulo(atual + 1)) + ' →</a>';
      else {
        const conf = D.querySelector('.pv2-conclusao[id]'), prob = D.getElementById('problemas');
        h += '<p class="pv2-passos-fim">Este é o último passo.' +
          (conf ? ' Antes de terminar, faça a <a href="#' + conf.id + '">conferência final</a>.' : '') +
          (prob ? ' Algo deu errado? Veja <a href="#problemas">' + esc(prob.dataset.fimTexto || 'as mensagens e situações mais comuns') + '</a>.' : '') + '</p>';
      }
      h += '<button class="pv2-passos-todos" type="button">Ver todos os passos de uma vez</button>';
      nav.innerHTML = h;
    }
    function aplicaModo(modo) {
      H.dataset.passos = modo;
      D.querySelectorAll('.pv2-mostrar button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.modo === modo)));
      mostraPasso(atual);
    }
    /* Endereço com #passo-N (ou um trecho dentro de um passo): abre aquele passo. Outros endereços ficam com o navegador. */
    function rota(rolar) {
      let id = ''; try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { /* endereço inválido */ }
      const alvo = id && D.getElementById(id);
      const n = numero(alvo);
      if (!n) return;
      mostraPasso(n);
      if (!rolar) return;
      requestAnimationFrame(() => {
        const inteiro = alvo === passos[n - 1] || alvo.classList.contains('pv2-ancora');
        if (partes() && inteiro) barra.scrollIntoView({ block: 'start' }); else alvo.scrollIntoView({ block: 'start' });
        if (inteiro) foca(passos[n - 1].querySelector('h3'));
      });
    }
    window.addEventListener('hashchange', () => rota(true));
    D.addEventListener('click', e => {
      const a = e.target.closest('a[href^="#"]');
      if (a && a.hash && a.hash === location.hash) {
        let alvo = null; try { alvo = D.getElementById(decodeURIComponent(a.hash.slice(1))); } catch (_) { /* nada */ }
        if (numero(alvo)) { e.preventDefault(); rota(true); }
      }
    });
    D.querySelectorAll('.pv2-mostrar button').forEach(b => b.addEventListener('click', () => {
      const modo = b.dataset.modo;
      if (modo === H.dataset.passos) return;
      const antes = b.getBoundingClientRect().top;
      guarda(modo);
      aplicaModo(modo);
      window.scrollBy({ top: b.getBoundingClientRect().top - antes, left: 0, behavior: 'instant' });
    }));
    nav.addEventListener('click', e => {
      if (!e.target.closest('.pv2-passos-todos')) return;
      guarda('tudo');
      aplicaModo('tudo');
      const p = passos[atual - 1];
      p.scrollIntoView({ block: 'start' });
      foca(p.querySelector('h3'));
    });
    /* Outras versões deste guia: leva junto o passo em que a pessoa está */
    D.querySelectorAll('.pv2-versoes a:not([aria-current])').forEach(a => a.addEventListener('click', () => {
      let alvo = null; try { alvo = D.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { /* nada */ }
      const n = numero(alvo);
      if (n) a.href = a.href.split('#')[0] + '#passo-' + n;
    }));
    aplicaModo(H.dataset.passos === 'tudo' ? 'tudo' : 'partes');
    rota(!!location.hash);
    window.addEventListener('load', () => { if (location.hash) rota(true); }, { once: true });
  }

  /* ---------- Imagens que ampliam ---------- */
  const gatilhos = Array.from(D.querySelectorAll('figure a.image-zoom-trigger'));
  if (gatilhos.length && window.HTMLDialogElement) {
    const janela = D.createElement('dialog');
    janela.className = 'pv2-lightbox';
    janela.setAttribute('aria-labelledby', 'pv2-lightbox-legenda');
    janela.innerHTML = '<div class="pv2-lightbox-barra"><p class="pv2-lightbox-legenda" id="pv2-lightbox-legenda"></p>' +
      '<button class="pv2-lightbox-fechar" type="button">Fechar <span aria-hidden="true">×</span></button></div>' +
      '<div class="pv2-lightbox-area"><img alt=""/></div>';
    D.body.appendChild(janela);
    const img = janela.querySelector('img'), legenda = janela.querySelector('.pv2-lightbox-legenda'), fechar = janela.querySelector('.pv2-lightbox-fechar');
    const area = janela.querySelector('.pv2-lightbox-area');
    /* Tela com o valor do procedimento escrito por cima (.pv2-tela-viva, guias específicos): amplia o conjunto. */
    const limpaViva = () => area.querySelectorAll('.pv2-tela-viva').forEach(n => n.remove());
    gatilhos.forEach(a => a.addEventListener('click', e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      const mini = a.querySelector('img'), fig = a.closest('figure'), cap = fig ? fig.querySelector('figcaption') : null;
      const viva = a.querySelector('.pv2-tela-viva');
      limpaViva();
      img.hidden = !!viva;
      if (viva) {
        const copia = viva.cloneNode(true), ci = copia.querySelector('img');
        ci.removeAttribute('loading');
        ci.alt = mini ? mini.alt : '';
        area.appendChild(copia);
      } else img.src = a.getAttribute('href');
      img.alt = mini ? mini.alt : '';
      legenda.textContent = cap ? cap.textContent : (mini && mini.alt ? mini.alt : 'Imagem ampliada');
      janela.showModal();
      fechar.focus();
    }));
    fechar.addEventListener('click', () => janela.close());
    janela.addEventListener('click', e => { if (e.target === janela) janela.close(); });
    janela.addEventListener('close', () => { img.removeAttribute('src'); limpaViva(); });
  }

  /* ---------- Aparelho: "Você vai usar: Celular | Computador" ---------- */
  const escolhas = Array.from(D.querySelectorAll('[data-aparelho-escolha]'));
  if (escolhas.length) {
    const marca = () => escolhas.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.aparelhoEscolha === H.dataset.aparelho)));
    escolhas.forEach(b => b.addEventListener('click', () => {
      const antes = b.getBoundingClientRect().top;
      H.dataset.aparelho = b.dataset.aparelhoEscolha;
      try { localStorage.setItem('guias-cca:aparelho', H.dataset.aparelho); } catch (_) { /* navegação privada */ }
      marca();
      window.scrollBy({ top: b.getBoundingClientRect().top - antes, left: 0, behavior: 'instant' });
    }));
    marca();
  }

  /* ---------- Solicitações disponíveis: "Filtrar esta lista" ---------- */
  const campo = D.querySelector('[data-filtra-pedidos]');
  if (campo) {
    const itens = Array.from(D.querySelectorAll('details.pv2-pedido'));
    const cats = Array.from(D.querySelectorAll('.pv2-categoria'));
    const norm = t => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    const textos = itens.map(d => norm(d.textContent + ' ' + (d.dataset.busca || '')));
    const PARADAS = new Set('a o as os de da do das dos e em no na nos nas um uma para pelo pela com por meu minha quero preciso como fazer pedir solicitar'.split(' '));
    const conta = D.getElementById('pv2-pedidos-contagem'), vazio = D.querySelector('.pv2-filtro-vazio');
    const limpar = campo.parentNode.querySelector('.pv2-indice-limpar');
    const filtra = () => {
      const termos = norm(campo.value).split(/[^a-z0-9]+/).filter(t => t && !PARADAS.has(t));
      let n = 0;
      itens.forEach((d, i) => { const ok = termos.every(t => textos[i].includes(t)); d.hidden = !ok; if (ok) n++; });
      cats.forEach(c => { c.hidden = !c.querySelector('details.pv2-pedido:not([hidden])'); });
      if (limpar) limpar.hidden = !campo.value;
      if (vazio) vazio.hidden = !(termos.length && !n);
      if (conta) conta.textContent = termos.length ? (n === 1 ? '1 solicitação encontrada.' : n + ' solicitações encontradas.') : '';
    };
    const zera = () => { if (campo.value) { campo.value = ''; filtra(); } };
    campo.addEventListener('input', filtra);
    campo.addEventListener('keydown', e => {
      if (e.key === 'Escape') zera();
      if (e.key === 'Enter') {
        const vis = itens.filter(d => !d.hidden);
        if (vis.length === 1) { e.preventDefault(); vis[0].open = true; vis[0].scrollIntoView({ block: 'start' }); vis[0].querySelector('summary').focus(); }
      }
    });
    if (limpar) limpar.addEventListener('click', () => { zera(); campo.focus(); });
    /* Um link para um pedido ou categoria escondido pelo filtro (categorias do topo, busca, índice) limpa o filtro */
    const mostraAlvo = () => {
      let t = null; try { t = D.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { /* nada */ }
      if (t && (t.closest('[hidden]') || t.hidden)) zera();
    };
    window.addEventListener('hashchange', mostraAlvo);
    D.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a && a.hash === location.hash) mostraAlvo(); }, true);
    filtra();
  }

  /* ---------- Problemas (e pedidos) em cartões que abrem e fecham ---------- */
  const problemas = Array.from(D.querySelectorAll('details.pv2-problema, details.pv2-pedido'));
  if (problemas.length) {
    const doEndereco = () => { try { return D.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { return null; } };
    const cartaoDe = el => (el && el.closest ? el.closest('details.pv2-problema, details.pv2-pedido') : null);
    /* Um aberto por vez é feito aqui (o atributo name dos cartões faz o mesmo quando não há JavaScript);
       na impressão, todos abrem ao mesmo tempo. */
    let imprimindo = false;
    problemas.forEach(d => d.removeAttribute('name'));
    problemas.forEach(d => d.addEventListener('toggle', () => {
      if (!d.open || imprimindo) return;
      problemas.forEach(o => { if (o !== d) o.open = false; });
      const t = doEndereco();
      if (!(t && d.contains(t))) { try { history.replaceState(null, '', '#' + d.id); } catch (_) { /* nada */ } }
    }));
    const abre = rolar => {
      const t = doEndereco(), d = cartaoDe(t);
      if (!d) return;
      problemas.forEach(o => { if (o !== d) o.open = false; });
      d.open = true;
      if (rolar) requestAnimationFrame(() => t.scrollIntoView({ block: 'start' }));
    };
    window.addEventListener('hashchange', () => abre(true));
    D.addEventListener('click', e => {
      const a = e.target.closest('a[href^="#"]');
      if (a && a.hash && a.hash === location.hash && cartaoDe(doEndereco())) { e.preventDefault(); abre(true); }
    });
    abre(false);
    let abertos = null;
    window.addEventListener('beforeprint', () => { imprimindo = true; abertos = problemas.map(d => d.open); problemas.forEach(d => { d.open = true; }); });
    window.addEventListener('afterprint', () => {
      if (abertos) problemas.forEach((d, i) => { d.open = abertos[i]; });
      abertos = null;
      setTimeout(() => { imprimindo = false; }, 0);
    });
  }

  /* ---------- Copiar modelo ---------- */
  D.querySelectorAll('[data-copy]').forEach(b => b.addEventListener('click', async () => {
    const texto = b.getAttribute('data-copy');
    try {
      await navigator.clipboard.writeText(texto);
      const rotulo = b.dataset.rotulo || b.textContent;
      b.dataset.rotulo = rotulo;
      b.textContent = 'Copiado';
      setTimeout(() => { b.textContent = rotulo; }, 1600);
    } catch (_) { window.prompt('Copie o texto:', texto); }
  }));
})();
