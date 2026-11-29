# Project state

The single reference for agents and people preparing the demo video and the hackathon
submission. A snapshot as of **2026-11-29, 12:30 IST (07:00 UTC)**; every item was checked on that day
unless it says otherwise. Read this first, then follow the pointers.

- **Ticket-by-ticket history:** [`tickets/STATUS.md`](tickets/STATUS.md).
- **Submission checklist with evidence:** [`07-submission-checklist.md`](07-submission-checklist.md).
- **Demo-video facts and verified workarounds:** [`demo-video-prep.md`](demo-video-prep.md).

## 1. In one paragraph

Second Audience is A/B testing for the interfaces AI agents use. A product's website is
tested on humans constantly, while the MCP server the same product exposes to agents is
worded by taste and never measured. Second Audience measures it, with agents as the
experiment subjects and Flagsmith Experimentation as the engine.

The one experiment, `error-style-v1`, compared an informative error (it states the fact) with
a prescriptive error (it adds a suggested alternative and a corrected call). It ran to its
pre-registered stopping rule, and the result is final. Prescriptive cut tool calls per
session by 14.2% (win probability 1.000), but completed fewer tasks correctly: 74 of 80
against 95 of 95, a guardrail interval entirely below zero. The pre-registered rule therefore
**kept control** (the informative error). That decision is shipped in Flagsmith and live on
the public server.

## 2. Hackathon facts

| Item | Value |
|---|---|
| Event | Toggle Wars: The Flagsmith Experimentation Hackathon (WeMakeDevs x Flagsmith) |
| Window | 2026-11-26 08:00 IST to 2026-11-29 20:00 IST |
| Internal submission deadline | **2026-11-29 18:00 IST**; hard deadline 20:00 IST |
| Submission needs | Repository, README, demo video, chosen tracks |
| Tracks entered | Track 01 (Test Something Real), Track 02 (AI Agents and Feature Flags), Track 04 (Flagsmith Agent Skills) |
| Judging | Use of Flagsmith, Impact, Creativity, Demo video (no published weights) |
| Team | Solo developer, GitHub `Ishaan2053` |
| Still to confirm on the form | Video length limit; how to select several tracks; Track 04 rules on naming, location and token reporting (the SA-23 note) |

## 3. Status at a glance

| Area | State |
|---|---|
| Experiment `error-style-v1` (Flagsmith 680) | **Completed**, decision `keep_control`, rollout `control` |
| Code and tests | All tickets SA-01 to SA-23 merged; 776 offline tests pass; CI green on `main` |
| Releases | `v0.1.0`, `v0.2.0`, `v0.3.0`, `v1.0.0` (latest) published on GitHub |
| Public endpoint | Live at `https://second-audience.onrender.com`; `/healthz` ok |
| README and `docs/RESULTS.md` | Final numbers and decision filled; final results screenshot added (SA-17b) |
| Audit-log webhook | Live and verified end to end (SA-22a) |
| Remaining (developer) | Run `/ship`, submit (the demo video is recorded and linked: <https://youtu.be/61mylo0vono>) |

## 4. What is built

| Part | Package or path | What it does |
|---|---|---|
| Core middleware | `second_audience.core` | Assigns a variant per agent session from a Flagsmith multivariate flag; exposure is recorded lazily, at the first styled error. Sends the conversion events and keeps a ledger of every session (SQLAlchemy Core: SQLite locally, Supabase Postgres in production). Public API: `SecondAudience` (SA-18). |
| Reference server | `second_audience.booking` | FastMCP room-booking server: 7 tools, 12 scenarios (5 traps, 7 aligned), suggestion heuristic, correctness checker, field limits, `/healthz`. The test subject, not the product. |
| Lab runner | `second_audience.lab` | Drives agent sessions as subjects: the Gemini runner (`runner.py`) and the Claude Code driver (`claude_cli.py`, SA-19). Paced to free-tier quotas, resumable, tagged `lab`. |
| Operator agent | `second_audience.operator`, CLI `sa` | `doctor`, `start`, `status`, `report`, `propose`, `ship`, `ship --per-model`. Every change to Flagsmith needs a typed human confirmation and is written to the ledger's `audit_log`. |
| Demo kit | `scripts/replay.py`, `scripts/find_pairs.py` | Read-only side-by-side replay of recorded sessions, and the pair finder. |
| Second example | `examples/inventory_server/` | Shows the middleware on another MCP server, on its own flag (SA-18). |
| Operational controls | `core/controls.py` | `field_enabled` (kill switch) and `field_limits` as Flagsmith flags, cached 60 s (SA-20). |
| Per-model rollout | `operator/per_model.py` | Segment `agent_label IN …` plus an override, for models where prescriptive is credibly better (SA-21). |
| Audit-log webhook | `booking/audit_hook.py` | `POST /hooks/flagsmith-audit`: HMAC-verified Flagsmith audit events, stored in the ledger (SA-22, SA-22a). |
| Agent Skill (Track 04) | `skills/flagsmith-run-experiment/` | A stand-alone skill that runs a disciplined experiment through the Flagsmith CLI only. Six phases: preflight, pre-register, create, start, check, decide and roll out. |

**Where Flagsmith is used:**
- The multivariate flag `error_style`, which assigns the variants.
- SDK events: `task_finished`, `task_completed`, `task_wrong_booking`.
- Experimentation's Bayesian results: lift, credible interval and win probability.
- The `flagsmith` CLI v2 and Admin API, to create, start and complete the experiment.
- Flags `field_enabled` and `field_limits` for operations.
- A segment and override for the per-model rollout.
- The organisation audit-log webhook.
- **Not used:** Flagsmith's MCP server, because it cannot start experiments.

## 5. The experiment (final)

| Item | Value |
|---|---|
| Pre-registration | `HYPOTHESIS.md`, frozen at `3679478`, committed 2026-11-26 15:26:54 UTC, **3 minutes before** the start |
| Flagsmith | Organisation "Second Audience" (42163), project `second-audience` (56456), environment Production, experiment 680, flag `error_style`, 50/50 |
| Started | 2026-11-26 15:29:45 UTC, by `sa start` with typed approval (Ishaan2053) |
| Stopping rule | At least 75 exposed sessions per arm, or the hard end 2026-11-29 06:30 UTC (12:00 IST). Met on 2026-11-28 at 95 and 80. |
| Ended | 2026-11-28 22:09:23 UTC by `sa ship` (typed `ship error-style-v1`, Ishaan2053), rollout `control`; smoke session confirmed the informative style |
| Amendment A1 | Claude Haiku 5.5 joined the lab through Claude Code once both Gemini models hit their daily quota. Decided from enrolment counts only, merged before its first production session (SA-19). |

### Results (Flagsmith, matched exactly by the ledger)

| Arm | Exposed | Mean tool calls | Completed correctly | Wrong bookings |
|---|---|---|---|---|
| Informative (control) | 95 | 4.358 | 95 of 95 | 0 |
| Prescriptive | 80 | 3.737 | 74 of 80 | 0 |

| Metric (prescriptive against control) | Lift | 95% credible interval | Win probability |
|---|---|---|---|
| Tool calls per session (primary) | −14.2% | −21.7% to −6.8% | 1.000 |
| Task completed correctly (guardrail) | −7.5% | −13.3% to −1.7% | 0.006 |
| Wrong booking (guardrail) | no inference: 0 events in both arms | n/a | n/a |

- **The 6 prescriptive sessions that failed:**
  - 3 ended with no booking: gemini-3.5-flash-lite, aligned scenarios.
  - 3 were abandoned: gemini-3.1-flash-lite, trap scenarios.
  - No session in either arm made a wrong booking, including on traps.
- **Split health:** chi-square 1.286, p = 0.257, no sample-ratio mismatch.
- **Reconciliation:** every ledger count equals Flagsmith's.
- **Per-model rollout** (`sa ship --per-model`): no model met its rule, so nothing changed.
- **Flagsmith's own page** says "> 99% Winner Probability Confirmed … Consider rolling out
  prescriptive", because it shows only the primary metric. It also shows "Control rolled out
  to everyone". The guardrail explains the difference.

### Traffic

| Source | Model | Sessions | Exposed |
|---|---|---|---|
| lab | gemini-3.1-flash-lite | 130 | 39 |
| lab | gemini-3.5-flash-lite | 145 | 90 |
| lab | claude-haiku-5-5 (Claude Code) | 192 | 45 |
| field | claude-code | 1 | 1 |

Sources: [`reports/error-style-v1/report.md`](../reports/error-style-v1/report.md),
[`decision.md`](../reports/error-style-v1/decision.md), [`RESULTS.md`](RESULTS.md).

## 6. Live systems

| System | Where | State on 2026-11-29 |
|---|---|---|
| Public MCP endpoint | `https://second-audience.onrender.com/mcp` (landing page at `/`) | Live. A free Render host (Oregon) that sleeps when idle, so open the landing page first. |
| Health | `https://second-audience.onrender.com/healthz` | `status: ok`, commit `5dcca50` (SA-22a, after `v1.0.0`; `v1.0.0` itself is `7693189`). The merge of this ticket redeploys it again. |
| Ledger | Supabase Postgres | Holds every session, tool call and audit row. |
| Flagsmith | Cloud, free plan | Experiment 680 completed. `error_style` serves control. `field_enabled` and `field_limits` on. |
| Audit-log webhook | Flagsmith organisation webhook 1592 → `/hooks/flagsmith-audit` | Verified: a Development flag toggle produced complete `flagsmith_audit` rows within seconds. Flagsmith wraps each event in `{"data": …, "event_type": …}`. |
| CI | GitHub Actions | Lint, format, types, tests, lock check, secret scan, Docker build, GitGuardian, all green. A scheduled keep-alive workflow pings the host. |

## 7. Repository and releases

- **Repository:** `https://github.com/Ishaan2053/second-audience`. Public, MIT licence. The
  secret scan runs in CI on every push.
- **Releases:**

  | Tag | Commit | Contents |
  |---|---|---|
  | `v0.1.0` | `3679478` | Checkpoint B: the experiment is live |
  | `v0.2.0` | `e57d0b2` | Public field endpoint |
  | `v0.3.0` | `88d6483` | Operator complete, ship hardening |
  | `v1.0.0` | `7693189` | Final results, latest release |

  Later commits on `main` (SA-22a, SA-17b) are documentation and the webhook fix; they don't
  change the results.
- **Checks on 2026-11-29:**
  - `uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy src`: clean.
  - `uv run pytest -m "not network"`: 776 passed, 31 deselected.
  - The `network` tests were not re-run after the experiment ended.
  - Two report tests depended on the date; they failed after 2026-11-29 06:30 UTC and were
    fixed in SA-17b.
- **Code review:** findings from the SA-17 prep review were fixed in SA-17a (#53). The
  user-visible remainder is listed under Limitations in the README. `/ship` is still to run
  (developer).

## 8. Documentation map

| File | Use it for |
|---|---|
| `README.md` | Pitch, tracks, results, criteria sections (Use of Flagsmith, Impact, Creativity, Demo video), architecture, setup, limitations |
| `docs/RESULTS.md` | Full results write-up with Flagsmith screenshots (`docs/img/`) |
| `HYPOTHESIS.md` | Pre-registration and amendment A1. Frozen: do not edit. |
| `reports/error-style-v1/` | Final report, decision record, raw results JSON |
| `docs/demo-script.md` | Shot list and recording setup (numbers there are an interim snapshot) |
| `docs/demo-video-prep.md` | Final facts, verified shot states and workarounds for the 3-minute video |
| `docs/02-architecture.md` | Components, contracts, data model |
| `docs/deployment.md` | Render, Flagsmith integrations (section 11) |
| `docs/spike-findings.md` | Everything surprising found along the way |
| `skills/flagsmith-run-experiment/` | The Track 04 skill (`SKILL.md`, `EVIDENCE.md`) |

## 9. What remains

| # | Task | Owner | Notes |
|---|---|---|---|
| 1 | Record the demo video (about 3:00) | Developer | Follow `docs/demo-video-prep.md`. Blur the Flagsmith login email in the `sa start` checks. |
| 2 | Upload it; test the link in a private window | Developer | |
| 3 | ~~Fill the 2 video-link placeholders~~ | Done in SA-17c | The README links <https://youtu.be/61mylo0vono>; setup reference moved to `docs/SETUP.md`. |
| 4 | Run `/ship` | Developer | Mandatory under the project's workflow; only the developer can start it. |
| 5 | Submit the form | Developer | Repository link, README, video link, Tracks 01, 02 and 04; before 18:00 IST; save the confirmation. |
| 6 | Optional: a field session today | Developer | The checklist asks for an external MCP client to finish a task "today". The last one was on 26 Nov. |
| 7 | Optional: Slack and GitHub integrations | Developer | Need OAuth in the Flagsmith dashboard (`docs/deployment.md` section 11). Not required. |
| 8 | Optional: `network` tests | Agent | Now safe, as the experiment has ended. |

## 10. Known limitations (say them plainly)

- **The lab population is small, cheap models:** two Gemini Flash-Lite models, plus Claude
  Haiku added mid-experiment (amendment A1). The result may not carry over to other models.
- **The scenarios are synthetic:** twelve of them, in one fictional office. The trap share
  (5 of 12) is a design choice, not a real-world rate.
- **Field traffic is negligible:** 1 session. Flagsmith's results mix lab and field; the
  ledger reports them apart.
- **The wrong-booking guardrail had no events**, so Flagsmith gave no inference on it; it is
  reported from ledger counts.
- **The breakdowns are exploratory** (by scenario kind, model and source) and were not
  decision criteria.
- **`sa start` can't be re-run** for the ended experiment: it refuses, by design. The demo
  shows its plan and a real approval prompt in Development instead (`demo-video-prep.md`
  section 7a).
- **The public endpoint has rate limits only, no authentication**, by design. The leftmost
  `X-Forwarded-For` is spoofable (SA-10 note).
