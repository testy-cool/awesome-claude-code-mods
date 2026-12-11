#!/usr/bin/env bash
# Install the mod review page as a systemd user service from this clone.
# Usage: deploy/install.sh [--no-start] | deploy/install.sh --uninstall
# Environment (all optional):
#   MODS_PORT   port the page listens on, default 8130
#   MODS_UNIT   unit name without .service, default mods-inbox
#   MODS_PYTHON python3 to run it with, default /usr/bin/python3
#   MODS_UNIT_DIR where the unit file goes, default ~/.config/systemd/user
# It never edits a Caddyfile: it prints the route to add.
set -eu

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
port="${MODS_PORT:-8130}"
unit="${MODS_UNIT:-mods-inbox}"
python="${MODS_PYTHON:-}"
unit_dir="${MODS_UNIT_DIR:-${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user}"
file="$unit_dir/$unit.service"

if [ "${1:-}" = "--uninstall" ]; then
  systemctl --user disable --now "$unit.service" 2>/dev/null || true
  rm -f "$file"
  systemctl --user daemon-reload
  echo "removed $file"
  exit 0
fi

[ -f "$repo/review/server.py" ] || { echo "review/server.py not found in $repo" >&2; exit 1; }
case "$port" in ''|*[!0-9]*) echo "MODS_PORT must be a number" >&2; exit 1;; esac
if [ -z "$python" ]; then
  if [ -x /usr/bin/python3 ]; then python=/usr/bin/python3; else python="$(command -v python3)"; fi
fi
[ -x "$python" ] || { echo "no python3 found; set MODS_PYTHON" >&2; exit 1; }

# The server commits and pushes decisions itself, as this user.
git -C "$repo" rev-parse --abbrev-ref '@{u}' >/dev/null 2>&1 \
  || echo "warning: the checked-out branch has no upstream; clone the repo rather than copying it" >&2
[ -n "$(git -C "$repo" config user.email || true)" ] \
  || echo "warning: git user.name and user.email are not set; commits will fail" >&2

mkdir -p "$unit_dir"
sed -e "s|@REPO@|$repo|g" -e "s|@PYTHON@|$python|g" -e "s|@PORT@|$port|g" \
  "$repo/deploy/mods-inbox.service.in" > "$file"
echo "wrote $file"

systemctl --user daemon-reload
if [ "${1:-}" != "--no-start" ]; then
  systemctl --user enable --now "$unit.service"
  echo "started $unit.service on 127.0.0.1:$port"
fi

echo
echo "Add this route to your Caddyfile, then reload Caddy:"
sed "s|127.0.0.1:8130|127.0.0.1:$port|" "$repo/deploy/Caddyfile.snippet"
