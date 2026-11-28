import { $ } from "../../shared/lib/dom.js";

export function createHealthBadge() {
  const badge = $("healthBadge");

  async function check() {
    try {
      const res = await fetch("/api/health");
      const data = await res.json();
      badge.textContent = data.model || "ok";
      badge.className = "badge ok";
      badge.title = data.base_url || "";
    } catch {
      badge.textContent = "offline";
      badge.className = "badge bad";
    }
  }

  return { check };
}
