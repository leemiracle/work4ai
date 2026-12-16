<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-newest-shut-down.md](.changeset/boot-newest-shut-down.md)
- [.changeset/dismiss-keyboard-jsdoc.md](.changeset/dismiss-keyboard-jsdoc.md)
- [docs/executors.mdx](docs/executors.mdx)
- [docs/migrate/playwright.mdx](docs/migrate/playwright.mdx)
- [docs/mobile.mdx](docs/mobile.mdx)
- [docs/reference/agent.mdx](docs/reference/agent.mdx)
- [docs/reference/config.mdx](docs/reference/config.mdx)
- [docs/reference/engine.mdx](docs/reference/engine.mdx)
- [docs/reference/errors.mdx](docs/reference/errors.mdx)
- [docs/reference/mobile.mdx](docs/reference/mobile.mdx)
- [docs/reference/screen.mdx](docs/reference/screen.mdx)
- [packages/e2e/src/agent/action-names.ts](packages/e2e/src/agent/action-names.ts)
- [packages/e2e/src/agent/primitives.ts](packages/e2e/src/agent/primitives.ts)
- [packages/e2e/src/config/resolve.ts](packages/e2e/src/config/resolve.ts)
- [packages/e2e/src/engine/contract.ts](packages/e2e/src/engine/contract.ts)
- [packages/e2e/src/locator/screen.ts](packages/e2e/src/locator/screen.ts)
- [packages/e2e/src/types.ts](packages/e2e/src/types.ts)
- [packages/e2e/tests/integration/agent-policy.test.ts](packages/e2e/tests/integration/agent-policy.test.ts)
- [packages/e2e/tests/types/sdk-types.ts](packages/e2e/tests/types/sdk-types.ts)
- [packages/e2e/tests/unit/agent-grammar-tools.test.ts](packages/e2e/tests/unit/agent-grammar-tools.test.ts)
- [packages/e2e/tests/unit/config.test.ts](packages/e2e/tests/unit/config.test.ts)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/src/device.ts](packages/mobile/src/device.ts)
- [packages/mobile/src/options.ts](packages/mobile/src/options.ts)
- [packages/mobile/src/pool.ts](packages/mobile/src/pool.ts)
- [packages/mobile/src/surface.ts](packages/mobile/src/surface.ts)
- [packages/mobile/tests/unit/engine.test.ts](packages/mobile/tests/unit/engine.test.ts)
- [packages/mobile/tests/unit/provider.test.ts](packages/mobile/tests/unit/provider.test.ts)
- [plugins/e2e/skills/e2e/references/agent.md](plugins/e2e/skills/e2e/references/agent.md)
- [plugins/e2e/skills/e2e/references/debugging.md](plugins/e2e/skills/e2e/references/debugging.md)
- [plugins/e2e/skills/e2e/references/setup.md](plugins/e2e/skills/e2e/references/setup.md)
- [plugins/e2e/skills/e2e/references/writing-tests.md](plugins/e2e/skills/e2e/references/writing-tests.md)
- [skills/e2e/references/agent.md](skills/e2e/references/agent.md)
- [skills/e2e/references/debugging.md](skills/e2e/references/debugging.md)
- [skills/e2e/references/setup.md](skills/e2e/references/setup.md)
- [skills/e2e/references/writing-tests.md](skills/e2e/references/writing-tests.md)

</details>



### Purpose and Scope
This wiki page provides formal technical definitions for core terminology, architectural primitives, and subsystem abstractions used across the `e2e` codebase. Each entry details its runtime role, data flow mechanics, and exact code pointers within the repository.

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-50](), `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-30]()

---

## 1. Architectural Primitives: Target, Engine, and Surface

### Target
A **Target** represents a fully specified testing destination declared in `e2e.config.ts`. It binds a specific test target environment—such as a web URL or native mobile app binary—with a driver engine instance (`Target`, `E2EConfig`).

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `docs/reference/config.mdx` [docs/reference/config.mdx:30-65]()

### Engine
An **Engine** is a concrete platform adapter module (e.g., `@e2e-dev/web` or `@e2e-dev/mobile`) conforming to the Engine Service Provider Interface (SPI). It translates framework-agnostic actions (`tap`, `fill`, `observe`, `locate`) into platform-specific CDP or agent-device calls via an `EngineHandle` interface.

* **Code Pointers**: `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-60](), `packages/mobile/src/engine.ts` [packages/mobile/src/engine.ts:1-50]()

### Surface
A **Surface** is the active runtime session encapsulation created by an engine for a worker execution context. For web, it maps to a browser context/page; for mobile, it represents a specific simulator/emulator session driven via the `agent-device` client, managing observation ID spaces and screenshot counters.

* **Code Pointers**: `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50](), `packages/mobile/tests/unit/engine.test.ts` [packages/mobile/tests/unit/engine.test.ts:1-40]()

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-60](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

---

## 2. Agent & Grammar Subsystem

### Grammar Tools
**Grammar Tools** (`createGrammarTools`) are the generated runtime tool definitions exposed to the AI language model during an `agent.act` step. They restrict model output to valid engine primitives (e.g., `tap`, `type`, `scroll`, `observe`) combined with strict argument schemas.

* **Code Pointers**: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-50](), `packages/e2e/tests/unit/agent-grammar-tools.test.ts` [packages/e2e/tests/unit/agent-grammar-tools.test.ts:1-45]()

### Verdict
A **Verdict** is the terminal evaluation outcome returned by an agent judgment step (`assert`, `waitFor`, `extract`). It encapsulates success/failure states, reasonings, and blocked diagnostics mapped to specific `AgentError` error codes.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:140-181](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:60-90]()

### Step Kinds
**Step Kinds** categorize high-level or atomic operations executed within test flows. The primary agent step kinds include `act` (goal-driven multi-action loops), `assert` (immediate visual/semantic judgments), `waitFor` (polled condition checks), and `extract` (structured data extraction via schemas).

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:100-150](), `skills/e2e/references/agent.md` [skills/e2e/references/agent.md:1-50]()

### Semantic Node
A **Semantic Node** (`SemanticNode`) is a normalized representation of a UI element tree captured from an engine observation. It abstracts underlying DOM nodes or accessibility elements into a standard schema containing roles, names, bounding boxes, and states.

* **Code Pointers**: `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:100-150](), `packages/mobile/src/nodes.ts` [packages/mobile/src/nodes.ts:1-40]()

Sources: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-50](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:100-150](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:60-90]()

---

## 3. Execution & Storage Primitives

### Replay Cache
The **Replay Cache** persists successful model action sequences and traces (`RecordedAction`, `ActionTrace`). During subsequent test runs, deterministic steps bypass LLM execution by replaying cached tool interactions, speeding up execution and stabilizing test suites.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:5-40](), `skills/e2e/references/agent.md` [skills/e2e/references/agent.md:100-150]()

### Secret Handle
A **Secret Handle** (`Secret`) represents sensitive configuration values (passwords, API tokens) injected at execution time. Secrets are redacted from transcripts, logs, and prompt payloads, reaching actions/judgments strictly by reference name.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-35](), `docs/reference/errors.mdx` [docs/reference/errors.mdx:90-110]()

### Unique (`unique()`)
`unique()` generates deterministic or randomized unique string identifiers used in test parameters. It ensures data isolation across parallel test runs while maintaining compatibility with replay cache lookups.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-15](), `packages/e2e/tests/types/sdk-types.ts` [packages/e2e/tests/types/sdk-types.ts:1-20]()

### Settle Window
The **Settle Window** is a configured time buffer (in milliseconds) or heuristic check executed after an action where the engine pauses to allow animations, network requests, and layout reflows to stabilize prior to capturing a new semantic observation snapshot.

* **Code Pointers**: `docs/reference/mobile.mdx` [docs/reference/mobile.mdx:80-110](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

### Event Spine
The **Event Spine** is the internal run orchestration pipeline (`RunEvent`) that broadcasts lifecycle updates, step telemetry, action invocations, and failures across workers, reporters, and live debugging windows.

* **Code Pointers**: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:10-25](), `packages/e2e/tests/types/sdk-types.ts` [packages/e2e/tests/types/sdk-types.ts:100-130]()

### Slot Binding
A **Slot Binding** (`SlotBinding`) maps concurrent worker execution slots to specific physical or virtual device instances (e.g., individual iOS simulators or emulator ports) within a `DevicePool`.

* **Code Pointers**: `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-35](), `packages/mobile/src/pool.ts` [packages/mobile/src/pool.ts:1-50]()

Sources: `packages/e2e/src/types.ts` [packages/e2e/src/types.ts:1-40](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50](), `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-35]()

---

## 4. Architecture & Space Bridge Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Agent Act Flow)
This diagram maps high-level human/agent intent strings down to internal grammar generation, engine execution, and semantic tree projection.

```mermaid
graph TD
  NL[""NaturalLanguageGoal: agent.act('add a todo')"" -->|Parses via| GT[""createGrammarTools() in primitives.ts""]
  GT -->|Dispatches Tool| EE[""EngineHandle / Engine SPI in contract.ts""]
  EE -->|Drives Platform| SF[""Surface Session in surface.ts""]
  SF -->|Captures Snapshot| SN[""SemanticNode Tree Structure""]
```
Sources: `packages/e2e/src/agent/primitives.ts` [packages/e2e/src/agent/primitives.ts:1-30](), `packages/e2e/src/engine/contract.ts` [packages/e2e/src/engine/contract.ts:1-50](), `packages/mobile/src/surface.ts` [packages/mobile/src/surface.ts:1-50]()

### Diagram 2: Configuration to Runtime Execution Mapping
This diagram links static configuration entries (`E2EConfig`) to active worker slot allocation and runner scheduling entities.

```mermaid
graph TD
  CFG[""E2EConfig in e2e.config.ts""] -->|Defines Targets| TGT[""Target Definition Array""]
  TGT -->|Spawns Worker| SB[""SlotBinding in bindings.ts""]
  SB -->|Leases Device/Browser| DP[""DevicePool in pool.ts""]
  DP -->|Instantiates| SRF[""Surface & Engine SPI Runtime""]
```
Sources: `docs/reference/config.mdx` [docs/reference/config.mdx:15-40](), `packages/mobile/src/bindings.ts` [packages/mobile/src/bindings.ts:1-30](), `packages/mobile/src/pool.ts` [packages/mobile/src/pool.ts:1-40]()