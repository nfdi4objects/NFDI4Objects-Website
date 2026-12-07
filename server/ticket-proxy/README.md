# Ticket-Proxy für Helpdesk- und Kommentarformulare

Die Formulare unter `/help/` und `/comment/` (DE/EN) legen Tickets in Zammad
(`ticket.nfdi4objects.net`) an. Früher stand dafür der Zammad-API-Token im
HTML der Seite – damit konnte ihn jede Besucherin und jeder Besucher auslesen
und die Zammad-API mit den Rechten dieses Accounts benutzen.

Jetzt gilt:

```
Browser ──POST /api/ticket──► Caddy ──► ticket_proxy.py ──Token──► Zammad
          (nur Formularfelder)     gleiche Domain   127.0.0.1:8085
```

* Der Token liegt **nur** in `/etc/nfdi4objects/zammad.env` auf dem Server.
* Der Proxy nimmt nur die Formularfelder an, prüft sie und baut die
  Zammad-Anfrage selbst. Die Zammad-Gruppe kommt aus einer festen Liste.
* Schutz vor Missbrauch: Origin-Prüfung, Größenlimits, Honeypot-Feld gegen
  Bots, Rate-Limit pro IP (Standard 5 Tickets / 10 min) und insgesamt
  (Standard 60 Tickets / Stunde).
* Der Website-Build braucht **keinen** Token mehr (`_plugins/env.rb` entfällt).

Der Ordner `server/` ist in `_config.yml` von Jekyll ausgeschlossen und wird
nicht mit der Website veröffentlicht.

---

## Einrichtung auf dem Server

### 1. Token erneuern

Der bisherige Token war öffentlich und muss als kompromittiert gelten.

1. In Zammad den alten Token löschen (Profil → Token-Zugriff).
2. Einen neuen Token mit **nur den nötigen Rechten** anlegen
   (`ticket.agent`, sonst nichts – kein `admin.*`).
   Der Agent braucht in allen Formular-Gruppen (siehe Liste in
   `ticket_proxy.py`, plus `Comment`) das Recht „create“.
3. Neuen Token eintragen:

```bash
sudoedit /etc/nfdi4objects/zammad.env
sudo chmod 600 /etc/nfdi4objects/zammad.env
```

```ini
ZAMMAD_TOKEN=hier-der-neue-token
# optional:
# ZAMMAD_URL=https://ticket.nfdi4objects.net
# ANON_EMAIL=anonym@nfdi4objects.net
# RATE_PER_IP=5
# RATE_GLOBAL=60
```

### 2. Proxy installieren

```bash
sudo mkdir -p /opt/nfdi4objects/ticket-proxy
sudo cp server/ticket-proxy/ticket_proxy.py /opt/nfdi4objects/ticket-proxy/
sudo cp server/ticket-proxy/ticket-proxy.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now ticket-proxy
curl -s http://127.0.0.1:8085/healthz     # -> {"ok": true}
```

Voraussetzung: Python 3.8 oder neuer (nur Standardbibliothek).

### 3. Caddy: `/api/ticket` weiterleiten

In `/etc/caddy/Caddyfile` im Block `www.nfdi4objects.net { … }` direkt unter
dem bestehenden `@webhook`-Block einfügen:

```caddy
    # Ticket-Proxy für Helpdesk-/Kommentarformulare
    @ticket {
        path /api/ticket
        method POST
    }
    handle @ticket {
        request_body {
            max_size 64KB
        }
        reverse_proxy 127.0.0.1:8085 {
            header_up X-Real-IP {remote_host}
        }
    }
```

Caddy führt `handle`-Blöcke vor dem `route { … }` mit den Redirects und
`try_files` aus – der Eintrag greift also, egal wo er im Block steht.
`X-Real-IP` braucht der Proxy für das Rate-Limit pro Besucher.

```bash
sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl reload caddy
```

### 4. Aufräumen

* Den Build auf dem Server (`jekyll_builder.service`) braucht
  `EnvironmentFile=/etc/nfdi4objects/zammad.env` nicht mehr – die Zeile kann
  dort entfernt werden.
* Formular einmal testen und in Zammad prüfen, ob das Ticket ankommt.
* Logs: `journalctl -u ticket-proxy -f` (es werden keine Formularinhalte geloggt).

---

## Konfiguration (Umgebungsvariablen)

| Variable | Standard | Bedeutung |
|---|---|---|
| `ZAMMAD_TOKEN` | – (Pflicht) | API-Token des Zammad-Agenten |
| `ZAMMAD_URL` | `https://ticket.nfdi4objects.net` | Zammad-Instanz |
| `ALLOWED_ORIGINS` | `https://www.nfdi4objects.net,https://nfdi4objects.net` | Erlaubte Herkunft der Formulare |
| `TICKET_PROXY_HOST` / `TICKET_PROXY_PORT` | `127.0.0.1` / `8085` | Adresse des Proxys |
| `TRUSTED_PROXIES` | `127.0.0.1,::1` | Nur von hier wird `X-Real-IP` akzeptiert |
| `RATE_PER_IP` / `RATE_PER_IP_WINDOW` | `5` / `600` s | Rate-Limit pro IP |
| `RATE_GLOBAL` / `RATE_GLOBAL_WINDOW` | `60` / `3600` s | Rate-Limit insgesamt |
| `ANON_EMAIL` / `ANON_NAME` | `anonym@nfdi4objects.net` / `Anonym` | Absender anonymer Kommentare |
| `COMMENT_GROUP` | `Comment` | Zammad-Gruppe für Kommentare |
| `HELPDESK_GROUPS` | Liste im Skript | Erlaubte Gruppen (kommagetrennt) |

**Wichtig:** Wenn im Helpdesk-Formular (`_pages/help.md`, `_pages/en/help.md`)
eine Kategorie hinzukommt oder umbenannt wird, muss sie auch in
`HELPDESK_GROUPS` (Skript oder Umgebungsvariable) ergänzt werden – sonst
lehnt der Proxy die Anfrage ab.
