/**
 * NFDI4Objects – Karten nach Kategorie filtern
 * (z.B. /events/ nach Veranstaltungsart, /commons/ und /oers/ nach Herkunft
 * und optional nach Art)
 *
 * Markup:
 *   <div class="card-filter" data-card-filter="<id des Grids>"
 *        data-filter-empty="<id des Hinweises>" hidden>
 *     <button data-filter="all">Alle</button>
 *     <button data-filter="workshop">Workshop</button> …
 *   </div>
 *   <div id="<id des Grids>"> <article data-filter-tags="workshop talk"> … </div>
 *   <p id="<id des Hinweises>" hidden>Keine Treffer.</p>
 *
 * Mehrere Filterleisten dürfen dasselbe Grid steuern (z.B. Herkunft und Art);
 * eine Karte ist sichtbar, wenn sie zu der Auswahl in jeder Leiste passt.
 * Die Werte der Leisten sollten sich deshalb nicht überschneiden
 * (z.B. "areas" und "type-script").
 *
 * Ohne JavaScript bleiben die Filterleisten verborgen und alle Karten sichtbar.
 */
document.addEventListener("DOMContentLoaded", () => {
  const groups = new Map();
  document.querySelectorAll("[data-card-filter]").forEach((bar) => {
    const id = bar.dataset.cardFilter;
    if (!groups.has(id)) groups.set(id, []);
    groups.get(id).push(bar);
  });

  groups.forEach((bars, gridId) => {
    const grid = document.getElementById(gridId);
    if (!grid) return;

    const cards = grid.querySelectorAll("[data-filter-tags]");
    const emptyId = bars.map((b) => b.dataset.filterEmpty).find(Boolean);
    const empty = emptyId ? document.getElementById(emptyId) : null;
    const selected = new Map(bars.map((bar) => [bar, "all"]));

    const apply = () => {
      let visible = 0;
      cards.forEach((card) => {
        const tags = (card.dataset.filterTags || "").split(" ");
        const show = [...selected.values()].every((f) => f === "all" || tags.includes(f));
        card.hidden = !show;
        if (show) visible++;
      });
      bars.forEach((bar) => {
        bar.querySelectorAll("button[data-filter]").forEach((btn) => {
          const active = btn.dataset.filter === selected.get(bar);
          btn.classList.toggle("active", active);
          btn.setAttribute("aria-pressed", active ? "true" : "false");
        });
      });
      if (empty) empty.hidden = visible > 0;
    };

    bars.forEach((bar) => {
      bar.querySelectorAll("button[data-filter]").forEach((btn) => {
        btn.addEventListener("click", () => {
          selected.set(bar, btn.dataset.filter);
          apply();
        });
      });
      bar.hidden = false;
    });
  });
});
