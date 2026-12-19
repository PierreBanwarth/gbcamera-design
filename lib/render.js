// gbcamera-design — rendu canvas d'images 4 tons Game Boy Camera.

/**
 * Dessine des indices 2bpp (0-3) sur un canvas avec une palette.
 * indices : Uint8Array ou tableau, `width` pixels de large (hauteur déduite).
 * palette : tableau de 4 couleurs "#rrggbb".
 * opts.scale : facteur d'agrandissement (défaut 1, pas d'interpolation).
 */
export function indicesToCanvas(indices, width, palette, opts = {}) {
  const scale = opts.scale ?? 1;
  const height = Math.ceil(indices.length / width);
  const canvas = document.createElement("canvas");
  canvas.width = width * scale;
  canvas.height = height * scale;
  const ctx = canvas.getContext("2d");
  const img = ctx.createImageData(width, height);
  for (let i = 0; i < indices.length && i < width * height; i++) {
    const c = palette[indices[i] & 3];
    const r = parseInt(c.slice(1, 3), 16), g = parseInt(c.slice(3, 5), 16),
          b = parseInt(c.slice(5, 7), 16);
    img.data[i * 4] = r; img.data[i * 4 + 1] = g; img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  if (scale > 1) {
    const tmp = document.createElement("canvas");
    tmp.width = width; tmp.height = height;
    tmp.getContext("2d").putImageData(img, 0, 0);
    ctx.imageSmoothingEnabled = false;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(tmp, 0, 0, canvas.width, canvas.height);
  }
  return canvas;
}

/**
 * Échantillon horizontal d'une palette (4 bandes), en data URL PNG.
 * Utile pour des vignettes CSS background-image.
 */
export function paletteSwatchSVG(palette, { height = 24, border } = {}) {
  const w = height; // 4 carrés
  const rects = palette.map((c, i) =>
    `<rect x="${i * (w / 4)}" y="0" width="${w / 4}" height="${height}" fill="${c}"/>`).join("");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${height}"` +
    (border ? ` style="border:1px solid ${border}"` : "") + `>${rects}</svg>`;
}
