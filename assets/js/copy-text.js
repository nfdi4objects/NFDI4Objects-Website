/**
 * NFDI4Objects – Text in die Zwischenablage kopieren
 * Buttons mit data-copy-target="<id>" kopieren den Text des Elements mit
 * dieser ID (z.B. den Zitiervorschlag auf Commons-Seiten). Die Buttons sind
 * verborgen und werden nur eingeblendet, wenn die Clipboard-API verfügbar ist.
 */
document.addEventListener("DOMContentLoaded", () => {
  if (!navigator.clipboard) return;

  document.querySelectorAll("button[data-copy-target]").forEach((btn) => {
    const target = document.getElementById(btn.dataset.copyTarget);
    if (!target) return;

    const label = btn.querySelector("span") || btn;
    const original = label.textContent;

    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(target.textContent.replace(/\s+/g, " ").trim());
        label.textContent = btn.dataset.copiedLabel || original;
        setTimeout(() => { label.textContent = original; }, 2000);
      } catch (e) {
        /* Kopieren nicht erlaubt – Text bleibt markierbar */
      }
    });
    btn.hidden = false;
  });
});
