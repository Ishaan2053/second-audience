# Commands

Every command adds `-p <project>` (name or ID) and `--no-input`. Commands marked **env** also
add `-e <env-key>`: the environment's **client-side** key from preflight, never a numeric ID
(the Admin API answers 403 to that). `<A>` stands for `api/v1/environments/<env-key>`.

Rules for every call:

- Reads end with the `--jq` filter shown, so only the fields the next step needs come back.
- Request bodies go in a file under `.flagsmith-experiment/` and are sent with `--input <file>`.
  Do not pass JSON inline: shells (PowerShell above all) strip or mangle the quotes.
- CLI writes outside an interactive terminal need `--yes`.
- A call failed if it exits non-zero **or** prints a stderr line starting with `Error:`.

## Preflight

| Check | Command | Pass when |
|---|---|---|
| CLI | `flagsmith --version` | `v2` or later |
| Login | `flagsmith auth status --jq '{logged_in: (.email != null)}'` | `true`; else ask the user to run `flagsmith login` |
| Project | `flagsmith project list --jq '[.[] \| {id, name}]'` | the user's project is listed |
| Environment | `flagsmith environment list -p <project> --jq '[.[] \| {name, api_key}]'` | the named environment is listed; record `api_key` |
| Warehouse | `flagsmith api <A>/warehouse-connections/ --jq 'length'` | `> 0` (status may say `pending_connection`; existence is the test) |
| Flag exists | `flagsmith feature list --jq '[.[] \| select(.name == "<flag>") \| {id, name}]'` | one item (or empty: phase 3 creates it) |
| Flag state (**env**) | `flagsmith flag get <flag> --jq '{enabled, value, variants: [.variants[] \| {id, key, weight}]}'` | read for the plan |
| Other experiments | `flagsmith api <A>/experiments/ --jq '[.results[] \| select(.feature.name == "<flag>") \| {id, name, status}]'` | none `created` or `running`, except this slug's own |

`feature get` on a missing feature is an error, so look up by listing.

## Create

Look up, then create only what is missing.

**Flag** (project-wide: it appears in every environment):

```text
flagsmith feature create <flag> --value <control-value> --enabled --yes --jq '{id, name}'
```

**Variant**, one per non-control arm (**env**). Weight 0, so only the experiment assigns it.
For an existing flag, list first; for a flag created in this run, skip the list:

```text
flagsmith feature variant list <flag> --jq '[.[] | {id, key}]'
flagsmith feature variant add <flag> --key <arm-key> --value <arm-value> --weight 0 --yes
```

`variant add` prints nothing on stdout. Its stderr line `✓ Added variant <value> (<id>)` gives
the option ID; no list afterwards.

**Metric**, one per metric:

```text
flagsmith api <A>/experiment-metrics/ --jq '[.results[] | {id, name, event: .definition.event}]'
flagsmith api <A>/experiment-metrics/ -X POST --input .flagsmith-experiment/metric-<name>.json --jq '{id, name}'
```

```json
{"name": "<metric name>", "aggregation": "occurrence", "direction": "up",
 "definition": {"version": 1, "event": "<exact event name>"}}
```

`aggregation`: `occurrence` (share of identities with the event), `count`, `sum`, `mean`
(of the event's value). `direction`: `up`, `down`, `informational`.

**Experiment** (status `created`; looked up by name with the "Other experiments" read):

```text
flagsmith api <A>/experiments/ -X POST --input .flagsmith-experiment/<slug>.experiment.json --jq '{id, status}'
```

```json
{
  "feature": <flag id>,
  "name": "<slug>",
  "hypothesis": "<one line from experiment.md>",
  "metrics": [{"metric": <primary metric id>, "expected_direction": "increase"}],
  "experiment_rollout": {
    "enabled": true,
    "rollout_percentage": 100,
    "feature_state_value": {"type": "string", "value": "<control value>"},
    "multivariate_feature_state_values": [
      {"multivariate_feature_option": <option id>, "percentage_allocation": 50}
    ]
  }
}
```

`expected_direction`: `increase` or `decrease` for the primary metric; a guardrail is a
metric with `not_increase` or `not_decrease`. Control gets whatever the variants do not.

## Start

```text
flagsmith api <A>/experiments/<id>/start/ -X POST --jq '{id, status, started_at}'
```

The response is the server's own record of the experiment and counts as the read-back: it
must say `running`. The flag is locked from now on.

## Check

```text
flagsmith api <A>/experiments/<id>/results/refresh/ -X POST
flagsmith api <A>/experiments/<id>/results/ --jq '.results | if . == null then {as_of: null} else {as_of, is_final, metrics: [.payload.metrics[] | {metric_id, n: (.variants | map_values(.n)), sum: (.variants | map_values(.sum)), inference: .inference}]} end'
```

- A refresh inside 5 minutes of the last one fails with "requested recently" (HTTP 429). Not
  an error: read the latest results.
- `n` is exposed identities per arm (keyed by variant key, `control` included). `sum` is
  conversions for `occurrence`, the event total otherwise. `inference.<arm>` is `null` until
  each arm has 50 identities and 5 conversions; then it has `lift`, `ci_low`, `ci_high` and
  `chance_to_win` (in the metric's expected direction).
- **Before the stopping rule is met**, report only `n` per arm and the minimum. Do not show
  `sum` ratios, `lift` or `chance_to_win`.

## Roll out

Rollback commands, recorded **before** ending the experiment:

| Decision | Rollback (**env**) |
|---|---|
| `variant` | `flagsmith flag update <flag> --weight <arm-key>=0 --yes` (serves control again) |
| `control` | none needed: the flag already serves control |

End the experiment (**irreversible**: it cannot be restarted):

```text
flagsmith api <A>/experiments/<id>/complete/ -X POST --input .flagsmith-experiment/<slug>.complete.json --jq '{id, status, rollout_decision, rollout_variant}'
```

```json
{"rollout_decision": "variant", "rollout_variant": <option id>}
```

or `{"rollout_decision": "control"}`.

Read back (all **env**):

```text
flagsmith api <A>/experiments/<id>/ --jq '{status, rollout_decision, rollout_variant}'
flagsmith flag get <flag> --jq '{enabled, value, variants: [.variants[] | {key, weight}]}'
flagsmith evaluate <flag> --identity rollout-check-<random> --jq '{value}'
```

Pass when status is `completed`, the winning variant's weight is 100 (or every variant is 0
for `control`), and a fresh identity is served the decided value.

`results.is_final` stays `false` until a refresh after completion (once the 5-minute window
allows it).
