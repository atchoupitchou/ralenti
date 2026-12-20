// Maquette du thème clair : recolore une page en ligne, élément par élément.
module.exports = function lightify(P) {
  P = Object.assign({ bg: P.bg, panel: '#FFFFFF', panel2: P.panel2, line: '#D3DBD0', shadow: true }, P || {});
  const THEME = [
    [[10, 22, 16], P.bg], [[10, 23, 17], P.bg], [[17, 26, 22], P.bg], [[18, 31, 24], P.panel],
    [[19, 36, 27], P.panel], [[21, 34, 27], P.panel], [[28, 44, 35], P.panel2], [[36, 53, 43], '#E3E9E0'],
    [[38, 54, 45], '#D8DFD5'], [[44, 61, 51], '#CBD4C8'], [[58, 74, 64], '#B9C4B6'], [[58, 82, 69], '#B9C4B6'],
  ];
  const INK = '#0E1A14', INK2 = '#2B3A32', MUTED = '#55635B', GREEN = '#4A6B00', LIMEB = '#8DB600';
  const parse = (s) => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[, /]+/).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const theme = (c) => { let best = null, bd = 1e9; for (const [t, v] of THEME) { const d = Math.hypot(c.r - t[0], c.g - t[1], c.b - t[2]); if (d < bd) { bd = d; best = v; } } return bd < 16 ? best : null; };
  const isLime = (c) => c.g > 200 && c.r > 150 && c.r < 215 && c.b < 90;
  const lum = (c) => (0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b) / 255;
  const sat = (c) => (Math.max(c.r, c.g, c.b) - Math.min(c.r, c.g, c.b));
  const els = [...document.querySelectorAll('html, body, body *')];
  const info = new Map();
  for (const e of els) {
    const cs = getComputedStyle(e);
    info.set(e, { bg: parse(cs.backgroundColor), img: cs.backgroundImage, col: parse(cs.color), bt: parse(cs.borderTopColor), bb: parse(cs.borderBottomColor), bl: parse(cs.borderLeftColor), fill: parse(cs.fill), tag: e.tagName, tdc: parse(cs.textDecorationColor) });
  }
  // fond effectif d'origine
  const eff = (e) => { let n = e; while (n && n.nodeType === 1) { const i = info.get(n); if (i) { if (/url\(/.test(i.img)) return 'image'; if (i.bg && i.bg.a > 0.5) { if (theme(i.bg)) return 'theme'; if (isLime(i.bg)) return 'lime'; return lum(i.bg) > 0.6 ? 'light' : 'colour'; } if (i.bg && i.bg.a > 0.05 && lum(i.bg) < 0.1 && n !== e && n.closest && n.closest('figure, .th, [class*=thumb], [class*=card] img')) return 'image'; } n = n.parentElement; } return 'theme'; };
  for (const e of els) {
    const i = info.get(e); if (!i) continue;
    if (e.tagName === 'IMG' || e.tagName === 'VIDEO' || e.tagName === 'IFRAME') continue;
    const st = e.style;
    if (i.bg && i.bg.a > 0) { const t = theme(i.bg); if (t) { if (P.border && t === P.panel && e !== document.body && e !== document.documentElement && !e.closest('header.sb')) { e.dataset.pb = '1'; } st.setProperty('background-color', i.bg.a < 1 ? t + Math.round(i.bg.a * 255).toString(16).padStart(2, '0') : t, 'important'); } }
    if (/gradient/.test(i.img) && !/url\(/.test(i.img)) {
      // dégradés du thème : on les retire, sauf ceux posés sur une image
      if (!e.querySelector(':scope > img') && !e.closest('[class*=thumb], .th, figure')) st.setProperty('background-image', 'none', 'important');
    }
    const ctx = eff(e);
    if (ctx === 'theme' || ctx === 'light') {
      if (i.col) {
        let c = null;
        if (isLime(i.col)) c = GREEN; else if (sat(i.col) < 40) { const l = lum(i.col); if (l > 0.9) c = INK; else if (l > 0.75) c = INK2; else if (l > 0.4) c = MUTED; }
        else if (lum(i.col) > 0.6) c = INK2;
        if (c) st.setProperty('color', c, 'important');
      }
      for (const [k, v] of [['border-top-color', i.bt], ['border-bottom-color', i.bb], ['border-left-color', i.bl], ['border-right-color', i.bl]]) {
        if (!v || v.a === 0) continue; const t = theme(v); if (t) st.setProperty(k, P.line, 'important'); else if (isLime(v)) st.setProperty(k, LIMEB, 'important'); else if (sat(v) < 40 && lum(v) > 0.5) st.setProperty(k, '#C3CCC0', 'important');
      }
      if (e.dataset.pb) { st.setProperty('border', '1px solid ' + P.border, 'important'); }
      if (i.tdc && sat(i.tdc) < 40 && lum(i.tdc) > 0.2) st.setProperty('text-decoration-color', '#9AA79D', 'important');
      if (e instanceof SVGElement && i.fill && i.fill.a > 0) { if (sat(i.fill) < 40 && lum(i.fill) > 0.6) st.setProperty('fill', INK, 'important'); else if (theme(i.fill)) st.setProperty('fill', '#FFFFFF', 'important'); }
    }
    if (ctx === 'theme' || ctx === 'light') { const sh = getComputedStyle(e).boxShadow; if (sh && sh !== 'none') st.setProperty('box-shadow', P.shadow ? '0 1px 2px rgba(14,26,20,.08), 0 6px 18px rgba(14,26,20,.06)' : 'none', 'important'); }
  }
  document.documentElement.style.setProperty('color-scheme', 'light');
  // le bouton clair / sombre, dans la barre
  const lang = document.querySelector('header.sb .sb-lang, header.sb details, header.sb select');
  if (lang) {
    const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Passer en sombre');
    b.style.cssText = 'width:40px;height:40px;border-radius:50%;border:1px solid #C3CCC0;background:#fff;color:#0E1A14;display:inline-flex;align-items:center;justify-content:center;margin-inline-end:8px;flex:none;cursor:pointer';
    b.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4 7 7 0 1 0 20 14.5z"/></svg>';
    lang.parentElement.insertBefore(b, lang);
  }
  return true;
};
