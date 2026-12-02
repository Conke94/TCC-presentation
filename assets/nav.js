/* =====================================================================
   Navegação, escala do palco e controle de passos (comum a todos os slides)

   Teclado:
     → ou PageDown ........ próximo slide
     ← ou PageUp .......... slide anterior
     Home / End ........... primeiro / último slide
     ↓ / ↑ ................ próximo / anterior passo da animação (quando houver)
     1 a 9 ................ ir direto para um passo
   Tela cheia: use a tela cheia do navegador (F11; no Mac, Ctrl+Cmd+F),
   que continua ativa ao trocar de slide.
   ===================================================================== */
(function () {
  'use strict';
  const ORDEM = window.ORDEM || [];
  const arquivo = decodeURIComponent(location.pathname.split('/').pop() || '');
  const indice = ORDEM.indexOf(arquivo);

  function irSlide(k) {
    if (k >= 0 && k < ORDEM.length && k !== indice) location.href = ORDEM[k];
  }

  /* ------------------------------------------------ escala do palco */
  const ouvintes = [];
  const Palco = {
    escala: 1,
    aoRedimensionar(fn) { ouvintes.push(fn); },
    /* Prepara um <canvas> nítido em qualquer escala. Devolve o contexto já
       ajustado para desenhar em unidades do palco (pixels de 1280 x 720). */
    canvas(el) {
      const w = el.clientWidth || +el.getAttribute('width');
      const h = el.clientHeight || +el.getAttribute('height');
      const r = (window.devicePixelRatio || 1) * Palco.escala;
      el.width = Math.round(w * r);
      el.height = Math.round(h * r);
      const ctx = el.getContext('2d');
      ctx.setTransform(r, 0, 0, r, 0, 0);
      return { ctx, w, h };
    },
  };
  function ajustar() {
    const e = Math.min(window.innerWidth / 1280, window.innerHeight / 720);
    Palco.escala = e;
    document.documentElement.style.setProperty('--escala', e);
    ouvintes.forEach(fn => fn(e));
  }
  window.addEventListener('resize', ajustar);

  /* ------------------------------------------------ passos */
  const Passos = {
    ativo: false, atual: 0, total: 0, fn: null,
    registrar(total, fn, inicial) {
      this.ativo = true; this.total = total; this.fn = fn;
      document.querySelectorAll('[data-passo]').forEach(b =>
        b.addEventListener('click', () => this.ir(+b.dataset.passo)));
      document.querySelectorAll('[data-passo-ant]').forEach(b =>
        b.addEventListener('click', () => this.anterior()));
      document.querySelectorAll('[data-passo-prox]').forEach(b =>
        b.addEventListener('click', () => this.proximo()));
      this.ir(inicial || 1);
    },
    ir(n) {
      n = Math.max(1, Math.min(this.total, n));
      const antes = this.atual;
      this.atual = n;
      document.querySelectorAll('[data-passo]').forEach(b => {
        const k = +b.dataset.passo;
        b.classList.toggle('on', k === n);
        b.classList.toggle('feito', k < n);
      });
      if (this.fn) this.fn(n, antes);
    },
    proximo() { this.ir(this.atual + 1); },
    anterior() { this.ir(this.atual - 1); },
  };

  /* ------------------------------------------------ teclado */
  window.addEventListener('keydown', ev => {
    if (ev.altKey || ev.ctrlKey || ev.metaKey) return;
    const k = ev.key;
    if (k === 'ArrowRight' || k === 'PageDown') { ev.preventDefault(); irSlide(indice + 1); }
    else if (k === 'ArrowLeft' || k === 'PageUp') { ev.preventDefault(); irSlide(indice - 1); }
    else if (k === 'Home') { ev.preventDefault(); irSlide(0); }
    else if (k === 'End') { ev.preventDefault(); irSlide(ORDEM.length - 1); }
    else if (k === 'ArrowDown' && Passos.ativo) { ev.preventDefault(); Passos.proximo(); }
    else if (k === 'ArrowUp' && Passos.ativo) { ev.preventDefault(); Passos.anterior(); }
    else if (/^[1-9]$/.test(k) && Passos.ativo) { Passos.ir(+k); }
  });
  // Depois de clicar num botão ou controle, devolve o foco à página,
  // para as setas continuarem trocando de slide.
  document.addEventListener('pointerup', () => setTimeout(() => {
    const a = document.activeElement;
    if (a && a !== document.body && typeof a.blur === 'function') a.blur();
  }, 0));

  /* ------------------------------------------------ numeração e início */
  function numerar() {
    const total = String(ORDEM.length).padStart(2, '0');
    const n = indice >= 0 ? String(indice + 1).padStart(2, '0') : '--';
    document.querySelectorAll('.pag').forEach(el => { el.textContent = n + ' / ' + total; });
  }

  window.Palco = Palco;
  window.Passos = Passos;
  ajustar();
  numerar();
  const pronto = () => document.body.classList.add('pronto');
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(pronto);
    setTimeout(pronto, 600);
  } else pronto();
})();
