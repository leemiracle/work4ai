<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 18 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.githooks/pre-commit](.githooks/pre-commit)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [FEATURE_PARITY.md](FEATURE_PARITY.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.ru.md](README.ru.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/README.md](crates/README.md)
- [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs](crates/loop/ironclaw_loop_host/src/tool_disclosure.rs)
- [crates/loop/ironclaw_loop_host/src/tool_disclosure_port.rs](crates/loop/ironclaw_loop_host/src/tool_disclosure_port.rs)
- [tests/integration/support/assertions.rs](tests/integration/support/assertions.rs)
- [tests/integration/support/builder.rs](tests/integration/support/builder.rs)
- [tests/integration/support/group.rs](tests/integration/support/group.rs)
- [tests/integration/support/group_options.rs](tests/integration/support/group_options.rs)
- [tests/integration/support/harness/mod.rs](tests/integration/support/harness/mod.rs)
- [tests/integration/tool_disclosure.rs](tests/integration/tool_disclosure.rs)

</details>



This wiki page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout IronClaw. It serves as a comprehensive technical reference mapping high-level architecture to specific code entities across the Reborn runtime, security kernel, tool ecosystem, and test harness.

## Core Runtime & Execution Concepts

*   **Reborn**: The unified host-runtime architecture providing strict security perimeters, capability-based authorization, and durable process management across all crates [Cargo.toml:1-10]().
*   **TurnCoordinator**: The central kernel orchestrator managing the lifecycle, scheduling, idempotency, and state machine of agent turns [tests/integration/support/builder.rs:57-60]().
*   **TurnRunner**: The runtime execution engine responsible for executing a single agent turn, invoking loop drivers, and applying exit evidence [tests/integration/support/group.rs:109-112]().
*   **ProcessJournalStore**: The durable lifecycle authority (in `ironclaw_processes`) maintaining an append-only log of process transitions, states, and leases across restarts [crates/AGENTS.md:39]().
*   **ActiveLock**: A concurrency control mechanism ensuring that only one turn is active per session or thread, preventing race conditions during execution [tests/integration/support/builder.rs:33-43]().
*   **CapabilityHost**: The subsystem that coordinates capability authorization, runtime approval gates, and secure tool dispatch [tests/integration/support/harness/mod.rs:55]().
*   **SurfaceKind**: The taxonomy classifying user-facing product surfaces and capability access scopes [Cargo.toml:1-10]().
*   **LoopFamily**: Categorization of agent loop behaviors and execution profiles [crates/AGENTS.md:41]().

---

## Domain Entity Mapping (Natural Language to Code Space)

The following diagrams bridge natural language domain concepts to specific Rust structs and traits in the codebase.

### Concept to Code Entity Map: Runtime & Security
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""The Goal / Turn""]
        B[""The Authority / Journal""]
        C[""The Permission / Grant""]
        D[""The Resource Limit""]
    end

    subgraph "Code Entity Space"
        A1["struct TurnCoordinator"]
        B1["struct ProcessJournalStore"]
        C1["struct CapabilityGrant"]
        D1["struct ResourceGovernor"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
    end

    A1 -->|"Enforces"| B1
    A1 -->|"Checks"| C1
    A1 -->|"Bounded By"| D1
```
Sources: [tests/integration/support/builder.rs:57-60](), [tests/integration/support/group.rs:87-89](), [crates/hosts/ironclaw_host_api/src/lib.rs:1-10]()

### Concept to Code Entity Map: Storage & Tooling
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Virtual Storage Path""]
        B[""Progressive Tool Discovery""]
        C[""Session Thread""]
        D[""Security Obligation""]
    end

    subgraph "Code Entity Space"
        A1["struct VirtualPath"]
        B1["struct CapabilityCatalog"]
        C1["struct ScopedFilesystem"]
        D1["struct ObligationHandler"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
    end

    C1 -->|"Resolves"| A1
    B1 -->|"Filters via"| D1
```
Sources: [tests/integration/support/builder.rs:30-43](), [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs:110-112]()

---

## Tool Disclosure & Progressive Discovery

*   **ToolDisclosureMode**: Configuration policy governing how tools are exposed to the LLM (`Bridged`, `Compact`, `Namespaces`, `Off`) [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs:18]().
*   **bridge meta-tools**: Specialized core tools (`tool_search`, `tool_describe`, `tool_call`) enabling dynamic lookup and execution of discoverable tools outside the core set [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs:29-34]().
*   **CapabilityCatalog**: A pure catalog structure managing core versus discoverable tool definitions, token budgeting, and namespace summaries [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs:110-112]().

Sources: [crates/loop/ironclaw_loop_host/src/tool_disclosure.rs:1-196]()

---

## Context Management & Compaction

*   **CompactionStrategy**: A policy dictating how agent context windows are managed when approaching token limits, using summarization or archival [Cargo.toml:2-]().
*   **CumulativeBarrier**: A mechanism establishing summaries and barriers in the conversation transcript to preserve accepted tasks and steering across compaction boundaries [CHANGELOG.md:58-62]().
*   **ThreadScope**: The isolated boundary defining a session thread's identity, storage pointers, and execution context [tests/integration/support/builder.rs:33-43]().

Sources: [tests/integration/support/builder.rs:33-43](), [CHANGELOG.md:58-62]()

---

## Filesystem & Substrate Architecture

*   **VirtualPath**: An abstracted, kernel-mediated path used for secure filesystem access independent of host layout [tests/integration/support/builder.rs:33-43]().
*   **RootFilesystem**: A unified trait and storage interface over multiple storage backends (PostgreSQL, libSQL, in-memory) [tests/integration/support/builder.rs:30-32]().
*   **ScopedFilesystem**: A restricted view of a filesystem constrained to a specific tenant, user, or thread path hierarchy [tests/integration/support/builder.rs:30-32]().
*   **StorageMode**: The integration harness configuration enum (`InMemory`, `LibSql`, `Postgres`) determining persistence behavior during testing [tests/integration/support/builder.rs:100-113]().

Sources: [tests/integration/support/builder.rs:30-113]()

---

## Extensions, Manifests & Sandbox Standards

*   **ManifestV2/V3**: Versioned configuration manifests governing extension capabilities, permissions, and runtime metadata [Cargo.toml:2-]().
*   **WIT**: WebAssembly Interface Type definitions specifying the component model contracts between WASM tools/channels and the host runtime [Cargo.toml:2-]().
*   **trust class**: Classification level assigned to extensions determining their permission ceiling and audit requirements [Cargo.toml:2-]().

Sources: [Cargo.toml:1-75]()

---

## Testing, Quality & Harness Jargon

*   **Emulate**: The provider world simulation framework used in Python end-to-end tests for mocking vendor responses [FEATURE_PARITY.md:70-97]().
*   **ProviderOperationCase**: Test case descriptor defining expected inputs and outputs for specific LLM provider operations [FEATURE_PARITY.md:70-97]().
*   **canary lane**: Live QA and canary testing pipeline used for verifying builds against live services [FEATURE_PARITY.md:70-97]().
*   **hermetic test process**: An isolated, deterministic execution process ensuring tests share no unintended side effects [Cargo.toml:1-10]().
*   **affected-area test plan**: CI testing strategy that dynamically selects integration test suites based on changed files in a PR [Cargo.toml:1-10]().

Sources: [FEATURE_PARITY.md:70-97](), [Cargo.toml:1-75]()

---

## Product Services, UI & Governance

*   **WebChat v2**: The browser-based React single-page application and web gateway interface (`ironclaw_webui`) [Cargo.toml:2-]().
*   **Trace Commons**: Shared diagnostic, metrics, and account services (`ironclaw_trace_commons`) [Cargo.toml:2-]().
*   **TEE attestation**: Trusted Execution Environment cryptographic attestation supporting secure enclave verification [Cargo.toml:2-]().
*   **OOBE**: Out-Of-Box Experience empty state and guided onboarding flows [README.md:40-66]().
*   **ResourceGovernor**: Kernel component enforcing CPU, memory, network, and budget quotas across sandboxed execution lanes [tests/integration/support/group.rs:87-89]().
*   **obligations**: Security and lifecycle side-effects (such as credential injection, audit recording, and network policy application) staged during capability execution [tests/integration/support/harness/mod.rs:1-10]().

Sources: [README.md:40-66](), [tests/integration/support/group.rs:87-89](), [tests/integration/support/harness/mod.rs:1-10](), [Cargo.toml:1-75]()