/* Guias da CCA — botão e painel "Acessibilidade" (tema e tamanho do texto).
   Usado pelas páginas do novo visual (portal-v2.css): o script procura o cabeçalho .pv2-header-in,
   acrescenta o botão e cria o painel logo abaixo do cabeçalho. Sem JavaScript, nada aparece.

   As escolhas ficam guardadas neste aparelho (localStorage):
     guias-cca:tema  = claro | escuro          (sem valor = Automático, segue o aparelho)
     guias-cca:texto = grande | muito-grande   (sem valor = Normal)
   O trecho curto no <head> de cada página aplica essas escolhas antes do CSS, para a página
   não "piscar" no tema errado. Este arquivo só cuida do painel e das mudanças feitas nele. */
(() => {
  const D = document, H = D.documentElement, PFX = 'guias-cca:';
  const cabecalho = D.querySelector('.pv2-header-in');
  if (!cabecalho) return;

  const gravar = (chave, valor) => {
    try {
      if (valor === null) localStorage.removeItem(PFX + chave);
      else localStorage.setItem(PFX + chave, valor);
    } catch (_) { /* navegação privada ou armazenamento bloqueado: vale só para esta visita */ }
  };
  const escuroNoAparelho = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function aplicaTema(pref) {
    H.dataset.temaPref = pref;
    const escuro = pref === 'escuro' || (pref === 'auto' && escuroNoAparelho && escuroNoAparelho.matches);
    H.dataset.tema = escuro ? 'escuro' : 'claro';
  }
  function aplicaTexto(valor) {
    if (valor === 'normal') delete H.dataset.texto;
    else H.dataset.texto = valor;
  }
  if (!H.dataset.temaPref) aplicaTema('auto');
  if (escuroNoAparelho) {
    const segue = () => { if (H.dataset.temaPref === 'auto') aplicaTema('auto'); };
    if (escuroNoAparelho.addEventListener) escuroNoAparelho.addEventListener('change', segue);
    else if (escuroNoAparelho.addListener) escuroNoAparelho.addListener(segue);
  }

  const icone = '<svg aria-hidden="true" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9.2" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="7.4" r="1.45" fill="currentColor"/><path d="M7.6 9.9 12 10.9l4.4-1M12 10.9v3.2m0 0-2.3 4m2.3-4 2.3 4" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7"/></svg>';

  const botao = D.createElement('button');
  botao.type = 'button';
  botao.className = 'pv2-a11y-btn';
  botao.id = 'pv2-a11y-btn';
  botao.setAttribute('aria-expanded', 'false');
  botao.setAttribute('aria-controls', 'pv2-a11y');
  botao.title = 'Acessibilidade: tema e tamanho do texto';
  botao.innerHTML = icone + '<span>Acessibilidade</span>';
  cabecalho.appendChild(botao);

  const painel = D.createElement('div');
  painel.id = 'pv2-a11y';
  painel.className = 'pv2-a11y';
  painel.hidden = true;
  painel.setAttribute('role', 'region');
  painel.setAttribute('aria-labelledby', 'pv2-a11y-titulo');
  painel.innerHTML =
    '<div class="pv2-wrap pv2-a11y-in">' +
      '<p class="pv2-a11y-titulo" id="pv2-a11y-titulo">Acessibilidade</p>' +
      '<div class="pv2-a11y-grupo"><span class="pv2-a11y-rotulo" id="pv2-rot-tema">Tema</span>' +
        '<div aria-labelledby="pv2-rot-tema" class="pv2-seg" data-pref="tema" role="group">' +
          '<button data-valor="auto" type="button">Automático</button>' +
          '<button data-valor="claro" type="button">Claro</button>' +
          '<button data-valor="escuro" type="button">Escuro</button>' +
        '</div>' +
        '<span class="pv2-a11y-dica">Automático segue a configuração do seu celular ou computador.</span></div>' +
      '<div class="pv2-a11y-grupo"><span class="pv2-a11y-rotulo" id="pv2-rot-texto">Tamanho do texto</span>' +
        '<div aria-labelledby="pv2-rot-texto" class="pv2-seg" data-pref="texto" role="group">' +
          '<button data-valor="normal" type="button">Normal</button>' +
          '<button data-valor="grande" type="button">Grande</button>' +
          '<button data-valor="muito-grande" type="button">Muito grande</button>' +
        '</div></div>' +
      '<p class="pv2-a11y-rodape">As escolhas ficam salvas neste aparelho.' +
        ' <button class="pv2-a11y-fechar" type="button">Fechar</button></p>' +
    '</div>';
  D.querySelector('.pv2-header').after(painel);

  function marcaEscolhas() {
    painel.querySelectorAll('.pv2-seg').forEach(grupo => {
      const atual = grupo.dataset.pref === 'tema' ? (H.dataset.temaPref || 'auto') : (H.dataset.texto || 'normal');
      grupo.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.valor === atual)));
    });
  }
  marcaEscolhas();

  function abre() { painel.hidden = false; botao.setAttribute('aria-expanded', 'true'); }
  function fecha(devolveFoco) {
    painel.hidden = true;
    botao.setAttribute('aria-expanded', 'false');
    if (devolveFoco) botao.focus();
  }
  botao.addEventListener('click', () => (painel.hidden ? abre() : fecha(false)));
  painel.addEventListener('click', e => {
    const b = e.target.closest('.pv2-seg button');
    if (b) {
      const pref = b.closest('.pv2-seg').dataset.pref, valor = b.dataset.valor;
      if (pref === 'tema') { aplicaTema(valor); gravar('tema', valor === 'auto' ? null : valor); }
      else { aplicaTexto(valor); gravar('texto', valor === 'normal' ? null : valor); }
      marcaEscolhas();
      return;
    }
    if (e.target.closest('.pv2-a11y-fechar')) fecha(true);
  });
  D.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !painel.hidden && (painel.contains(D.activeElement) || D.activeElement === botao)) fecha(true);
  });
})();
