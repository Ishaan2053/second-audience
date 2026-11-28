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
