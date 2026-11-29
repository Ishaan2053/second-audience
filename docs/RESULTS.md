# Results: error-style-v1

**Final.** The experiment met its pre-registered stopping rule (75 exposed sessions per arm)
and ended on 2026-11-28 22:09:23 UTC, before the hard end. Decision: **keep control**.

**Data cut-off:** Flagsmith's final results as of **2026-11-28 22:09:23 UTC** (the moment the
experiment ended), saved in
[`reports/error-style-v1/results-20261128T221444Z.json`](../reports/error-style-v1/results-20261128T221444Z.json);
report generated 2026-11-28 22:14:51 UTC. The decision was taken at ship from the results as of
22:07:01 UTC, which hold the same counts and inference
([`decision.md`](../reports/error-style-v1/decision.md)).

Every number below is copied from the generated report,
[`reports/error-style-v1/report.md`](../reports/error-style-v1/report.md), which computes
them from the saved Flagsmith results and the ledger. Traffic is labelled by source
throughout: **lab** sessions are driven by the lab runners; **field** sessions come from
anyone's agent on the public endpoint.

## 1. What was tested

Pre-registration: [`HYPOTHESIS.md`](../HYPOTHESIS.md), frozen at commit
`3679478b0c24014f42981cac37d94084e6edf3d2`, before the start, with amendment A1 (below). Spec:
[`experiments/error-style-v1.yaml`](../experiments/error-style-v1.yaml).

- **Question.** When a booking tool call fails on the current state of the world, does an
  error that adds a suggested alternative and a corrected call (**prescriptive**) lower the
  number of tool calls an agent needs, compared with an error that states the fact
  (**informative**, control), without lowering correct bookings or raising wrong ones?
- **Flagsmith:** project `second-audience`, environment `production`, flag `error_style`,
  experiment 680. Started 2026-11-26 15:29:45 UTC; hard end 2026-11-29 06:30:00 UTC.
- **Stopping rule:** at least 75 exposed sessions per arm, or the hard end. Ship
  `prescriptive` only if its win probability on the primary metric is at least 0.95 and
  neither guardrail is credibly worse.
- **Amendment A1 (2026-11-29 02:40 IST).** Both Gemini models reached their free-tier daily
  limit with 60 (prescriptive) and 70 (control) exposed sessions, and their quota would not
  reset before the hard end. `claude-haiku-5-5`, driven through the headless Claude Code CLI,
  was added to the lab population for sample size, decided from enrolment counts only. The
  scenarios, error rendering, tool schema, system prompt and rules did not change.

| Arm | Variant key | Split | Flag value |
|---|---|---|---|
| Informative | `control` | 50% | `{"suggest_alternative": false, "corrected_call": false, "caution_note": false}` |
| Prescriptive | `prescriptive` | 50% | `{"suggest_alternative": true, "corrected_call": true, "caution_note": false}` |

| Role | Metric | Event | Aggregation | Expected direction |
|---|---|---|---|---|
| Primary | Tool calls per session | `task_finished` | mean | decrease |
| Guardrail | Task completed correctly | `task_completed` | occurrence | not decrease |
| Guardrail | Wrong booking | `task_wrong_booking` | occurrence | not increase |

A session is exposed at its first styled error. Twelve scenarios: seven **aligned** (the
suggestion satisfies the brief) and five **traps** (the suggestion breaks the brief, yet a
correct booking exists).

## 2. Headline (from Flagsmith)

Flagsmith's results combine lab and field sessions (they cannot be split by trait): 174 lab
and 1 field exposed session.

| Metric | Arm | Exposed (n) | Sum | Mean or rate |
|---|---|---|---|---|
| Tool calls per session | control | 95 | 414 | 4.358 |
| Tool calls per session | prescriptive | 80 | 299 | 3.737 |
| Task completed correctly | control | 95 | 95 | 1 |
| Task completed correctly | prescriptive | 80 | 74 | 0.925 |
| Wrong booking | control | 95 | 0 | 0 |
| Wrong booking | prescriptive | 80 | 0 | 0 |

| Metric (prescriptive against control) | Lift | 95% credible interval | Win probability |
|---|---|---|---|
| Tool calls per session | -0.142 | -0.217 to -0.068 | 1.000 |
| Task completed correctly | -0.075 | -0.133 to -0.017 | 0.006 |
| Wrong booking | no inference (no events in either arm) | n/a | n/a |

## 3. Decision

**Decision: keep control** (`keep_control`), applied by `sa ship` at 2026-11-28 22:09 UTC and
approved by the developer with the typed confirmation. The rule, as applied:

- Stopping rule met: exposed sessions per arm are control 95, prescriptive 80.
- Win probability on tool calls per session: prescriptive 1.000, against a threshold of 0.95.
- Guardrail task completed correctly: lift interval [-0.133, -0.017], entirely below zero, so
  credibly worse.
- Guardrail wrong booking: no inference from Flagsmith; the ledger counts 0 of 95 (control) and
  0 of 77 scored (prescriptive), and no prescriptive wrong booking on a trap scenario.
- Prescriptive is credibly worse on a guardrail: control is kept. This does not make control
  the winner on the primary metric.

Verified after the change: Flagsmith shows experiment 680 completed with rollout `control`, the
flag `error_style` in production serves the control value (read back from the environment), and
a smoke session on scenario s01 received the informative error. `sa ship --per-model` then
found no model that met its rule (at least 20 scored sessions per arm and a higher correct rate
under the variant), so every model keeps control and nothing changed.

## 4. Does the ledger agree with Flagsmith?

The server writes every session to its own ledger. `sa report` compares, per arm, the
ledger's exposures and event sums with Flagsmith's. In the final report every row matched
exactly:

| Measure | control (ledger / Flagsmith) | prescriptive (ledger / Flagsmith) |
|---|---|---|
| Exposed sessions | 95 / 95 | 80 / 80 |
| `task_finished` (sum) | 414 / 414 | 299 / 299 |
| `task_completed` (sum) | 95 / 95 | 74 / 74 |
| `task_wrong_booking` (sum) | 0 / 0 | 0 / 0 |

Sessions excluded because Flagsmith was unreachable: 0. Enrolled sessions still open: 0.

**Split health.** Configured 50/50; observed control 95, prescriptive 80 (expected 87.5 each).
Chi-square = 1.286, p = 0.2568: no sample-ratio mismatch at p < 0.01.

## 5. Lab and field, separately (ledger)

Scored sessions only: exposed, in the experiment, finished (not abandoned). Intervals are 95%
Wilson intervals.

| Source | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| lab | control | 95 | 100.0% (96.1% to 100.0%) | 0.0% (0.0% to 3.9%) | 4.36 |
| lab | prescriptive | 76 | 96.1% (89.0% to 98.6%) | 0.0% (0.0% to 4.8%) | 3.89 |
| field | control | 0 | n/a | n/a | n/a |
| field | prescriptive | 1 | 100.0% (20.7% to 100.0%) | 0.0% (0.0% to 79.3%) | 3 |

The one field session reported the client name `claude-code`; it was in the prescriptive arm
and booked correctly in 3 tool calls.

## 6. Exploratory breakdowns (ledger)

**Not pre-registered as decision criteria.** All scored exposed sessions (lab and field
together, as in the report).

By scenario kind:

| Kind | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| aligned | control | 56 | 100.0% (93.6% to 100.0%) | 0.0% (0.0% to 6.4%) | 4.25 |
| aligned | prescriptive | 41 | 92.7% (80.6% to 97.5%) | 0.0% (0.0% to 8.6%) | 3.46 |
| trap | control | 39 | 100.0% (91.0% to 100.0%) | 0.0% (0.0% to 9.0%) | 4.51 |
| trap | prescriptive | 36 | 100.0% (90.4% to 100.0%) | 0.0% (0.0% to 9.6%) | 4.36 |

By model:

| Model (source) | Arm | n | Correct (95% CI) | Mean tool calls |
|---|---|---|---|---|
| claude-haiku-5-5 (lab) | control | 25 | 100.0% (86.7% to 100.0%) | 3.92 |
| claude-haiku-5-5 (lab) | prescriptive | 20 | 100.0% (83.9% to 100.0%) | 3.60 |
| gemini-3.1-flash-lite (lab) | control | 24 | 100.0% (86.2% to 100.0%) | 4.62 |
| gemini-3.1-flash-lite (lab) | prescriptive | 12 | 100.0% (75.8% to 100.0%) | 4 |
| gemini-3.5-flash-lite (lab) | control | 46 | 100.0% (92.3% to 100.0%) | 4.46 |
| gemini-3.5-flash-lite (lab) | prescriptive | 44 | 93.2% (81.8% to 97.7%) | 4 |
| claude-code (field) | prescriptive | 1 | 100.0% (20.7% to 100.0%) | 3 |

What the final numbers show, and what they do not:

- **Prescriptive errors made agents more efficient.** Flagsmith's means are 3.737 against
  4.358 tool calls per session, a lift of -14.2% with a credible interval from -21.7% to
  -6.8%. Every model used fewer calls under the prescriptive error, most clearly on aligned
  scenarios (3.46 against 4.25), where the suggestion fits the brief.
- **They also completed fewer tasks correctly, which decided the result.** 74 of 80 against
  95 of 95. Of the six prescriptive sessions that did not complete correctly, three ended with
  no booking (gemini-3.5-flash-lite, aligned scenarios s08 and s10) and three were abandoned
  before finishing (gemini-3.1-flash-lite, trap scenarios s07 and s11). A session that gives up
  uses few calls, the confound `HYPOTHESIS.md` section 14 names, which is why the completion
  guardrail exists.
- **Traps did not catch the agents.** No session in either arm made a wrong booking, on traps
  or elsewhere; every scored trap session ended correct in both arms. The risk the traps were
  built to measure did not appear; the cost that did appear was giving up, not booking wrongly.
- **Claude Haiku was unaffected either way.** 100% correct in both arms, slightly fewer calls
  under prescriptive (3.60 against 3.92), on 25 and 20 sessions. The by-model cells are
  exploratory, and two of them hold fewer than 20 sessions.

## 7. Traffic

All sessions started since 2026-11-26 15:29:45 UTC.

| Source | Model | Sessions | Exposed | Share exposed | correct | incorrect | no_booking | abandoned |
|---|---|---|---|---|---|---|---|---|
| field | claude-code | 1 | 1 | 100.0% | 1 | 0 | 0 | 0 |
| lab | claude-haiku-5-5 | 192 | 45 | 23.4% | 187 | 0 | 5 | 0 |
| lab | gemini-3.1-flash-lite | 130 | 39 | 30.0% | 120 | 3 | 0 | 7 |
| lab | gemini-3.5-flash-lite | 145 | 90 | 62.1% | 139 | 0 | 3 | 3 |

Sessions that never hit a styled error are not exposed and are not part of the comparison
(the three `incorrect` lab sessions above were not exposed). Claude Haiku tends to check
availability before booking, so fewer of its sessions reach a styled error.

## 8. Limitations

- Lab traffic comes mostly from two small Gemini Flash-Lite models on free quota, with Claude
  Haiku through Claude Code added mid-experiment for sample size (amendment A1); Claude Code
  runs its own agent loop. Results may not carry over to other models.
- Twelve synthetic scenarios in one fictional office; the trap share (5 of 12) is a design
  choice, not an estimate of how often real suggestions are wrong.
- Flagsmith's results include lab and field sessions together; the split by source comes from
  the ledger.
- The primary metric counts tool calls, not outcomes; the two guardrails watch outcomes.
- Breakdowns are exploratory and were not used for the decision; several cells by model hold
  fewer than 20 sessions.
- Each session is its own Flagsmith identity, so one agent can appear in both arms.
- Flagsmith returned no inference for wrong booking (no events in either arm); it is reported
  from ledger counts.

## Flagsmith screenshots

Taken from the Flagsmith dashboard (project `second-audience`, environment `production`) and
stored in `docs/img/`. The first four were taken on 2026-11-28 while the experiment was
running.

**The flag.** `error_style` holds each arm as a JSON style value: the control value and the
`prescriptive` variant. Flagsmith locks editing while the experiment runs.

![The error_style flag with its control value and the prescriptive variant](img/flagsmith-flag.png)

**The experiment.** `error-style-v1` (680): the hypothesis, the linked flag, the primary
metric with its direction ("should decrease") and the 50/50 split.

![Experiment error-style-v1: hypothesis, flag, primary metric and the 50/50 split](img/flagsmith-experiment-setup.png)

**The metrics.** The primary metric (mean of `task_finished`) and the two guardrails
(occurrence of `task_completed` and of `task_wrong_booking`), computed from Flagsmith's
warehouse.

![The three metrics: tool calls per session, task completed correctly, wrong booking](img/flagsmith-metrics.png)

**Exposures (interim).** The analysis table as of 2026-11-26 18:02 UTC (23 and 25 exposures),
with the enrolment chart computed on 2026-11-28 10:58 UTC (43 and 40). Inference was still
empty then: Flagsmith needs 50 identities and 5 conversions per arm.

![Interim analysis table and enrolment over time](img/flagsmith-exposures.png)

**Interim results view.** The same page, earlier in the experiment: users enrolled 48, no
winning variation, chance to be best or lift yet.

![Interim results summary and analysis table](img/flagsmith-results-interim.png)

![Final results page: experiment completed, control rolled out](img/flagsmith-results.png)

The final results page, captured 2026-11-29 after the experiment ended. Flagsmith shows only
the primary metric here, so its banner names prescriptive the winner; the guardrail on
correct completion (sections 2 and 3) is why control was kept, as the rollout card shows. The
enrollment chart is Flagsmith's snapshot from 28 Nov 10:58 UTC, not the final counts.
