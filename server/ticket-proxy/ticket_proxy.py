#!/usr/bin/env python3
"""
NFDI4Objects Ticket-Proxy
=========================

Nimmt die Helpdesk- und Kommentar-Formulare der Website entgegen und legt
daraus Tickets in Zammad an. Der Zammad-API-Token bleibt dabei ausschließlich
auf dem Server – er steht weder im HTML noch im JavaScript der Website.

Der Browser schickt nur die Formularfelder an /api/ticket (gleiche Domain,
per Reverse-Proxy hierher weitergeleitet). Dieser Dienst
  * prüft Herkunft (Origin), Größe und Inhalt der Anfrage,
  * begrenzt die Anzahl der Tickets pro IP und insgesamt,
  * verwirft Spam-Bots über ein unsichtbares Honeypot-Feld,
  * baut die Zammad-Anfrage selbst zusammen (Gruppe nur aus fester Liste).

Nur Python-Standardbibliothek, keine Abhängigkeiten.
Konfiguration über Umgebungsvariablen – siehe README.md in diesem Ordner.
"""

import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ---------------------------------------------------------------------------
# Konfiguration
# ---------------------------------------------------------------------------

def _env_list(name, default):
    value = os.environ.get(name)
    if value is None:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


ZAMMAD_URL = os.environ.get("ZAMMAD_URL", "https://ticket.nfdi4objects.net").rstrip("/")
ZAMMAD_TOKEN = os.environ.get("ZAMMAD_TOKEN", "")
LISTEN_HOST = os.environ.get("TICKET_PROXY_HOST", "127.0.0.1")
LISTEN_PORT = int(os.environ.get("TICKET_PROXY_PORT", "8085"))

# Nur Formulare von diesen Origins werden angenommen.
ALLOWED_ORIGINS = _env_list(
    "ALLOWED_ORIGINS",
    ["https://www.nfdi4objects.net", "https://nfdi4objects.net"],
)

# Nur Verbindungen von diesen Adressen dürfen X-Real-IP setzen (Reverse-Proxy).
TRUSTED_PROXIES = set(_env_list("TRUSTED_PROXIES", ["127.0.0.1", "::1"]))

# Rate-Limits
RATE_PER_IP = int(os.environ.get("RATE_PER_IP", "5"))              # Tickets je IP …
RATE_PER_IP_WINDOW = int(os.environ.get("RATE_PER_IP_WINDOW", "600"))  # … in Sekunden
RATE_GLOBAL = int(os.environ.get("RATE_GLOBAL", "60"))             # Tickets gesamt …
RATE_GLOBAL_WINDOW = int(os.environ.get("RATE_GLOBAL_WINDOW", "3600"))  # … in Sekunden

# Absender für anonyme Kommentare (keine fremde Domain verwenden!)
ANON_EMAIL = os.environ.get("ANON_EMAIL", "anonym@nfdi4objects.net")
ANON_NAME = os.environ.get("ANON_NAME", "Anonym")

# Zammad-Gruppe für das Kommentarformular
COMMENT_GROUP = os.environ.get("COMMENT_GROUP", "Comment")

# Erlaubte Zammad-Gruppen für das Helpdesk-Formular.
# Muss zu den <option value="…"> in _pages/help.md und _pages/en/help.md passen.
HELPDESK_GROUPS = set(_env_list("HELPDESK_GROUPS", [
    "Technical Support",
    "Cross-Cutting-Topics",
    "Cooporation",
    "Revocation of Data Protection Agreement",
    "Public Relations",
    "Research Funding",
    "Field Data",
    "Remote Sensing",
    "GIS",
    "3D-Data",
    "Legacy Data",
    "Collection Data",
    "Natural Scientific Data",
    "Experimental Data",
    "Protecting/Conservation",
    "Long Time Data Storage",
    "Metadata & Vocabularies",
    "IT-Services",
    "Skills & Qualification",
    "Website",
    "Commons",
    "Service-Certification",
]))

MAX_BODY_BYTES = 64 * 1024
LIMITS = {"name": 100, "gname": 100, "email": 254, "subject": 200, "message": 10000}
EMAIL_RE = re.compile(r"^[^@\s<>\"',;]+@[^@\s<>\"',;]+\.[^@\s<>\"',;]{2,}$")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# ---------------------------------------------------------------------------
# Rate-Limiter (im Speicher, pro Prozess)
# ---------------------------------------------------------------------------

_lock = threading.Lock()
_per_ip = defaultdict(deque)
_global = deque()


def _allow(ip, now=None):
    now = now or time.monotonic()
    with _lock:
        for q, window in ((_per_ip[ip], RATE_PER_IP_WINDOW), (_global, RATE_GLOBAL_WINDOW)):
            while q and now - q[0] > window:
                q.popleft()
        if len(_per_ip[ip]) >= RATE_PER_IP or len(_global) >= RATE_GLOBAL:
            return False
        _per_ip[ip].append(now)
        _global.append(now)
        # Speicher aufräumen
        if len(_per_ip) > 10000:
            for key in [k for k, v in _per_ip.items() if not v]:
                del _per_ip[key]
        return True

# ---------------------------------------------------------------------------
# Validierung
# ---------------------------------------------------------------------------


class ValidationError(Exception):
    pass


def _clean(data, field, required=True, multiline=False):
    value = data.get(field, "")
    if not isinstance(value, str):
        raise ValidationError(f"invalid field: {field}")
    value = CONTROL_RE.sub("", value).strip()
    if not multiline:
        value = " ".join(value.split())
    if required and not value:
        raise ValidationError(f"missing field: {field}")
    if len(value) > LIMITS[field]:
        raise ValidationError(f"field too long: {field}")
    return value


def build_ticket(data):
    """Prüft die Formulardaten und baut daraus die Zammad-Anfrage."""
    if not isinstance(data, dict):
        raise ValidationError("invalid payload")

    form = data.get("form")
    if form == "helpdesk":
        group = data.get("category")
        if group not in HELPDESK_GROUPS:
            raise ValidationError("invalid category")
        anonymous = False
    elif form == "comment":
        group = COMMENT_GROUP
        anonymous = data.get("anonymous") is True
    else:
        raise ValidationError("invalid form")

    subject = _clean(data, "subject")
    message = _clean(data, "message", multiline=True)

    if anonymous:
        email, full_name = ANON_EMAIL, ANON_NAME
    else:
        email = _clean(data, "email")
        if not EMAIL_RE.match(email):
            raise ValidationError("invalid email")
        first = _clean(data, "gname", required=False)
        last = _clean(data, "name", required=False)
        full_name = " ".join(part for part in (first, last) if part)

    sender = f'"{full_name}" <{email}>' if full_name else email

    return {
        "title": subject,
        "group": group,
        "customer_id": "guess:" + email,
        "article": {
            "from": sender,
            "subject": subject,
            "body": message,
            "content_type": "text/plain",
            "sender": "Customer",
            "type": "web",
            "internal": False,
        },
    }


def create_ticket(ticket):
    request = urllib.request.Request(
        ZAMMAD_URL + "/api/v1/tickets",
        data=json.dumps(ticket).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": "Token token=" + ZAMMAD_TOKEN,
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode("utf-8"))
    return result.get("number")

# ---------------------------------------------------------------------------
# HTTP-Server
# ---------------------------------------------------------------------------


def log(message):
    print(message, file=sys.stderr, flush=True)


class Handler(BaseHTTPRequestHandler):
    server_version = "n4o-ticket-proxy"
    sys_version = ""

    def log_message(self, fmt, *args):  # Standard-Log ohne Formularinhalte
        log("%s %s" % (self.client_ip(), fmt % args))

    def client_ip(self):
        peer = self.client_address[0]
        if peer in TRUSTED_PROXIES:
            return self.headers.get("X-Real-IP", peer).strip()
        return peer

    def reply(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/healthz":
            self.reply(200, {"ok": True})
        else:
            self.reply(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?")[0].rstrip("/") not in ("/api/ticket", ""):
            return self.reply(404, {"error": "not found"})

        if ALLOWED_ORIGINS and self.headers.get("Origin") not in ALLOWED_ORIGINS:
            return self.reply(403, {"error": "origin not allowed"})

        if "application/json" not in self.headers.get("Content-Type", ""):
            return self.reply(415, {"error": "expected application/json"})

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length <= 0 or length > MAX_BODY_BYTES:
            return self.reply(413, {"error": "invalid request size"})

        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self.reply(400, {"error": "invalid json"})

        # Honeypot: für Menschen unsichtbares Feld – Bots füllen es aus.
        # Wir tun so, als wäre alles gut gegangen.
        if isinstance(data, dict) and data.get("website"):
            log(f"{self.client_ip()} honeypot triggered")
            return self.reply(200, {"number": None})

        try:
            ticket = build_ticket(data)
        except ValidationError as error:
            return self.reply(400, {"error": str(error)})

        if not _allow(self.client_ip()):
            return self.reply(429, {"error": "too many requests"})

        try:
            number = create_ticket(ticket)
        except urllib.error.HTTPError as error:
            detail = error.read(500).decode("utf-8", "replace")
            log(f"zammad error {error.code}: {detail}")
            return self.reply(502, {"error": "ticket system error"})
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            log(f"zammad unreachable: {error}")
            return self.reply(502, {"error": "ticket system unreachable"})

        log(f"{self.client_ip()} created ticket #{number} in group '{ticket['group']}'")
        return self.reply(201, {"number": number})


def main():
    if not ZAMMAD_TOKEN:
        log("ZAMMAD_TOKEN is not set – refusing to start.")
        sys.exit(1)
    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), Handler)
    log(f"ticket proxy listening on {LISTEN_HOST}:{LISTEN_PORT} -> {ZAMMAD_URL}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
