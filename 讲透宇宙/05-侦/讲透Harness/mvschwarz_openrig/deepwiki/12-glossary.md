<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 12 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/reference/agent-spec.md](docs/reference/agent-spec.md)
- [docs/reference/agent-startup-guide.md](docs/reference/agent-startup-guide.md)
- [docs/reference/edge-types.md](docs/reference/edge-types.md)
- [docs/reference/getting-started.md](docs/reference/getting-started.md)
- [docs/reference/help.md](docs/reference/help.md)
- [docs/reference/rig-spec.md](docs/reference/rig-spec.md)
- [docs/reference/rosters.md](docs/reference/rosters.md)
- [packages/cli/src/cli-error.ts](packages/cli/src/cli-error.ts)
- [packages/cli/src/commands/queue.ts](packages/cli/src/commands/queue.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/daemon-reachability.ts](packages/cli/src/daemon-reachability.ts)
- [packages/cli/test/daemon-blocked-connection.test.ts](packages/cli/test/daemon-blocked-connection.test.ts)
- [packages/cli/test/queue-destination-advisory.test.ts](packages/cli/test/queue-destination-advisory.test.ts)
- [packages/cli/test/queue.test.ts](packages/cli/test/queue.test.ts)
- [packages/cli/test/response-integrity.test.ts](packages/cli/test/response-integrity.test.ts)
- [packages/cli/test/setup-output.test.ts](packages/cli/test/setup-output.test.ts)
- [packages/cli/test/setup.test.ts](packages/cli/test/setup.test.ts)
- [packages/cli/test/wake-after-invalid-duration.test.ts](packages/cli/test/wake-after-invalid-duration.test.ts)
- [packages/daemon/assets/onboarding/02-self-and-competent-action.md](packages/daemon/assets/onboarding/02-self-and-competent-action.md)
- [packages/daemon/assets/skills/rigs/SKILL.md](packages/daemon/assets/skills/rigs/SKILL.md)
- [packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md](packages/daemon/specs/rigs/launch/kernel/agents/operator/agent/guidance/role.md)
- [packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md](packages/daemon/specs/rigs/launch/kernel/culture/CULTURE.md)
- [packages/daemon/src/db/all-migrations.ts](packages/daemon/src/db/all-migrations.ts)
- [packages/daemon/src/domain/hot-potato-enforcer.ts](packages/daemon/src/domain/hot-potato-enforcer.ts)
- [packages/daemon/src/domain/inbox-handler.ts](packages/daemon/src/domain/inbox-handler.ts)
- [packages/daemon/src/domain/queue-repository.ts](packages/daemon/src/domain/queue-repository.ts)
- [packages/daemon/src/domain/queue-transition-log.ts](packages/daemon/src/domain/queue-transition-log.ts)
- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/routes/queue.ts](packages/daemon/src/routes/queue.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/inbox-handler.test.ts](packages/daemon/test/inbox-handler.test.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/queue-cross-host-create.test.ts](packages/daemon/test/queue-cross-host-create.test.ts)
- [packages/daemon/test/queue-cross-host-handoff.test.ts](packages/daemon/test/queue-cross-host-handoff.test.ts)
- [packages/daemon/test/queue-list-compact.test.ts](packages/daemon/test/queue-list-compact.test.ts)
- [packages/daemon/test/queue-recent-transitions.test.ts](packages/daemon/test/queue-recent-transitions.test.ts)
- [packages/daemon/test/queue-repository.test.ts](packages/daemon/test/queue-repository.test.ts)
- [packages/daemon/test/queue-routes.test.ts](packages/daemon/test/queue-routes.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)
- [packages/daemon/test/self-host-queue-sender.test.ts](packages/daemon/test/self-host-queue-sender.test.ts)
- [packages/tui/test/founder-live-qa-correction.test.ts](packages/tui/test/founder-live-qa-correction.test.ts)
- [packages/tui/test/instance-mission-control.test.ts](packages/tui/test/instance-mission-control.test.ts)
- [skills/rigs/SKILL.md](skills/rigs/SKILL.md)

</details>



## Purpose and Scope

This page provides exact technical definitions for OpenRig-specific terms, architectural primitives, and runtime structures. Each entry defines the system concept and points to its governing codebase implementations, schema representations, and core type definitions.

---

## 1. Topologies and Core Entities

### Rig
A top-level administrative boundary and containment unit for a multi-agent topology. A rig groups pods, nodes, edges, and shared operational configurations into a single managed system.
- **Code Entity**: Defined as `Rig` in `[packages/daemon/src/domain/types.ts:3-8]()`.

### Pod
A logical grouping within a rig designed to organize related agent seats by namespace, operational domain, or team structure, complete with inherited continuity policies.
- **Code Entity**: Defined as `Pod` in `[packages/daemon/src/domain/types.ts:10-18]()`.

### Node / Seat
An execution endpoint representing a single agent or infrastructure instance within a rig. In domain documentation, "seat" refers to the operational role (e.g., owner, checker), while "node" refers to the underlying database and orchestration entity.
- **Code Entity**: Defined as `Node` in `[packages/daemon/src/domain/types.ts:29-61]()`.

### Logical ID
A human-readable, stable identifier for a node within a rig (e.g., `dev-build`, `dev-qa`), independent of ephemeral database primary keys or runtime process IDs.
- **Code Entity**: Referenced as `logicalId` in `[packages/daemon/src/domain/types.ts:32]()`.

### Session Name
The concrete name of the underlying terminal transport session (such as a `tmux` session or window) bound to a running node occupant.
- **Code Entity**: Defined as `sessionName` in `[packages/daemon/src/domain/types.ts:88]()`.

### Occupant Tenure
The active generational lifespan of an agent session occupying a node. When an agent is restarted, restored, or rotated, a new occupant tenure begins while preserving the underlying node identity and provenance stack.
- **Code Entity**: Governed by occupant lifecycle fields and tenures schema in `[packages/daemon/src/domain/types.ts:55]()` and `[packages/daemon/test/helpers/test-app.ts:36-39]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Rig["Rig"]
        Pod["Pod"]
        Seat["Seat / Node"]
    end

    subgraph "Code Entity Space"
        RigType["Rig Interface\n[packages/daemon/src/domain/types.ts:3-8]"]
        PodType["Pod Interface\n[packages/daemon/src/domain/types.ts:10-18]"]
        NodeType["Node Interface\n[packages/daemon/src/domain/types.ts:29-61]"]
    end

    Rig --> RigType
    Pod --> PodType
    Seat --> NodeType
```

**Sources:**
- `[packages/daemon/src/domain/types.ts:3-61]()`
- `[packages/daemon/test/helpers/test-app.ts:36-39]()`

---

## 2. State, Resume and Provenance

### Resume Token / Provenance
Opaque tokens and structured ledger metadata used by runtime harnesses (such as Claude Code or Codex) to resume previous conversation histories across container reboots or crash recoveries. Provenance tracks verification freshness and generation validity.
- **Code Entity**: Defined in `[packages/daemon/src/domain/types.ts:90-97]()`.

### Identity Provenance
The cryptographic and configurational verification record that ties a running agent session to its authorized spec, profile, and permission policy boundaries.
- **Code Entity**: Governed by session origin and identity validation logic in `[packages/daemon/src/domain/types.ts:101]()`.

### Honest-Unknown
An architectural rendering discipline where missing, unread, or unresolvable telemetry states are explicitly surfaced as unknown (`null` or explicit unverified indicators) rather than synthesized, guessed, or defaulted to safe-looking values.
- **Code Entity**: Enforced across state hydrators and type models [packages/daemon/src/domain/queue-repository.ts:104-110]().

### Sidecar / Launch ID
An ephemeral auxiliary process or correlation ID associated with a runtime adapter or runner (such as the Pi runner protocol) to isolate launch attempts and track process state.
- **Code Entity**: Managed via runner and session state structures in `[packages/daemon/src/domain/types.ts:85-104]()`.

**Sources:**
- `[packages/daemon/src/domain/types.ts:85-104]()`
- `[packages/daemon/src/domain/queue-repository.ts:104-110]()`

---

## 3. Coordination, Workflows, and Gateways

### QItem (Queue Item)
A durable unit of work passed between agents or humans, tracking source, destination, priority, tier, and execution state (`pending`, `in-progress`, `done`, `blocked`, etc.).
- **Code Entity**: Defined as `QueueItem` and `QueueState` in `[packages/daemon/src/domain/queue-repository.ts:33-43]()`.

### Hot-Potato Closure
The architectural rule governing queue item transition: work cannot remain parked indefinitely without clear ownership and bounded-time execution. Transactions enforcing closure require explicit validation rules and target repository scoping.
- **Code Entity**: Implemented via `[packages/daemon/src/domain/queue-repository.ts:19-22]()`.

### Wake Intent
A durable intent record generated to wake a dormant agent or trigger a system action in response to an incoming queue item, message, or timeout event.
- **Code Entity**: Managed by `[packages/daemon/src/domain/outbox-handler.ts:9-10]()` and queue wake repositories `[packages/daemon/src/domain/queue-repository.ts:25-28]()`.

### Outbox / Inbox
The messaging infrastructure pattern used to reliably dispatch events, wake intents, and agent messages across network boundaries and process lifecycles.
- **Code Entity**: Managed via `[packages/daemon/src/domain/outbox-handler.ts:9-10]()` and `[packages/daemon/src/domain/inbox-handler.ts:14-15]()`.

### Parking
A state where an agent or queue item is suspended pending external admission, human intervention, or dependency resolution, protected by specific validation enforcers.
- **Code Entity**: Governed by human route enforcers and parking status definitions in `[packages/daemon/src/domain/queue-repository.ts:23-28]()`.

### Scope / Slice / Mission
Hierarchical primitives for structuring project execution graphs. Missions decompose into slices, which map to operational scopes and governing workspaces.
- **Code Entity**: Represented in daemon execution routes `[packages/daemon/src/server.ts:102-107]()`.

### Gate Lane
A governed execution check or release requirement evaluated during workflow progression, build steps, or CI/CD test pipelines.
- **Code Entity**: Evaluated through workflow compilation and test infrastructure `[packages/daemon/src/server.ts:102]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        QItem["Queue Item (QItem)"]
        Wake["Wake Intent"]
        Closure["Hot-Potato Closure"]
    end

    subgraph "Code Entity Space"
        QItemType["QueueItem Interface\n[packages/daemon/src/domain/queue-repository.ts:33-43]"]
        OutboxHandler["OutboxHandler\n[packages/daemon/src/domain/outbox-handler.ts:9-10]"]
        ClosureEnforcer["HotPotatoEnforcer\n[packages/daemon/src/domain/queue-repository.ts:19-22]"]
    end

    QItem --> QItemType
    Wake --> OutboxHandler
    Closure --> ClosureEnforcer
```

**Sources:**
- `[packages/daemon/src/domain/queue-repository.ts:19-43]()`
- `[packages/daemon/src/domain/outbox-handler.ts:9-10]()`
- `[packages/daemon/src/domain/inbox-handler.ts:14-15]()`
- `[packages/daemon/src/server.ts:102-107]()`

---

## 4. Specifications, Bundles, and Execution Plans

### RigSpec / AgentSpec / RigBundle
Declarative configuration formats expressed in YAML. `RigSpec` defines multi-pod/multi-node topologies, `AgentSpec` defines individual agent configurations and resource requirements, and `RigBundle` packages these specs with assets into a distributable archive.
- **Code Entity**: Schemas and parsers defined in specification modules `[packages/daemon/src/domain/rigspec-instantiator.ts:15-17]()` and reference definitions `[docs/reference/rig-spec.md:1-5]()`.

### Bind Plan
The resolved mapping configuration that connects abstract nodes to concrete terminal transport bindings (such as `tmux` sessions, windows, and panes or `cmux` surfaces).
- **Code Entity**: Represented by the `Binding` interface in `[packages/daemon/src/domain/types.ts:72-83]()`.

### Projection Plan
The runtime data transformation pipeline that maps database state, inventory reads, and event logs into user-facing snapshots for CLI and UI clients.
- **Code Entity**: Handled by projection services such as `[packages/daemon/src/startup.ts:75]()`.

### Managed Block
A designated configuration section in user dotfiles or workspace settings (such as `~/.tmux.conf` or hook registrations) automatically managed and updated by OpenRig setup routines.
- **Code Entity**: Managed via configuration disclosures and setup routines in `[packages/cli/src/commands/setup.ts:85-113]()`.

### Context Pack
Addressable markdown bundles and profile source resolutions provided to agents to bootstrap their runtime knowledge and operational context.
- **Code Entity**: Manifests and library routes located in `[packages/daemon/src/server.ts:85]()`.

### Skill Mirror
The canonical storage layout and synchronization mechanism that mirrors skill definitions into local agent skill directories (e.g., `~/.claude/skills`).
- **Code Entity**: Tracked via skill registries and setup guidelines in `[skills/rigs/SKILL.md:98-103]()`.

### YOLO Posture
An execution mode configuration that relaxes specific permission prompts or sandbox restrictions for automated agent runs, used explicitly under operator discretion.
- **Code Entity**: Configured via runtime settings and policy schemas in `[docs/reference/rig-spec.md:180-181]()`.

### Crash Cart
The emergency recovery cockpit and diagnostic subsystem used when a daemon fails or a fleet enters an unverified state, providing ledger exploration and restoration primitives.
- **Code Entity**: Rendered via crash cart routes in `[packages/daemon/src/server.ts:46]()`.

**Sources:**
- `[packages/daemon/src/domain/types.ts:72-83]()`
- `[packages/daemon/src/domain/rigspec-instantiator.ts:15-17]()`
- `[packages/daemon/src/startup.ts:75]()`
- `[packages/daemon/src/server.ts:46-85]()`
- `[packages/cli/src/commands/setup.ts:85-113]()`
- `[docs/reference/rig-spec.md:1-181]()`
- `[skills/rigs/SKILL.md:98-103]()`