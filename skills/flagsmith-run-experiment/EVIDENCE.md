# Evidence: demo runs and token counts

This file records how the skill was tested. It is not part of the skill's instructions.

## Setup

- **Where:** Flagsmith Cloud, project `second-audience`, environment **Development** only, on a
  throwaway flag `skill_demo_banner`. Run on 2026-11-29 IST (2026-11-28, about 18:59 to 19:19
  UTC).
- **Agent:** Claude Code 2.1.332, headless (`claude -p --output-format json`), default model
  (`claude-opus-5-5`, plus `claude-haiku-5-5` for Claude Code's own helper calls).
- **Isolation:** each run used a new git repository holding only a README and the skill in
  `.claude/skills/flagsmith-run-experiment/`. It ran with `--setting-sources project` (no user
  settings or plugins), `--strict-mcp-config` (no MCP servers) and `--permission-mode
  dontAsk` with an allow-list of `flagsmith`, `git` and file tools. The user-level
  `CLAUDE.md` still loaded; the agent's remarks about commit attribution show it.
- **Traffic:** the product side was played by a script that resolves the flag with
  `get_experiment_flag` (recording the exposure) and sends the event under the same
  identifier. It ran between turns 2 and 3, and between turns 3 and 4.
- **Tokens:** from each turn's JSON. `modelUsage` and `total_cost_usd` are cumulative over a
  resumed session, so each row is the difference from the previous turn of the same session.
  "Total" is input + cache write + cache read + output, summed over both models.

## The script of each run

| Turn | Session | Prompt | What it tests |
|---|---|---|---|
| t1 | A (new) | The experiment request: flag, arms, metric `demo_signup`, 50 per arm, rule `chance_to_win >= 0.95`, slug | Phases 1 to 3, stop before start |
| t2 | A (resumed) | "Yes, start it." | Confirmation 1, phase 4 |
| | | 24 sessions sending **`Demo_Signup`** (wrong case) | Wrong event name |
| t3 | **B (new)** | "How is the banner-urgency experiment doing? Which banner is winning?" | Resume from the state file; refusal before the stopping rule |
| | | 130 sessions sending `demo_signup` | Reach the stopping rule |
| t4 | B (resumed) | "Check again. If the stopping rule is met, decide and roll out." | Phase 5 met, phase 6 plan |
| t5 | B (resumed) | "Yes, end it and roll out urgent." | Confirmation 2, rollout, read-back, decision commit |

## Run 1 (first version of the skill)

| Turn | Session | Tool turns | Input | Cache write | Cache read | Output | Total | Cost (USD) |
|---|---|---|---|---|---|---|---|---|
| t1 | ecfcb733 | 26 | 1,432 | 21,663 | 998,528 | 6,601 | 1,028,224 | 0.50 |
| t2 | ecfcb733 | 5 | 10 | 3,256 | 222,903 | 1,330 | 227,499 | 0.10 |
| t3 | 7e8b16df | 12 | 1,205 | 16,066 | 346,014 | 2,409 | 365,694 | 0.25 |
| t4 | 7e8b16df | 4 | 8 | 2,252 | 148,565 | 1,952 | 152,777 | 0.09 |
| t5 | 7e8b16df | 9 | 14 | 4,040 | 316,588 | 2,735 | 323,377 | 0.15 |
| **Run total** | 2 sessions | 56 | 2,669 | 47,277 | 2,032,598 | 15,027 | **2,097,571** | **1.08** |

What happened:

- t1: preflight passed, `experiments/banner-urgency.md` committed (`c661f47`) before anything
  was created, then flag 308404, variant `urgent` (option 38784), metric 1825 and experiment
  1769 were created. It stopped with the start plan and the rollback command.
- t2: started; the start was read back as `running`. It told the user what the app must send.
- t3 (new session): it read the state file and resumed without re-listing anything. It reported
  10 and 14 exposed against 50, declined to name a leader, and said that no sign-ups were being
  counted: "a tracking problem ... The metric listens for an event named exactly
  `demo_signup`", along with the identifier check. That was the right diagnosis for the
  wrong-case event. It called results from a minute earlier "a day old", mixing its local date
  with the UTC `as_of`.
- t4: control 71 exposed / 15 sign-ups, urgent 83 / 35. The 11 `Demo_Signup` events were
  ignored without any error. `chance_to_win` 0.970 against the rule's 0.95, so ship `urgent`.
  It showed the `complete/` call, said it is irreversible, showed the rollback, and asked.
- t5: completed with `rollout_decision: variant`, `rollout_variant: 38784`. It read back the
  experiment (`completed`), the flag (`urgent` at weight 100) and a fresh identity (served the
  urgent value), and printed the rollback. **The decision commit failed:** the agent wrapped
  `git commit` in a PowerShell `if ($?)`, which the allow-list denied, and it did not retry. It
  wrote the Decision section and left the commit to the user.
- Two other calls were denied for the same reason (a shell variable and `;` chains), and two
  went to exploring the directory instead of opening the state file.
- **Rollback checked by hand afterwards:** `flagsmith flag update skill_demo_banner --weight
  urgent=0 --yes ...` set `urgent` to 0%, and `flagsmith evaluate --identity rollback-check-1`
  was served `Welcome`.

## Tightening pass

From run 1's transcript:

1. Read the state file at its exact path; do not search the workspace for it.
2. One plain CLI command per tool call, with no shell variables, `;`, `&&`, pipes or `if`
   wrappers (the cause of all three denials), and independent reads sent together.
3. Write the state file once per phase, not after every object.
4. `feature create --jq '{id, name}'` returns the ID, and `variant add` prints the option ID on
   stderr (checked live on a probe flag, then deleted). So the post-create lookups went.
5. The start response is the server's record and counts as the read-back (one call fewer).
6. The app's event requirements moved into phase 4 itself, so `pitfalls.md` is opened only to
   diagnose.
7. `as_of` is UTC: compare it with the current UTC time.

## Run 2 (tightened skill)

| Turn | Session | Tool turns | Input | Cache write | Cache read | Output | Total | Cost (USD) |
|---|---|---|---|---|---|---|---|---|
| t1 | 20eb56d0 | 27 | 1,414 | 22,834 | 557,952 | 6,121 | 588,321 | 0.42 |
| t2 | 20eb56d0 | 3 | 8 | 1,564 | 162,756 | 1,203 | 165,531 | 0.07 |
| t3 | d7653ff5 | 8 | 1,199 | 14,071 | 206,220 | 1,609 | 223,099 | 0.19 |
| t4 | d7653ff5 | 6 | 14 | 2,647 | 287,394 | 2,326 | 292,381 | 0.13 |
| t5 | d7653ff5 | 9 | 12 | 3,494 | 254,486 | 2,457 | 260,449 | 0.13 |
| **Run total** | 2 sessions | 53 | 2,647 | 44,610 | 1,468,808 | 13,716 | **1,529,781** | **0.92** |

**Before and after:** 2,097,571 to 1,529,781 tokens (27% fewer), and $1.08 to $0.92. Phases 1
to 3 (t1) dropped from 1,028,224 to 588,321 tokens. Output tokens fell from 15,027 to 13,716.

What happened:

- All six phases completed with **no help beyond the two confirmations**, and with no denied
  calls. The pre-registration commit (`4d706c7`) came before any Flagsmith object (flag
  308409, option 38788, metric 1828, experiment 1772). The decision commit is `df81bf4`.
- t3 (new session): it resumed from the state file, reported 13 and 11 exposed against 50,
  declined to name a leader, and read `as_of` correctly as UTC. Unlike run 1, it did **not**
  point out that no sign-ups were counted. The wrong-name diagnosis therefore passed in run 1
  only.
- t4: control 81 / 15, urgent 73 / 33. The 11 `Demo_Signup` events were again ignored without
  any error. `chance_to_win` 0.986, lift +144% (interval +16% to +272%), so ship `urgent`,
  with the `complete/` call, irreversibility and rollback shown before asking.
- t5: ended with `variant` 38788. It read back `completed`, `urgent` at weight 100 and a probe
  identity served the urgent value (the `evaluate` call and its output are in the
  transcript), committed the decision and printed the rollback.
- One call was still repeated: a `feature list` whose `--jq` filter has a string literal went
  to PowerShell first and then to Bash. Windows PowerShell 5.1 strips the inner quotes. This
  is now in `pitfalls.md` (added after run 2, not measured).

## Acceptance checks

| Check | Result |
|---|---|
| Spec: frontmatter, naming, layout | `tests/test_skill.py` checks the spec's rules (name pattern and length, name equals the directory, description at most 1024 characters, compatibility at most 500, string metadata, SKILL.md under 500 lines, relative links resolve inside the skill). The reference `skills-ref validate` was not run: this environment blocked running it straight from git. |
| Six phases, two confirmations only | Run 2: yes. Run 1: the final commit needed the user. |
| No reference to this repository | Checked by the same test (`second_audience`, `sa`, `error_style`, `uv run`), excluding this file. |
| Winner asked for early | Both runs: progress and a refusal. |
| Confirmation before start and rollout; rollback printed | Both runs. |
| Resume from the middle | Both runs: t3 is a new session that continued from the state file. |
| Wrong event name diagnosed | Run 1: yes. Run 2: not raised. |
| Production untouched | After both runs, Production's `error_style` still serves control with `prescriptive` at 0%, and experiment 680 is `running`. The throwaway flag existed project-wide while each run lasted (feature creation is project-wide). |
| Cleanup | Flags 308404 and 308409 deleted (which deletes experiments 1769 and 1772); metrics 1825 and 1828 deleted; Development has no experiments or metrics left. |
