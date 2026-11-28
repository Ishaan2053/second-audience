---
name: flagsmith-run-experiment
description: Run a disciplined A/B experiment on a Flagsmith flag with the Flagsmith CLI, from a committed hypothesis to rolling out the winner. Use when asked to A/B test, experiment on, or prove a change with an existing or new Flagsmith flag, to check an experiment's progress, or to decide and roll out its result. Enforces a pre-registered stopping rule, explicit confirmation before start and rollout, and a recorded rollback command.
license: MIT
compatibility: Needs the Flagsmith CLI v2 or later (logged in with `flagsmith login`), git, and a Flagsmith project whose environment has experiments and a warehouse connection.
metadata:
  version: "1.0"
---

# Run a Flagsmith experiment

Six phases. Each ends with an exit condition written to the state file
`.flagsmith-experiment/<slug>.json` (IDs and `phase`). **First read that exact path**; if it
does not exist, start at phase 1. Do not search the workspace for it. Resume at the first
phase whose exit condition is not met, and never re-list projects, environments or features
that the state file already holds.

Open a reference only in the phase that needs it:
[references/commands.md](references/commands.md) has every command with its `--jq` filter;
[references/pitfalls.md](references/pitfalls.md) is for diagnosing a failure only. Fill
[assets/experiment.template.md](assets/experiment.template.md) in phase 2.

Working style, to keep the run short:

- One plain CLI command per tool call, values written out literally. No shell variables,
  `;`, `&&`, pipes or `if` wrappers: they break on other shells and on command allow-lists.
  Send independent reads together in one step.
- Write the state file once, at each phase's exit.
- Report each phase to the user in one or two lines.

## Hard rules

1. **Confirm every change in the same turn.** Before starting an experiment, before ending
   one, and before any write to a production environment, show the exact command(s) and
   their effect, then stop and wait. Proceed only on an explicit yes to that plan. Treat an
   environment as production unless its name says development, staging, test or similar.
2. **Rollback first.** Write the rollback command into `experiment.md` before the change and
   print it after the change.
3. **No early verdicts.** Until the stopping rule is met, report progress only. Do not name a
   leader, show lift or chance to win, or hint at a direction, even when asked.
4. **Never edit the flag while its experiment is running.**
5. **Never print or store credentials.** The client-side environment key is public; server
   keys (`ser.`) and the CLI login token are not. Never echo `flagsmith auth` tokens.
6. **No guessed endpoints.** Use only the commands in `references/commands.md`. If a command's
   effect is not documented or verified there, stop and ask.
7. **Errors are not always exit codes.** Treat any stderr line starting with `Error:` as a
   failure (see pitfalls).

## Phase 1: Preflight

Commands: "Preflight" in `commands.md`. Check: CLI v2+, logged in, project and environment
resolved (record the environment's client-side key), warehouse connection exists, the flag's
current state, and no other experiment on the flag is `created` or `running`.
Stop with one clear message if any check fails.
**Exit:** state file exists with `project`, `environment`, `flag` and `phase: "preflight"`.

## Phase 2: Pre-register

Copy the template to `experiments/<slug>.md` and fill every field with the user (question,
hypothesis, arms, primary metric and exact event name, split, minimum exposure per arm,
decision rule, end date, rollback). Minimum exposure is at least 50 per arm: Flagsmith shows
no inference below that. Commit only that file:
`git add experiments/<slug>.md` then `git commit -m "Pre-register experiment <slug>"`.
Nothing is created in Flagsmith before this commit exists.
**Exit:** state has `registered_commit` (the commit SHA) and `phase: "registered"`.

## Phase 3: Create

Commands: "Create" in `commands.md`. Look up each object before creating it, so a rerun reuses
it: the flag (default value = control), one keyed variant per arm at weight 0, the metric(s),
then the experiment (status `created`). A new feature appears in every environment of the
project; say so before creating it. If the environment is production, rule 1 applies here.
**Exit:** state has `flag.id`, `variants` (key to option ID), `metrics` (name to ID),
`experiment_id` and `phase: "created"`.

## Phase 4: Start

Show the plan: flag, arms and values, split, traffic, metrics and event names, stopping rule,
and that the flag is locked while it runs. Get explicit confirmation (rule 1). Start, read the
status back, and require `running`. Then tell the user what their app must send: an exposure
through the SDK's experiment-flag call (a plain flag read records none), then the metric
event under the **same identifier**, with the exact, case-sensitive event name.
**Exit:** status `running` read back; state has `started_at` and `phase: "running"`.

## Phase 5: Check

Commands: "Check" in `commands.md`. Refresh (once per 5 minutes; a 429 means use the latest
results), then read the summarised results. The stopping rule is met when every arm has at
least the pre-registered exposures for every metric and the primary metric has inference, or
the end date has passed. Before it is met, report exposures per arm against the minimum and
decline to name a leader (rule 3). `as_of` is UTC: compare it with the current UTC time
before calling results stale. If exposures grow but the metric's sums stay at 0, open
`pitfalls.md` and diagnose the event name and identifier.
**Exit:** stopping rule met, recorded as `phase: "ready"`. Otherwise stay in this phase.

## Phase 6: Decide and roll out

Apply the committed decision rule to the numbers, without changing the rule. The result is
`variant` (with its option ID) or `control`. Show the exact `complete/` call, say that ending
is irreversible, and show the rollback command (commands.md, "Roll out"). Get explicit
confirmation (rule 1). Then end the experiment, read back the experiment and the flag, and
print the rollback command. Append the "Decision" section of `experiment.md` (numbers as read,
rule applied, result, read-back) and commit it.
**Exit:** status `completed` and the served value read back; decision committed;
`phase: "decided"`.
