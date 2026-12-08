#!/bin/sh
# Holt den fertigen Website-Build aus dem GitHub-Branch "deploy" und legt ihn
# in das Webroot. Wird vom GitHub-Webhook (über n4o-site-pull.service) und
# stündlich vom Timer n4o-site-pull.timer gestartet.
#
# Das Git-Verzeichnis liegt AUSSERHALB des Webroots (GIT_DIR), damit niemals
# ein .git-Ordner über den Webserver erreichbar ist.
#
# Konfiguration über Umgebungsvariablen (siehe n4o-site-pull.service):
#   SITE_DIR  Webroot, in das die Website geschrieben wird
#   GIT_DIR   Git-Daten des Builds (außerhalb des Webroots)
#   REPO_URL  GitHub-Repository
#   BRANCH    Branch mit dem fertigen Build

set -eu

SITE_DIR="${SITE_DIR:-/var/www/nfdi4objects}"
GIT_DIR="${GIT_DIR:-/var/lib/nfdi4objects/site.git}"
REPO_URL="${REPO_URL:-https://github.com/nfdi4objects/NFDI4Objects-Website.git}"
BRANCH="${BRANCH:-deploy}"
export GIT_DIR

case "$SITE_DIR" in
  ""|/) echo "SITE_DIR ist ungültig: '$SITE_DIR'" >&2; exit 1 ;;
esac

# Nie zwei Läufe gleichzeitig (Webhook + Timer, oder schnell aufeinander
# folgende Builds). Ein zweiter Lauf wartet, bis der erste fertig ist, und
# holt dann ggf. den noch neueren Build.
mkdir -p "$(dirname "$GIT_DIR")"
exec 9>"$GIT_DIR.lock"
if ! flock -w 600 9; then
  echo "Ein anderer Lauf blockiert seit 10 Minuten – breche ab." >&2
  exit 1
fi

# Einmalige Einrichtung
if [ ! -f "$GIT_DIR/HEAD" ]; then
  echo "Initialisiere $GIT_DIR für $SITE_DIR"
  mkdir -p "$GIT_DIR" "$SITE_DIR"
  git init -q
  git config core.bare false
  git config core.worktree "$SITE_DIR"
  git remote add origin "$REPO_URL"
fi

git fetch -q --depth 1 origin "$BRANCH"
NEW="$(git rev-parse FETCH_HEAD)"
OLD="$(git rev-parse -q --verify HEAD || true)"

if [ "$NEW" = "$OLD" ]; then
  exit 0
fi

# Webroot auf den neuen Stand bringen. Dateien, die im Build gelöscht wurden,
# werden entfernt; Dateien, die nie Teil des Builds waren (z.B. .well-known/),
# bleiben unangetastet.
git reset -q --hard "$NEW"

echo "Website aktualisiert: ${OLD:-(leer)} -> $NEW ($(git log -1 --format=%s "$NEW"))"

# Alte Objekte gelegentlich aufräumen
git gc -q --auto
