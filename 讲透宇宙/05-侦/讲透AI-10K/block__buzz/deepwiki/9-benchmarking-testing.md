<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 9 Benchmarking & Testing · fetched 2026-11-19 -->

# Benchmarking & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/buzz-dataset/README.md](benchmarks/buzz-dataset/README.md)
- [benchmarks/harbor-buzz-orchestra/README.md](benchmarks/harbor-buzz-orchestra/README.md)
- [benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py](benchmarks/harbor-buzz-orchestra/scripts/run_leaderboard.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/__init__.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py](benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/task_fixtures.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/buzz_cli.py)
- [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py](benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_benchmark.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_keys.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_live.py)
- [benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py](benchmarks/harbor-buzz-orchestra/testbed/tests/test_provisioner_unit.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_agent.py](benchmarks/harbor-buzz-orchestra/tests/test_agent.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py](benchmarks/harbor-buzz-orchestra/tests/test_container_runtime.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py](benchmarks/harbor-buzz-orchestra/tests/test_expanded_buzz_native_verifiers.py)
- [benchmarks/harbor-buzz-orchestra/tests/test_manifest.py](benchmarks/harbor-buzz-orchestra/tests/test_manifest.py)
- [desktop/playwright.config.ts](desktop/playwright.config.ts)
- [desktop/scripts/check-file-sizes.mjs](desktop/scripts/check-file-sizes.mjs)
- [desktop/src-tauri/src/commands/agent_discovery.rs](desktop/src-tauri/src/commands/agent_discovery.rs)
- [desktop/src-tauri/src/commands/agent_models.rs](desktop/src-tauri/src/commands/agent_models.rs)
- [desktop/src-tauri/src/commands/agents.rs](desktop/src-tauri/src/commands/agents.rs)
- [desktop/src-tauri/src/lib.rs](desktop/src-tauri/src/lib.rs)
- [desktop/src-tauri/src/managed_agents/discovery.rs](desktop/src-tauri/src/managed_agents/discovery.rs)
- [desktop/src-tauri/src/managed_agents/restore.rs](desktop/src-tauri/src/managed_agents/restore.rs)
- [desktop/src-tauri/src/managed_agents/runtime.rs](desktop/src-tauri/src/managed_agents/runtime.rs)
- [desktop/src-tauri/src/managed_agents/runtime/tests.rs](desktop/src-tauri/src/managed_agents/runtime/tests.rs)
- [desktop/src-tauri/src/managed_agents/types.rs](desktop/src-tauri/src/managed_agents/types.rs)
- [desktop/src/app/AppShell.tsx](desktop/src/app/AppShell.tsx)
- [desktop/src/features/channels/ui/ChannelScreenHeader.tsx](desktop/src/features/channels/ui/ChannelScreenHeader.tsx)
- [desktop/src/features/chat/ui/ChatHeader.tsx](desktop/src/features/chat/ui/ChatHeader.tsx)
- [desktop/src/features/sidebar/ui/AppSidebar.tsx](desktop/src/features/sidebar/ui/AppSidebar.tsx)
- [desktop/src/features/sidebar/ui/CustomChannelSection.tsx](desktop/src/features/sidebar/ui/CustomChannelSection.tsx)
- [desktop/src/features/sidebar/ui/SidebarSection.tsx](desktop/src/features/sidebar/ui/SidebarSection.tsx)
- [desktop/src/shared/api/tauri.ts](desktop/src/shared/api/tauri.ts)
- [desktop/src/shared/api/types.ts](desktop/src/shared/api/types.ts)
- [desktop/src/testing/e2eBridge.ts](desktop/src/testing/e2eBridge.ts)
- [desktop/tests/helpers/bridge.ts](desktop/tests/helpers/bridge.ts)

</details>



The Buzz codebase employs a multi-layered testing strategy designed to ensure the reliability of its Nostr-based event system, the performance of the `buzz-relay`, and the accuracy of AI agents. This strategy spans from isolated unit tests to complex multi-agent benchmarking frameworks.

For details on the test pyramid, MockBridge patterns, and CI infrastructure, see [Testing Strategy & E2E Infrastructure](#9.1). For details on manifest formats, container networks, and benchmark provisioners, see [Harbor Buzz Orchestra Benchmarking](#9.2).

---

## Testing Strategy Overview

Buzz follows a standard test pyramid, moving from fast, infrastructure-free unit tests to comprehensive end-to-end (E2E) suites. The testing infrastructure is managed primarily through `just` commands and Docker-backed services.

| Tier | Tooling | Scope | Command |
| :--- | :--- | :--- | :--- |
| **Unit** | `cargo nextest`, `vitest` | Logic, event parsing, filter matching | `just test-unit` |
| **Integration** | `buzz-test-client`, Postgres, Redis | Relay event pipeline, DB persistence, Auth | `just test` |
| **E2E (Desktop)** | Playwright, `e2eBridge.ts` | Tauri UI, IPC bridge, MockBridge pattern | `just desktop-tauri-test` |
| **Benchmarking** | Harbor Buzz Orchestra | Agent performance, team coordination, latency | `just benchmark` |

The Desktop application utilizes a sophisticated `e2eBridge` [desktop/src/testing/e2eBridge.ts:211-217]() to simulate Tauri IPC commands and seed the UI with mock identities [desktop/tests/helpers/bridge.ts:6-37](), managed agents [desktop/src/testing/e2eBridge.ts:110-138](), and personas [desktop/src/testing/e2eBridge.ts:159-176]().

### Natural Language to Code Mapping: Testing

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Unit Testing"]
        B["Integration Testing"]
        C["E2E UI Testing"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        A1["just_test-unit"]
        A2["cargo_nextest"]
        B1["buzz-test-client"]
        C1["e2eBridge.ts"]
        C2["mockIPC"]
        C3["mockWindows"]
        C4["installMockBridge"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    C --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
```
**Sources:** [desktop/src/testing/e2eBridge.ts:1-11](), [desktop/playwright.config.ts:4-21](), [desktop/tests/helpers/bridge.ts:39-45]()

---

## Harbor Buzz Orchestra Benchmarking

The **Harbor Buzz Orchestra** is a specialized benchmarking framework used to evaluate the performance of AI agents within the Buzz ecosystem. Unlike standard tests, benchmarks focus on the quality of agent interactions, response latency, and the ability of "teams" to solve complex tasks defined in manifests.

### Key Components
*   **`BuzzOrchestraAgent`**: A specialized adapter that allows the benchmarking harness to drive agents through the standard `buzz-acp` (Agent Control Protocol).
*   **Team Rosters**: Manifest-defined groups of agents that are provisioned into a temporary testbed to perform collaborative tasks.
*   **Relay Forwarder**: Manages container networking to ensure agents, the benchmark runner, and the relay can communicate across Docker boundaries.
*   **Leaderboard**: A system for submitting and tracking performance metrics across different LLM providers and agent versions.

For details on manifest formats and the provisioner, see [Harbor Buzz Orchestra Benchmarking](#9.2).

### Natural Language to Code Mapping: Benchmarking

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        BA["Agent Adapter"]
        BM["Benchmark Manifest"]
        BT["Testbed Provisioner"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        BA1["BuzzOrchestraAgent"]
        BM1["task.toml"]
        BT1["harbor_buzz_orchestra/container_runtime.py"]
        SC["sprig"]
    end

    BA --> BA1
    BM --> BM1
    BT --> BT1
    BA1 --> SC
```
**Sources:** [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/container_runtime.py:1-20](), [benchmarks/buzz-dataset/README.md](), [benchmarks/harbor-buzz-orchestra/src/harbor_buzz_orchestra/agent.py](), [benchmarks/harbor-buzz-orchestra/testbed/src/harbor_buzz_testbed/provisioner.py]()

---

## Continuous Integration & Quality Gates

Testing is enforced through automated workflows and local `just` recipes. The CI pipeline ensures code quality via linting, unit tests, and cross-platform build verification.

*   **Rust Validation**: The codebase utilizes strict recursion limits for complex Tauri command futures [desktop/src-tauri/src/lib.rs:1-1]() and manages stack sizes for heavy async chains like `mesh-llm` [desktop/src-tauri/src/lib.rs:100-124]().
*   **Desktop Build**: Validates the Tauri application build and runs Playwright tests categorized into specific specs [desktop/playwright.config.ts:18-169]().
*   **Managed Agent Lifecycle**: Rust-side tests verify process management, including orphaned process sweeping [desktop/src-tauri/src/managed_agents/runtime.rs:91-94]() and PID verification via `process_is_running` [desktop/src-tauri/src/managed_agents/runtime.rs:83-86]().
*   **File Size Ratcheting**: A custom script `check-file-sizes.mjs` enforces a strict file-size policy to prevent technical debt in core directories [desktop/scripts/check-file-sizes.mjs:5-14]().

### Test Projects
Playwright tests are split into specific feature specs to optimize CI feedback loops [desktop/playwright.config.ts:18-169]():
1.  **Smoke**: Covers core UI functionality, identity management, and basic messaging [desktop/playwright.config.ts:22-43]().
2.  **Agent Logic**: Covers agent readiness, error states, and lifecycle feedback [desktop/playwright.config.ts:65-67](), [desktop/playwright.config.ts:159-161]().

**Sources:** [desktop/playwright.config.ts:1-169](), [desktop/scripts/check-file-sizes.mjs:1-21](), [desktop/src-tauri/src/lib.rs:1-174](), [desktop/src-tauri/src/managed_agents/runtime.rs:77-94]()

---

## Child Pages
*   [Testing Strategy & E2E Infrastructure](#9.1)
*   [Harbor Buzz Orchestra Benchmarking](#9.2)

---

