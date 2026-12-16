<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/oncall-kit · page 6 Worked Example: run1-webshop · fetched 2026-11-24 -->

# Worked Example: run1-webshop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/run1-webshop/README.md](examples/run1-webshop/README.md)

</details>



## Purpose and scope

`run1-webshop` is a fictional end-to-end setup for payments and checkout on-call in `#checkout-oncall`. It demonstrates how the kit discovers a team’s own failure classes rather than assuming CI-specific ones; the five phases took about two hours of human time in total. This parent page summarizes the run and its outputs; see [Mined Artifacts and Policy](#6.1) and [Validation and Weekly Output](#6.2) for details. [examples/run1-webshop/README.md:4-9]()

Sources: [examples/run1-webshop/README.md:4-9]()

## The run at a glance

The setup moved from discovery through installation, producing configuration, mined references, and replay results along the way. Later, shadow use and a month-two relapse led to playbook and staleness-rule changes; the team also opted into a weather routine. [examples/run1-webshop/README.md:11-47] [examples/run1-webshop/README.md:49-78]()

| Phase | What happened | Main outputs |
|---|---|---|
| Discover | A pager credential could read incidents but could not list services; the limitation was recorded as a gap. | `STACK.md` |
| Mine | The team reviewed 41 resolved incidents: 33 were mined and 8 reserved as holdouts. Human review produced three failure classes and left 6 incidents uncategorized. | Three drafted references, seeded `lessons.md`, and a routing tree with two flagged conflicts |
| Interview | The team set paging thresholds, resolved routing conflicts, bound deploy windows to the release channel, and confirmed the read-only guarantee. | Completed `ONCALL.md` |
| Validate | Eight held-out incidents were replayed. A mistaken correlation between a decline spike and a deploy prompted a proposed playbook change; the change was applied and the gate passed. | `replay-results.md` |
| Install | The handoff routine was scheduled; alert-watch entered shadow mode. Paging remained human-controlled, and status stayed on-demand. | Routines and shadow-mode setup |

[examples/run1-webshop/README.md:13-47]()

Sources: [examples/run1-webshop/README.md:13-47]()

### Phase flow: team activity to artifacts

```mermaid
flowchart LR
    Discover["Discover: probe connections"] --> Stack["STACK.md"]
    Mine["Mine: review incident history"] --> References["Three drafted references"]
    Mine --> Lessons["lessons.md: 33 seeded entries"]
    Mine --> Routing["Routing tree: two flagged conflicts"]
    Interview["Interview: agree thresholds and policy"] --> Oncall["ONCALL.md"]
    Validate["Validate: replay 8 holdouts"] --> Results["replay-results.md"]
    Install["Install: configure routines"] --> Shadow["Alert-watch: shadow mode"]
```

Sources: [examples/run1-webshop/README.md:13-47]()

### Natural-language concepts mapped to codebase artifacts

The run’s operational concepts have concrete artifact names that readers can locate in the example directory. The mappings below summarize the outputs described in the run log. [examples/run1-webshop/README.md:13-47]()

| Natural-language concept | Artifact or identifier |
|---|---|
| Connection capability gaps | `STACK.md` |
| Team-agreed policy and paging thresholds | `ONCALL.md` |
| Extracted failure-class guidance | `card-declines`, `webhook-lag`, `checkout-latency` |
| Mined incident lessons | `lessons.md` |
| Holdout replay outcome | `replay-results.md` |
| Weekly weather status | `weather-week.md` |

Sources: [examples/run1-webshop/README.md:13-40] [examples/run1-webshop/README.md:74-78]()

### From incident evidence to playbook and policy changes

The example shows two feedback loops: replay validation corrected a misleading deploy correlation, while shadow-period misses added a queue-consumer restart check. A later stale-incident relapse also informed the team’s staleness rules. [examples/run1-webshop/README.md:35-40] [examples/run1-webshop/README.md:49-67]()

```mermaid
flowchart LR
    Incidents["41 resolved incidents"] --> Mine["Mine"]
    Mine --> CardDeclines["card-declines.md"]
    Holdouts["8 held-out incidents"] --> Replay["replay-results.md"]
    Replay --> DeployCheck["Check processor status before deploy correlation"]
    Shadow["Shadow alert-watch"] --> WebhookMiss["Webhook-lag misses"]
    WebhookMiss --> QueueCheck["Add queue-consumer restart check"]
    Relapse["INC-368 stale-flag relapse"] --> Staleness["Update lessons.md and ONCALL.md staleness rules"]
```

Sources: [examples/run1-webshop/README.md:17-40] [examples/run1-webshop/README.md:49-67]()

## Mined artifacts and policy

Mining clustered the incident history into five proposed classes; human review merged the card-decline and 3DS patterns, removed a migration-era class, and retained three final classes. The resulting references, `lessons.md`, routing tree, and completed `ONCALL.md` connect observed incident history to reviewed operational guidance. For details, see [Mined Artifacts and Policy](#6.1). [examples/run1-webshop/README.md:17-33]()

Sources: [examples/run1-webshop/README.md:17-33]()

## Validation and weekly output

The initial replay had 5 ✅, 2 ⚠️, 1 ❌, and 0 🚫 results, reported as an 87% pass. The ❌ exposed a faulty deploy correlation; after a proposed `card-declines.md` change was applied, the gate passed. Later shadow operation surfaced missing webhook-lag guidance, and the team opted into a weather routine whose weekly log recorded posts and reasons for skipped cycles. For details, see [Validation and Weekly Output](#6.2). [examples/run1-webshop/README.md:35-40] [examples/run1-webshop/README.md:49-57] [examples/run1-webshop/README.md:74-78]()

Sources: [examples/run1-webshop/README.md:35-40] [examples/run1-webshop/README.md:49-57] [examples/run1-webshop/README.md:74-78]()

---

