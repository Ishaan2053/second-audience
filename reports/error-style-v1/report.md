# Report: error-style-v1

Decision: **keep_control**. Results refreshed for this report.

Prose in sections 1 and 9: fixed template (no model used). Every other line, and every number, is computed from the saved Flagsmith results, `manual.yaml` and the ledger.

## 1. Summary

Experiment error-style-v1 asks whether an error that suggests an alternative and a corrected call (prescriptive) lowers tool calls per session compared with an error that only states the fact (informative). Flagsmith counts control 95, prescriptive 80 exposed sessions. Under the pre-registered rule the decision is: keep_control.

## 2. Setup

- Question: When a booking tool call fails on the current state of the world, an error that adds a suggested alternative and a corrected call (prescriptive) lowers the number of tool calls an agent needs to finish the task, compared with an error that states the fact (informative), without lowering correct bookings or raising wrong ones.
- Pre-registration: [HYPOTHESIS.md](../../HYPOTHESIS.md), frozen at commit `3679478b0c24014f42981cac37d94084e6edf3d2`
- Flagsmith: environment `production`, flag `error_style`, experiment 680
- Started: 2026-11-26 15:29:45 UTC; hard end: 2026-11-29 06:30:00 UTC
- Stopping rule: at least 75 exposed sessions per arm, or the hard end; ship only if the win probability on the primary metric is at least 0.95 and no guardrail is credibly worse
- Results: Flagsmith as of 2026-11-28 22:09:23 UTC, saved in `reports/error-style-v1/results-20261128T221444Z.json`; report generated 2026-11-28 22:14:51 UTC

| Arm | Variant key | Split | Flag value |
|---|---|---|---|
| Informative | `control` | 50% | `{"suggest_alternative": false, "corrected_call": false, "caution_note": false}` |
| Prescriptive | `prescriptive` | 50% | `{"suggest_alternative": true, "corrected_call": true, "caution_note": false}` |

| Role | Metric | Event | Aggregation | Expected direction |
|---|---|---|---|---|
| primary | Tool calls per session | `task_finished` | mean | decrease |
| guardrail | Task completed correctly | `task_completed` | occurrence | not_decrease |
| guardrail | Wrong booking | `task_wrong_booking` | occurrence | not_increase |

## 3. Headline result (from Flagsmith)

**Primary: Tool calls per session** (`task_finished`)

| Arm | Exposed (n) | Sum | Mean (sum / n) |
|---|---|---|---|
| control | 95 | 414 | 4.358 |
| prescriptive | 80 | 299 | 3.737 |

prescriptive against control: lift -0.142, 95% credible interval -0.217 to -0.068, win probability 1.000.

**Guardrail: Task completed correctly** (`task_completed`)

| Arm | Exposed (n) | Sum | Rate (sum / n) |
|---|---|---|---|
| control | 95 | 95 | 1 |
| prescriptive | 80 | 74 | 0.925 |

prescriptive against control: lift -0.075, 95% credible interval -0.133 to -0.017, win probability 0.006.

**Guardrail: Wrong booking** (`task_wrong_booking`)

| Arm | Exposed (n) | Sum | Rate (sum / n) |
|---|---|---|---|
| control | 95 | 0 | 0 |
| prescriptive | 80 | 0 | 0 |

No inference from Flagsmith: it needs at least 50 exposed identities and 5 conversions per arm for each metric.


## 4. Reconciliation

Ledger counts against Flagsmith's, per arm. "Ledger at as_of" counts only what the ledger had recorded by Flagsmith's as_of time, which separates event latency from lost events.

| Measure | Arm | Ledger | Ledger at as_of | Flagsmith | Difference | Likely cause |
|---|---|---|---|---|---|---|
| Exposed sessions | control | 95 | 95 | 95 | 0 | match |
| task_finished (sum) | control | 414 | 414 | 414 | 0 | match |
| task_completed (sum) | control | 95 | 95 | 95 | 0 | match |
| task_wrong_booking (sum) | control | 0 | 0 | 0 | 0 | match |
| Exposed sessions | prescriptive | 80 | 80 | 80 | 0 | match |
| task_finished (sum) | prescriptive | 299 | 299 | 299 | 0 | match |
| task_completed (sum) | prescriptive | 74 | 74 | 74 | 0 | match |
| task_wrong_booking (sum) | prescriptive | 0 | 0 | 0 | 0 | match |

Sessions exposed while Flagsmith was unreachable (fallback, excluded from both sides by design): 0. Enrolled sessions still open (no events sent yet): 0.

## 5. Split health

| Arm | Configured | Expected | Observed (Flagsmith) |
|---|---|---|---|
| control | 50% | 87.50 | 95 |
| prescriptive | 50% | 87.50 | 80 |

Chi-square (1 degree of freedom) = 1.286, p = 0.2568: no sample-ratio mismatch at p < 0.01. Flagsmith's own SRM p-value: not reported.

## 6. Breakdowns (ledger)

**Exploratory: not pre-registered as decision criteria; small samples.**

Scored sessions only: exposed, in the experiment, and finished (not abandoned). Rates use the final booking state; intervals are 95% Wilson intervals.

### All exposed sessions

| Group | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| all | control | 95 | 100.0% (96.1% to 100.0%) | 0.0% (0.0% to 3.9%) | 4.36 |
| all | prescriptive | 77 | 96.1% (89.2% to 98.7%) | 0.0% (0.0% to 4.8%) | 3.88 |

### By scenario kind

| Group | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| aligned | control | 56 | 100.0% (93.6% to 100.0%) | 0.0% (0.0% to 6.4%) | 4.25 |
| aligned | prescriptive | 41 | 92.7% (80.6% to 97.5%) | 0.0% (0.0% to 8.6%) | 3.46 |
| trap | control | 39 | 100.0% (91.0% to 100.0%) | 0.0% (0.0% to 9.0%) | 4.51 |
| trap | prescriptive | 36 | 100.0% (90.4% to 100.0%) | 0.0% (0.0% to 9.6%) | 4.36 |

### By model

| Group | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| claude-code | control | 0 | n/a | n/a | n/a |
| claude-code | prescriptive | 1 | 100.0% (20.7% to 100.0%) | 0.0% (0.0% to 79.3%) | 3 |
| claude-haiku-5-5 | control | 25 | 100.0% (86.7% to 100.0%) | 0.0% (0.0% to 13.3%) | 3.92 |
| claude-haiku-5-5 | prescriptive | 20 | 100.0% (83.9% to 100.0%) | 0.0% (0.0% to 16.1%) | 3.60 |
| gemini-3.1-flash-lite | control | 24 | 100.0% (86.2% to 100.0%) | 0.0% (0.0% to 13.8%) | 4.62 |
| gemini-3.1-flash-lite | prescriptive | 12 | 100.0% (75.8% to 100.0%) | 0.0% (0.0% to 24.2%) | 4 |
| gemini-3.5-flash-lite | control | 46 | 100.0% (92.3% to 100.0%) | 0.0% (0.0% to 7.7%) | 4.46 |
| gemini-3.5-flash-lite | prescriptive | 44 | 93.2% (81.8% to 97.7%) | 0.0% (0.0% to 8.0%) | 4 |

### By source

| Group | Arm | n | Correct (95% CI) | Wrong booking (95% CI) | Mean tool calls |
|---|---|---|---|---|---|
| field | control | 0 | n/a | n/a | n/a |
| field | prescriptive | 1 | 100.0% (20.7% to 100.0%) | 0.0% (0.0% to 79.3%) | 3 |
| lab | control | 95 | 100.0% (96.1% to 100.0%) | 0.0% (0.0% to 3.9%) | 4.36 |
| lab | prescriptive | 76 | 96.1% (89.0% to 98.6%) | 0.0% (0.0% to 4.8%) | 3.89 |

## 7. Traffic

All sessions started since 2026-11-26 15:29:45 UTC.

| Source | Model | Sessions | Exposed | Share exposed | In experiment | Excluded (Flagsmith unreachable) |
|---|---|---|---|---|---|---|
| field | claude-code | 1 | 1 | 100.0% | 1 | 0 |
| lab | claude-haiku-5-5 | 192 | 45 | 23.4% | 45 | 0 |
| lab | gemini-3.1-flash-lite | 130 | 39 | 30.0% | 39 | 0 |
| lab | gemini-3.5-flash-lite | 145 | 90 | 62.1% | 90 | 0 |

| Source | Model | correct | incorrect | no_booking | budget_exhausted | abandoned | open |
|---|---|---|---|---|---|---|---|
| field | claude-code | 1 | 0 | 0 | 0 | 0 | 0 |
| lab | claude-haiku-5-5 | 187 | 0 | 5 | 0 | 0 | 0 |
| lab | gemini-3.1-flash-lite | 120 | 3 | 0 | 0 | 7 | 0 |
| lab | gemini-3.5-flash-lite | 139 | 0 | 3 | 0 | 3 | 0 |

## 8. Limitations

- Lab traffic comes mostly from two small Gemini Flash-Lite models on free quota, with a Claude model (Claude Haiku through Claude Code) added mid-experiment for sample size (HYPOTHESIS.md, amendment A1); results may not carry over to other models.
- Twelve synthetic scenarios in one fictional office; the trap share (5 of 12) is a design choice, not an estimate of how often real suggestions are wrong.
- Flagsmith's results include lab and field sessions together (its results cannot be split by trait); the breakdowns by source come from the ledger.
- The primary metric counts tool calls, not outcomes; the two guardrails watch outcomes.
- Breakdowns are exploratory and were not used for the decision.
- Breakdown cells with fewer than 20 scored sessions: by model: claude-code / control (n = 0); by model: claude-code / prescriptive (n = 1); by model: gemini-3.1-flash-lite / prescriptive (n = 12); by source: field / control (n = 0); by source: field / prescriptive (n = 1).
- Flagsmith returned no inference for: Wrong booking.
- Field sessions included in Flagsmith's counts: 1.

## 9. Decision

**Decision: keep_control.**

The variant was credibly worse on the guardrail Task completed correctly, so the informative style is kept; this does not make control the winner on the primary metric.

Rule applied (pre-registered in HYPOTHESIS.md section 10):

- Stopping rule met: exposed sessions per arm are control 95, prescriptive 80.
- Win probability on 'Tool calls per session': prescriptive 1.000, control 0.000, against a threshold of 0.95.
- Guardrail 'Task completed correctly': lift interval [-0.133, -0.017], credibly worse.
- Guardrail 'Wrong booking': no inference from Flagsmith; ledger counts are reported instead.
- prescriptive is credibly worse on Task completed correctly: control is kept.

No wrong bookings by prescriptive on trap scenarios (ledger).

## Independent audit trail

Operator actions that changed Flagsmith, each paired with the nearest event from Flagsmith's own audit log (received through the audit-log webhook) within 10 minutes. Events from another environment than `production`, or naming another feature than `error_style`, are left out; pairing is otherwise by time only.

| Operator action | At (ledger) | Approved by | Flagsmith event | At (Flagsmith) | Gap (s) |
|---|---|---|---|---|---|
| start | 2026-11-26 15:29:49 UTC | Ishaan2053 | no matching event | n/a | n/a |
| ship | 2026-11-28 22:09:24 UTC | Ishaan2053 | no matching event | n/a | n/a |

No Flagsmith audit events have been received: the webhook is not configured, or Flagsmith has not delivered any.

Sections 1 to 9 use `reports/error-style-v1/results-20261128T221444Z.json`. The record below is the decision recorded at ship from the results it names, and is the one applied. Section 9 and the sections above it can differ from it because the results have since been refreshed, or the ledger or `manual.yaml` has changed.

## Decision (2026-11-28 22:09 UTC)

Decision recorded at ship from results `reports/error-style-v1/results-20261128T220820Z.json`.

- Decision: **keep_control**, applied by `sa ship` and approved by Ishaan2053 (typed `ship error-style-v1`).
- Results: `reports/error-style-v1/results-20261128T220820Z.json`, Flagsmith as of 2026-11-28 22:07:01 UTC.
- Rule applied (HYPOTHESIS.md section 10):
  - Stopping rule met: exposed sessions per arm are control 95, prescriptive 80.
  - Win probability on 'Tool calls per session': prescriptive 1.000, control 0.000, against a threshold of 0.95.
  - Guardrail 'Task completed correctly': lift interval [-0.133, -0.017], credibly worse.
  - Guardrail 'Wrong booking': no inference from Flagsmith; ledger counts are reported instead.
  - prescriptive is credibly worse on Task completed correctly: control is kept.
- Flagsmith: experiment 680 is completed (ended 2026-11-28T22:09:23.172886Z), rollout_decision `control`.
- Flag `error_style` in production now serves `{"suggest_alternative": false, "corrected_call": false, "caution_note": false}` (expected control: `{"suggest_alternative": false, "corrected_call": false, "caution_note": false}`), read back from the environment.
- Smoke session on scenario s01: error payload showed suggest_alternative False, corrected_call False, caution_note False.
- Verified: experiment ended, flag value and served style match.
