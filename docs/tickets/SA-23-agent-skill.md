# SA-23: Track 04: Flagsmith Agent Skill for a disciplined experiment

Read `CLAUDE.md` and `docs/02-architecture.md` before starting. This ticket is self-contained;
where it conflicts with an older plan document, the ticket wins and the document is updated.

| Field | Value |
|---|---|
| Priority | P1 |
| Type | feature |
| Estimate | 2.5h |
| Depends on | SA-09 and SA-12 merged (their command knowledge is reused). Start only when SA-16 is on track. |
| Components | `skills/flagsmith-run-experiment/`, README |
| Branch | `feat/SA-23-agent-skill` |
| Can run in parallel with | SA-16 |

## 1. Objective

Package the experiment lifecycle we already proved (pre-register, create, start, guarded status, verdict, rollout) as a standalone Agent Skill that drives the Flagsmith CLI, measured for token use, so the project can also enter Track 04.

## 2. Context

Toggle Wars added Track 04, Flagsmith Agent Skills ($500). A skill is a packaged set of instructions a coding agent loads, following the Agent Skills spec (https://agentskills.io/specification). The track requires a complete Flagsmith job done through the Flagsmith CLI, not a single command, and judges four things: completes the whole job, token efficiency, creative use of the CLI, and safety around production changes. Token count is judged, so the demo run's token count must be recorded. Winning skills are merged into Flagsmith's official skills repository, so the skill must stand alone: it cannot depend on Second Audience's Python code or the `sa` command. One of the organisers' own idea starters is "prove a change works: set up an experiment and roll out the winner", so plain versions of this will be common. Ours differs by enforcing discipline and safety that we built and tested in this project: a hypothesis committed before the start, a stopping rule that blocks early verdicts, and rollback recorded before any production change.

## 3. Scope

**In scope**

- `skills/flagsmith-run-experiment/SKILL.md` and supporting files, valid against the Agent Skills spec.
- A demo run in the `development` environment on a throwaway flag, with the token count recorded.
- `skills/flagsmith-run-experiment/EVIDENCE.md`: transcript summary and token numbers.
- A short README section for Track 04.

**Out of scope**

- Any dependency on `second_audience` code or the `sa` CLI.
- The Flagsmith MCP server (the track specifies the CLI).
- Touching the live `error_style` experiment or any production flag.
- More than one skill.

## 4. Implementation instructions

- **Read first:** the Agent Skills spec (frontmatter fields, naming rules, directory layout, progressive disclosure), the Flagsmith CLI docs (https://docs.flagsmith.com/integrating-with-flagsmith/CLI), `docs/spike-findings.md`, and `src/second_audience/operator/flagsmith_admin.py` for the exact commands that worked. Use Context7 for the CLI. Check the hackathon's Rules tab for anything specific to Track 04 (naming, where the skill must live, how token count is reported) and follow it over this ticket where they differ.
- **Layout:**
  ```
  skills/flagsmith-run-experiment/
    SKILL.md                 short: when to use, the six phases, hard rules
    references/commands.md   exact CLI and `flagsmith api` calls with --json/--jq filters
    references/pitfalls.md   failure modes we hit (see below)
    assets/experiment.template.md   the pre-registration file the agent fills in
    EVIDENCE.md              demo run and token count (not part of the skill's instructions)
  ```
  The `name` in the frontmatter must equal the directory name. Write the `description` so an agent knows when to load it: running an A/B experiment on an existing or new Flagsmith flag from hypothesis to rollout.
- **The job, in six phases.** Each phase states its exit condition so the agent can resume from a state file instead of rediscovering.
  1. *Preflight:* CLI installed and logged in, project and environment resolved, warehouse connected, the flag's current state. Stop with a clear message if any check fails.
  2. *Pre-register:* fill `experiment.md` from the template (question, hypothesis, arms, primary metric and event name, split, minimum exposure per arm, decision threshold, end date, rollback command). Commit it. No experiment is created before this commit exists.
  3. *Create:* flag and keyed variants, metric, experiment. Look up before creating, so a rerun is safe.
  4. *Start:* show the plan, get explicit confirmation from the user, start, verify status is running, write IDs to `.flagsmith-experiment/<slug>.json`.
  5. *Check:* report enrolment against the stopping rule. Before it is met, report progress only and decline to name a leader.
  6. *Decide and roll out:* apply the pre-registered rule; show the exact change and the rollback command; get explicit confirmation; end the experiment and set the winning value, or keep control; read back to verify; append the decision to `experiment.md` and commit.
- **Safety rules, stated as hard rules in SKILL.md:**
  - Never mutate a production environment without showing the exact change and receiving explicit confirmation in the same turn.
  - Record the rollback command before making the change, and print it after.
  - Never edit flag values while an experiment is running.
  - Never print or store credentials.
  - If a command's effect is not documented or verified, stop and ask; do not guess an endpoint.
- **Token efficiency, by design:**
  - Every read uses `--json` with a `--jq` filter that returns only the fields the next step needs. Put the filters in `references/commands.md`.
  - SKILL.md stays short; the agent opens a reference file only in the phase that needs it.
  - The state file holds IDs so no phase re-lists projects, environments or features.
  - Tell the agent to report each phase in one or two lines.
- **`references/pitfalls.md`** (from our experience; confirm each against `docs/spike-findings.md` before writing it down): every variation needs a key and `control` is reserved for the flag's own value; metric event names are case-sensitive and unmatched events are ignored silently; an environment without a connected warehouse rejects events; results refresh is limited to once every five minutes; exposures and conversions must use the same identifier; the flag is locked while the experiment runs.
- **Demo run:** in a clean directory with only the skill installed, ask a fresh agent session to run an experiment on a throwaway flag in `development`, through all six phases (use the smoke script from SA-07, or a short scripted sender, to generate events between phases 4 and 5). Record input, output and total tokens for the run from the session's usage report (for a headless run, `claude -p --output-format json` returns usage; confirm with Context7). Then tighten the skill and rerun once; keep both numbers in `EVIDENCE.md`.
- Clean up the throwaway flag and experiment afterwards.

## 5. Dependencies

- Tickets: SA-09 and SA-12 merged (their command knowledge is reused). Start only when SA-16 is on track.
- Check `docs/tickets/STATUS.md` to confirm they are merged before starting.

## 6. Acceptance criteria

- The skill validates against the Agent Skills spec (frontmatter, naming, layout).
- A fresh agent session with only the skill completes all six phases in `development` without help beyond the two confirmations.
- The skill contains no reference to `second_audience`, `sa` or this repository's code.
- Asking for the winner before the stopping rule is met gets progress and a refusal.
- The agent asks for confirmation before start and before rollout, and prints the rollback command.
- `EVIDENCE.md` records the token count of the demo run and the before/after of the tightening pass.
- The live `error_style` experiment and all production flags are untouched.

## 7. Testing requirements

- Manual: the demo run described above, twice.
- Manual: a rerun from the middle (delete nothing, start a new session) to prove the state file makes it resumable.
- Manual: a deliberately wrong event name, to check that the pitfalls reference leads the agent to diagnose it.

## 8. Definition of done

- All acceptance criteria met and demonstrated, with real command output in the pull request.
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy src` and `uv run pytest` pass locally; CI is green.
- New settings are in `Settings`, `.env.example` and the environment reference.
- Documentation touched by this change is updated to match the code.
- No secrets, dead code or unexplained workarounds.
- `docs/tickets/STATUS.md` updated and the handoff written in the format in `CLAUDE.md`.

## 9. GitHub workflow

1. Issue: `SA-23: Track 04: Flagsmith Agent Skill for a disciplined experiment`. Create it with `gh issue create` if it does not exist, using this file as the body, with labels `P1` and the type label.
2. Branch from an up-to-date `main`: `feat/SA-23-agent-skill`.
3. Commit in small, meaningful steps. Open a pull request titled `SA-23: Track 04: Flagsmith Agent Skill for a disciplined experiment` with `Closes #<issue>` and the template filled in.
4. Wait for CI. Squash-merge when green. Delete the branch.
5. Lean workflow: `/code-review` is not required for this ticket unless stated above; it is mandatory in SA-17.

## 10. Next ticket

None if others are done.