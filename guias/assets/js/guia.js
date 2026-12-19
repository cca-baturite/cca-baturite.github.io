/* Guias da CCA — guias passo a passo no novo visual (sei-cadastro-inicial.html, sei-recuperacao-de-senha.html).
   - "Passo a passo" com "Mostrar: Tudo de uma vez / Uma parte por vez". O padrão vem da largura da tela
     (computador e tablet deitado: tudo; celular: uma parte por vez) e a escolha fica guardada neste aparelho
     (localStorage guias-cca:passos-mostrar; o trecho no <head> aplica antes do CSS).
     Em "Uma parte por vez" aparece um passo de cada vez, com "Passo X de N", os números dos passos e os
     botões "Passo anterior" / "Próximo". Os links #passo-N (inclusive os já enviados por e-mail e os do
     índice e da busca) abrem o passo certo nos dois modos.
   - Imagens que ampliam: o link da imagem abre uma janela com a imagem e a legenda; "Fechar", Esc ou um
     toque fora da imagem fecham.
   - "Algo deu errado?": cada problema é um cartão que abre e fecha (um aberto por vez). Ao abrir, o endereço
     da página passa a apontar para ele; um link com o id do problema (ex.: #duplicado) abre o cartão certo.
     Na impressão, todos saem abertos.
   - Botões "Copiar modelo" (atributo data-copy).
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
    const numero = el => { const s = el && el.closest ? el.closest('.pv2-passo') : null; return s ? +s.dataset.passo : 0; };
    const titulo = n => { const t = passos[n - 1].querySelector('h3 > span:last-child'); return t ? t.textContent.trim() : 'Passo ' + n; };
    const partes = () => H.dataset.passos === 'partes';

    const barra = D.createElement('div');
    barra.className = 'pv2-passos-barra';
    barra.innerHTML = '<p aria-live="polite" class="pv2-passos-conta"></p><ol aria-label="Ir para o passo" class="pv2-passos-pontos">' +
      passos.map((p, i) => '<li><a href="#passo-' + (i + 1) + '" title="' + esc(titulo(i + 1)) + '"><span class="pv2-sr">Passo </span>' + (i + 1) + '</a></li>').join('') +
      '</ol>';
    caixa.querySelector('.pv2-comece-topo').after(barra);
    const conta = barra.querySelector('.pv2-passos-conta'), pontos = Array.from(barra.querySelectorAll('a'));
    const nav = D.createElement('nav');
    nav.className = 'pv2-passos-nav';
    nav.setAttribute('aria-label', 'Navegação entre os passos');
    caixa.appendChild(nav);

    function mostraPasso(n) {
      atual = Math.min(Math.max(1, n || 1), total);
      const p = partes();
      passos.forEach((s, i) => { s.hidden = p && i + 1 !== atual; });
      barra.hidden = !p; nav.hidden = !p;
      conta.textContent = 'Passo ' + atual + ' de ' + total;
      pontos.forEach((a, i) => { if (i + 1 === atual) a.setAttribute('aria-current', 'step'); else a.removeAttribute('aria-current'); });
      let h = '';
      if (atual > 1) h += '<a class="button button-secondary" href="#passo-' + (atual - 1) + '">← Passo anterior</a>';
      if (atual < total) h += '<a class="button button-primary" href="#passo-' + (atual + 1) + '">Próximo: ' + esc(titulo(atual + 1)) + ' →</a>';
      else h += '<p class="pv2-passos-fim">Este é o último passo.' + (D.getElementById('problemas') ? ' Algo deu errado? Veja <a href="#problemas">as mensagens e situações mais comuns</a>.' : '') + '</p>';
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
        const inteiro = alvo === passos[n - 1];
        if (partes() && inteiro) barra.scrollIntoView({ block: 'start' }); else alvo.scrollIntoView({ block: 'start' });
        if (inteiro) foca(alvo.querySelector('h3'));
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
    gatilhos.forEach(a => a.addEventListener('click', e => {
      if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      const mini = a.querySelector('img'), fig = a.closest('figure'), cap = fig ? fig.querySelector('figcaption') : null;
      img.src = a.getAttribute('href');
      img.alt = mini ? mini.alt : '';
      legenda.textContent = cap ? cap.textContent : (mini && mini.alt ? mini.alt : 'Imagem ampliada');
      janela.showModal();
      fechar.focus();
    }));
    fechar.addEventListener('click', () => janela.close());
    janela.addEventListener('click', e => { if (e.target === janela) janela.close(); });
    janela.addEventListener('close', () => img.removeAttribute('src'));
  }

  /* ---------- Problemas em cartões que abrem e fecham ---------- */
  const problemas = Array.from(D.querySelectorAll('details.pv2-problema'));
  if (problemas.length) {
    const doEndereco = () => { try { return D.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (_) { return null; } };
    const cartaoDe = el => (el && el.closest ? el.closest('details.pv2-problema') : null);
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
