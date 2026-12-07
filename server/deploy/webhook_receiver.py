"""
GitHub-Webhook-Empfänger für die NFDI4Objects-Website
=====================================================

Wird von gunicorn gestartet (webhook_receiver:app, siehe webhook-receiver.service).

Ablauf:
  push auf main  -> GitHub Action baut die Website -> Push in Branch "deploy"
  -> GitHub schickt dafür ein push-Event hierher -> wir starten das Abholen
     des fertigen Builds (n4o-site-pull.service / pull-site.sh).

Pushes auf andere Branches (auch main) werden bewusst ignoriert – dort ist
der Build noch nicht fertig.

Jede Anfrage wird über die Signatur (X-Hub-Signature-256, HMAC-SHA256 mit
WEBHOOK_SECRET) geprüft. Der URL-Pfad ist egal, damit die bestehende
Webhook-URL in GitHub unverändert bleiben kann.

Umgebungsvariablen:
  WEBHOOK_SECRET   (Pflicht) Secret aus GitHub → Settings → Webhooks
  WEBHOOK_REPO     erwartetes Repository (Standard: nfdi4objects/NFDI4Objects-Website)
  DEPLOY_BRANCH    Branch mit dem fertigen Build (Standard: deploy)
  PULL_COMMAND     Befehl zum Abholen (Standard:
                   sudo -n /usr/bin/systemctl start --no-block n4o-site-pull.service)
"""

import hashlib
import hmac
import json
import logging
import os
import shlex
import subprocess

from flask import Flask, jsonify, request

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("webhook")

SECRET = os.environ.get("WEBHOOK_SECRET", "").encode()
REPO = os.environ.get("WEBHOOK_REPO", "nfdi4objects/NFDI4Objects-Website")
DEPLOY_REF = "refs/heads/" + os.environ.get("DEPLOY_BRANCH", "deploy")
PULL_COMMAND = shlex.split(os.environ.get(
    "PULL_COMMAND",
    "sudo -n /usr/bin/systemctl start --no-block n4o-site-pull.service",
))

if not SECRET:
    raise RuntimeError("WEBHOOK_SECRET ist nicht gesetzt – Empfänger startet nicht.")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # GitHub-Payloads sind deutlich kleiner


def signature_ok(body: bytes) -> bool:
    header = request.headers.get("X-Hub-Signature-256", "")
    if not header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(SECRET, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header)


def parse_payload(body: bytes):
    # GitHub kann JSON oder form-encoded ("payload=…") schicken
    if request.mimetype == "application/x-www-form-urlencoded":
        return json.loads(request.form.get("payload", "{}"))
    return json.loads(body or b"{}")


def start_pull() -> bool:
    # Bei "systemctl start --no-block" kehrt der Befehl sofort zurück.
    # GitHub wartet höchstens 10 s auf die Antwort.
    try:
        result = subprocess.run(PULL_COMMAND, capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.TimeoutExpired) as error:
        log.error("Abholen konnte nicht gestartet werden: %s", error)
        return False
    if result.returncode != 0:
        log.error("Abholen fehlgeschlagen (%s): %s", result.returncode, result.stderr.strip())
        return False
    return True


@app.route("/", defaults={"path": ""}, methods=["POST"])
@app.route("/<path:path>", methods=["POST"])
def webhook(path):
    body = request.get_data(cache=True)
    if not signature_ok(body):
        log.warning("Ungültige Signatur von %s", request.remote_addr)
        return jsonify(error="invalid signature"), 403

    event = request.headers.get("X-GitHub-Event", "")
    delivery = request.headers.get("X-GitHub-Delivery", "-")

    try:
        payload = parse_payload(body)
    except (ValueError, TypeError):
        return jsonify(error="invalid payload"), 400

    if event == "ping":
        log.info("Ping von GitHub (%s)", delivery)
        return jsonify(ok=True, message="pong")

    if event != "push":
        return jsonify(ok=True, ignored=f"event {event}"), 202

    repo = (payload.get("repository") or {}).get("full_name", "")
    ref = payload.get("ref", "")
    if repo.lower() != REPO.lower():
        log.warning("Push aus unerwartetem Repository ignoriert: %s", repo)
        return jsonify(ok=True, ignored=f"repository {repo}"), 202
    if ref != DEPLOY_REF:
        log.info("Push auf %s ignoriert (warte auf %s)", ref, DEPLOY_REF)
        return jsonify(ok=True, ignored=f"ref {ref}"), 202

    commit = (payload.get("after") or "")[:8]
    log.info("Neuer Build %s in %s – starte Abholen (%s)", commit, ref, delivery)
    if not start_pull():
        return jsonify(error="pull could not be started"), 500
    return jsonify(ok=True, deploying=commit)


@app.get("/healthz")
def healthz():
    return jsonify(ok=True)
