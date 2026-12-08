# NFDI4Objects Relaunch

Dieses Projekt ist eine vereinfachte, moderne Jekyll-Struktur für als Grundlage für den Relaunch der Website von NFDI4Objects.

## Build & Deployment

Die Website wird bei jedem Push auf `main` (und täglich) von der GitHub Action
[Build & Deploy](.github/workflows/build-deploy.yml) gebaut. Der fertige Build
landet im Branch `deploy`; der Push dorthin löst den GitHub-Webhook aus, und der
Webserver holt den Build ab.

* Einrichtung auf dem Server: [server/deploy/README.md](server/deploy/README.md)
* Helpdesk-/Kommentarformulare (Zammad): [server/ticket-proxy/README.md](server/ticket-proxy/README.md)

Lokal bauen:

```bash
bundle install
bundle exec jekyll serve --future
```

Vor dem Veröffentlichen prüft die Action den Build mit
[`scripts/check_site.py`](scripts/check_site.py): Defekte interne Links oder
ungültiges JSON-LD lassen den Build fehlschlagen, die Website bleibt dann auf
dem letzten Stand. Das Ergebnis steht in der Zusammenfassung des Laufs
(Tab *Actions*). Lokal nach `jekyll build`:

```bash
python3 scripts/check_site.py _site
```

Bekannte, noch nicht behebbare Links stehen in
[`scripts/known-broken-links.txt`](scripts/known-broken-links.txt).
Fremdbibliotheken (Suche, Icons, SPARQL-Editor) liegen selbst gehostet in
[`assets/vendor/`](assets/vendor/README.md).
