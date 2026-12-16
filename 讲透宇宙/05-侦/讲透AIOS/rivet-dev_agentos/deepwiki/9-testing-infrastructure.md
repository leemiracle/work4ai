<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 9 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [crates/client/tests/session_e2e.rs](crates/client/tests/session_e2e.rs)
- [crates/client/tests/session_event_types.rs](crates/client/tests/session_event_types.rs)
- [examples/flue/README.md](examples/flue/README.md)
- [examples/flue/actors.ts](examples/flue/actors.ts)
- [examples/flue/agents/assistant.ts](examples/flue/agents/assistant.ts)
- [examples/flue/flue.config.ts](examples/flue/flue.config.ts)
- [examples/flue/tsconfig.json](examples/flue/tsconfig.json)
- [packages/agentos/tests/agent-os-conformance.e2e.test.ts](packages/agentos/tests/agent-os-conformance.e2e.test.ts)
- [packages/agentos/tests/helpers/actor-runtime.ts](packages/agentos/tests/helpers/actor-runtime.ts)
- [packages/core/tests/claude-session.nightly.test.ts](packages/core/tests/claude-session.nightly.test.ts)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [packages/core/tests/helpers/rich-media.ts](packages/core/tests/helpers/rich-media.ts)
- [packages/core/tests/opencode-session.nightly.test.ts](packages/core/tests/opencode-session.nightly.test.ts)
- [packages/core/tests/pi-headless.test.ts](packages/core/tests/pi-headless.test.ts)
- [packages/flue/tests/actor-e2e.test.ts](packages/flue/tests/actor-e2e.test.ts)
- [software/codex/tests/package.test.mjs](software/codex/tests/package.test.mjs)
- [test-harness/src/agent-os-conformance-fixture.ts](test-harness/src/agent-os-conformance-fixture.ts)
- [test-harness/src/agent-os-conformance.ts](test-harness/src/agent-os-conformance.ts)

</details>



The AgentOS testing infrastructure ensures correctness across the Rust-to-TypeScript boundary, virtual filesystem (VFS) integrity, and agent session lifecycles. The strategy combines native Rust integration tests, TypeScript Vitest suites, and automated conformance suites that run against real actor runtimes.

## Test Strategy Overview

AgentOS employs a multi-layered testing approach to validate the interactions between the host, sidecar, and guest environments.

| Test Layer | Technology | Primary Focus |
| :--- | :--- | :--- |
| **Rust E2E** | `cargo test` | Sidecar binary, VFS mounts, ACP protocol, and process management. |
| **TypeScript Core** | `vitest` | VM lifecycle, ToolKit permissions, Cron management, and Adapter logic. |
| **Conformance** | `agent-os-conformance.ts` | Validating that different backends (Core vs. Actors) obey the same AgentOS API contract. |
| **LLM Simulation** | `llmock` | Validating agent prompt turns (Pi/Claude) without hitting live LLM APIs. |
| **Parity Tests** | `vitest` | Ensuring TypeScript and Rust clients behave identically for session history and events. |

### System Integration Map

The following diagram illustrates how testing entities bridge the gap between the Rust sidecar and the TypeScript client using symbols from the codebase.

```mermaid
graph TD
    subgraph "Test Runners"
        A["cargo test"]
        B["vitest"]
    end

    subgraph "Rust Entities (crates/client/tests)"
        A --> D["common::new_vm()"]
        D --> E["AgentOs (Rust Client)"]
        E --> F["agent-os-sidecar (Binary)"]
        A --> G["pi_session_e2e.rs"]
    end

    subgraph "TS Entities (packages/core/tests)"
        B --> H["AgentOs (TS Client)"]
        H --> F
        B --> I["pi-headless.test.ts"]
        I --> J["llmock-helper.js"]
    end

    subgraph "Conformance Entities (test-harness)"
        K["defineAgentOsConformanceSuite"] --> L["AgentOsConformanceBackend"]
        L --> M["actorHandle"]
    end

    F -- "ACP Protocol" --> E
    F -- "ACP Protocol" --> H
    J -- "Mock LLM" --> I
    G -- "Mock LLM" --> N["llmock-server.mjs"]
```
**Sources:** [crates/client/tests/common/mod.rs:83-100](), [packages/core/tests/pi-headless.test.ts:9-12](), [test-harness/src/agent-os-conformance.ts:181-183](), [crates/client/tests/pi_session_e2e.rs:82-91]()

---

## Rust End-to-End Tests

The Rust test suite, located in `crates/client/tests`, validates the "Lower Half" of the architecture. It ensures the `agent-os-sidecar` binary correctly implements the Virtual Filesystem (VFS), process spawning, and networking.

### Session and Protocol Validation
Rust tests like `session_e2e.rs` and `pi_session_e2e.rs` verify that the Rust `AgentOs` client can open sessions, handle prompt round-trips, and persist history to SQLite [crates/client/tests/session_e2e.rs:105-108](). These tests often build mock ACP adapters on the fly using Node.js to exercise the sidecar's session management without external dependencies [crates/client/tests/session_e2e.rs:25-74]().

### VFS and Process Tests
Integration tests verify that WASM commands (coreutils) can be mounted and executed within the guest environment, ensuring the `agent-os-sidecar` correctly routes syscalls [crates/client/tests/common/mod.rs:144-162]().

For details, see [Rust End-to-End Tests](#9.1).

**Sources:** [crates/client/tests/common/mod.rs:1-118](), [crates/client/tests/session_e2e.rs:1-9]()

---

## TypeScript & Registry Tests

The TypeScript test suite in `packages/core/tests` uses `vitest` to validate the high-level `AgentOs` class, session management, and built-in agent adapters like Pi and Claude.

### LLMock Integration
To test agents without live API costs, AgentOS uses `llmock`. In TypeScript, `llmock-helper.js` starts a mock server [packages/core/tests/pi-headless.test.ts:9-12](), while Rust tests spawn `llmock-server.mjs` as a child process [crates/client/tests/pi_session_e2e.rs:82-91](). This allows testing complex scenarios like rich media (PNG) preservation in agent prompts [packages/core/tests/pi-headless.test.ts:133-136]().

### Agent Conformance Suite
The `test-harness` package defines a comprehensive `AgentOsConformanceAction` list [test-harness/src/agent-os-conformance.ts:14-101](). This suite is used to verify that different AgentOS implementations (e.g., direct Core vs. Rivet Actors) behave identically for filesystem, process, and session operations [packages/agentos/tests/agent-os-conformance.e2e.test.ts:41-45]().

For details, see [TypeScript Tests & Registry Tests](#9.2).

**Sources:** [packages/core/tests/pi-headless.test.ts:1-22](), [test-harness/src/agent-os-conformance.ts:1-130](), [packages/agentos/tests/agent-os-conformance.e2e.test.ts:1-10]()

---

## Cross-Runtime Parity

A critical part of the infrastructure is ensuring that the Rust and TypeScript clients provide the same API and data shapes.

### Session Event Parity
Tests in `crates/client/tests/session_event_types.rs` assert that the Rust client produces the exact flat JSON shape expected by the TypeScript public API [crates/client/tests/session_event_types.rs:5-14](). This includes validating durability fields (`durable` vs `ephemeral`) and sequence numbers [crates/client/tests/session_event_types.rs:15-21]().

### Actor E2E Testing
The `agentos-apps` and `actor-runtime` helpers allow running the full TypeScript stack inside a simulated Rivet actor environment, verifying that the `actorHandle` correctly proxies AgentOS commands to the underlying VM [packages/agentos/tests/helpers/actor-runtime.ts:174-182]().

```mermaid
sequenceDiagram
    participant T as Test Runner (Vitest)
    participant H as actorHandle
    participant R as Actor Runtime (Node)
    participant S as agent-os-sidecar (Rust)

    T->>H: call("filesystem.writeFile", path, data)
    H->>R: RPC Request
    R->>S: ACP/VFS Request
    S-->>R: Success
    R-->>H: RPC Response
    H-->>T: Promise Resolved
```
**Sources:** [packages/agentos/tests/agent-os-conformance.e2e.test.ts:70-82](), [packages/agentos/tests/helpers/actor-runtime.ts:202-216]()

---

## Child Pages

* [Rust End-to-End Tests](#9.1) — Details on the native integration suite, sidecar pooling, and VFS validation.
* [TypeScript Tests & Registry Tests](#9.2) — Details on Vitest suites, the AgentOS conformance harness, and LLM mocking for Pi/Claude.

---

