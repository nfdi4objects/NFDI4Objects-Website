/**
 * NFDI4Objects – Karten nach Kategorie filtern
 * (z.B. /events/ nach Veranstaltungsart, /commons/ nach Herkunft)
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
 * Ohne JavaScript bleibt die Filterleiste verborgen und alle Karten sichtbar.
 */
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-card-filter]").forEach((bar) => {
    const grid = document.getElementById(bar.dataset.cardFilter);
    if (!grid) return;

    const buttons = bar.querySelectorAll("button[data-filter]");
    const cards = grid.querySelectorAll("[data-filter-tags]");
    const empty = bar.dataset.filterEmpty ? document.getElementById(bar.dataset.filterEmpty) : null;

    const apply = (filter) => {
      let visible = 0;
      cards.forEach((card) => {
        const tags = (card.dataset.filterTags || "").split(" ");
        const show = filter === "all" || tags.includes(filter);
        card.hidden = !show;
        if (show) visible++;
      });
      buttons.forEach((btn) => {
        const active = btn.dataset.filter === filter;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
      });
      if (empty) empty.hidden = visible > 0;
    };

    buttons.forEach((btn) => btn.addEventListener("click", () => apply(btn.dataset.filter)));
    bar.hidden = false;
  });
});
