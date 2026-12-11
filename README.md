# show-up-today (Hermes plugin)

Installable Hermes plugin that adds **`/gym`** in CLI and messaging (Telegram, etc.).

Zero-token slash command: returns links to the **Show Up Today** adaptive training web app.

## What you get

| Command | Result |
|---------|--------|
| `/gym` | App + progress URLs |
| `/gym progress` | Progress dashboard URL only |
| `/gym status` | HTTP health check of those URLs |
| `/gym set base_url https://…` | Persist public base URL |
| `/gym help` | Usage |

## Install

From GitHub (recommended):

```bash
hermes plugins install pyrahmania/hermes-plugin-show-up-today --enable
# or:
hermes plugins install https://github.com/pyrahmania/hermes-plugin-show-up-today --enable
```

From a local checkout:

```bash
hermes plugins install file://$PWD --enable
```

Then reload the gateway so Telegram picks up the command menu:

```bash
# from SSH (not from inside the gateway chat process):
hermes gateway restart --system
# or in Telegram: /restart
```

Verify:

```bash
hermes plugins list
hermes plugins validate /path/to/hermes-plugin-show-up-today
```

Type `/gym` in Telegram or CLI.

## Configure base URL

Default is `http://127.0.0.1:8765` (fine on the same host). For phones off-VPN, set your VPS public URL:

```text
/gym set base_url http://YOUR.PUBLIC.IP:8765
```

Or env (gateway service):

```bash
SHOW_UP_BASE_URL=http://YOUR.PUBLIC.IP:8765
```

Plugin config keys (also via `ctx` / config schema): `base_url`, `app_path`, `progress_path`, `title`.

## Web app (separate)

This plugin only ships the **slash command**. The SPA + API live in the Show Up Today tree, typically:

```text
/root/Show-Up-Today/serve.py   # static + /api/log-set
```

Run / install service (on the host that serves the app):

```bash
# one-shot
PORT=8765 python3 /root/Show-Up-Today/serve.py

# or systemd unit template in unit/show-up-today.service
sudo cp unit/show-up-today.service /etc/systemd/system/
# edit WorkingDirectory / ExecStart paths if needed
sudo systemctl daemon-reload
sudo systemctl enable --now show-up-today
```

Open firewall / security group for TCP **8765** if you use a public IP.

## Conflict with quick_commands

If `config.yaml` has `quick_commands.gym`, that **wins** over the plugin. Remove it after installing the plugin:

```bash
# edit config and delete quick_commands.gym, or:
python3 -c "
from pathlib import Path
import re
p = Path.home()/'.hermes'/'config.yaml'
# prefer: hermes config — manual delete of quick_commands.gym block
print('Remove quick_commands.gym from', p)
"
```

## Uninstall

```bash
hermes plugins disable show-up-today
hermes plugins remove show-up-today
```

## License

MIT
