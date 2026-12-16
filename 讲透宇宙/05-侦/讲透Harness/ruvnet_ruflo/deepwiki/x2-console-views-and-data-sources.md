<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · extra page Console Views and Data Sources · fetched 2026-11-13 -->

# Console Views and Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/ruflo-console/hooks/ap-live.ts](plugins/ruflo-console/hooks/ap-live.ts)
- [plugins/ruflo-console/hooks/ap-pin-live.ts](plugins/ruflo-console/hooks/ap-pin-live.ts)
- [plugins/ruflo-console/hooks/data/ap-adapt.ts](plugins/ruflo-console/hooks/data/ap-adapt.ts)
- [plugins/ruflo-console/hooks/data/ap-envelope.ts](plugins/ruflo-console/hooks/data/ap-envelope.ts)
- [plugins/ruflo-console/hooks/data/ap-guard.ts](plugins/ruflo-console/hooks/data/ap-guard.ts)
- [plugins/ruflo-console/hooks/data/ap-journal.ts](plugins/ruflo-console/hooks/data/ap-journal.ts)
- [plugins/ruflo-console/hooks/data/ap-loop.ts](plugins/ruflo-console/hooks/data/ap-loop.ts)
- [plugins/ruflo-console/hooks/data/ap-pin.ts](plugins/ruflo-console/hooks/data/ap-pin.ts)
- [plugins/ruflo-console/hooks/data/cli.ts](plugins/ruflo-console/hooks/data/cli.ts)
- [plugins/ruflo-console/hooks/data/evolve.ts](plugins/ruflo-console/hooks/data/evolve.ts)
- [plugins/ruflo-console/hooks/data/memmap.ts](plugins/ruflo-console/hooks/data/memmap.ts)
- [plugins/ruflo-console/hooks/data/memory-health.ts](plugins/ruflo-console/hooks/data/memory-health.ts)
- [plugins/ruflo-console/hooks/data/parse.ts](plugins/ruflo-console/hooks/data/parse.ts)
- [plugins/ruflo-console/hooks/data/recall.ts](plugins/ruflo-console/hooks/data/recall.ts)
- [plugins/ruflo-console/hooks/data/research.ts](plugins/ruflo-console/hooks/data/research.ts)
- [plugins/ruflo-console/hooks/data/safe.ts](plugins/ruflo-console/hooks/data/safe.ts)
- [plugins/ruflo-console/hooks/data/swarm-status.ts](plugins/ruflo-console/hooks/data/swarm-status.ts)
- [plugins/ruflo-console/hooks/data/wf-activity.ts](plugins/ruflo-console/hooks/data/wf-activity.ts)
- [plugins/ruflo-console/hooks/data/wf-clean.ts](plugins/ruflo-console/hooks/data/wf-clean.ts)
- [plugins/ruflo-console/hooks/gfx/memmap.ts](plugins/ruflo-console/hooks/gfx/memmap.ts)
- [plugins/ruflo-console/hooks/gfx/svg.ts](plugins/ruflo-console/hooks/gfx/svg.ts)
- [plugins/ruflo-console/hooks/memory-lab.ts](plugins/ruflo-console/hooks/memory-lab.ts)
- [plugins/ruflo-console/hooks/memory-lines.ts](plugins/ruflo-console/hooks/memory-lines.ts)
- [plugins/ruflo-console/hooks/mh-lab.ts](plugins/ruflo-console/hooks/mh-lab.ts)
- [plugins/ruflo-console/hooks/optimizer.ts](plugins/ruflo-console/hooks/optimizer.ts)
- [plugins/ruflo-console/hooks/perf.ts](plugins/ruflo-console/hooks/perf.ts)
- [plugins/ruflo-console/hooks/pulse.ts](plugins/ruflo-console/hooks/pulse.ts)
- [plugins/ruflo-console/hooks/secure.ts](plugins/ruflo-console/hooks/secure.ts)
- [plugins/ruflo-console/hooks/views/ap-panel.ts](plugins/ruflo-console/hooks/views/ap-panel.ts)
- [plugins/ruflo-console/hooks/views/automate.ts](plugins/ruflo-console/hooks/views/automate.ts)
- [plugins/ruflo-console/hooks/views/devtools.ts](plugins/ruflo-console/hooks/views/devtools.ts)
- [plugins/ruflo-console/hooks/views/learning-pulse.ts](plugins/ruflo-console/hooks/views/learning-pulse.ts)
- [plugins/ruflo-console/hooks/views/learning.ts](plugins/ruflo-console/hooks/views/learning.ts)
- [plugins/ruflo-console/hooks/views/memmap.ts](plugins/ruflo-console/hooks/views/memmap.ts)
- [plugins/ruflo-console/hooks/views/memory-health.ts](plugins/ruflo-console/hooks/views/memory-health.ts)
- [plugins/ruflo-console/hooks/views/memory-lab.ts](plugins/ruflo-console/hooks/views/memory-lab.ts)
- [plugins/ruflo-console/hooks/views/memory.ts](plugins/ruflo-console/hooks/views/memory.ts)
- [plugins/ruflo-console/hooks/views/metaharness.ts](plugins/ruflo-console/hooks/views/metaharness.ts)
- [plugins/ruflo-console/hooks/views/mh-lab.ts](plugins/ruflo-console/hooks/views/mh-lab.ts)
- [plugins/ruflo-console/hooks/views/neural.ts](plugins/ruflo-console/hooks/views/neural.ts)
- [plugins/ruflo-console/hooks/views/recall-rows.ts](plugins/ruflo-console/hooks/views/recall-rows.ts)
- [plugins/ruflo-console/hooks/views/secure.ts](plugins/ruflo-console/hooks/views/secure.ts)
- [plugins/ruflo-console/hooks/views/select.ts](plugins/ruflo-console/hooks/views/select.ts)
- [plugins/ruflo-console/hooks/views/subhead.ts](plugins/ruflo-console/hooks/views/subhead.ts)
- [plugins/ruflo-console/hooks/views/swarm.ts](plugins/ruflo-console/hooks/views/swarm.ts)
- [plugins/ruflo-console/hooks/views/vector.ts](plugins/ruflo-console/hooks/views/vector.ts)
- [plugins/ruflo-console/scripts/bench-health.mjs](plugins/ruflo-console/scripts/bench-health.mjs)
- [plugins/ruflo-console/scripts/bench-memmap.mjs](plugins/ruflo-console/scripts/bench-memmap.mjs)
- [plugins/ruflo-console/scripts/bench-recall.mjs](plugins/ruflo-console/scripts/bench-recall.mjs)
- [plugins/ruflo-console/tests/ap-live.spec.ts](plugins/ruflo-console/tests/ap-live.spec.ts)
- [plugins/ruflo-console/tests/ap-review.spec.ts](plugins/ruflo-console/tests/ap-review.spec.ts)
- [plugins/ruflo-console/tests/display-truth.spec.ts](plugins/ruflo-console/tests/display-truth.spec.ts)
- [plugins/ruflo-console/tests/fixtures/ap-rig.ts](plugins/ruflo-console/tests/fixtures/ap-rig.ts)
- [plugins/ruflo-console/tests/fixtures/security-rig.ts](plugins/ruflo-console/tests/fixtures/security-rig.ts)
- [plugins/ruflo-console/tests/learning-pulse.spec.ts](plugins/ruflo-console/tests/learning-pulse.spec.ts)
- [plugins/ruflo-console/tests/learning-router.spec.ts](plugins/ruflo-console/tests/learning-router.spec.ts)
- [plugins/ruflo-console/tests/learning.spec.ts](plugins/ruflo-console/tests/learning.spec.ts)
- [plugins/ruflo-console/tests/memmap-vectors.spec.ts](plugins/ruflo-console/tests/memmap-vectors.spec.ts)
- [plugins/ruflo-console/tests/memmap.spec.ts](plugins/ruflo-console/tests/memmap.spec.ts)
- [plugins/ruflo-console/tests/memory-health-recall.spec.ts](plugins/ruflo-console/tests/memory-health-recall.spec.ts)
- [plugins/ruflo-console/tests/memory-health.spec.ts](plugins/ruflo-console/tests/memory-health.spec.ts)
- [plugins/ruflo-console/tests/memory-lab.spec.ts](plugins/ruflo-console/tests/memory-lab.spec.ts)
- [plugins/ruflo-console/tests/pure.spec.ts](plugins/ruflo-console/tests/pure.spec.ts)
- [plugins/ruflo-console/tests/recall.spec.ts](plugins/ruflo-console/tests/recall.spec.ts)
- [plugins/ruflo-console/tests/security-audit-live.spec.ts](plugins/ruflo-console/tests/security-audit-live.spec.ts)
- [plugins/ruflo-console/tests/security-audit.spec.ts](plugins/ruflo-console/tests/security-audit.spec.ts)
- [v3/docs/adr/ADR-408-ruflo-console-mission-control.md](v3/docs/adr/ADR-408-ruflo-console-mission-control.md)
- [v3/docs/adr/ADR-419-console-agentdb-reads-and-coverage-audit.md](v3/docs/adr/ADR-419-console-agentdb-reads-and-coverage-audit.md)
- [v3/docs/adr/ADR-463-workflows-worktrees-templates-anatole.md](v3/docs/adr/ADR-463-workflows-worktrees-templates-anatole.md)
- [v3/docs/adr/ADR-464-workflows-page-wiring-and-slots.md](v3/docs/adr/ADR-464-workflows-page-wiring-and-slots.md)
- [v3/docs/adr/ADR-467-control-plane-and-autopilot-security-audit.md](v3/docs/adr/ADR-467-control-plane-and-autopilot-security-audit.md)

</details>



This page documents the console views catalog in the `ruflo-console` plugin and their backing data sources, including data parsers, CLI JSON probes, and autopilot live feeds (`ap-live.ts`) that supply displayed information. It covers implementation details, core functions and classes involved, and diagrams the data flow and bridge between natural language spaces and code entity spaces.

---

## 1. Overview

The `ruflo-console` plugin is a pure-functional TUI/cockpit rendering system inside Claude Code, implementing numerous views to provide real-time monitoring, control, and insight into Ruflo’s distributed AI orchestration environment. It manages views such as:

- **overview**: general system state and version (backed by `versionProbe` and `memoryProbe`) [plugins/ruflo-console/hooks/data/cli.ts:94-137]()
- **swarm**: multi-agent swarm status and topology (backed by `parseSwarmStore()`, `parseAgents()`) [plugins/ruflo-console/tests/pure.spec.ts:35-36]()
- **memory/recall/memmap/memory-health**: multi-layered memory backends details, ranked context, and recall logs [plugins/ruflo-console/hooks/data/recall.ts:22-28]()
- **learning**: intelligence pattern store, neural outcomes, router stats (`learningView()`) [plugins/ruflo-console/hooks/views/learning.ts:71-119]()
- **neural**: neural learning subsystem stats and actions
- **secure**: security audits and findings (`entryRow()`, `resultRows()`) [plugins/ruflo-console/hooks/views/secure.ts:24-42]()
- **metaharness lab**: test harness and policy evaluation (`labRows()`) [plugins/ruflo-console/hooks/views/mh-lab.ts:86-115]()
- **automate**: task and automation tool results
- **mission-control**: plan, mission, and task orchestration with Claude UI integration (ADR-408) [v3/docs/adr/ADR-408-ruflo-console-mission-control.md:1-15]()
- **devtools**: development tooling commands and results (`entryRow()`, `fieldRows()`, `resultRows()`) [plugins/ruflo-console/hooks/views/devtools.ts:51-101]()
- **cost**: cost and model usage stats (`modelStatsProbe`) [plugins/ruflo-console/hooks/data/cli.ts:75-92]()
- **skills**: agents and skill invocation
- **terminal**: interactive shell and command runs
- **settings**: dynamic system configuration (`configRows()`) [plugins/ruflo-console/hooks/views/learning.ts:24-59]()

Sources: `plugins/ruflo-console/hooks/data/cli.ts:94-137()`, `plugins/ruflo-console/hooks/views/learning.ts:24-119()`, `plugins/ruflo-console/hooks/views/secure.ts:24-42()`, `v3/docs/adr/ADR-408-ruflo-console-mission-control.md:1-15()`

---

## 2. Console Views Catalog and Implementation

Console views are implemented as pure functions receiving a rendering context `Ctx` and returning arrays of `RenderElement` objects. They use UI primitives such as `row()`, `section()`, `button()`, `text()`, and `kv()` from common view helpers.

### 2.1. View Functions and Render Elements
- **Secure View (`secure.ts`)**: Renders security inspection entries via `entryRow()`, computing cost tags (`TAG`) and execution states, alongside result panels via `resultRows()` [plugins/ruflo-console/hooks/views/secure.ts:24-42]().
- **Learning View (`learning.ts`)**: Combines configuration settings (`configRows()`), action menus (`actionRows()`), and live intelligence metrics (`learningView()`) [plugins/ruflo-console/hooks/views/learning.ts:24-71]().
- **DevTools View (`devtools.ts`)**: Organizes utility commands into groups, rendering dynamic input fields (`fieldRows()`) and action buttons (`entryRow()`) [plugins/ruflo-console/hooks/views/devtools.ts:50-89]().
- **MetaHarness Lab (`mh-lab.ts`)**: Iterates through `LAB_GROUPS` to render test suites, inspection rows, and policy promotion commands [plugins/ruflo-console/hooks/views/mh-lab.ts:86-115]().

Sources: `plugins/ruflo-console/hooks/views/secure.ts:24-42()`, `plugins/ruflo-console/hooks/views/learning.ts:24-71()`, `plugins/ruflo-console/hooks/views/devtools.ts:50-89()`, `plugins/ruflo-console/hooks/views/mh-lab.ts:86-115()`

---

## 3. Data Parsing and Fact Extraction

Data parsers process raw outputs from CLI probes, MCP executions, and on-disk JSON stores under `.claude-flow/` and `.swarm/`.

- **CLI JSON Extractor (`jsonAfter`)**: Scans stdout for `"Result:"` markers or the first opening brace/bracket, using bracket-matching (`closeOf`) to safely extract valid JSON objects while discarding trailing log lines [plugins/ruflo-console/hooks/data/cli.ts:33-55]().
- **Sanitization (`plain`)**: Strips ANSI escape sequences (`ESCAPES`), zero-width formatting characters (`INVISIBLE`), and control codes, mitigating injection or display corruption [plugins/ruflo-console/hooks/data/parse.ts:17-36]().
- **Bounded File Readers (`readBounded`)**: Enforces safety caps (`MAX_TEXT = 4_000_000` bytes) to prevent large files from blocking the TUI event loop [plugins/ruflo-console/hooks/data/parse.ts:10-14]().

Sources: `plugins/ruflo-console/hooks/data/cli.ts:33-55()`, `plugins/ruflo-console/hooks/data/parse.ts:10-36()`, `plugins/ruflo-console/tests/pure.spec.ts:74-80()`

---

## 4. Autopilot Live Feeds and Probes

Background services and probes feed real-time state into the TUI.

- **Autopilot Loop (`ap-live.ts`)**: Managed by `wireAutopilot()`, which registers a periodic timer (`host.every(TICK_MS, ...)`), reads sealed envelopes, replays journals (`replayJournal()`), and dispatches tasks [plugins/ruflo-console/hooks/ap-live.ts:93-144]().
- **Probes (`cli.ts`)**: Periodic commands (`memoryProbe`, `modelStatsProbe`, `versionProbe`) execute with defined timeouts (`timeoutMs`) and parse structured output [plugins/ruflo-console/hooks/data/cli.ts:67-137]().

Sources: `plugins/ruflo-console/hooks/ap-live.ts:93-144()`, `plugins/ruflo-console/hooks/data/cli.ts:67-137()`

---

## 5. Architecture and Natural Language to Code Entity Mappings

The following diagrams bridge natural language concepts to concrete code entities within the codebase.

### Diagram 1: View Rendering to Code Entity Mapping
```mermaid
graph TD
    NL_Overview["Natural Language: Overview & Memory Stats"] --> CE_Overview["plugins/ruflo-console/hooks/data/cli.ts:memoryProbe"]
    NL_Learning["Natural Language: Learning & SONA Metrics"] --> CE_Learning["plugins/ruflo-console/hooks/views/learning.ts:learningView"]
    NL_Secure["Natural Language: Security Audits & Findings"] --> CE_Secure["plugins/ruflo-console/hooks/views/secure.ts:resultRows"]
    NL_DevTools["Natural Language: Developer Tooling & Fields"] --> CE_DevTools["plugins/ruflo-console/hooks/views/devtools.ts:fieldRows"]

    CE_Overview --> Parser1["plugins/ruflo-console/hooks/data/cli.ts:jsonAfter"]
    CE_Learning --> Parser2["plugins/ruflo-console/hooks/data/recall.ts:parseRanked"]
    CE_Secure --> Parser3["plugins/ruflo-console/hooks/secure.ts:secMemo"]
    CE_DevTools --> Parser4["plugins/ruflo-console/hooks/devtools.ts:devSpec"]
```
Sources: `plugins/ruflo-console/hooks/data/cli.ts:33-137()`, `plugins/ruflo-console/hooks/views/learning.ts:71-119()`, `plugins/ruflo-console/hooks/views/secure.ts:80-120()`, `plugins/ruflo-console/hooks/views/devtools.ts:70-89()`

### Diagram 2: Autopilot and Mission Control Data Flow
```mermaid
graph TD
    NL_AP["Natural Language: Autopilot Tick & Envelopes"] --> CE_AP["plugins/ruflo-console/hooks/ap-live.ts:wireAutopilot"]
    NL_Mission["Natural Language: Mission Control & GOAP Planner"] --> CE_Mission["v3/docs/adr/ADR-408-ruflo-console-mission-control.md:hooks/goap.ts"]

    CE_AP --> Store["plugins/ruflo-console/hooks/ap-live.ts:storeOf"]
    CE_AP --> Journal["plugins/ruflo-console/hooks/data/ap-journal.ts:replayJournal"]
    Store --> Tick["plugins/ruflo-console/hooks/ap-live.ts:apTick"]
    Tick --> Host["plugins/ruflo-console/hooks/host.ts:Host"]
```
Sources: `plugins/ruflo-console/hooks/ap-live.ts:86-114()`, `plugins/ruflo-console/hooks/data/ap-journal.ts:1-30()`, `v3/docs/adr/ADR-408-ruflo-console-mission-control.md:27-35()`

---

## 6. Detailed Reference of Views and Backing Data Sources

| View | Source File | Backing Data Parsers & Probes |
|---|---|---|
| `overview` | `plugins/ruflo-console/hooks/views/overview.ts` | `versionProbe`, `memoryProbe` (`hooks/data/cli.ts`) |
| `swarm` | `plugins/ruflo-console/hooks/views/swarm.ts` | `parseSwarmStore()`, `parseAgents()` (`hooks/data/parse.ts`) |
| `memory` | `plugins/ruflo-console/hooks/views/memory.ts` | `memoryProbe`, `namespacesProbe` (`hooks/data/cli.ts`) |
| `recall` | `plugins/ruflo-console/hooks/views/recall-rows.ts` | `parseRanked()`, `parseSessionRecall()` (`hooks/data/recall.ts`) |
| `learning` | `plugins/ruflo-console/hooks/views/learning.ts` | `intelligence` probe, `parseNeural()` (`hooks/data/facts.ts`) |
| `secure` | `plugins/ruflo-console/hooks/views/secure.ts` | Security scan reports under `.claude/security-scans/` |
| `metaharness` | `plugins/ruflo-console/hooks/views/mh-lab.ts` | MetaHarness test execution outcomes (`mh-lab.ts`) |
| `devtools` | `plugins/ruflo-console/hooks/views/devtools.ts` | Sandbox execution state, CLI command runners (`devtools.ts`) |
| `mission-control` | `plugins/ruflo-console/hooks/views/mission-control.ts` | Task ledger, GOAP state planner (`hooks/goap.ts`) |

Sources: `plugins/ruflo-console/hooks/data/cli.ts:94-137()`, `plugins/ruflo-console/hooks/data/parse.ts:78-93()`, `plugins/ruflo-console/hooks/data/recall.ts:89-105()`

---

