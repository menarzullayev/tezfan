# tezfan: rules for people and agents

## Delivery

- `main` changes only through a pull request with green CI. Never push to `main` directly
  (`git config core.hooksPath .githooks` enables the guard).
- Conventional Commits.
- Before a pull request: `uv run ruff format --check .`, `uv run ruff check .`, `uv run mypy`,
  `uv run pytest`. New or changed lines need 80% test coverage (CI gate).
- Dependencies are exact pins plus `uv.lock`.

## Layout

- `src/tezfan/modules/assets/`: `build.py`, `slides.py` (render HTML to PNG and PDF with Chrome).
- `src/tezfan/modules/publishing/`: `publish*.py` (post approved content through the Telegram MCP
  client). They post to a public channel when run: never run them from CI or tests.
- `src/tezfan/presentation/bot/`: bot handlers (`/start` only). `src/tezfan/runtime/`: the bot
  process. `src/tezfan/infrastructure/observability/`: logs, Sentry, heartbeat, probes.
- `src/tezfan/i18n/locales/{uz,ru,en}/*.ftl`: every key in all three languages.
- `html/` and `posts.md` are inputs; `out/` is generated and not committed.

## Data and behaviour

- Resume and banner data is invented. Do not add real personal data.
- No ordering or payment logic in this repository.
- Tests run the module files in place with `TEZFAN_ROOT` pointing at a temporary folder.

## Safety

- Never commit `.env`, bot tokens or session strings. Encrypted files go in `secrets/` as
  `*.enc.*` (sops; `.sops.yaml` holds the shared public key).
- Never log tokens or user text.
