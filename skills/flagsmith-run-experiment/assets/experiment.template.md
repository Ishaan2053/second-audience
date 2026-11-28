# Experiment: <slug>

Pre-registered. Everything above "Decision" is committed before the experiment exists in
Flagsmith and is not edited afterwards.

| Field | Value |
|---|---|
| Question | <what we want to learn, one sentence> |
| Hypothesis | <changing X to Y will move metric M in direction D, because ...> |
| Project / environment | <project> / <environment name> |
| Flag | `<flag>` (new or existing) |
| Control arm | key `control`, value `<the flag's current default value>` |
| Variant arm(s) | key `<arm-key>`, value `<value>` |
| Split | control <50>% / `<arm-key>` <50>%; traffic <100>% |
| Primary metric | `<metric name>`: event `<exact_event_name>`, aggregation `<occurrence>`, expected direction `<increase>` |
| Guardrail metric(s) | <none, or name, event, aggregation, `not_increase`/`not_decrease`> |
| Minimum exposure per arm | <at least 50> identities, for every metric |
| Decision rule | Ship `<arm-key>` if the primary metric's `chance_to_win` is at least <0.95> and no guardrail's `chance_to_win` is below <0.05>. Otherwise keep control. |
| End date | <YYYY-MM-DD>. If the minimum is not reached by then, keep control. |
| Rollback | `<exact command from commands.md, "Roll out">` |

## Decision

<Appended in phase 6: date; exposures and the primary metric's numbers per arm as read from
Flagsmith; the rule applied; the result (`variant` or `control`); the read-back.>
