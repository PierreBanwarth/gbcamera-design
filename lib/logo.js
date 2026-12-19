// gbcamera-design — générateur du logo GBCamera Android Manager.
// Miroir JS de tools/build_assets.py : même géométrie mesurée sur l'icône d'origine.

export const TONES = ["#ffffff", "#aaaaaa", "#555555", "#000000"];

// Géométrie canonique (grille 512)
export const GEOMETRY = {
  grid: 512,
  corner: 111,     // empreinte du coin superellipse
  exponent: 1.77,  // exposant superellipse
  ringOut: 158,    // rayon extérieur de l'anneau
  ringIn: 135,     // rayon intérieur
};

function handleLen(corner, exponent) {
  // Poignée Bézier d'un quart de superellipse (0.5523*r pour un cercle)
  const xMid = corner * (1 - 2 ** (-1 / exponent));
  return (4 * corner - 8 * xMid) / 3;
}

export function silhouettePath({ grid = GEOMETRY.grid, corner = GEOMETRY.corner,
                                 exponent = GEOMETRY.exponent } = {}) {
  const h = handleLen(corner, exponent);
  const a = corner, b = grid - corner, k = grid;
  const f = (v) => v.toFixed(1);
  return `M ${f(a)},0 L ${f(b)},0` +
    ` C ${f(b + h)},0 ${k},${f(a - h)} ${k},${f(a)}` +
    ` L ${k},${f(b)}` +
    ` C ${k},${f(b + h)} ${f(b + h)},${k} ${f(b)},${k}` +
    ` L ${f(a)},${k}` +
    ` C ${f(a - h)},${k} 0,${f(b + h)} 0,${f(b)}` +
    ` L 0,${f(a)}` +
    ` C 0,${f(a - h)} ${f(a - h)},0 ${f(a)},0 Z`;
}

export function ringPaths({ grid = GEOMETRY.grid, ringOut = GEOMETRY.ringOut,
                            ringIn = GEOMETRY.ringIn } = {}) {
  const c = grid / 2, o = ringOut.toFixed(1), i = ringIn.toFixed(1);
  const lo = (c - ringOut).toFixed(1), ro = (c + ringOut).toFixed(1);
  const li = (c - ringIn).toFixed(1), ri = (c + ringIn).toFixed(1);
  return {
    TL: `M ${lo},${c} A ${o},${o} 0 0 1 ${c},${lo} L ${c},${li} A ${i},${i} 0 0 0 ${li},${c} Z`,
    TR: `M ${c},${lo} A ${o},${o} 0 0 1 ${ro},${c} L ${ri},${c} A ${i},${i} 0 0 0 ${c},${li} Z`,
    BR: `M ${ro},${c} A ${o},${o} 0 0 1 ${c},${ro} L ${c},${ri} A ${i},${i} 0 0 0 ${ri},${c} Z`,
    BL: `M ${c},${ro} A ${o},${o} 0 0 1 ${lo},${c} L ${li},${c} A ${i},${i} 0 0 0 ${c},${ri} Z`,
  };
}

/**
 * SVG complet du logo.
 * opts: { size (px), tones (4 couleurs), grid, corner, exponent, ringOut, ringIn }
 */
export function logoSVG(opts = {}) {
  const grid = opts.grid ?? GEOMETRY.grid;
  const tones = opts.tones ?? TONES;
  const half = grid / 2;
  const sil = silhouettePath(opts);
  const ring = ringPaths(opts);
  const id = "gbclip" + Math.random().toString(36).slice(2, 8);
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${grid} ${grid}"` +
    (opts.size ? ` width="${opts.size}" height="${opts.size}"` : "") +
    ` role="img" aria-label="GBCamera Android Manager">
<defs><clipPath id="${id}"><path d="${sil}"/></clipPath></defs>
<g clip-path="url(#${id})">
<rect x="0" y="0" width="${half}" height="${half}" fill="${tones[0]}"/>
<rect x="${half}" y="0" width="${half}" height="${half}" fill="${tones[1]}"/>
<rect x="0" y="${half}" width="${half}" height="${half}" fill="${tones[2]}"/>
<rect x="${half}" y="${half}" width="${half}" height="${half}" fill="${tones[3]}"/>
<path d="${ring.TL}" fill="${tones[3]}"/>
<path d="${ring.TR}" fill="${tones[2]}"/>
<path d="${ring.BR}" fill="${tones[0]}"/>
<path d="${ring.BL}" fill="${tones[1]}"/>
</g></svg>`;
}

/** Injecte le logo dans un élément du DOM. */
export function mountLogo(el, opts = {}) {
  el.innerHTML = logoSVG(opts);
  return el.firstElementChild;
}
