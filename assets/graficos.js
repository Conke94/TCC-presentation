/* =====================================================================
   Funções comuns dos gráficos dos slides de métodos e resultados.
   Tudo em SVG, com as cores do tema "Periódico".
   ===================================================================== */
(function () {
  'use strict';
  const NS = 'http://www.w3.org/2000/svg';
  const G = {
    AMARELO: '#FCBC00', PRETO: '#0A0A0A', CINZA: 'rgba(10,10,10,.12)', CINZA2: 'rgba(10,10,10,.28)',
    TINTA2: 'rgba(10,10,10,.64)', TINTA3: 'rgba(10,10,10,.40)', LINHA: 'rgba(10,10,10,.16)',

    /* cria um elemento SVG filho de "pai" */
    el(pai, tag, at, txt) {
      const e = document.createElementNS(NS, tag);
      for (const k in at) e.setAttribute(k, at[k]);
      if (txt !== undefined) e.textContent = txt;
      pai.appendChild(e);
      return e;
    },

    /* número com vírgula decimal e sinal de menos tipográfico */
    fmt(v, casas = 3) {
      const s = Math.abs(v).toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
      return (v < 0 ? '−' : '') + s;
    },

    /* animação com desaceleração; fn recebe u de 0 a 1 */
    anima(ms, fn) {
      const t0 = performance.now();
      const f = () => {
        const u = Math.min(1, (performance.now() - t0) / ms);
        fn(1 - Math.pow(1 - u, 3));
        if (u < 1) requestAnimationFrame(f);
      };
      requestAnimationFrame(f);
    },

    /* mostra ou esconde um elemento (HTML ou SVG) com transição */
    ver(el, on) {
      if (!el) return;
      el.style.transition = 'opacity .45s ease';
      el.style.opacity = on ? 1 : 0;
    },

    /* liga as classes "on" (passo atual) e "feito" (passos anteriores) em elementos com data-de="n" */
    marcarPassos(n) {
      document.querySelectorAll('[data-de]').forEach(e => {
        const de = +e.dataset.de, ate = e.dataset.ate ? +e.dataset.ate : 99;
        G.ver(e, n >= de && n <= ate);
      });
    },

    /* barras horizontais: itens = [{rotulo, valor, desvio?, destaque?, nota?}]
       devolve uma função mostrar(lista de índices visíveis) */
    barrasH(svg, itens, op) {
      const o = Object.assign({ x0: 230, y0: 20, larg: 420, alt: 30, esp: 14, min: 0, max: 1, casas: 3, zero: 0,
                                rotuloLarg: 220, unidade: '' }, op);
      const x = v => o.x0 + (v - o.min) / (o.max - o.min) * o.larg;
      const linhaZero = G.el(svg, 'line', { x1: x(o.zero), x2: x(o.zero), y1: o.y0 - 6, y2: o.y0 + itens.length * (o.alt + o.esp) - o.esp + 6, stroke: G.PRETO, 'stroke-width': 1.5 });
      const els = itens.map((it, i) => {
        const y = o.y0 + i * (o.alt + o.esp);
        const g = G.el(svg, 'g', { opacity: 0 });
        g.style.transition = 'opacity .45s ease';
        G.el(g, 'text', { x: o.x0 - 14, y: y + o.alt / 2 + 5, 'text-anchor': 'end', 'font-size': 16, 'font-weight': it.destaque ? 600 : 400 }, it.rotulo);
        if (it.nota) G.el(g, 'text', { x: o.x0 - 14, y: y + o.alt / 2 + 22, 'text-anchor': 'end', 'font-size': 12, fill: G.TINTA2 }, it.nota);
        const r = G.el(g, 'rect', { x: x(o.zero), y, width: 0, height: o.alt, fill: it.destaque ? G.AMARELO : G.CINZA, stroke: G.PRETO, 'stroke-width': 1.2 });
        let barraErro = null;
        if (it.desvio) {
          barraErro = G.el(g, 'g', { opacity: 0 });
          const xa = x(it.valor - it.desvio), xb = x(it.valor + it.desvio), ym = y + o.alt / 2;
          G.el(barraErro, 'line', { x1: xa, x2: xb, y1: ym, y2: ym, stroke: G.PRETO, 'stroke-width': 1.6 });
          G.el(barraErro, 'line', { x1: xa, x2: xa, y1: ym - 7, y2: ym + 7, stroke: G.PRETO, 'stroke-width': 1.6 });
          G.el(barraErro, 'line', { x1: xb, x2: xb, y1: ym - 7, y2: ym + 7, stroke: G.PRETO, 'stroke-width': 1.6 });
        }
        const neg = it.valor < o.zero;
        const txt = (it.texto !== undefined ? it.texto : G.fmt(it.valor, o.casas) + (it.desvio ? ' ± ' + G.fmt(it.desvio, o.casas) : '')) + o.unidade;
        const xt = neg ? x(it.valor) - 8 : x(it.desvio ? it.valor + it.desvio : it.valor) + 8;
        const t = G.el(g, 'text', { x: xt, y: y + o.alt / 2 + 6, 'text-anchor': neg ? 'end' : 'start', 'font-size': 16, 'font-weight': 600, opacity: 0 }, txt);
        return { g, r, t, barraErro, it, mostrado: false };
      });
      function mostrar(idx) {
        els.forEach((e, i) => {
          const on = idx.includes(i);
          e.g.setAttribute('opacity', on ? 1 : 0);
          if (on && !e.mostrado) {
            e.mostrado = true;
            G.anima(700, u => {
              const v = o.zero + (e.it.valor - o.zero) * u, xa = x(Math.min(v, o.zero)), xb = x(Math.max(v, o.zero));
              e.r.setAttribute('x', xa); e.r.setAttribute('width', Math.max(0, xb - xa));
              if (u > .7) { e.t.setAttribute('opacity', 1); if (e.barraErro) e.barraErro.setAttribute('opacity', 1); }
            });
          }
          if (!on) { e.mostrado = false; e.t.setAttribute('opacity', 0); if (e.barraErro) e.barraErro.setAttribute('opacity', 0); }
        });
      }
      return { mostrar, x, els, linhaZero };
    },
  };
  window.G = G;
})();
