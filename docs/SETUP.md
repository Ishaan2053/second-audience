# Local setup and reference

Setup, configuration and test instructions for Second Audience. The project overview is in
the [README](../README.md).

## Requirements

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/). Every command works in Windows
PowerShell from the repository root.

```powershell
git clone https://github.com/Ishaan2053/second-audience.git
cd second-audience
uv sync
uv run pytest -m "not network"   # the offline suite, as CI runs it
uv run ruff check .
uv run ruff format --check .
uv run mypy src examples
```

## Run the reference server offline

`Settings` loads `.env` from the current directory
automatically, every time. Real environment variables override it, but an empty one does not
(empty values are ignored and the `.env` value is used). So a checkout with a production `.env`
is never offline: the server would enrol sessions in the live experiment and write to the
production ledger, and `scripts/smoke.py` would target `SA_SERVER_URL` by default.

> **Warning.** Never run `scripts/smoke.py` or the lab runner against the production server or
> with production credentials while an experiment is running. Smoke sessions are scripted:
> they send the offered `corrected_call` unchanged, so prescriptive sessions end with wrong
> bookings on traps, and those sessions would be counted in the live experiment and the ledger.

Run offline from a separate clone that has no `.env`, in a shell with no `FLAGSMITH_*`, `SA_*`
or `GEMINI_*` variables set. Make that clone next to the first one, not inside it (`cd ..`
first), so it is a separate working tree. Stop any local lab server first, and use a port
other than 8000 (below, 8765): a configured server on 8000 would answer the smoke sessions
instead. Without `FLAGSMITH_ENVIRONMENT_KEY`, every session gets the
control style outside any experiment. Terminal 1, the server:

```powershell
cd ..                                                            # out of the first clone
git clone https://github.com/Ishaan2053/second-audience.git sa-offline
cd sa-offline
Test-Path .env                                                   # must print False
Get-ChildItem env: | Where-Object Name -Match '^(FLAGSMITH_|SA_|GEMINI_)'   # must print nothing
uv sync
$env:SA_DATABASE_URL = "sqlite:///./sa-offline.db"   # local ledger file in this clone
$env:SA_LAB_KEY = "local-dev-key"                    # any local value; set before the server starts
uv run python -m second_audience.booking.server --transport http --port 8765   # MCP at /mcp
```

For stdio instead of HTTP: `uv run python -m second_audience.booking.server --transport stdio`.

Terminal 2, scripted sessions with no model, in the same clone and with the same two values.
`SA_LAB_KEY` sends them as lab traffic; without it they count as field sessions, which are
rate-limited to 10 per IP per hour. First confirm that port 8765 is the offline server:
`/healthz` reports `checks.flagsmith` as `null` (not configured) only when the server has no
`FLAGSMITH_ENVIRONMENT_KEY`. Stop if the check below throws. Then pass the local URL
explicitly:

```powershell
cd ..\sa-offline                                                 # from the first clone: the offline clone beside it
Test-Path .env                                                   # must print False
$health = Invoke-RestMethod http://127.0.0.1:8765/healthz
# Stop if this throws: port 8765 is then a configured server, not the offline one.
if ($null -ne $health.checks.flagsmith) { throw "port 8765 is not the offline server: Flagsmith is configured" }
$env:SA_DATABASE_URL = "sqlite:///./sa-offline.db"
$env:SA_LAB_KEY = "local-dev-key"
uv run python scripts/smoke.py --url http://127.0.0.1:8765/mcp --sessions 24
```

## With credentials

Copy `.env.example` to `.env` and fill it in; Flagsmith CLI v2 logged
in for the operator. These commands read the configured Flagsmith environment and ledger:

```powershell
uv run sa doctor                                         # needs credentials and a running server
uv run sa status error-style-v1                          # needs credentials
uv run python -m second_audience.lab.runner status       # needs a database; plan and run also need GEMINI_API_KEY
uv run python -m second_audience.lab.runner plan --replicates 1
uv run python -m second_audience.lab.runner run
uv run python scripts/find_pairs.py --width 200          # needs the ledger database
uv run python scripts/replay.py --scenario s05 --model gemini-3.1-flash-lite --width 140
```

## Environment variables

All configuration goes through `second_audience.config.Settings`; [`.env.example`](../.env.example)
lists every variable. With `SA_ENV=prod`, `FLAGSMITH_ENVIRONMENT_KEY`, `SA_DATABASE_URL` and
`SA_LAB_KEY` are required.

| Variable | Default | Used by | Purpose |
|---|---|---|---|
| `SA_ENV` | `dev` | all | `dev`, `test` or `prod` |
| `FLAGSMITH_ENVIRONMENT_KEY` | none | server, operator | Flagsmith server-side environment key; without it, control style only |
| `FLAGSMITH_API_URL` | SDK default | server | Flagsmith API override |
| `FLAGSMITH_REQUEST_TIMEOUT_SECONDS` | `2` | server | per-request timeout; one retry, then the control style |
| `SA_FLAG_NAME` | `error_style` | server, operator | the multivariate flag |
| `SA_FLAGSMITH_PROJECT` | `second-audience` | operator | project the `flagsmith` CLI manages |
| `SA_DATABASE_URL` | `sqlite:///./sa.db` | server, lab, operator, demo | ledger; Postgres as `postgresql+psycopg://...` |
| `GEMINI_API_KEY` | none | lab, operator | model access |
| `SA_LAB_MODELS` | empty | lab | comma-separated Gemini model IDs |
| `SA_LAB_KEY` | none | server, lab, operator, smoke | shared secret marking lab sessions; also salts IP hashes |
| `SA_SERVER_URL` | none | lab, operator, smoke | MCP endpoint the runner, `sa doctor`, `sa ship` and `scripts/smoke.py` (default target) use |
| `SA_LAB_REQUESTS_PER_MINUTE` | `8` | lab | pacing per model |
| `SA_LAB_REQUESTS_PER_DAY` | `400` | lab | per-model daily budget before parking |
| `SA_LAB_CONCURRENCY` | `1` | lab | sessions at once, 1 to 3 |
| `SA_LAB_CLAUDE_MODEL` | `claude-haiku-5-5` | lab (Claude driver) | Claude model the Claude Code driver runs |
| `SA_CLAUDE_CLI` | `claude` | lab (Claude driver) | Claude Code executable |
| `SA_OPERATOR_MODEL` | `gemini-3.5-flash-lite` | operator | drafts report prose and proposals |
| `SA_MAX_TOOL_CALLS` | `12` | server | per-session tool-call budget |
| `SA_SESSION_IDLE_SECONDS` | `600` | server | idle timeout |
| `SA_FIELD_SESSIONS_PER_IP_PER_HOUR` | `10` | server | field rate limit; fallback for the `field_limits` flag |
| `SA_FIELD_ENABLED` | `true` | server | kill switch for field sessions; fallback for the `field_enabled` flag |
| `SA_MAX_CONCURRENT_SESSIONS` | `50` | server | open sessions above which field sessions are refused; fallback for the `field_limits` flag |
| `SA_TRUST_PROXY` | `false` | server | read the client IP from `X-Forwarded-For` (only behind the host's proxy) |
| `SA_GIT_COMMIT` | none | server | commit shown at `/healthz` |
| `SA_WEBHOOK_TOKEN` | none | server | secret of Flagsmith's audit-log webhook; unset disables `POST /hooks/flagsmith-audit` |

## Tests

`uv run pytest -m "not network"` runs every test that needs no credentials; CI runs exactly
this. One file: `uv run pytest tests/test_booking_world.py`.

`uv run pytest` with no marker also runs the tests marked `network`, which skip without
credentials. With credentials they make real changes outside this repository:

- they create a temporary `sa_test_*` feature in the Flagsmith project through the `flagsmith`
  CLI (which must be logged in), add a variant in the Development environment, and delete the
  feature afterwards. They resolve it with `FLAGSMITH_ENVIRONMENT_KEY`, which must therefore be
  a **Development** environment key (with a Production key the probes never see the variant
  and `tests/test_core_experiment.py` times out);
- they create temporary `sa_test_*` schemas in the Postgres at `SA_DATABASE_URL` and drop them
  afterwards;
- they drive one real Gemini session per model in `SA_LAB_MODELS`, using quota.

While an experiment is running, use `uv run pytest -m "not network"`.
