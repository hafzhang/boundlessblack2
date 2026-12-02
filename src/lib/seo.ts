/** Shared SEO helpers and slug utilities. */

export function pageTitle(title: string, siteName = "Boundless Black 2 Guide"): string {
  // Keep titles under ~62 chars so Google does not truncate them.
  if (title.length + siteName.length + 3 > 62) return title;
  return `${title} | ${siteName}`;
}

export function pageDescription(desc: string): string {
  return desc;
}

// Type color lookup
export const TYPE_COLORS: Record<string, string> = {
  Normal: "#9fa19f",
  Fire: "#e62829",
  Water: "#2980ef",
  Electric: "#f0c040",
  Grass: "#389f29",
  Ice: "#75d0c1",
  Fighting: "#d56723",
  Poison: "#b041a9",
  Ground: "#915121",
  Flying: "#a890f0",
  Psychic: "#ef4179",
  Bug: "#91a119",
  Rock: "#6f5d4d",
  Ghost: "#704170",
  Dragon: "#5060e1",
  Dark: "#3b3531",
  Steel: "#60a1b8",
  Fairy: "#ef70ef",
};

// Rarity based on encounter rate
export function rarityClass(rate: number | null): string {
  if (rate === null) return "rarity-common";
  if (rate <= 5) return "rarity-very-rare";
  if (rate <= 15) return "rarity-rare";
  if (rate <= 30) return "rarity-uncommon";
  return "rarity-common";
}

// Format phase for URLs and display
export function phaseForUrl(phase: string): string {
  return phase.replace("unova-pre-game", "unova-pre-game").replace("unova-post-game", "unova-post-game");
}
