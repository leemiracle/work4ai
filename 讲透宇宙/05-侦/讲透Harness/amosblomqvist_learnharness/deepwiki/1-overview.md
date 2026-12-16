<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 1 Overview · fetched 2026-11-13 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [electron-builder.yml](electron-builder.yml)
- [electron/server-title-guard.cjs](electron/server-title-guard.cjs)
- [next-env.d.ts](next-env.d.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/core/index.ts](src/core/index.ts)
- [src/server/index.ts](src/server/index.ts)
- [tests/graph-context.test.ts](tests/graph-context.test.ts)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)
- [tests/server-title-guard.test.ts](tests/server-title-guard.test.ts)

</details>



LearnHarness is an AI agent harness for teaching and practice featuring a persistent, cross-session knowledge graph [README.md:1-21](). Rather than providing single-turn answers, the system builds an explicit formal plan tree during tutoring sessions, verifies understanding through structured questions, and accumulates learned propositions and reasoning chains into a global world model stored locally on disk [README.md:18-39]().

This page serves as a high-level parent overview of the repository layout, architectural subsystems, and primary concepts. For detailed technical specifications, see the child pages:
- [Architecture Principles](#1.1) — Pure core / adapters topology, inward dependencies, append-only ledgers, derived views, and the contracts layer.
- [Getting Started & Development](#1.2) — Dev scripts, `tsconfig.json`, Next.js configuration, data directory isolation (`LH_DATA_DIR`), `AGENTS.md` conventions, and CI workflows.

---

## Major Subsystems & Runtime Ownership

The architecture partitions runtime ownership across isolated systems. Each persistent store on disk has a designated owning writer-system communicating through strict protocols [docs/architecture.md:24-34]().

```mermaid
flowchart TB
    subgraph MachineRoom["HostOSAndConfig"]
        MC["electron/main.cjs"]
        CFG["src/server/stores.ts"]
    end

    subgraph Classroom["SessionEngine"]
        CH["src/server/chat-handler.ts"]
        CC["src/core/contracts.ts"]
    end

    subgraph Workbench["BackgroundLabor"]
        JB["src/server/jobs.ts"]
        SA["src/agent/subagents/"]
    end

    subgraph Library["WorldModel"]
        EX["src/agent/subagents/extraction.ts"]
        GS["src/store/graph.ts"]
    end

    subgraph Practice["ProblemSets"]
        PR["src/core/question-core.ts"]
    end

    subgraph Stage["PresentationShell"]
        UI["components/"]
        AP["app/"]
    end

    MachineRoom -->|configAndProcess| Classroom
    Classroom -->|writesChatsJson| CH
    Workbench -->|writesJobsJson| JB
    Library -->|writesGraphLedgers| GS
    Practice -->|writesPractice| PR
    Stage -->|readsViaApi| AP
```
*Diagram 1: Mapping natural language runtime subsystems to concrete code modules like `src/server/chat-handler.ts`, `src/store/graph.ts`, and `src/core/question-core.ts`.*

Sources: `docs/architecture.md:24-34`, `src/server/chat-handler.ts`, `src/server/jobs.ts`, `src/store/graph.ts`, `src/core/contracts.ts`, `src/core/question-core.ts`

---

## Repository Layout & Architectural Topology

The codebase follows a strict hexagonal architecture where domain logic resides in a pure core (`src/core`), external adapters handle effects (`src/store`, `src/server`), and two composition roots wire them together (`src/server/stores.ts`, `src/server/chat-handler.ts`) [docs/architecture.md:14-22]().

```mermaid
flowchart LR
    subgraph SHELL["ShellLayer"]
        A["app/api/"]
        C["components/session-core.ts"]
    end

    subgraph SERVER["ServerCompositionRoot"]
        S["src/server/chat-handler.ts"]
    end

    subgraph AGENT["AgentLayer"]
        AG["src/agent/teacher-agent.ts"]
    end

    subgraph CORE["CoreDomainPure"]
        CO["src/core/contracts.ts"]
    end

    subgraph STORE["StoreAdapters"]
        ST["src/store/chats.ts"]
    end

    A --> S
    A --> CO
    C --> CO
    S --> AG
    S --> CO
    S --> ST
    AG --> CO
    ST --> CO
```
*Diagram 2: Static dependency topology showing inward-only pointers toward `src/core/index.ts` and `src/server/index.ts` via concrete modules such as `src/core/contracts.ts` and `src/server/chat-handler.ts` [docs/architecture.md:40-68]().*

Sources: `docs/architecture.md:39-68`, `src/core/index.ts`, `src/server/index.ts`, `src/server/chat-handler.ts`, `src/store/chats.ts`, `src/agent/teacher-agent.ts`, `components/session-core.ts`

- **`src/core/`**: Pure domain logic, contracts, derivations, and state machines with zero I/O operations [docs/architecture.md:57-61](). Exported via `@/src/core` [src/core/index.ts:1-77]().
- **`src/agent/`**: LLM teaching loops, prober/teacher agents, subagents, prompt fragments, and the proposition extraction pipeline [docs/architecture.md:52-56]().
- **`src/server/`**: Composition roots, service seams, UI stream bridge (`src/server/pi/ui-stream.ts`), and the server barrel `@/src/server` [docs/architecture.md:48-51](), [src/server/index.ts:1-45]().
- **`src/store/`**: Filesystem adapters implementing core storage ports for chats, graph ledgers, and jobs [docs/architecture.md:63-66]().
- **`app/` & `components/`**: Next.js route handlers and UI presentation components [docs/architecture.md:44-47]().

---

## Child Pages

For comprehensive technical documentation, refer to the following child pages:
- **[Architecture Principles](#1.1)**: Deep dive into the pure core / adapters topology, inward dependency enforcement via ESLint rules, append-only ledgers, derived views, and the contracts layer [docs/architecture.md:7-78]().
- **[Getting Started & Development](#1.2)**: Development scripts, TypeScript and Next.js configurations, data directory isolation via `LH_DATA_DIR`, `AGENTS.md` conventions, and continuous integration workflows [README.md:62-71]().

Sources: `docs/architecture.md:1-102`, `README.md:1-79`, `src/core/index.ts:1-92`, `src/server/index.ts:1-58`

---

