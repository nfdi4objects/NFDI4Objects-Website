/**
 * NFDI4Objects – Filter für "Demnächst" auf /events/all/
 * Blendet Karten aus, deren data-event-types den gewählten Typ nicht enthält.
 * Ohne JavaScript bleibt die Filterleiste verborgen und alle Karten sichtbar.
 */
document.addEventListener("DOMContentLoaded", () => {
  const bar = document.querySelector(".events-filter");
  if (!bar) return;

  const buttons = bar.querySelectorAll("button[data-filter]");
  const cards = document.querySelectorAll(".events-upcoming-grid .event-card");
  const empty = document.querySelector(".events-filter-empty");

  const apply = (filter) => {
    let visible = 0;
    cards.forEach((card) => {
      const types = (card.dataset.eventTypes || "").split(" ");
      const show = filter === "all" || types.includes(filter);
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
