# Pitfalls

Failure modes seen on Flagsmith Cloud with CLI v2. Find the symptom, then apply the fix.

## Exposures grow, the metric stays at 0

1. **Event name mismatch.** Metric event names are case-sensitive and must equal the name the
   app sends. An event with any other name is ignored without an error: no failed request, no
   warning, just a `sum` of 0. Compare `definition.event` (the metric read in commands.md)
   with the app's `track_event(...)` call, character for character.
2. **Different identifier.** Exposures and events must use the same identifier. An event
   counts only for an identity that was exposed first, so an event sent under a session ID
   when the exposure used a user ID is dropped.
3. **Results not refreshed.** Results recompute only on a refresh, allowed once every 5
   minutes. A 429 "requested recently" means wait, not failure.

Fixing the app's event name is the right fix. Do not change the metric of a running
experiment.

## No exposures at all

- **Variation without a key.** Every variation needs a key, or it records no exposures. The
  key `control` is reserved for the flag's own default value; do not create a variant with it.
- **The app does not call the experiment-flag method.** Exposure is recorded by the SDK's
  experiment call (for example `get_experiment_flag` in the Python SDK, with events enabled),
  not by a plain flag read.
- **No warehouse connection.** Results need the environment's warehouse connection. Preflight
  checks that it exists; its status can stay `pending_connection` while it works. If the SDK
  logs that the events API rejected or refused events, check the connection and that the app
  uses this environment's key.
- **A new flag is not on every edge node yet.** For the first minute after creating a flag,
  some evaluations may not see it. Wait before sending traffic.

## No inference yet

`inference.<arm>` is `null` until each arm has at least 50 identities and 5 conversions for
that metric. This is why the minimum exposure per arm is at least 50.

## Writes refused or ignored

- **The flag is locked while its experiment runs.** Value and weight edits are refused or
  overridden. End the experiment first (phase 6).
- **A command "succeeded" but nothing changed.** The npm-installed CLI is a wrapper that can
  exit 0 on a failed call. Check stderr for a line starting with `Error:`.
- **`pass --yes to confirm`.** CLI writes need `--yes` outside an interactive terminal.
- **403 on an `api/v1/environments/<x>/...` path.** Use the client-side environment key, not
  the numeric environment ID.
- **A `--jq` filter with a string literal fails on Windows PowerShell 5.1.** It strips the
  inner double quotes before the CLI sees them. Run such commands from a POSIX shell (Git
  Bash), or filter on a number instead of a string.

## Surprises when creating or cleaning up

- `flagsmith feature create` creates the feature in **every** environment of the project.
- `feature get <missing>` is an error, not an empty result: look up with `feature list`.
- Experiment list and detail responses nest the feature (`.feature.id`, `.feature.name`),
  although create takes a bare feature ID.
- A running experiment cannot be deleted (400), and its metrics cannot be deleted while it is
  active (409).
- Deleting a flag deletes its experiments and their results page. Capture results first.
- `complete/` is irreversible: an ended experiment cannot be restarted.
