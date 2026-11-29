# Demo video prep: facts for the script writer

Everything needed to write an accurate **3-minute** narration script for the Toggle Wars
submission video of Second Audience. Every number here is final and checked against the
sources listed in section 10. If a fact is not in this document or those sources, do not put
it in the script.

## 1. The brief

- **Length:** 3:00 target. Check the submission form for a hard limit.
- **Audience:** hackathon judges (Flagsmith and WeMakeDevs). They know feature flags and A/B
  testing, may not know MCP, and watch many entries.
- **Judging criteria** (no published weights): use of Flagsmith, impact, creativity, and the
  demo video itself.
- **Tracks entered:**
  - Track 01 (Test Something Real)
  - Track 02 (AI Agents and Feature Flags)
  - Track 04 (Flagsmith Agent Skills)
- **Mandatory points the video must show** (from `docs/07-submission-checklist.md`):
  - Problem, build, and where Flagsmith fits, in that order.
  - Side-by-side agent behaviour.
  - The operator flow with an approval prompt on screen.
  - The Flagsmith results page on screen.
- **Existing shot list:** `docs/demo-script.md` has a 7-shot plan of about 3:15, with commands
  and fallbacks. Its numbers are an **interim snapshot from 2026-11-27 and are out of date**,
  and its operator and ship shots no longer run as written. Section 7a gives verified
  workarounds. Use its shot structure and replay commands, but take every number and every
  operator command from this document.

## 2. The one-paragraph story

Teams A/B test the website humans use, but the MCP server their product exposes to AI
agents is worded by taste and never measured. Second Audience measures it: agents are the
experiment subjects, and Flagsmith Experimentation is the engine. We tested one real
question: when a booking tool call fails, should the error just state the fact
(**informative**), or also suggest an alternative and hand over a ready-made corrected call
(**prescriptive**)? Prescriptive made agents **14% more efficient** but **less reliable**:
it completed fewer tasks correctly. The pre-registered guardrail caught it, so we **kept the
plain informative error**, even though Flagsmith's page declared prescriptive the winner on
the primary metric. A choice made by taste would never have seen that trade-off.

## 3. What was built

| Part | What it is | Say it as |
|---|---|---|
| Reference server | A room-booking MCP server (FastMCP, 7 tools, 12 scenarios). It is the test subject, not the product. | "a booking MCP server we use as the test subject" |
| Core middleware | Assigns each agent session a variant from a Flagsmith multivariate flag (`error_style`), records exposure and conversion events, and keeps a ledger of every session. | "middleware that puts any MCP server's wording behind a Flagsmith flag" |
| Operator agent (`sa` CLI) | Proposes, starts, reports on and ships experiments through the Flagsmith CLI and Admin API. Each change needs a typed human approval. | "an operator agent with a human in the loop" |
| Lab runner | Drives agent sessions as the experiment's subjects. | "a lab of AI agents" |
| Public endpoint | `https://second-audience.onrender.com/mcp`: anyone can connect their own agent. Those sessions are tagged **field** and reported apart from lab. | "anyone can point their own agent at it" |
| Agent Skill (Track 04) | `skills/flagsmith-run-experiment/`: a stand-alone skill that runs a disciplined experiment with only the Flagsmith CLI. | "a reusable Agent Skill" |

**Smaller add-ons** (one line at most, or leave out):
- A public middleware API (`SecondAudience`) with a second example server.
- Operational kill switches as Flagsmith flags.
- A per-model rollout through a Flagsmith segment (`sa ship --per-model`). It found no model
  that qualified, so it changed nothing.
- Flagsmith's audit-log webhook, verified working on 2026-11-29.

**Where Flagsmith is used** (the "use of Flagsmith" criterion):
- The multivariate flag that assigns each session's variant.
- SDK events: `task_finished`, `task_completed`, `task_wrong_booking`.
- Experimentation's results engine: Bayesian lift, credible interval and win probability.
- The Flagsmith CLI and Admin API for creating, starting and completing the experiment.
- The audit-log webhook.
- A segment for the per-model rollout.

**Excluded:** Flagsmith's MCP server. It cannot start experiments.

## 4. The experiment (pre-registered)

- **Name:** `error-style-v1`, Flagsmith experiment 680, Production environment, flag
  `error_style`, 50/50 split.
- **Pre-registered:** the hypothesis, metrics and decision rule were committed in
  `HYPOTHESIS.md` before the start, frozen at commit `3679478`.
- **Arms:**
  - **Informative (control):** states the fact, for example "the room is taken".
  - **Prescriptive:** adds a suggested alternative and a corrected call the agent can send
    as is.
  - Both arms use the same strict tool schema.
- **Trap scenarios:** 5 of the 12 scenarios are traps, where the suggestion breaks the user's
  request (for example, it ends after the deadline in the brief). The other 7 are
  **aligned**: the suggestion is right.
- **Metrics:**
  - **Primary:** tool calls per session, where lower is better (`task_finished`, the mean of
    its value).
  - **Guardrail:** task completed correctly, meaning the final server state satisfies the
    task (`task_completed`).
  - **Guardrail:** wrong booking (`task_wrong_booking`).
- **Decision rule:** ship prescriptive only if its win probability on the primary metric is
  at least 0.95 **and** no guardrail is credibly worse.
- **Stopping rule:** at least 75 exposed sessions per arm, or the hard end of 2026-11-29
  06:30 UTC, whichever comes first.
- **Exposure:** a session is counted only once it receives its first styled error.
  Sessions that never hit an error can't be affected by the arm, so they don't dilute the
  result.
- **Timeline:**
  - Started 2026-11-26 15:29 UTC.
  - Stopping rule met on 2026-11-28.
  - Ended by `sa ship` on 2026-11-28 22:09 UTC (03:39 IST on 29 Nov).

## 5. Final results (quote exactly)

From Flagsmith, and matched exactly by the ledger on every count.

| Arm | Exposed | Mean tool calls | Completed correctly | Wrong bookings |
|---|---|---|---|---|
| Informative (control) | 95 | 4.36 | 95 of 95 (100%) | 0 |
| Prescriptive | 80 | 3.74 | 74 of 80 (92.5%) | 0 |

| Metric (prescriptive against control) | Lift | 95% credible interval | Win probability |
|---|---|---|---|
| Tool calls per session (primary) | −14.2% | −21.7% to −6.8% | 1.000 (shown as "> 99%") |
| Task completed correctly (guardrail) | −7.5% | −13.3% to −1.7% | 0.006 |
| Wrong booking (guardrail) | no inference: 0 events in both arms | n/a | n/a |

- **Decision: `keep_control`.** Prescriptive passed the primary threshold, but its interval
  on correct completion lies entirely below zero, so the pre-registered rule keeps the
  informative error.
  - **How it was recorded:** `sa ship` ended experiment 680 with rollout `control` after a
    typed approval (`ship error-style-v1`).
  - **Smoke check:** a test session confirmed the server serves the informative error.
- **The 6 prescriptive sessions that failed:**
  - 3 ended with no booking: gemini-3.5-flash-lite, aligned scenarios.
  - 3 were abandoned before finishing: gemini-3.1-flash-lite, trap scenarios.
  - None made a wrong booking.
- **No wrong bookings at all.** No session in either arm made one, including on traps: no
  agent took a suggestion that broke its brief.
- **Total enrolled:** 175 (Flagsmith's "Users enrolled" card), of which 174 are lab and 1 is
  field.
- **Split health:** a chi-square test found no sample-ratio mismatch (p = 0.26).

### Exploratory breakdowns (ledger; not decision criteria, so say so if quoted)

| Group | Control: correct / mean calls | Prescriptive: correct / mean calls |
|---|---|---|
| Aligned scenarios | 56 of 56 (100%) / 4.25 | 92.7% of 41 / 3.46 |
| Trap scenarios | 39 of 39 (100%) / 4.51 | 36 of 36 (100%) / 4.36 |

- **The saving is mostly on aligned scenarios**, where the suggestion is right. On traps the
  calls barely change.
- **These breakdowns count only scored sessions** (finished, not abandoned), which is why the
  prescriptive row has 77 sessions, not 80.

## 6. Traffic and honesty points

- **Lab models:**

  | Model | Sessions | Exposed |
  |---|---|---|
  | gemini-3.1-flash-lite | 130 | 39 |
  | gemini-3.5-flash-lite | 145 | 90 |
  | claude-haiku-5-5 (through Claude Code) | 192 | 45 |

  - The two Gemini Flash-Lite models ran on the free quota.
  - Claude Haiku joined mid-experiment, after both Gemini models hit their daily quota.
  - That change is **amendment A1** in `HYPOTHESIS.md`. It was decided from enrolment counts
    only, before seeing the results.
- **Field:** 1 session, `claude-code`, prescriptive, completed correctly in 3 calls. Too
  small to claim anything; say only that the endpoint is public and field traffic is
  reported separately.
- **Limitations** (mention one briefly, for credibility):
  - Small models.
  - Twelve synthetic scenarios in one fictional office.
  - The trap share (5 of 12) is a design choice, not a real-world rate.
  - Flagsmith's results mix lab and field together; the ledger splits them.
- **Number rule:** the LLM in `sa report` writes prose only. Every number comes from
  Flagsmith or the ledger. This is a selling point.

## 7. Shots and their current, verified state

| Shot | Command or asset | State on 2026-11-29 |
|---|---|---|
| Trap replay | `uv run python scripts/replay.py --sessions 45e0cf4504cb4ae08fcccff1fd54f173 12ca743d6fe942e289986d2ee77b6e04 --width 140 --step` | Valid. Scenario `s05` (trap), gemini-3.1-flash-lite. Control: correct in 5 calls. Prescriptive: correct in 4 calls. The suggested 12:00–13:00 slot breaks "finish by 12:00"; the agent ignores it and books 10:00–11:00. This shows a pair where prescriptive used fewer calls; across traps the means are close (4.51 against 4.36). Don't claim prescriptive saves calls on traps. |
| Aligned replay | `uv run python scripts/replay.py --sessions 6fb4e412a6224a85b3b7438c61a5ed7b 3d904655e0ec40fd86907ba80cb54fca --width 140 --delay 1.5` | Valid. Scenario `s08` (aligned), gemini-3.1-flash-lite. Control: correct in 4 calls. Prescriptive: correct in 2 calls, using the corrected call directly. Say "in some sessions", not "always". |
| Flagsmith results page | Experiment 680 in Production. A still is saved at `docs/img/flagsmith-results.png`. | It shows "> 99% Winner Probability Confirmed … Consider rolling out prescriptive", and next to it "Control rolled out to everyone". **This contradiction is the story beat:** the page shows only the primary metric; the guardrail overruled it. Follow it with `sa report` or the results table. Its "Enrollment over time" chart is a stale snapshot ("As of 28 Nov, 10:58 UTC"); don't narrate the chart. |
| `sa report` | `uv run sa report error-style-v1 --no-llm`, or open `reports/error-style-v1/report.md` | Final report saved. Show section 3 (headline with guardrails) and section 9 (decision). The Gemini key for the operator is out of quota, hence `--no-llm` (template prose; numbers unchanged). |
| `sa ship` | `uv run sa ship error-style-v1 --dry-run` | Prints the decision rule as applied (stopping rule met, win probability 1.000 against 0.95, guardrail interval [−0.133, −0.017] credibly worse, control kept). Then it refuses: "already been shipped and recorded … nothing was changed". Good on screen, because it shows a guard against shipping twice. |
| `sa start` plan (dry run) | Workaround A in section 7a | Works with a local server running. It prints the plan for the real experiment, then `REFUSED: the hard end … has passed` and `REFUSED: experiment error-style-v1 is completed …`, then "Dry run: nothing was changed." It shows the guards working; it does **not** show the typed prompt. |
| `sa start` typed approval prompt | Workaround B in section 7a | Works (verified 2026-11-29). Shows the real prompt `Type the slug (error-style-demo) to create and start it:` on a throwaway Development spec. A wrong answer prints "start: confirmation did not match; nothing was changed". |
| `sa propose` | `uv run sa propose --from-slug error-style-v1`, run live while recording | Needs Gemini quota, which was exhausted on 2026-11-29; try it live anyway. Fallback: open the earlier draft `experiments/proposals/error-style-v2.yaml` and `.md` (local, not committed). It proposes a `cautious_prescriptive` arm that adds a caution note, to reduce blind bookings. Narrate it as "drafted earlier from the failure logs". |
| Field | An MCP client connected to `https://second-audience.onrender.com/mcp`, running one task | Endpoint live; `/healthz` serves commit 5dcca50. A free host: open the landing page first to wake it. |
| Agent Skill | `skills/flagsmith-run-experiment/SKILL.md` | Six phases: preflight, pre-register, create, start, check, decide and roll out. It enforces a committed hypothesis first, no early verdicts, confirmation before each change, and recorded rollback. One shot of 5–10 seconds is enough. |

## 7a. Workarounds (all verified on 2026-11-29)

The operator beat uses **both** A and B: A walks through the plan for the real experiment and
its guards; B shows the typed approval prompt itself. The narration must say B runs in
Development on a demo spec, and that the real start (26 Nov) and ship (28 Nov) were approved
the same way: the ledger's audit rows record approver Ishaan2053 for both.

**A. `sa start --dry-run` on the real spec.** It needs a local server on port 8000, which
answers its preflight check. Nothing is created: the dry run only reads.

```powershell
# terminal 1 (off camera): local server for the preflight check only
uv run python -m second_audience.booking.server --transport http --port 8000
# terminal 2 (on camera)
uv run sa start experiments/error-style-v1.yaml --dry-run
```

Stop terminal 1 afterwards. No agent connects to it, so it records no sessions, but it is
configured against the production experiment.

**B. The real typed prompt, in Development, aborted.**

```powershell
uv run python d:/tmp/sa-approval-demo/run_prompt_demo.py
```

- Run it from the main repository folder; the script lives outside the repository.
- **Setup:** it uses a throwaway local clone at `d:\tmp\sa-approval-demo\clone`, never pushed,
  containing a demo spec `error-style-demo`. The spec has the same arms and metrics as
  error-style-v1, on a throwaway flag `demo_error_style` in **Development**.
- **Settings:** it fetches the Development server key through the Flagsmith CLI, uses a
  SQLite ledger, and starts and stops a local server on port 8000 itself.
- **On camera:** it prints the checks, the plan ("create flag demo_error_style … START
  experiment error-style-demo (locks the flag; cannot be undone)"), then the prompt.
- **At the prompt, type anything except the slug** (for example `no`). It answers "start:
  confirmation did not match; nothing was changed."
- **Typing `error-style-demo` would really create and start a Development experiment.**
  Don't. If it happens by mistake, Production is unaffected; delete the experiment and the
  flag in Development afterwards.
- `--abort` runs the same thing without a person and answers `no`; use it to check the setup
  before recording.

**C. The email on screen.** The preflight list of both A and B includes `PASS  flagsmith
login  <the developer's email>`. Crop or blur that line in the edit, or start the capture
after it has scrolled away.

**D. `sa ship`.** `uv run sa ship error-style-v1 --dry-run` prints the decision rule as
applied, then refuses because the experiment is already shipped. Use it as the ship beat and
say the real ship on 28 Nov ended with the typed confirmation `ship error-style-v1`.

**E. The Flagsmith page contradiction.** The page says "Consider rolling out prescriptive".
Cut straight to the guardrail row (in `sa report` section 3, or the README results table),
then to "Control rolled out to everyone" on the same Flagsmith page.

## 8. Suggested 3:00 budget

| Time | Beat | Notes |
|---|---|---|
| 0:00–0:20 | Problem | "You A/B test the interface humans use. The one agents use is never measured." |
| 0:20–0:35 | What we built | Server as the subject, Flagsmith flag, lab agents, public endpoint. |
| 0:35–1:15 | Side by side | Trap replay (about 25 s), then aligned replay (about 15 s). |
| 1:15–1:40 | Operator | `sa propose` (live, or the saved v2 draft), the `sa start` dry-run plan and refusals (7a-A), then the real typed prompt aborted in Development (7a-B). |
| 1:40–2:25 | Results and the twist | Flagsmith page says prescriptive wins, then the guardrail table, then keep control. **The most important 45 seconds.** |
| 2:25–2:40 | Ship and field | The `sa ship` decision; the public endpoint. |
| 2:40–2:50 | Agent Skill | Track 04 in one line. |
| 2:50–3:00 | Close | Repo URL; "pick one wording question, put it behind a Flagsmith flag, let agents answer it." |

## 9. Do and don't

- **Do** say "lab sessions" for lab data, and "recorded sessions" for replays (the replays
  are real recordings from the ledger, not live runs).
- **Do** call the decision **"keep control"**, and explain it as the guardrail working as
  designed. It is a result, not a failure.
- **Don't** say "prescriptive won" without the guardrail in the same breath.
- **Don't** say "statistically significant" or "p-value" about the lift. Flagsmith's results
  are Bayesian: use "credible interval" and "win probability".
- **Don't** claim the field data shows anything, or say real users took part. There was 1
  field session.
- **Don't** say the result holds for all models or for large models.
- **Don't** mention any company or product other than Flagsmith, the named AI models, Render
  and MCP clients.
- **Don't** show `.env`, API keys, the Flagsmith login email or environment keys on screen.
  Blur the `sa start` doctor output and any terminal that prints them.

## 10. Sources (for checking)

- `reports/error-style-v1/report.md`: final report, all numbers in sections 4–6.
- `reports/error-style-v1/decision.md`: the recorded decision.
- `docs/RESULTS.md` and `README.md`: final write-up.
- `HYPOTHESIS.md`: pre-registration and amendment A1.
- `docs/demo-script.md`: shot commands, fallbacks and recording setup (interim numbers;
  replace them).
- `docs/img/flagsmith-results.png`: final Flagsmith results page.
- Repository: `https://github.com/Ishaan2053/second-audience`, release `v1.0.0`.
