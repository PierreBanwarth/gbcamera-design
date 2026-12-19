# AGENTS.md — gbcamera-design

Charte graphique et librairie JS **unifiées pour tous les projets
GBCamera** : logo vectoriel, 57 palettes Game Boy Camera, tokens de
design. Une seule source de vérité pour l'app Android, le site
pierrebanwarth.com et le deck de présentation. Deep dive :
`../gbcamera-knowledge/docs/repos/gbcamera-design.md`.

## Faits vérifiés (vérifier avant de supposer)

- `lib/` est une lib ESM native (`"type": "module"`), aucun build.
  Exports : `PALETTES`, `logoSVG`, `TOKENS`, `indicesToCanvas`, `GBCharts`, …
- **Fichiers générés — ne jamais éditer à la main** : `lib/palettes.js`
  (et `palettes/palettes.json` en amont) sont produits par
  `tools/build_assets.py` ; le chemin palettes par défaut du script
  pointe vers l'app Android (hors repo) — en local ou CI, passer
  `--palettes palettes/palettes.json --palettes-only`.
- CI `.github/workflows/ci.yml` : idempotence (rejouer
  `build_assets.py` sur les sources commitées ne doit rien changer,
  `git diff --exit-code`) + smoke ESM (57 palettes × 4 couleurs,
  `logoSVG()`).

## Contrats de flux (à ne pas casser)

- **Palettes : app → design** (l'app est la source de vérité) :
  `sync-palettes.yml` (cron lundi 05:33 UTC + `repository_dispatch`
  `palettes-changed` envoyé par la CI de l'app quand
  `res/raw/palettes.json` change) régénère `palettes/` + `lib/palettes.js`
  et commit si diff.
- **Branding : design → app + deck** : les exports logo (`logo/`,
  `logo/android/`) sont copiés à la main vers l'app (commit `7954330`)
  et le deck du site consomme maintenant les palettes via
  `sync-deck-palettes.yml` du repo personnal-website (05:45 UTC).
  Tout re-export du logo exige une re-copie manuelle côté app.
- **GBCharts : design → deck** : `lib/gbcharts.js` (ESM) est la source de
  vérité ; le deck du site charge une copie JS classique générée par
  `tools/presentation/tools/sync_deck_gbcharts.py` (repo website),
  synchronisée par le même workflow `sync-deck-palettes.yml`.

## Règles

1. Le repo doit rester idempotent : après régénération, `git diff`
   doit être vide, sinon le commit des sources ET du généré est
   décalé (la CI le détecte).
2. `lib/palettes.js` et `palettes/palettes.json` ne s'éditent jamais
   directement — passer par `tools/build_assets.py`.
3. Les sous-agents ne committent pas ; l'orchestrateur est le seul
   commetteur.
