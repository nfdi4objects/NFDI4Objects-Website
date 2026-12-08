# Deployment: Build auf GitHub, Server holt fertige Website

```
push auf main ──► GitHub Action "Build & Deploy" (.github/workflows/build-deploy.yml)
(+ täglich 00:15)   Jekyll-Build, JSON-Prüfung, JS-Minifizierung
                      │
                      ▼
                    Branch "deploy" = fertige Website (_site)
                      │
                      │  GitHub-Webhook (push, ref = refs/heads/deploy)
                      ▼
Server: Webhook-Empfänger → n4o-site-pull.service → pull-site.sh
        git fetch deploy → Webroot aktualisieren
        (+ stündlich n4o-site-pull.timer als Sicherheitsnetz)
```

* Auf dem Server wird **nicht mehr gebaut** – kein Ruby, kein Jekyll nötig.
* Der Server braucht **keine Zugangsdaten** (öffentliches Repository, nur lesen).
* GitHub braucht **keinen Zugang** zum Server – der bestehende Webhook
  stößt nur das Abholen an.
* Der tägliche Build hält zeitabhängige Inhalte (kommende Events) aktuell.
* Pull Requests werden nur gebaut (Test), nicht veröffentlicht.

---

> ⚠️ **Reihenfolge beim Umstieg:** Sobald die neue `Gemfile`/`Gemfile.lock`
> (Dart Sass statt sassc, `bigdecimal`, `logger`) auf `main` ist, holt der
> **alte** Webhook sie auf den Server – und der alte Jekyll-Build dort findet
> die neuen Gems nicht mehr und bricht ab. Daher entweder die Umstellung
> unten direkt nach dem Merge durchführen, oder auf dem Server vorher einmal
> `bundle install` im alten Arbeitsverzeichnis ausführen.

## Einrichtung auf dem Server

Voraussetzung: `git` (≥ 2.20). Beispiele mit Webroot `/var/www/nfdi4objects`
und Benutzer `n4o-deploy` – beides in `n4o-site-pull.service` anpassen.

### 1. Erster Build auf GitHub

Nach dem Push auf `main` läuft die Action „Build & Deploy“ (Tab *Actions*).
Danach existiert der Branch `deploy`. Ohne diesen Branch schlägt Schritt 3 fehl.

### 2. Dateien installieren

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin n4o-deploy   # falls noch nicht vorhanden
sudo mkdir -p /opt/nfdi4objects/deploy /var/lib/nfdi4objects /var/www/nfdi4objects
sudo chown n4o-deploy: /var/lib/nfdi4objects /var/www/nfdi4objects
sudo install -m 755 server/deploy/pull-site.sh /opt/nfdi4objects/deploy/
sudo cp server/deploy/n4o-site-pull.service server/deploy/n4o-site-pull.timer /etc/systemd/system/
sudo systemctl daemon-reload
```

> **Tipp:** Für einen Umstieg ohne Ausfall ein **neues, leeres** Webroot
> verwenden (z.B. `/var/www/nfdi4objects`), erst befüllen und dann den
> Webserver darauf umstellen. Ein bestehendes Webroot mit altem Build würde
> veraltete Dateien behalten, die nicht mehr Teil der Website sind.

### 3. Erstes Abholen testen

```bash
sudo systemctl start n4o-site-pull.service
journalctl -u n4o-site-pull.service -n 20
ls /var/www/nfdi4objects        # index.html, assets/, en/, …
```

### 4. Webhook-Empfänger umstellen

Der bestehende GitHub-Webhook bleibt (URL und Secret unverändert). Nur der
Empfänger auf dem Server (`webhook_receiver.service`, gunicorn/Flask) wird durch
[`webhook_receiver.py`](webhook_receiver.py) aus diesem Ordner ersetzt. Er

* prüft die Signatur (`X-Hub-Signature-256` mit dem Webhook-Secret),
* reagiert **nur** auf Pushes in `refs/heads/deploy` dieses Repositorys –
  Pushes auf `main` werden ignoriert (dort ist der Build noch nicht fertig),
* baut nichts mehr, sondern startet nur `n4o-site-pull.service`,
* nimmt Anfragen auf jedem URL-Pfad an, die Webhook-URL in GitHub bleibt also gleich.

> Der alte Empfänger (`/home/ffricke/NFDI4Objects-Website-Deployment/webhook_receiver.py`)
> hat bei jeder signierten Anfrage auf `/webhook` nur `git pull origin main` in
> `/home/ffricke/NFDI4Objects-Website` ausgeführt; gebaut hat
> `jekyll_builder.service`. Beides entfällt mit der Umstellung.

```bash
# 1. Secret aus der alten Unit in eine eigene Datei verschieben (nur root lesbar)
sudo install -d -m 755 /etc/nfdi4objects      # sudoedit legt das Verzeichnis nicht an
sudoedit /etc/nfdi4objects/webhook.env        # Inhalt: WEBHOOK_SECRET=...
sudo chmod 600 /etc/nfdi4objects/webhook.env

# 2. Empfänger installieren (Flask und gunicorn sind bereits vorhanden)
sudo install -m 644 server/deploy/webhook_receiver.py /opt/nfdi4objects/deploy/

# 3. Der Empfänger (Benutzer ffricke) darf genau diesen einen Dienst starten
echo 'ffricke ALL=(root) NOPASSWD: /usr/bin/systemctl start --no-block n4o-site-pull.service' \
  | sudo tee /etc/sudoers.d/n4o-site-pull
sudo chmod 440 /etc/sudoers.d/n4o-site-pull && sudo visudo -c

# 4. Neue Unit einsetzen und neu starten
sudo cp server/deploy/webhook_receiver.service /etc/systemd/system/webhook_receiver.service
sudo systemctl daemon-reload
sudo systemctl restart webhook_receiver.service
journalctl -u webhook_receiver.service -n 20
```

Test: GitHub → *Settings → Webhooks* → Webhook → *Recent Deliveries* →
letzte Zustellung → **Redeliver**. Ein Push auf `main` erscheint im Log als
„ignoriert“, ein Push auf `deploy` als „Neuer Build … starte Abholen“.

**Hinweis:** Die neue Unit bindet gunicorn nur noch an `127.0.0.1:5000`.
GitHub erreicht den Empfänger über Caddy (`@webhook path /webhook` →
`reverse_proxy localhost:5000`, bereits im Caddyfile). In GitHub
(*Settings → Webhooks*) muss die Payload-URL daher
`https://www.nfdi4objects.net/webhook` lauten – falls dort noch
`http://…:5000/…` steht, die URL entsprechend ändern.

### 5. Sicherheitsnetz-Timer aktivieren

Falls eine Webhook-Zustellung fehlschlägt, holt der Timer stündlich ab:

```bash
sudo systemctl enable --now n4o-site-pull.timer
systemctl list-timers n4o-site-pull.timer
```

### 6. Caddy auf das neue Webroot umstellen

In `/etc/caddy/Caddyfile` im Block `www.nfdi4objects.net { … }` nur die
`root`-Zeile ändern (Redirects, `/webhook` usw. bleiben wie sie sind):

```caddy
    # alt: root * /home/ffricke/NFDI4Objects-Website/_site
    root * /var/www/nfdi4objects
```

Gleich im selben Schritt die Weiterleitung für die Formulare ergänzen
(direkt unter dem `@webhook`-Block, siehe `server/ticket-proxy/README.md`).
Dann prüfen und ohne Ausfall neu laden:

```bash
sudo -u caddy ls /var/www/nfdi4objects/index.html   # Caddy muss lesen dürfen
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
```

Zurück geht es genauso: alte `root`-Zeile wieder einsetzen, `reload`.

### 7. Alten Build abschalten

```bash
sudo systemctl disable --now jekyll_builder.service   # ggf. auch einen zugehörigen .timer
```

Ruby/Jekyll werden auf dem Server danach nicht mehr gebraucht. Wenn alles
ein paar Tage stabil läuft, können auch `/home/ffricke/NFDI4Objects-Website`
(alter Klon + `_site`) und `/home/ffricke/NFDI4Objects-Website-Deployment`
(alter Webhook-Empfänger) weg.

### 8. Sicherheits- und Cache-Header

Caddy schickt von sich aus keine Sicherheits-Header. In `/etc/caddy/Caddyfile`
im Block `www.nfdi4objects.net { … }` ergänzen:

```caddy
    # Sicherheits-Header für alle Antworten
    header {
        # Nur noch HTTPS (1 Jahr). Ohne includeSubDomains, solange nicht
        # sicher ist, dass alle Subdomains HTTPS können.
        Strict-Transport-Security "max-age=31536000"
        # Browser sollen Dateitypen nicht raten
        X-Content-Type-Options "nosniff"
        # Fremde Seiten bekommen nur die Domain als Referrer, nicht den Pfad
        Referrer-Policy "strict-origin-when-cross-origin"
        # Website darf nicht in fremde Seiten eingebettet werden (Clickjacking)
        X-Frame-Options "SAMEORIGIN"
        # Die Website braucht weder Kamera, Mikrofon noch Standort
        Permissions-Policy "camera=(), microphone=(), geolocation=()"
        # Server-Software nicht verraten
        -Server
    }

    # CSS/JS/Bilder/Fonts eine Stunde zwischenspeichern; danach fragt der
    # Browser per ETag nach, ob sich etwas geändert hat. (Länger nicht, weil
    # die Dateinamen bei Änderungen gleich bleiben.)
    @assets path /assets/*
    header @assets Cache-Control "public, max-age=3600"

    # Der Wissensgraph darf auch von anderen Websites per JavaScript geladen
    # werden (z.B. SPARQL-Werkzeuge im Browser). Nur diese eine Datei, nur
    # lesend – für den Rest der Website gibt es bewusst keinen CORS-Header.
    @knowledge_graph path /nfdi4objects.ttl
    header @knowledge_graph Access-Control-Allow-Origin "*"
```

Prüfen und ohne Ausfall neu laden:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
curl -sI https://www.nfdi4objects.net/ | grep -iE "strict-transport|x-content-type|referrer-policy|x-frame|permissions-policy"
curl -sI https://www.nfdi4objects.net/nfdi4objects.ttl | grep -i access-control   # -> access-control-allow-origin: *
curl -sI https://www.nfdi4objects.net/ | grep -i access-control                   # -> (nichts)
```

> Eine Content-Security-Policy (CSP) fehlt noch bewusst: Dafür müssen erst die
> Inline-Skripte (z.B. in `_includes/header.html`) in eigene Dateien wandern.

### 9. Weiterleitungen für geänderte Event-URLs

Sieben Events hatten fehlerhafte Permalinks und liegen seit der Korrektur unter
neuen Adressen:

* `/de/events/<name>/` → `/events/<name>/` (sechs Events)
* `/events/n4o_activity_20261211-CC_Digitale_Provenienzforschung.html`
  → `/events/n4o_activity_20261211-CC_Digitale_Provenienzforschung/`

Damit alte Links (Newsletter, Social Media, Kalender) weiter funktionieren, in
`/etc/caddy/Caddyfile` im Block `www.nfdi4objects.net { … }` ergänzen –
direkt in den Block, **nicht** in den `route { … }`-Block mit `try_files`
(Caddy führt `redir` auf oberster Ebene vor `route` und `handle` aus):

```caddy
    # Alte Event-URLs dauerhaft weiterleiten (301)
    @old_de_events path_regexp old_de_events ^/de/events/(.+)$
    redir @old_de_events /events/{re.old_de_events.1} permanent
    redir /events/n4o_activity_20261211-CC_Digitale_Provenienzforschung.html /events/n4o_activity_20261211-CC_Digitale_Provenienzforschung/ permanent
```

> **Erst eintragen, wenn der Build mit den neuen Adressen live ist.** Vorher
> gibt es die Seiten unter `/events/…` noch nicht, die Weiterleitung würde ins
> Leere führen.

Prüfen und neu laden:

```bash
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
curl -sI https://www.nfdi4objects.net/de/events/n4o_activity_20261120-varm2026/ | grep -iE "^HTTP|^location"
# -> 301, location: /events/n4o_activity_20261120-varm2026/
curl -sI https://www.nfdi4objects.net/events/n4o_activity_20261211-CC_Digitale_Provenienzforschung.html | grep -iE "^HTTP|^location"
```

### 10. Weiterleitungen der Veranstaltungsübersicht

Die Veranstaltungsübersicht liegt jetzt wie die News direkt unter
`/events/` bzw. `/en/events/` (vorher `/events/all/`). Die eigene
Workshop-Seite gibt es nicht mehr; die Workshops stehen in der Übersicht im
Abschnitt `#workshop`. Im Block `www.nfdi4objects.net { … }` ergänzen (wie in
Schritt 9 direkt im Block, nicht im `route { … }`):

```caddy
    # Alte Adressen der Veranstaltungsübersicht
    redir /events/all          /events/ permanent
    redir /events/all/         /events/ permanent
    redir /en/events/all       /en/events/ permanent
    redir /en/events/all/      /en/events/ permanent
    # Entfernte Workshop-Seite -> Workshops in der Übersicht
    redir /events/workshops    /events/#workshop permanent
    redir /events/workshops/   /events/#workshop permanent
    redir /en/events/workshops  /en/events/#workshop permanent
    redir /en/events/workshops/ /en/events/#workshop permanent
```

> **Erst eintragen, wenn der Build mit der Übersicht unter `/events/` live
> ist.** Vorher gibt es dort noch keine Seite, die Weiterleitung würde auf die
> Startseite (Fallback) führen.

```bash
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
curl -sI https://www.nfdi4objects.net/events/all/ | grep -iE "^HTTP|^location"
# -> 301, location: /events/
curl -sI https://www.nfdi4objects.net/events/workshops/ | grep -iE "^HTTP|^location"
# -> 301, location: /events/#workshop
```

---

## Betrieb

* **Sofort aktualisieren** (falls der Webhook nicht gegriffen hat):
  `sudo systemctl start n4o-site-pull.service`
* **Neu bauen ohne Commit:** GitHub → *Actions* → *Build & Deploy* → *Run workflow*.
* **Logs:** `journalctl -u n4o-site-pull.service`
* **Webhook-Zustellungen prüfen:** GitHub → *Settings → Webhooks* → Webhook →
  *Recent Deliveries* (dort auch „Redeliver“).
* **Zurück auf einen älteren Build:** Im Branch `deploy` hat jeder Build einen
  eigenen Commit. Auf dem Server:

  ```bash
  sudo -u n4o-deploy env GIT_DIR=/var/lib/nfdi4objects/site.git \
    sh -c 'git fetch --depth 20 origin deploy && git log --oneline FETCH_HEAD | head'
  sudo -u n4o-deploy env GIT_DIR=/var/lib/nfdi4objects/site.git git reset --hard <commit>
  sudo systemctl stop n4o-site-pull.timer   # sonst holt der Timer wieder den neuesten Stand
  ```

  Achtung: Der nächste Build (Push auf `main` oder nächtlicher Build) holt
  per Webhook wieder den neuesten Stand. Also zügig den Fehler in `main`
  beheben und danach den Timer wieder starten.

## Build-Optionen (`.github/workflows/build-deploy.yml`)

* `--future`: Inhalte mit einem `date:` in der Zukunft werden sofort
  veröffentlicht. Wer Beiträge zeitgesteuert erst ab ihrem Datum zeigen will,
  entfernt `--future` – der tägliche Build schaltet sie dann am Stichtag frei.
* Zeitplan des täglichen Builds: `cron: "15 23 * * *"` (UTC).
