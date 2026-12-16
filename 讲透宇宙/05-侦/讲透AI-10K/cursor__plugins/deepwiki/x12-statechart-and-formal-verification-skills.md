<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Statechart and Formal Verification Skills · fetched 2026-11-19 -->

# Statechart and Formal Verification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/docs/guide/06-verify-and-ship.md](harness/pstack/claude-code/docs/guide/06-verify-and-ship.md)
- [harness/pstack/claude-code/docs/guide/09-make-it-yours.md](harness/pstack/claude-code/docs/guide/09-make-it-yours.md)
- [harness/pstack/claude-code/skills/create-formal-verification-skill/SKILL.md](harness/pstack/claude-code/skills/create-formal-verification-skill/SKILL.md)
- [harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md](harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md)
- [harness/pstack/claude-code/skills/statechart/SKILL.md](harness/pstack/claude-code/skills/statechart/SKILL.md)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/marks.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/marks.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/messages.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/messages.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/frontends/trace.ts](harness/pstack/claude-code/skills/statechart/scripts/frontends/trace.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/test/cli.test.ts](harness/pstack/claude-code/skills/statechart/scripts/test/cli.test.ts)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/ChartRun.out](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/ChartRun.out)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.cfg](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.cfg)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.tla](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterInstance.tla)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterSteps.tla](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/CounterSteps.tla)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/chart.mmd](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/chart.mmd)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/graph.dot](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/graph.dot)
- [harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/report.md](harness/pstack/claude-code/skills/statechart/scripts/test/corpus/CounterInstance/report.md)
- [pstack/skills/create-formal-verification-skill/SKILL.md](pstack/skills/create-formal-verification-skill/SKILL.md)
- [pstack/skills/create-verification-skill/SKILL.md](pstack/skills/create-verification-skill/SKILL.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/README.md](pstack/skills/create-verification-skill/references/feature-map-example/README.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/create-note.md](pstack/skills/create-verification-skill/references/feature-map-example/create-note.md)
- [pstack/skills/create-verification-skill/references/feature-map-example/search.md](pstack/skills/create-verification-skill/references/feature-map-example/search.md)
- [pstack/skills/maintain-verification-skill/SKILL.md](pstack/skills/maintain-verification-skill/SKILL.md)
- [pstack/skills/statechart/SKILL.md](pstack/skills/statechart/SKILL.md)
- [pstack/skills/statechart/scripts/test/cli.test.ts](pstack/skills/statechart/scripts/test/cli.test.ts)

</details>



This section documents the statechart execution engine, TLA+ model checking integration, view module contracts, test corpus, and the formal verification lifecycle skills (`create-formal-verification-skill`, `maintain-formal-verification-skill`, `create-verification-skill`, and `maintain-verification-skill`) within the `pstack` plugin architecture [pstack/skills/statechart/SKILL.md:1-69](), [pstack/skills/create-formal-verification-skill/SKILL.md:1-43](), [pstack/skills/maintain-verification-skill/SKILL.md:1-39]().

---

## 1. Statechart Architecture and Execution Engine

The statechart skill (`/statechart`) processes formal specifications written in TLA+ [harness/pstack/claude-code/skills/statechart/SKILL.md:1-5](), compiles or runs them using the TLC model checker via a Java runtime managed through `mise`, and translates raw model execution traces into human-readable Mermaid statecharts and diagnostic reports [pstack/skills/statechart/SKILL.md:11-21]().

The engine core is driven by a TypeScript CLI (`scripts/statechart.ts`) that coordinates the workflow:
1. Validates the availability of a compatible runtime (Node.js, Bun, or Deno) [pstack/skills/statechart/scripts/test/cli.test.ts:180-182]().
2. Invokes the Java runtime and the TLC model checker JAR (`tla2tools.jar`), installing them via `mise` on initial execution if necessary [pstack/skills/statechart/SKILL.md:21]().
3. Parses raw TLC output streams via frontend parsers (`scripts/frontends/messages.ts`, `trace.ts`, `dot.ts`) [pstack/skills/statechart/scripts/frontends/messages.ts:1-52]().
4. Renders intermediate representations (IR) into final backends such as Mermaid (`chart.mmd`) and markdown reports (`report.md`) [pstack/skills/statechart/scripts/test/cli.test.ts:96-97]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["UserPrompt"] --> B["StatechartSkill"]
    end

    subgraph "Code Entity Space"
    B --> C["statechart.ts"]
    C --> D["java.ts"]
    D --> E["tla2tools.jar"]
    E --> F["messages.ts"]
    F --> G["dot.ts"]
    G --> H["chart.mmd"]
    end

    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Statechart Execution Pipeline bridging natural language prompt input to concrete TypeScript and Java execution artifacts.*

Sources: `pstack/skills/statechart/SKILL.md:11-21`, `pstack/skills/statechart/scripts/frontends/messages.ts:1-53`, `pstack/skills/statechart/scripts/test/cli.test.ts:17-71`

---

## 2. View Modules and State/Step Mapping

To convert low-level TLA+ variables and state IDs into domain-specific user terms, the execution engine accepts an optional view module (`--view FILE`) [pstack/skills/statechart/SKILL.md:16,31](). The view module is a JavaScript/TypeScript module exporting standard mapper functions:

- `state(vars)`: Receives the raw TLA+ variable assignment object and returns either a string (flat state), an array (hierarchical parent states), or an object (parallel regions) [pstack/skills/statechart/SKILL.md:33-38](). Sequences are mapped to objects with 1-based index keys, and sets are mapped to arrays [pstack/skills/statechart/SKILL.md:39]().
- `step(action, from, to)`: Receives the TLC action name and states, returning an arrow label describing the transition from the user's perspective [pstack/skills/statechart/SKILL.md:41]().
- `group(vars)`: Groups model states into high-level phases to apply color classes [pstack/skills/statechart/SKILL.md:47]().
- `colors`: Maps group names to style classes [pstack/skills/statechart/SKILL.md:48]().
- `title`: Defines the title string rendered at the top of the generated Mermaid chart [pstack/skills/statechart/SKILL.md:49]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    V["view.mjs"] --> S1["state(vars)"]
    V --> S2["step(action, from, to)"]
    V --> S3["group(vars)"]
    
    TLA["TLA+ Model State"] --> S1
    TLA --> S2
    TLA --> S3
    
    S1 --> MM["chart.mmd"]
    S2 --> MM
    S3 --> MM
    end

    style V fill:none,stroke:#000,stroke-width:2px
    style S1 fill:none,stroke:#000,stroke-width:2px
    style S2 fill:none,stroke:#000,stroke-width:2px
    style S3 fill:none,stroke:#000,stroke-width:2px
    style MM fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: View Module Mapping Data Flow translating raw model states into Mermaid statechart constructs.*

Sources: `pstack/skills/statechart/SKILL.md:31-52`

---

## 3. Statechart CLI and Test Corpus

The statechart test suite (`pstack/skills/statechart/scripts/test/cli.test.ts`) verifies the correctness of the CLI launcher, error handling across runtimes (Node.js, Bun), and output generation against a suite of corpus models (`MediaPlayer`, `Login`, `DieHard`, `LoginParallel`, `TwoPhase`, `CounterInstance`) [pstack/skills/statechart/scripts/test/cli.test.ts:1-193]().

The test runner spawns `statechart.ts` with test configurations (`*.cfg`) and view modules, asserting that:
- The generated `chart.mmd` and `report.md` match committed reference artifacts [pstack/skills/statechart/scripts/test/cli.test.ts:87-101]().
- Exit statuses correctly reflect model checking verdicts (e.g., invariant violations or deadlocks) [pstack/skills/statechart/scripts/test/cli.test.ts:92-94]().
- Launcher resolution handles absolute/relative symlinks and missing runtimes cleanly [pstack/skills/statechart/scripts/test/cli.test.ts:115-185]().

Sources: `pstack/skills/statechart/scripts/test/cli.test.ts:1-193`

---

## 4. Formal Verification and App-Driving Lifecycle Skills

In addition to statechart model checking, the `pstack` verification system includes four core meta-skills that automate validation across codebases:

### `create-verification-skill`
Scaffolds a project-local skill (`.cursor/skills/verify-<app>/`) that programs an agent to launch, inspect, drive, and capture evidence from the real application surface [pstack/skills/create-verification-skill/SKILL.md:1-44](). It inventories user-facing features, builds a feature map (`features/README.md`), and proves the harness end-to-end prior to sign-off [pstack/skills/create-verification-skill/SKILL.md:9-41]().

### `maintain-verification-skill`
Acts as a periodic upkeep loop that audits existing verification skills and feature maps against source code changes, executing concurrent source reviews and live verification passes [pstack/skills/maintain-verification-skill/SKILL.md:1-39]().

### `create-formal-verification-skill`
Identifies high-risk business logic or concurrency bottlenecks where tests are insufficient, selects an appropriate formal verification tool (such as TLA+ for state ordering or verifiers for memory safety), establishes models, and generates a project-local skill with tracked sync commits [pstack/skills/create-formal-verification-skill/SKILL.md:1-43]().

### `maintain-formal-verification-skill`
Brings formal verifications and TLA+ models back into alignment after code refactors or merges. It diffs covered files from the last sync commit, updates verification harnesses without weakening properties, and distinguishes verification drift from genuine product bugs [harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md:1-60]().

Sources: `pstack/skills/create-verification-skill/SKILL.md:1-45`, `pstack/skills/maintain-verification-skill/SKILL.md:1-40`, `pstack/skills/create-formal-verification-skill/SKILL.md:1-46`, `harness/pstack/claude-code/skills/maintain-formal-verification-skill/SKILL.md:1-61`

---

