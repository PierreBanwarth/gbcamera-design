#!/usr/bin/env python3
"""Générateur des assets graphiques gbcamera-design.

Reconstruit le logo GBCamera Android Manager en vectoriel et le rastérise :
  - logo/logo.svg                 : source vectorielle canonique (viewBox 512)
  - logo/logo-<N>.png             : exports PNG (superellipse transparente)
  - logo/android/                 : icône adaptative Android (vector drawables)
  - lib/palettes.js                : module ESM généré depuis palettes/palettes.json

Géométrie mesurée sur l'icône d'origine (icon-512.png) :
  - 4 quadrants : #ffffff, #aaaaaa, #555555, #000000 (palette "Black & White")
  - silhouette  : carré aux coins superellipse, empreinte 111/512, exposant n = 1.77
  - anneau      : quadrant central inversé (tones[i+2]), R extérieur 158, R intérieur 135

Usage :
  python tools/build_assets.py [--ref <icon-512.png>] [--palettes <palettes.json>]
"""
import argparse
import json
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---- paramètres canoniques (grille 512) -------------------------------------
GRID = 512.0
C = GRID / 2.0                     # centre
TONES = ["#ffffff", "#aaaaaa", "#555555", "#000000"]
CORNER = 111.0                     # empreinte du coin superellipse
EXPONENT = 1.77                    # exposant superellipse mesuré
RING_OUT = 158.0                   # rayon extérieur de l'anneau
RING_IN = 135.0                    # rayon intérieur

UI_TOKENS = {
    "gb": {"white": "#ffffff", "light": "#aaaaaa", "dark": "#555555", "black": "#0d0d0d"},
    "dmg": {"green": "#9bbc0f", "dim": "#6b8a0b"},
    "ui": {"bg": "#0b0e0c", "card": "#171a17", "line": "#2a2e2a",
           "text": "#cfcfcf", "hint": "#3a3f3a"},
}


def handle_len(n=EXPONENT, r=CORNER):
    """Longueur des poignées de Bézier pour un quart de superellipse.

    On impose que le point médian du Bézier cubique tombe sur la courbe
    au point à 45°. Retrouve 0.5523 pour n = 2 (cercle).
    """
    x_mid = r * (1.0 - 2.0 ** (-1.0 / n))
    return (4.0 * r - 8.0 * x_mid) / 3.0


def silhouette_path(grid=GRID, r=CORNER, n=EXPONENT):
    """Chemin SVG de la silhouette superellipse, coins en un seul cubic chacun."""
    c = handle_len(n, r)
    a = round(r, 1)        # début du coin sur les bords
    b = round(grid - r, 1)
    h = round(c, 1)        # longueur de poignée
    k = round(grid, 1)
    return (
        f"M {a},0 L {b},0 "
        f"C {b + h},0 {k},{a - h} {k},{a} "
        f"L {k},{b} "
        f"C {k},{b + h} {b + h},{k} {b},{k} "
        f"L {a},{k} "
        f"C {a - h},{k} 0,{b + h} 0,{b} "
        f"L 0,{a} "
        f"C 0,{a - h} {a - h},0 {a},0 Z"
    )


def ring_quarter_paths(grid=GRID, r_out=RING_OUT, r_in=RING_IN):
    """4 quartiers d'anneau (TL, TR, BR, BL) dans la grille donnée."""
    c = grid / 2.0
    o, i = round(r_out, 1), round(r_in, 1)
    left_o, top_o, right_o, bot_o = round(c - o, 1), round(c - o, 1), round(c + o, 1), round(c + o, 1)
    left_i, top_i, right_i, bot_i = round(c - i, 1), round(c - i, 1), round(c + i, 1), round(c + i, 1)
    return {
        "TL": f"M {left_o},{c} A {o},{o} 0 0 1 {c},{top_o} L {c},{top_i} A {i},{i} 0 0 0 {left_i},{c} Z",
        "TR": f"M {c},{top_o} A {o},{o} 0 0 1 {right_o},{c} L {right_i},{c} A {i},{i} 0 0 0 {c},{top_i} Z",
        "BR": f"M {right_o},{c} A {o},{o} 0 0 1 {c},{bot_o} L {c},{bot_i} A {i},{i} 0 0 0 {right_i},{c} Z",
        "BL": f"M {c},{bot_o} A {o},{o} 0 0 1 {left_o},{c} L {left_i},{c} A {i},{i} 0 0 0 {c},{bot_i} Z",
    }


def write_svg(path):
    sil = silhouette_path()
    ring = ring_quarter_paths()
    half = GRID / 2
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {int(GRID)} {int(GRID)}" role="img" aria-label="GBCamera Android Manager">
  <!-- gbcamera-design - logo canonique. Généré par tools/build_assets.py -->
  <defs>
    <clipPath id="silhouette"><path d="{sil}"/></clipPath>
  </defs>
  <g clip-path="url(#silhouette)">
    <rect x="0" y="0" width="{half}" height="{half}" fill="{TONES[0]}"/>
    <rect x="{half}" y="0" width="{half}" height="{half}" fill="{TONES[1]}"/>
    <rect x="0" y="{half}" width="{half}" height="{half}" fill="{TONES[2]}"/>
    <rect x="{half}" y="{half}" width="{half}" height="{half}" fill="{TONES[3]}"/>
    <path d="{ring['TL']}" fill="{TONES[3]}"/>
    <path d="{ring['TR']}" fill="{TONES[2]}"/>
    <path d="{ring['BR']}" fill="{TONES[0]}"/>
    <path d="{ring['BL']}" fill="{TONES[1]}"/>
  </g>
</svg>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def _inside_silhouette(ux, uy, r=CORNER, n=EXPONENT):
    g = GRID
    if ux < r and uy < r:
        return (r - ux) ** n + (r - uy) ** n <= r ** n
    if ux > g - r and uy < r:
        return (ux - (g - r)) ** n + (r - uy) ** n <= r ** n
    if ux < r and uy > g - r:
        return (r - ux) ** n + (uy - (g - r)) ** n <= r ** n
    if ux > g - r and uy > g - r:
        return (ux - (g - r)) ** n + (uy - (g - r)) ** n <= r ** n
    return True


def _pixel(ux, uy, fullbleed=False):
    """Couleur RGBA d'un point de la grille 512."""
    if not fullbleed and not _inside_silhouette(ux, uy):
        return (0, 0, 0, 0)
    idx = (1 if ux > C else 0) + (2 if uy > C else 0)
    d = math.hypot(ux - C, uy - C)
    if RING_IN <= d <= RING_OUT:
        idx = 3 - idx  # anneau = ton inversé du quadrant (blanc<->noir, clair<->sombre)
    rgb = tuple(int(TONES[idx][k:k + 2], 16) for k in (1, 3, 5))
    return (rgb[0], rgb[1], rgb[2], 255)


def render_png(size, fullbleed=False, ss=4):
    """Rastérise le logo à `size` px avec supersampling x `ss`."""
    big = size * ss
    im = Image.new("RGBA", (big, big))
    px = im.load()
    step = GRID / big
    for j in range(big):
        uy = (j + 0.5) * step
        for i in range(big):
            ux = (i + 0.5) * step
            px[i, j] = _pixel(ux, uy, fullbleed)
    return im.resize((size, size), Image.LANCZOS)


def write_android_vectors(outdir):
    """Icône adaptative : quadrants pleine surface + anneau à l'échelle de la fenêtre visible.

    Le launcher ne montre que les 72dp centraux du canevas 108dp (bleed 18dp).
    Le logo dessine l'anneau à 61.7% de l'icône ; pour qu'il apparaisse à
    61.7% de l'icône AFFICHÉE, il faut le porter à 61.7% x 72/108 = 41.1%
    du canevas (sinon il déborde visuellement à ~92%, trop grand).
    """
    half = 54
    vis = 72.0 / GRID          # facteur de réduction vers la fenêtre visible
    o = round(RING_OUT * vis, 2)
    i = round(RING_IN * vis, 2)
    c = 54.0
    lo, to, ro, bo = round(c - o, 2), round(c - o, 2), round(c + o, 2), round(c + o, 2)
    li, ti, ri, bi = round(c - i, 2), round(c - i, 2), round(c + i, 2), round(c + i, 2)
    fg = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- gbcamera-design : quadrants pleine surface, anneau a l'echelle de la fenetre visible (72dp) -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="{TONES[0]}" android:pathData="M0,0h{half}v{half}h-{half}z"/>
    <path android:fillColor="{TONES[1]}" android:pathData="M{half},0h{half}v{half}h-{half}z"/>
    <path android:fillColor="{TONES[2]}" android:pathData="M0,{half}h{half}v{half}h-{half}z"/>
    <path android:fillColor="{TONES[3]}" android:pathData="M{half},{half}h{half}v{half}h-{half}z"/>
    <path android:fillColor="{TONES[3]}" android:pathData="M{lo},{c} A{o},{o} 0 0 1 {c},{to} L{c},{ti} A{i},{i} 0 0 0 {li},{c} Z"/>
    <path android:fillColor="{TONES[2]}" android:pathData="M{c},{to} A{o},{o} 0 0 1 {ro},{c} L{ri},{c} A{i},{i} 0 0 0 {c},{ti} Z"/>
    <path android:fillColor="{TONES[0]}" android:pathData="M{ro},{c} A{o},{o} 0 0 1 {c},{bo} L{c},{bi} A{i},{i} 0 0 0 {ri},{c} Z"/>
    <path android:fillColor="{TONES[1]}" android:pathData="M{c},{bo} A{o},{o} 0 0 1 {lo},{c} L{li},{c} A{i},{i} 0 0 0 {c},{bi} Z"/>
</vector>
"""
    with open(os.path.join(outdir, "ic_launcher_foreground.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fg)
    bg = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- gbcamera-design : fond de l'icône adaptative -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="{UI_TOKENS['gb']['black']}" android:pathData="M0,0h108v108h-108z"/>
</vector>
"""
    with open(os.path.join(outdir, "ic_launcher_background.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(bg)


def write_palettes_lib(palettes, path):
    lines = ["// Généré par tools/build_assets.py depuis palettes/palettes.json — ne pas éditer à la main.",
             "export const PALETTES = ["]
    for p in palettes:
        cols = ", ".join(f'"{c}"' for c in p["palette"])
        lines.append(f'  {{ shortName: "{p["shortName"]}", name: "{p["name"]}",'
                     f' origin: "{p.get("origin", "")}", palette: [{cols}] }},')
    lines.append("];")
    lines.append("""
export function paletteByShortName(shortName) {
  return PALETTES.find((p) => p.shortName === shortName) || null;
}""")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def validate(ref_path, tol=3):
    """Compare le rendu 512 avec l'icône d'origine (tolérance AA incluse)."""
    mine = render_png(512)
    ref = Image.open(ref_path).convert("RGBA")
    mp, rp = mine.load(), ref.load()
    total = same = 0
    for y in range(0, 512, 2):
        for x in range(0, 512, 2):
            m, r = mp[x, y], rp[x, y]
            if m[3] > 200 and r[3] > 200:
                ux, uy = x + 0.5, y + 0.5
                d = math.hypot(ux - C, uy - C)
                # ignorer les bordures (AA 1px) : bords d'anneau et axes centraux
                if min(abs(d - RING_IN), abs(d - RING_OUT)) <= 2.0:
                    continue
                if abs(ux - C) <= 1.5 or abs(uy - C) <= 1.5:
                    continue
                total += 1
                if all(abs(a - b) <= tol for a, b in zip(m[:3], r[:3])):
                    same += 1
    return same, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default=os.path.join(ROOT, "..", "website",
                   "public", "presentation", "img", "icon-512.png"))
    ap.add_argument("--palettes", default=os.path.join(ROOT, "..", "android dev",
                   "GBCamera-Android-Manager", "app", "src", "main", "res", "raw", "palettes.json"))
    ap.add_argument("--skip-validate", action="store_true")
    ap.add_argument("--palettes-only", action="store_true",
                    help="ne régénérer que palettes/palettes.json et lib/palettes.js "
                         "(utilisé par le workflow CI : évite de réécrire les PNG "
                         "avec une version de Pillow différente)")
    args = ap.parse_args()

    logo_dir = os.path.join(ROOT, "logo")
    os.makedirs(logo_dir, exist_ok=True)

    if not args.palettes_only:
        write_svg(os.path.join(logo_dir, "logo.svg"))
        for size in (48, 192, 512):
            render_png(size).save(os.path.join(logo_dir, f"logo-{size}.png"))
        print("logo : logo.svg + PNG 48/192/512")

        write_android_vectors(os.path.join(logo_dir, "android"))
        print("logo/android : vector drawables adaptatifs")

        for dpi, size in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96),
                          ("xxhdpi", 144), ("xxxhdpi", 192)):
            d = os.path.join(logo_dir, "android", f"mipmap-{dpi}")
            os.makedirs(d, exist_ok=True)
            im = render_png(size)
            im.save(os.path.join(d, "ic_launcher.png"))
            im.save(os.path.join(d, "ic_launcher_round.png"))
        print("logo/android : mipmaps 48/72/96/144/192")

    with open(args.palettes, encoding="utf-8") as f:
        data = json.load(f)
    palettes = data["palettes"] if "palettes" in data and isinstance(data["palettes"], list) and \
        data["palettes"] and "palette" in data["palettes"][0] else data.get("state", {}).get("palettes", [])
    dest = os.path.join(ROOT, "palettes", "palettes.json")
    with open(dest, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"palettes": palettes}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    write_palettes_lib(palettes, os.path.join(ROOT, "lib", "palettes.js"))
    print(f"palettes : {len(palettes)} palettes copiées + lib/palettes.js")

    with open(os.path.join(ROOT, "tokens", "tokens.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(UI_TOKENS, f, indent=2)
        f.write("\n")
    css = ":root {\n"
    css += "".join(f"  --gb-{name}: {val};\n" for name, val in UI_TOKENS["gb"].items())
    css += f"  --dmg: {UI_TOKENS['dmg']['green']};\n  --dmg-dim: {UI_TOKENS['dmg']['dim']};\n"
    css += "".join(f"  --{name}: {val};\n" for name, val in UI_TOKENS["ui"].items())
    css += "}\n"
    with open(os.path.join(ROOT, "tokens", "gb.css"), "w", encoding="utf-8", newline="\n") as f:
        f.write(css)
    print("tokens : tokens.json + gb.css")

    if not args.skip_validate and os.path.exists(args.ref):
        same, total = validate(args.ref)
        pct = 100.0 * same / max(total, 1)
        print(f"validation vs icône d'origine : {same}/{total} pixels identiques ({pct:.2f} %)")
        if pct < 99.0:
            print("ECHEC : écart trop important avec l'icône d'origine", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
