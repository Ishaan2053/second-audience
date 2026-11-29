# Final Submission Checklist

Internal deadline: Nov 29, 2026, 6:00 PM IST. Hard deadline: 8:00 PM IST.

Status as of 2026-11-29, 12:30 IST. Each ticked item names its evidence; unticked items are
open, with their owner. The full picture is in [`PROJECT-STATE.md`](PROJECT-STATE.md).

## Experiment

- [x] `HYPOTHESIS.md` commit predates the experiment start time: `3679478` at 15:26:54 UTC,
  start 15:29:45 UTC on 2026-11-26.
- [x] Lab runs stopped with enough buffer for events to reach results: stopped before the
  ship; reconciliation found no missing events.
- [x] Final results JSON saved under `reports/`:
  `reports/error-style-v1/results-20261128T220820Z.json` (used at ship) and
  `results-20261128T221444Z.json` (final report).
- [x] Screenshots of Flagsmith: flag, experiment setup, metrics, exposures, interim results
  and final results, all in `docs/img/`.
- [x] `sa report` generated and reviewed by a human; every number traced to results or
  ledger: `reports/error-style-v1/report.md` (template prose, no model).
- [x] Ledger and Flagsmith counts reconcile: every row matches (report section 4).
- [x] Lab and field traffic reported separately and labelled: report sections 6–7,
  `docs/RESULTS.md` section 5.
- [x] Ship or no-ship decision recorded in the audit log: `ship` and `ship_verify` rows,
  approved by Ishaan2053; `reports/error-style-v1/decision.md` (keep_control).

## Repository

- [x] Public, MIT licence, no secrets in history: the repository is public, `LICENSE` is MIT,
  and the secret scan and GitGuardian pass in CI.
- [x] `main` green in CI.
- [x] `v1.0.0` tag and GitHub release with notes: `7693189`, latest release (`v0.3.0` on
  `88d6483` too).
- [x] `/code-review` findings resolved or listed as known limitations: fixed in SA-17a (#53);
  the rest are under Limitations in the README.
- [ ] `/ship` check run and its actual result recorded. **Developer.**

## README

- [x] One-line pitch and the corrected framing (two audiences of a product).
- [x] Sections titled with the four judging criteria: Use of Flagsmith, Impact, Creativity,
  Demo video.
- [x] Track 01 section: hypothesis, flag, metric, result.
- [x] Track 02 section: operator commands, approval points, sample output.
- [x] Track 04 section: the Agent Skill.
- [x] Architecture diagram (Mermaid, in the Architecture section).
- [x] "Connect your own agent" instructions with the public URL ("Try it with your own
  agent").
- [x] Local setup, environment variable reference, test instructions.
- [x] Honest limitations: lab population (mixed Gemini and Claude, amendment A1), reference
  server, sample size, field count.
- [x] Link to the demo video: <https://youtu.be/61mylo0vono>, with a thumbnail at the top of
  the README (SA-17c).

## Demo video

Plan and verified shot states: [`demo-video-prep.md`](demo-video-prep.md).

- [ ] Problem, build, where Flagsmith fits, in that order.
- [ ] Side-by-side agent behaviour (replays verified valid).
- [ ] Operator flow with an approval prompt on screen (a real prompt is available through
  workaround 7a-B).
- [ ] Flagsmith results page on screen.
- [ ] Length within any limit stated on the submission form (target 3:00).
- [x] Uploaded: <https://youtu.be/61mylo0vono> (YouTube oEmbed answers without sign-in).

## Deployment

- [x] Public endpoint responds at `/healthz`: `status: ok`. It served the `v1.0.0` commit
  `7693189` after the release, and now serves later documentation and fix commits on `main`.
- [ ] An external MCP client completed a task end to end today. The last field session was
  on 2026-11-26 (claude-code, correct). **Developer, optional:** run one during the video's
  field shot.

## Submission form

- [ ] Repo link, README, video link.
- [ ] Tracks selected: Track 01, Track 02 and Track 04. Confirm on the form how to choose
  several tracks, and the Track 04 rules.
- [ ] Submitted before 6:00 PM IST; confirmation saved.
