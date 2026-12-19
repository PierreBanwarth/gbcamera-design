# gbcamera-design

Charte graphique et librairie JS **unifiées pour tous les projets GBCamera** : logo vectoriel, palettes Game Boy Camera, tokens de design. Une seule source de vérité pour l'app Android, le site [pierrebanwarth.com](https://pierrebanwarth.com) et la présentation.

Démo : https://pierrebanwarth.github.io/gbcamera-design/

## Contenu

| Dossier | Contenu |
|---|---|
| `logo/` | `logo.svg` (source canonique, viewBox 512), exports PNG 512/192/48 |
| `logo/android/` | Icône adaptative Android : `ic_launcher_foreground.xml` + `ic_launcher_background.xml` |
| `palettes/` | `palettes.json` — les 57 palettes de l'app (source : `res/raw/palettes.json`) |
| `tokens/` | `tokens.json` + `gb.css` — couleurs gb/dmg et UI du deck de présentation |
| `lib/` | Librairie ESM : `logo.js`, `palettes.js`, `tokens.js`, `render.js` |
| `tools/` | `build_assets.py` — régénère tout le contenu dérivé |

## Utilisation

### CDN (jsDelivr)

```js
import { logoSVG, PALETTES, TOKENS, indicesToCanvas } from
  "https://cdn.jsdelivr.net/gh/PierreBanwarth/gbcamera-design@main/lib/index.js";

const svg = logoSVG({ size: 128 });   // logo vectoriel paramétrable
```

### npm (dépendance git)

```bash
npm i PierreBanwarth/gbcamera-design
```

```js
import { logoSVG, PALETTES } from "gbcamera-design";
```

### CSS (charte)

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/PierreBanwarth/gbcamera-design@main/tokens/gb.css">
```

### Android

Copier `logo/android/ic_launcher_foreground.xml` et `ic_launcher_background.xml` dans
`app/src/main/res/drawable/` — voir le commit correspondant dans GBCamera-Android-Manager.

## Le logo

Redessiné en vectoriel depuis l'icône d'origine, avec la géométrie mesurée sur le PNG 512 :

- 4 quadrants : palette *Black & White* (`#ffffff`, `#aaaaaa`, `#555555`, `#000000`)
- anneau central : tons **inversé** par quadrant, rayons 158/135 (grille 512)
- silhouette : carré aux coins superellipse (empreinte 111, exposant n = 1,77)

`tools/build_assets.py` rastérise indépendamment cette géométrie et la **valide**
contre l'icône d'origine (99,9 % de pixels identiques hors bordures d'antialiasing).

## Régénérer les assets

```bash
python tools/build_assets.py            # logo SVG/PNG + Android + palettes + tokens
python tools/build_assets.py --skip-validate
```

`lib/palettes.js` est **généré** depuis `palettes/palettes.json` — ne pas éditer à la main.
