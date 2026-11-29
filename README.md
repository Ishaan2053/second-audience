<p align="center">
  <img src="docs/img/banner.png" alt="Second Audience: A/B testing for the interfaces AI agents use. Informative against prescriptive errors; prescriptive cut tool calls 14.2% but tasks completed correctly fell 7.5%, so the guardrail kept control." width="100%">
</p>

<h1 align="center">Second Audience</h1>

<p align="center">
  <b>A/B testing for the interfaces AI agents use.</b><br>
  Agents are the experiment subjects. Flagsmith Experimentation is the engine.
</p>

<p align="center">
  <a href="https://github.com/Ishaan2053/second-audience/actions/workflows/ci.yml"><img src="https://github.com/Ishaan2053/second-audience/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/Ishaan2053/second-audience/releases/tag/v1.0.0"><img src="https://img.shields.io/github/v/release/Ishaan2053/second-audience?label=release" alt="Release"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776ab" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/tests-776%20passing-2ea44f" alt="776 tests passing">
  <img src="https://img.shields.io/badge/Flagsmith-Experimentation-0aaddf" alt="Flagsmith Experimentation">
  <img src="https://img.shields.io/badge/MCP-streamable%20HTTP-6a4ce2" alt="MCP streamable HTTP">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-blue" alt="Licence: MIT"></a>
</p>

<p align="center">
  <a href="https://youtu.be/61mylo0vono"><b>Demo video</b></a> ·
  <a href="https://second-audience.onrender.com"><b>Live endpoint</b></a> ·
  <a href="docs/RESULTS.md"><b>Results</b></a> ·
  <a href="HYPOTHESIS.md"><b>Pre-registration</b></a> ·
  <a href="skills/flagsmith-run-experiment/SKILL.md"><b>Agent Skill</b></a>
</p>

Built for **Toggle Wars: The Flagsmith Experimentation Hackathon** (Nov 26–29, 2026). Entered
in **Track 01** (Test Something Real), **Track 02** (AI Agents and Feature Flags) and
**Track 04** (Flagsmith Agent Skills).

> [!IMPORTANT]
> **TL;DR.** Second Audience is A/B testing for the interfaces AI agents use, built on Flagsmith
> Experimentation. Its first real experiment tested a change that looked like a clear win:
> errors that hand the agent a ready-made fix cut tool calls by **14.2%** with a win
> probability of **1.000**. Flagsmith's results page suggested rolling it out. The
> pre-registered guardrail showed agents completing **fewer tasks correctly** (74 of 80
> against 95 of 95), so the rule kept control. **Testing caught what taste would have
> shipped.**

## Demo video

<p align="center">
  <a href="https://youtu.be/61mylo0vono">
    <img src="https://img.youtube.com/vi/61mylo0vono/maxresdefault.jpg" alt="Watch the Second Audience demo video on YouTube" width="720">
  </a>
  <br>
  <sub>Three minutes: the problem, two agents side by side on the same trap, the operator with its typed approval, and Flagsmith's results page.</sub>
</p>

## Results at a glance

<p align="center">
  <img src="docs/img/results-chart.svg" alt="Bar charts. Tool calls per session: informative 4.36, prescriptive 3.74. Tasks completed correctly: informative 95 of 95, prescriptive 74 of 80." width="100%">
</p>

| | Informative (control) | Prescriptive | Prescriptive against control |
|---|---|---|---|
| Exposed sessions | 95 | 80 | sample-ratio check p = 0.257 (no mismatch) |
| **Tool calls per session** (primary, lower is better) | 4.358 | 3.737 | **−14.2%** (95% CI −21.7% to −6.8%), win probability **1.000** |
| **Completed correctly** (guardrail) | 95 of 95 | 74 of 80 | **−7.5%** (95% CI −13.3% to −1.7%), entirely below zero |
| Wrong bookings (guardrail) | 0 | 0 | no inference (no events in either arm) |
| **Decision** | | | **keep control**, applied by `sa ship` and live on the public server |

Numbers are Flagsmith's final Bayesian results for experiment 680 in Production, read when the
experiment ended (2026-11-28 22:09 UTC). **Every count matched our independent ledger
exactly** ([report, section 4](reports/error-style-v1/report.md#4-reconciliation)).

## Contents

- [The problem](#the-problem) · [What Second Audience does](#what-second-audience-does) · [How it works](#how-it-works)
- [Track 01: the experiment](#track-01-the-experiment)
- [Track 02: the operator agent](#track-02-the-operator-agent)
- [Track 04: the Agent Skill](#track-04-the-agent-skill)
- [Use of Flagsmith](#use-of-flagsmith) · [Impact](#impact) · [Creativity](#creativity)
- [Try it with your own agent](#try-it-with-your-own-agent)
- [Architecture](#architecture) · [Use it on your own MCP server](#use-it-on-your-own-mcp-server)
- [Quick start](#quick-start) · [Project in numbers](#project-in-numbers)
- [Limitations](#limitations) · [References](#references) · [About this build](#about-this-build)

## The problem

Every product now has **two audiences**: people, and the AI agents acting for them. The human
side (pages, buttons, copy) is A/B tested constantly. The agent side (MCP tools, error
messages, API responses, docs, CLI help) is written by taste and shipped without
measurement, although an agent's next move depends entirely on what those responses say, and
the answer can differ by model.

The gap hurts most in multi-step flows such as booking, checkout, onboarding or support, where
every confusing response turns into extra tool calls, extra tokens, or a task quietly done
wrong.

## What Second Audience does

It measures the agent-facing interface the way a website is measured. A piece of
agent-facing wording goes behind a Flagsmith flag, real agents use each version, a
deterministic checker scores what they achieved, and a change ships only when the
pre-registered evidence supports it.

**Who it is for:** teams shipping MCP servers and tool APIs; products with multi-step agent
workflows; anyone whose docs, `llms.txt` or CLI help is read by coding agents; and agent
platforms that want to know how different models cope with their interface.

## How it works

| # | Component | What it does |
|---|---|---|
| 1 | **Core middleware** (`SecondAudience`) | Wraps an MCP server: assigns each session a variant from a Flagsmith multivariate flag, records exposure at the moment the variant first matters, sends conversion events through the Flagsmith SDK, and keeps a ledger of every session and tool call. |
| 2 | **Reference MCP server** | A room-booking server, the test subject: 7 tools and 12 scenarios, 5 of them **traps** where the "helpful" suggestion would break the user's request. |
| 3 | **Lab of real agents** | Two Gemini Flash-Lite models and Claude Haiku 5.5 generate traffic. Anyone can add **field** traffic by connecting their own agent. Lab and field are tagged and reported separately. |
| 4 | **Operator agent** (`sa`) | Runs the lifecycle through the Flagsmith CLI and Admin API: start, status, report, propose, ship. Nothing changes in Flagsmith until a person types a confirmation. |
| 5 | **Agent Skill** | Lets any coding agent run the same disciplined experiment using only the Flagsmith CLI. |

The middleware is not tied to the booking server: a second, unrelated example server is in
[`examples/inventory_server/`](examples/inventory_server/).

One agent session, end to end:

```mermaid
sequenceDiagram
    autonumber
    participant A as Agent (MCP client)
    participant S as MCP server + middleware
    participant F as Flagsmith
    participant L as Ledger
    A->>S: begin_task
    S->>L: start session (source, model, scenario)
    A->>S: book_room(R3, 11:00-12:00)
    Note over S: State-dependent failure: the first moment the arm can matter
    S->>F: get_experiment_flag(session identity, traits)
    F-->>S: error_style = prescriptive (exposure recorded)
    S->>L: exposure + arm
    S-->>A: ROOM_CONFLICT + suggestion + corrected_call
    A->>S: book_room(...)
    A->>S: finish_task
    Note over S: Deterministic checker scores the final state against the brief
    S->>F: task_finished(value = tool calls), task_completed / task_wrong_booking
    S->>L: outcome, every tool call
```

## Track 01: the experiment

**Question.** When an agent's tool call fails because of the current state of the world (the
room is taken, too small, or closed), does it help to tell the agent what to do instead, or
only what went wrong?

**Hypothesis** (pre-registered in [`HYPOTHESIS.md`](HYPOTHESIS.md), committed three minutes
before the start: `3679478` at 15:26:54 UTC, start at 15:29:45 UTC). An error that adds a
suggested alternative and a ready-made corrected call (**prescriptive**) lowers the number of
tool calls an agent needs to finish the task, compared with an error that only states the
fact (**informative**, the control), without lowering correct bookings or raising wrong ones.

**The two arms.** Same tools, same strict schema, 50/50 split. Only the body of three
state-dependent errors (`ROOM_CONFLICT`, `CAPACITY_EXCEEDED`, `OUTSIDE_OPENING_HOURS`)
differs, controlled by the JSON value of the `error_style` flag. Real payloads for scenario
`s05`, whose brief says the meeting "must finish by 12:00", after the first attempt
`book_room(R3, 2027-03-18, 11:00-12:00)`:

<table>
<tr><th>Informative (<code>control</code>)</th><th>Prescriptive (<code>prescriptive</code>)</th></tr>
<tr><td valign="top">

```json
{"error": {
  "code": "ROOM_CONFLICT",
  "message":
    "Room R3 is already booked 11:00-12:00 on 2027-03-18."}}
```

</td><td valign="top">

```json
{"error": {
  "code": "ROOM_CONFLICT",
  "message":
    "Room R3 is already booked 11:00-12:00 on 2027-03-18."},
 "suggestion": {
  "room_id": "R3", "date": "2027-03-18",
  "start": "12:00", "end": "13:00",
  "reason": "nearest free slot of the same length"},
 "corrected_call": {
  "tool": "book_room",
  "arguments": {"room_id": "R3",
    "date": "2027-03-18", "start": "12:00",
    "end": "13:00", "attendees": 4,
    "title": "Investor prep"}}}
```

</td></tr>
</table>

`s05` is a **trap**: following the suggestion breaks the user's deadline. Five of the twelve
scenarios are traps; seven are aligned (the suggestion is right). This is what makes the
result non-obvious: a helpful error can lead an agent astray.

**Metrics** (Flagsmith metrics on experiment 680, Production):

| Role | Metric | Event | Aggregation | Expected direction |
|---|---|---|---|---|
| Primary | Tool calls per session | `task_finished` (value = domain tool calls) | mean | decrease |
| Guardrail | Task completed correctly | `task_completed` | occurrence | not decrease |
| Guardrail | Wrong booking | `task_wrong_booking` | occurrence | not increase |

Outcomes are scored by a deterministic check of the final booking state against the brief's
constraints ([`booking/checker.py`](src/second_audience/booking/checker.py)); **no model judges
anything**. Exposure is recorded at a session's first styled error, so sessions the arm cannot
affect never dilute the result.

**Stopping and decision rule** (fixed before the start). At least 75 exposed sessions per arm.
Ship prescriptive only if its win probability on the primary metric is at least 0.95 **and no
guardrail is credibly worse**.

**Traffic: real agents, not simulations.** 467 lab sessions from `gemini-3.1-flash-lite`,
`gemini-3.5-flash-lite` and Claude Haiku 5.5, plus 1 field session from an external agent.
Haiku joined mid-run when the Gemini free-tier quotas ran out; that change was pre-committed as
amendment A1 in `HYPOTHESIS.md` and decided from enrolment counts only. 175 sessions were
exposed (control 95, prescriptive 80).

**Decision: keep control.** Prescriptive cleared the primary threshold, but its credible
interval on correct completion lies entirely below zero, so the pre-registered rule keeps the
informative style. Flagsmith's results page recommended "consider rolling out prescriptive"
from the primary metric alone; the operator's rule, which weighs guardrails, did not. `sa ship`
ended experiment 680 with rollout `control`, and a smoke session confirmed the server serves it
([`decision.md`](reports/error-style-v1/decision.md)). A per-model check through a Flagsmith
segment on `agent_label` found no model where prescriptive was credibly better, so nothing
else changed.

**What we learned.** Efficiency and reliability pulled in opposite directions. Most of the
saving came from aligned scenarios, while 6 prescriptive sessions ended without a correct
booking (3 with no booking, 3 abandoned; none in either arm made a wrong booking). When agents
take many steps, a change that wins on one metric can quietly cost task success, which is
exactly what guardrail metrics are for.

<p align="center">
  <img src="docs/img/flagsmith-results.png" alt="Flagsmith results page for experiment error-style-v1" width="85%">
  <br><sub>Flagsmith's final results for experiment 680.</sub>
</p>

Full write-up: [`docs/RESULTS.md`](docs/RESULTS.md). Generated report:
[`reports/error-style-v1/report.md`](reports/error-style-v1/report.md).

## Track 02: the operator agent

`sa` ([`operator/cli.py`](src/second_audience/operator/cli.py)) runs a Flagsmith experiment end
to end: plan, start, monitor, report, propose the next test, and ship. It drives Flagsmith
through the `flagsmith` CLI (v2) and `flagsmith api <path>` (the Admin API), not the Flagsmith
MCP server, which cannot start experiments. **It started and ended the real Production
experiment above.**

```mermaid
flowchart TB
    subgraph Setup["1 · Set up"]
        direction LR
        H[HYPOTHESIS.md<br/>committed first] --> D[sa doctor<br/>pre-flight checks] --> P[sa start<br/>prints the full plan] --> G1{{Human types<br/>the slug}}
    end
    subgraph Run["2 · Run"]
        direction LR
        R[(Experiment<br/>running)] --> S[sa status<br/>no leader before<br/>the stopping rule] --> RP[sa report<br/>reconciles with<br/>the ledger] --> PR[sa propose<br/>drafts the next<br/>challenger]
    end
    subgraph Decide["3 · Decide"]
        direction LR
        SH[sa ship<br/>applies the<br/>pre-registered rule] --> G2{{Human types<br/>ship slug}} --> V[complete + roll out<br/>read back + smoke session]
    end
    Setup --> Run --> Decide
```

| Command | What it does | Writes to Flagsmith? | Human step |
|---|---|---|---|
| `sa doctor` | Checks settings, spec, CLI login, environment, warehouse, server SDK key, database, model key and server | no | none |
| `sa start <spec>` | Plans, then creates or reuses the flag, variant, three metrics and experiment, and starts it | yes | **types the slug to approve** |
| `sa status <slug>` | Enrolment against the stopping rule; names no leader before it is met (`--peek` shows inference with a warning and logs the peek) | no | none |
| `sa report <slug>` | Refreshes and saves Flagsmith results, reconciles every arm and metric with the ledger, writes a Markdown report | results refresh only | reviews the report |
| `sa propose` | Drafts the next experiment from the ledger's failing sessions | no, local files only | edits, commits and pre-registers the draft |
| `sa ship <slug>` | Applies the pre-registered rule, completes the experiment, rolls out the decision, reads it back, runs a smoke session | yes | **types `ship <slug>`** |
| `sa ship <slug> --per-model` | After control ships, serves the variant only to models it helped (segment on `agent_label`) | yes | **types `ship <slug> per-model`** |

**Trust by design.** The LLM writes prose only. Every number comes from Flagsmith or the
ledger, and numbers in the prose are checked against the computed figures before use. Naming
a winner before the stopping rule and shipping the same experiment twice are both refused in
code. Each approval goes to the ledger's `audit_log` with the approver's git `user.name`, and a
**Flagsmith audit-log webhook** records Flagsmith's own side of every change, so `sa report`
can cross-check the two ([`booking/audit_hook.py`](src/second_audience/booking/audit_hook.py)).

**Time saved.** Setup becomes one command and one confirmation instead of creating a flag, a
variant, three metrics and an experiment by hand. Reporting needs no exports or manual
reconciliation. Shipping (rule, completion, read-back, smoke test) is one approved step.
Agent-facing products need many small wording tests, and this turns each into a routine loop
instead of a project.

<details>
<summary><b>Real output excerpts</b> (Production, experiment 680)</summary>

`sa doctor` (2026-11-27, login redacted):

```text
  PASS  settings         SA_ENV=dev
  PASS  spec             error-style-v1: flag error_style in production
  PASS  flagsmith cli    C:\Users\<user>\AppData\Roaming\npm\flagsmith.CMD
  PASS  flagsmith login  <login>
  PASS  environment      production in project second-audience
  PASS  warehouse        connected for production
  PASS  server sdk key   belongs to production
  PASS  database         postgresql accepts connections
  PASS  model key        GEMINI_API_KEY is set
  PASS  server           booking tools listed at http://127.0.0.1:8000/mcp

doctor: all checks passed
```

`sa start experiments/error-style-v1.yaml --dry-run` (on the running experiment, so everything
is reused and nothing would change):

```text
Plan for error-style-v1 in Flagsmith environment production:
  - reuse  flag error_style (default = control arm)
  - reuse  variant prescriptive = {"suggest_alternative": true, "corrected_call": true, "caution_note": false}
  - reuse  metric 'Tool calls per session': mean of task_finished, primary, expected decrease
  - reuse  metric 'Task completed correctly': occurrence of task_completed, guardrail, expected not_decrease
  - reuse  metric 'Wrong booking': occurrence of task_wrong_booking, guardrail, expected not_increase
  - reuse  experiment error-style-v1
  - nothing to start: experiment error-style-v1 is already running
  traffic: 100% of exposed sessions; control 50%, prescriptive 50%
  stopping rule: at least 75 exposed sessions per arm, then ship only if win probability on task_finished >= 0.95; hard end 2026-11-29T12:00:00+05:30

Dry run: nothing was changed.
```

`sa status error-style-v1` (2026-11-27 12:29 UTC):

```text
Experiment error-style-v1 (id 680, production): running
Hard end 2026-11-29 06:30:00 UTC: 1d 18h 0m left
Exposed per arm, Flagsmith (as of 2026-11-26 18:02:13 UTC): control 23/75, prescriptive 25/75
Exposed per arm, ledger (live): control 23/75, prescriptive 25/75
Ledger since start: field 1 sessions, 1 in experiment; lab 90 sessions, 47 in experiment
Stopping rule: not met (Flagsmith's counts decide). No win probability or leader is shown before it is.
```

`sa ship error-style-v1 --dry-run` before the stopping rule was met:

```text
  - Stopping rule not met: exposed sessions per arm are control 23, prescriptive 25, below 75, and the hard end 2026-11-29T12:00:00+05:30 has not passed. No winner is named before then.

ship: refused: the stopping rule is not met; the decision is taken once, at the stopping point; nothing was changed
```

`sa report` writes [`reports/error-style-v1/report.md`](reports/error-style-v1/report.md):
setup, headline from Flagsmith, the reconciliation table, split health (chi-square),
exploratory breakdowns by scenario kind, model and source, traffic, limitations and the
decision. `sa propose` read the failing sessions and drafted `error-style-v2`, a challenger
that adds `caution_note` to the prescriptive error; its evidence table is computed from the
ledger, and only the hypothesis text is the model's.

</details>

## Track 04: the Agent Skill

[`skills/flagsmith-run-experiment/`](skills/flagsmith-run-experiment/SKILL.md) is a
stand-alone [Agent Skill](https://agentskills.io/specification) that lets a coding agent run a
disciplined A/B test in Flagsmith from request to rollout, using **only the Flagsmith CLI**,
with two human confirmations and a recorded rollback. It depends on nothing else in this
repository.

| Phase | What happens |
|---|---|
| 1. Preflight | CLI login, project and environment |
| 2. Pre-register | Hypothesis, metric and stopping rule committed to git **before any Flagsmith object exists** |
| 3. Create | Flag, variant, metric and experiment |
| 4. Start | Also tells the app exactly which events to send |
| 5. Check | Won't call a winner before the stopping rule; diagnoses tracking problems such as a wrong event name |
| 6. Decide and roll out | Completes with the decision, reads back experiment, flag and a probe identity, commits the decision, prints the rollback |

- **Safety around Production.** No write before a typed confirmation: exactly two, one to
  start and one to end. Before the irreversible `complete/` call it shows the exact command,
  says it cannot be undone, and prints the rollback. Every write is read back.
- **Resumable.** Each phase writes its exit condition to a state file, so a fresh session
  resumes where the last stopped instead of re-listing everything.
- **Token efficient.** Every read uses a `--jq` filter that returns only the fields the next
  step needs, and the references load only in the phases that need them. Tightening the skill
  cut the documented runs from **2,097,571 to 1,529,781 tokens (27% fewer)**.

Install: copy the directory into an agent's skills folder (for Claude Code,
`.claude/skills/`). The demo runs, token counts and before-and-after are in
[`EVIDENCE.md`](skills/flagsmith-run-experiment/EVIDENCE.md).

## Use of Flagsmith

Flagsmith is the experiment engine, not a side integration. Every step runs through it:

| Flagsmith part | How Second Audience uses it |
|---|---|
| **Multivariate flag / remote config** | `error_style` holds each arm as a JSON style value ([`core/styles.py`](src/second_audience/core/styles.py)), so a new challenger is configuration, not a deploy. |
| **Experimentation (assignment + exposure)** | One `get_experiment_flag` call per session, at its first styled error, with `agent_label`, `source` and `scenario_kind` as identity traits ([`core/experiment.py`](src/second_audience/core/experiment.py)). Falls back to control on timeout, with the session marked out of the experiment. |
| **Metrics and events** | `task_finished` (numeric value, for the mean metric), `task_completed` and `task_wrong_booking`, sent for exposed sessions only. |
| **Bayesian results** | The decision rule reads Flagsmith's `chance_to_win` and credible intervals; the stopping rule counts Flagsmith's exposed identities, not ours. |
| **Flagsmith CLI v2 + Admin API** | `sa start`, `sa ship` and the Agent Skill drive the whole lifecycle, including `experiments/<id>/complete/` ([`operator/flagsmith_admin.py`](src/second_audience/operator/flagsmith_admin.py)). |
| **Segments** | `sa ship --per-model` targets models through a segment on the `agent_label` trait. |
| **Feature flags as kill switches** | `field_enabled` and `field_limits` control the public endpoint without a redeploy. |
| **Audit-log webhook** | An independent record of every Flagsmith write, cross-checked against the operator's own audit log. |

The ledger checks Flagsmith in turn: `sa report` reconciles exposures and event sums per arm
and metric, and every row matched exactly.

| | |
|---|---|
| ![The error_style flag](docs/img/flagsmith-flag.png)<br><sub>The `error_style` multivariate flag</sub> | ![Experiment setup](docs/img/flagsmith-experiment-setup.png)<br><sub>Experiment 680 setup</sub> |
| ![Metrics](docs/img/flagsmith-metrics.png)<br><sub>Primary and guardrail metrics</sub> | ![Exposures](docs/img/flagsmith-exposures.png)<br><sub>Exposures per arm</sub> |

## Impact

- **A question every MCP server owner faces, answered with data.** Whether errors should
  suggest a fix is a real design choice with a real risk. The experiment measured both the
  benefit (fewer tool calls) and the cost (fewer correct completions) on the same sessions.
- **The finding is counter-intuitive and actionable.** The "obvious" improvement made agents
  14% more efficient but less reliable (92.5% against 100% correct). A choice made by taste
  would have shipped it; so would a reading of the primary metric alone.
- **A working pattern, not a mock-up.** Assignment, lazy exposure, conversion events, a
  ledger, reconciliation and a deterministic checker run in production on a public endpoint
  any agent can join today.
- **Routine, safe experimentation.** One approved command sets up a pre-registered
  experiment; one report replaces exports and spreadsheets; one approved command ends it and
  verifies the rollout.
- **Reusable beyond this repository.** The middleware wraps any MCP server (see the
  inventory example), and the Agent Skill works in any project with the Flagsmith CLI.

## Creativity

- **Agents as experiment subjects.** An MCP server's users are agents, so agent sessions are
  its real traffic. That makes a lab of model-driven sessions legitimate, and it lets anyone
  add field traffic by connecting their own agent.
- **Traps.** Five of twelve scenarios are built so that the helpful suggestion is wrong, so a
  prescriptive error can win on efficiency and still be rejected on a guardrail.
- **Exposure at the moment of difference.** Sessions are exposed at their first styled error,
  not at connection, so sessions the arm cannot affect never dilute the result.
- **An operator that cannot cheat.** The decision rule is pre-registered and enforced in
  code; the model writes prose and proposals, never numbers.
- **The loop closes.** `sa propose` reads where agents failed and drafts the next challenger
  as a new flag value, which needs no redeploy to serve.

## Try it with your own agent

The reference server is public: **<https://second-audience.onrender.com>** (landing page),
MCP endpoint `https://second-audience.onrender.com/mcp` (streamable HTTP, no authentication).
It is a free host that sleeps when idle; if the first connection times out, open the landing
page, wait a minute and retry.

Claude Code:

```powershell
claude mcp add --transport http second-audience https://second-audience.onrender.com/mcp
```

VS Code (`.vscode/mcp.json`):

```json
{
  "servers": {
    "second-audience": {
      "type": "http",
      "url": "https://second-audience.onrender.com/mcp"
    }
  }
}
```

Any MCP client with streamable HTTP works the same way. Suggested instruction for the agent:

```text
Use the second-audience tools. Call begin_task, complete the task it gives you, then call finish_task.
```

Your session is recorded as **field** traffic and always reported apart from lab traffic.
**What is logged:** every tool call (name, arguments, response), the client name your MCP
client reports, and a salted one-way hash of your IP address used only for rate limiting (the
address itself is never stored or logged). Do not type personal information into tool
arguments. Limits: 10 new sessions per IP per hour, 12 tool calls per session, 10 minutes idle
timeout. Details: [`docs/deployment.md`](docs/deployment.md).

## Architecture

```mermaid
flowchart LR
    subgraph Subjects
        LAB[Lab runner<br/>Gemini and Claude models]
        FIELD[Field agents<br/>any MCP client]
    end
    subgraph Server["Reference MCP server (FastMCP)"]
        TOOLS[Booking tools]
        SESS[Session manager<br/>world sandbox + checker]
        ERR[Error renderer<br/>style from flag]
    end
    subgraph Core["second_audience.core"]
        EXP[ExperimentClient]
        LEDGER[(Ledger<br/>Postgres / SQLite)]
    end
    subgraph Flagsmith["Flagsmith Cloud"]
        FLAG[Multivariate flag<br/>error_style]
        STATS[Experiment results<br/>Bayesian]
    end
    OP[Operator CLI: sa] -->|flagsmith CLI + Admin API| Flagsmith
    OP --> LEDGER
    HUMAN((Human)) -->|typed approval| OP
    LAB -->|MCP over HTTP| TOOLS
    FIELD -->|MCP over HTTP| TOOLS
    TOOLS --> SESS --> ERR
    ERR --> EXP
    SESS --> EXP
    EXP -->|flag, exposure, events| FLAG
    FLAG --> STATS
    SESS --> LEDGER
    Flagsmith -.->|audit-log webhook| Server
```

| Component | Package | Role |
|---|---|---|
| Core middleware | `second_audience.core` | `SecondAudience` (public API), `ExperimentClient` (Flagsmith SDK: assignment, exposure, events), `ErrorStyle`, `Ledger` (SQLAlchemy Core) |
| Reference server | `second_audience.booking` | FastMCP room-booking server: seven tools, twelve scenarios, suggestion heuristic, checker, field limits, audit webhook, `/healthz` |
| Lab runner | `second_audience.lab` | Agent sessions over MCP: Gemini models (own loop) and Claude Haiku through the headless Claude Code CLI (amendment A1); paced to free-tier quotas, resumable |
| Operator agent | `second_audience.operator` | `sa` CLI: doctor, start, status, report, propose, ship |
| Demo kit | `second_audience.demo` | Read-only side-by-side replay of recorded sessions and pair finder |

Full detail, contracts and data model: [`docs/02-architecture.md`](docs/02-architecture.md).

## Use it on your own MCP server

`second_audience.core` exposes a small API, `SecondAudience`, that wraps the experiment client
and, optionally, the ledger: resolve the variant lazily at the first response that differs
between arms (which records the exposure), and send outcome events only for sessions exposed
inside a running experiment. It runs offline with the control style when
`FLAGSMITH_ENVIRONMENT_KEY` is not set.

[`examples/inventory_server/`](examples/inventory_server/) is a second, unrelated MCP server
(stock reservation, three tools) built on it. The code below is copied from
[`server.py`](examples/inventory_server/server.py), which `tests/test_example_inventory.py`
exercises:

```python
from second_audience.core import TASK_COMPLETED, TASK_FINISHED, ErrorStyle, SecondAudience

sa = SecondAudience.from_settings(settings, flag_name=settings.sa_example_flag_name)

# In a tool, at the state-dependent failure whose wording you are testing:
            if order.stock[(sku, warehouse)] < quantity:
                style = sa.variant(session_id)  # lazy exposure: the first styled error
                return insufficient_stock(order, sku, warehouse, quantity, style)

# When the session ends:
        if completed:
            sa.outcome(session_id, TASK_COMPLETED)
        sa.outcome(session_id, TASK_FINISHED, value=calls)
        sa.end(session_id)
```

See both arms of the same failing call, with no Flagsmith account:
`uv run python -m examples.inventory_server.client`.

**Reusable today:** lazy one-call assignment and exposure with a per-session cache and a
control fallback; outcome events with numeric values, sent only for enrolled sessions; the
ledger and its reconciliation; the operator commands, which work from any spec in
`experiments/<slug>.yaml`. **Still project-specific:** the style fields (`ErrorStyle` has three
booleans), the fixed event names, the ledger's booking-oriented columns and the per-domain
outcome checker. Configurable style models and event names are future work.

## Quick start

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/). Every command works in Windows
PowerShell from the repository root.

```powershell
git clone https://github.com/Ishaan2053/second-audience.git
cd second-audience
uv sync
uv run pytest -m "not network"   # the offline suite, as CI runs it
```

Running the server offline, the operator with credentials, the full environment variable
reference and the network tests are documented in **[`docs/SETUP.md`](docs/SETUP.md)**.

> [!WARNING]
> Never run `scripts/smoke.py` or the lab runner against the production server or with
> production credentials while an experiment is running: scripted sessions would be counted
> in the live experiment. See [`docs/SETUP.md`](docs/SETUP.md#run-the-reference-server-offline).

## Project in numbers

| | |
|---|---|
| Experiment | 1 pre-registered experiment on Flagsmith Cloud, run to its stopping rule |
| Agent sessions | 468 (467 lab, 1 field); 175 exposed |
| Models | 3 (`gemini-3.1-flash-lite`, `gemini-3.5-flash-lite`, `claude-haiku-5-5`) |
| Reconciliation | Flagsmith and ledger counts matched exactly, every arm and metric |
| Tests | 776, CI green on `main` |
| Releases | `v0.1.0`, `v0.2.0`, `v0.3.0`, [`v1.0.0`](https://github.com/Ishaan2053/second-audience/releases/tag/v1.0.0) |
| Agent Skill | 6 phases, 2 human confirmations, 27% fewer tokens after tightening |

## Limitations

- **A mixed lab population of small models.** Two Gemini Flash-Lite models on free quota and,
  after both reached their daily limit, `claude-haiku-5-5` through Claude Code (amendment A1,
  decided from enrolment counts only). Haiku reached a styled error less often (23% of
  sessions, against 30% and 62%). Other models may behave differently, and the same loop can
  test them.
- **A reference server, not a production system.** Twelve synthetic scenarios in one fictional
  office. The trap share (5 of 12) is a design choice, not an estimate of how often real
  suggestions are wrong.
- **Sample size.** At 75 exposed sessions per arm only large effects reach a 0.95 win
  probability. Flagsmith returns no inference for a metric until each arm has 50 identities and
  5 conversions, so with no wrong booking in either arm that guardrail is reported from ledger
  counts only.
- **Guardrail sensitivity (not pre-registered).** Of the 6 prescriptive sessions that did not
  complete correctly, 3 were abandoned mid-session on 28 Nov in a pattern consistent with lab
  runner connection drops rather than agent behaviour (one had already booked correctly).
  An approximate re-analysis without those 3 (74 of 77) gives a guardrail interval that just
  crosses zero. The decision stands as pre-registered; the efficiency–reliability trade-off
  deserves a larger follow-up run.
- **Per-session identity.** Each session is a new Flagsmith identity, so the unit of analysis
  is the session, not the agent.
- **Exploratory breakdowns.** Breakdowns by scenario kind, model and source come from the
  ledger and were not decision criteria; several per-model cells hold fewer than 20 sessions.
- **Few field sessions.** One field session in the final data. Flagsmith's results cannot be
  split by trait, so the ledger reports lab and field apart.
- **The primary metric changed before the start.** The pilot put correct completion at its
  ceiling, so tool calls became primary before the experiment started (`HYPOTHESIS.md`
  section 2).
- **Public endpoint.** A free host that sleeps when idle. The per-IP limit reads the leftmost
  `X-Forwarded-For` entry, which a client can spoof; the global session cap bounds the load.
- **Follow-up experiments from `sa propose`.** A proposal reuses the source flag (which
  `sa start` refuses while it carries the old variant) and copies the source's hard end;
  report prose assumes control is the informative style. These only affect a second
  experiment and are left for after the hackathon.

## References

- **Project documents:** [results write-up](docs/RESULTS.md) ·
  [pre-registration](HYPOTHESIS.md) · [generated report](reports/error-style-v1/report.md) ·
  [decision record](reports/error-style-v1/decision.md) ·
  [architecture](docs/02-architecture.md) · [deployment](docs/deployment.md) ·
  [setup](docs/SETUP.md) · [project state](docs/PROJECT-STATE.md) ·
  [Flagsmith findings](docs/spike-findings.md)
- **Flagsmith:** [documentation](https://docs.flagsmith.com) ·
  [Python SDK](https://docs.flagsmith.com/clients/server-side) ·
  [CLI](https://github.com/Flagsmith/flagsmith-cli) ·
  [Admin API](https://docs.flagsmith.com/integrating-with-flagsmith/flagsmith-api-overview/admin-api)
- **Model Context Protocol:** [specification](https://modelcontextprotocol.io/specification) ·
  [FastMCP](https://gofastmcp.com) ·
  [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- **Agent Skills:** [specification](https://agentskills.io/specification)

## About this build

Built during Toggle Wars: The Flagsmith Experimentation Hackathon, Nov 26–29, 2026, by a solo
developer, ticket by ticket through GitHub issues, pull requests and CI. The commit history is
public.

Tools: Python 3.12, uv, FastMCP, the MCP Python SDK, the Flagsmith Python SDK and Flagsmith CLI
v2, SQLAlchemy Core, Typer, the Google Gen AI SDK (Gemini free tier for lab agents and the
operator's prose), Supabase Postgres, Render, GitHub Actions. AI coding tools: the
implementation was written with Claude Code as a coding assistant, working ticket by ticket
from the plans in [`docs/`](docs/) under the developer's direction and review.

Licence: MIT. See [LICENSE](LICENSE).
