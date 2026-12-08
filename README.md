# tezfan

Build tooling for TezFan: renders banners, sample resumes and slides from HTML with headless Chrome,
and a Telegram bot skeleton (`/start`) with probes and monitoring.

## Local use

```sh
uv sync --frozen --all-groups
TEZFAN_ROOT=. uv run python -m tezfan.modules.assets.build     # banners and resumes into out/
TEZFAN_ROOT=. uv run python -m tezfan.modules.assets.slides    # slides into out/slayd/
uv run pytest
```

The publish scripts in `src/tezfan/modules/publishing/` post to a public channel. Do not run them
unless the owner asks for that post.

## Bot

`BOT_TOKEN` in the environment, then `uv run python -m tezfan.runtime.main`. Probes on
`127.0.0.1:$TEZFAN_PROBE_PORT`: `/health`, `/ready`, `/metrics`. Settings: `.env.example`.

## Output

scripts/*: stdout = program output; diagnostics via structlog.

## Rules

See [AGENTS.md](AGENTS.md).
