<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 15 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [crates/AGENTS.md](crates/AGENTS.md)
- [crates/README.md](crates/README.md)

</details>



This page serves as a high-level guide for developers contributing to IronClaw. It outlines the core technology stack, workspace taxonomy, development and testing workflows, architectural patterns, and extension development. For deep technical details, refer to the child pages linked throughout this guide.

---

## Technology Stack and Workspace Layout

IronClaw is built on a modern Rust ecosystem (Edition 2024) utilizing async/await concurrency with `tokio`, web services via `axum`, WASM sandboxing via `wasmtime`, and LLM orchestration via `rig`. The repository is organized as a single Cargo workspace containing ten family directories under `crates/` [crates/README.md:1-4]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserRequest["User Request or CLI Command"] --> BinaryEntry["Binary Entry ironclaw_cli"]
    end
    
    subgraph "CodeEntitySpace"
        BinaryEntry --> CompositionRoot["crates/app/ironclaw_composition"]
        CompositionRoot --> KernelPerimeter["crates/kernel/ironclaw_turns"]
        KernelPerimeter --> RuntimeLanes["crates/lanes/ironclaw_wasm"]
        RuntimeLanes --> SubstrateStorage["crates/substrates/ironclaw_filesystem"]
    end
```
Sources: [crates/README.md:1-6](), [Cargo.toml:20-31]()

For full details on crate taxonomy, workspace layout, key dependencies, and supply-chain policies, see [Dependencies, Workspace Layout, and Tech Stack](#15.1).

---

## Building and Testing

Development workflows rely on standard Cargo tooling, nextest for fast test execution, and integration harnesses [crates/README.md:107-120](). The CI pipeline enforces strict quality gates via automated scripts like `reborn_pr_test_plan.py`.

For comprehensive instructions on the test pyramid, integration harnesses, Python E2E suites, and CI quality gates, see [Building and Testing](#15.2).

---

## Architecture Patterns and Agent Rules

The repository follows strict design discipline enforced by architecture tests and automated boundary checks. Core logic uses trait-based abstractions, strong typing via enums and newtypes, and prompt templates loaded from markdown files.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentPrompt["Agent Reasoning Prompt"] --> AgentLoop["Agent Loop Execution"]
    end

    subgraph "CodeEntitySpace"
        AgentLoop --> AgentLoopExecutor["ironclaw_agent_loop: AgentLoopExecutor"]
        AgentLoopExecutor --> CapabilityHost["ironclaw_capabilities: CapabilityHost"]
        CapabilityHost --> HostRuntime["ironclaw_host_api: HostRuntime"]
    end
```
Sources: [crates/AGENTS.md:38-41](), [CLAUDE.md:10-19]()

For details on design patterns, repo discipline, and boundary tests, see [Architecture Patterns and Agent Rules](#15.3).

---

## Creating WASM Extensions

IronClaw supports self-expanding capabilities through WASM-based extensions isolated via the Wasmtime component model [Cargo.toml:27-27]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MessagingPlatform["Messaging Platform Integration"] --> WASMChannel["WASM Channel Extension"]
        ExternalService["External Service Integration"] --> WASMTool["WASM Tool Extension"]
    end

    subgraph "CodeEntitySpace"
        WASMChannel --> ironclaw_wasm["crates/lanes/ironclaw_wasm"]
        WASMTool --> ironclaw_wasm["crates/lanes/ironclaw_wasm"]
        ironclaw_wasm --> ironclaw_capabilities["crates/kernel/ironclaw_capabilities"]
    end
```
Sources: [crates/README.md:58-60](), [Cargo.toml:27-27]()

For detailed guides on WIT interfaces, cargo-component workflows, and capability manifests, see [Creating WASM Extensions](#15.4).

---

## Live Canary and QA Testing

Live QA testing validates system integration against real providers and sandboxed environments using automated evaluation scripts and ChatOps workflows.

For instructions on executing live canary lanes, artifact scrubbing, and case matrix tiers, see [Live Canary and QA Testing](#15.5).

---

## Documentation Site and Codebase Memory

Project documentation is maintained using a Mintlify site under `docs/` alongside generated openwiki references and knowledge graph tooling (`codebase-memory`) to index crate interactions.

For details on documentation maintenance, doc-truth contract tests, and graph refresh workflows, see [Documentation Site and Codebase Memory](#15.6).

---

