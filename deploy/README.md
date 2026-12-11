# Run the review page on a new machine

The review page (`review/server.py`) lists the mods the scout found and records keep or skip.
It commits and pushes the decisions to this repo itself.
It needs `python3` (standard library only), `git`, systemd with user services, and Caddy if you want the `http://mods.localhost` name.

1. Clone the repo where the server will live, with a remote it can push to:

   ```bash
   git clone git@github.com:testy-cool/awesome-claude-code-mods.git ~/awesome-claude-code-mods
   cd ~/awesome-claude-code-mods
   git config user.name "<name>" && git config user.email "<email>"
   ```

2. Install and start the unit. It fills in this clone's path and the port:

   ```bash
   deploy/install.sh              # port 8130, unit mods-inbox
   MODS_PORT=8131 MODS_UNIT=mods-inbox-2 deploy/install.sh   # another port and name
   loginctl enable-linger "$USER" # keep it running when you are logged out
   ```

3. Add the route in `deploy/Caddyfile.snippet` to `/etc/caddy/Caddyfile`, then `sudo systemctl reload caddy`.
   The installer prints it with the port you chose.
   Without Caddy, open `http://127.0.0.1:8130/` directly.

4. Open `http://mods.localhost/`.

Remove it with `deploy/install.sh --uninstall` and delete the Caddy block.

## Push access

The server runs `git commit`, `git pull --rebase` and `git push` as the user that owns the unit, with prompts turned off.
So the clone's `origin` must accept a push with no password and no 1Password or terminal prompt:

- An SSH remote with a key the service can read. A deploy key with write access, added to this repo only, is enough.
  An agent socket that only exists in your desktop session is not available to a systemd service.
- Or an HTTPS remote with a stored credential, for example `gh auth setup-git` after `gh auth login`.

The server only ever stages `data/decisions.json` and `.claude-plugin/marketplace.json`.
Check the access before relying on it: `git push --dry-run` from the clone as that user.
`GET /api/status` shows whether the last commit, pull or push failed.
