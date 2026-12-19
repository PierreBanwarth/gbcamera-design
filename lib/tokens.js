// gbcamera-design — charte graphique (tokens issus du deck de présentation et du site).

export const TOKENS = {
  gb: { white: "#ffffff", light: "#aaaaaa", dark: "#555555", black: "#0d0d0d" },
  dmg: { green: "#9bbc0f", dim: "#6b8a0b" },
  ui: { bg: "#0b0e0c", card: "#171a17", line: "#2a2e2a", text: "#cfcfcf", hint: "#3a3f3a" },
};

/** Variables CSS prêtes à l'emploi (identiques à tokens/gb.css). */
export const CSS_VARIABLES =
  ":root {\n" +
  Object.entries(TOKENS.gb).map(([k, v]) => `  --gb-${k}: ${v};`).join("\n") + "\n" +
  `  --dmg: ${TOKENS.dmg.green};\n  --dmg-dim: ${TOKENS.dmg.dim};\n` +
  Object.entries(TOKENS.ui).map(([k, v]) => `  --${k}: ${v};`).join("\n") + "\n" +
  "}\n";
