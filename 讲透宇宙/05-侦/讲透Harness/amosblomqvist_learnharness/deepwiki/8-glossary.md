<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/chain-table.tsx](components/chain-table.tsx)
- [components/top-bar.tsx](components/top-bar.tsx)
- [docs/architecture.md](docs/architecture.md)
- [src/core/contracts/jobs.ts](src/core/contracts/jobs.ts)
- [src/core/index.ts](src/core/index.ts)
- [src/server/chat-handler.ts](src/server/chat-handler.ts)
- [src/server/index.ts](src/server/index.ts)
- [src/server/jobs.ts](src/server/jobs.ts)
- [tests/chat-flow.test.ts](tests/chat-flow.test.ts)
- [tests/jobs.test.ts](tests/jobs.test.ts)
- [tests/malformed-question-recovery.test.ts](tests/malformed-question-recovery.test.ts)
- [tests/render-chain-table.test.tsx](tests/render-chain-table.test.tsx)

</details>



## Purpose and Scope

This page defines the specialized codebase jargon, architectural concepts, and domain terminology used throughout LearnHarness. Each entry documents the technical definition, underlying implementation details, data flow roles, and exact file pointers across the core domain (`src/core`), agent runtime (`src/agent`), server layer (`src/server`), and client shell (`components/` and `app/`).

---

## Terminology Reference

### BYOK (Bring Your Own Key)
The model configuration and authentication pattern where users supply their own provider API keys (OpenAI, Anthropic, Google, DeepSeek, OpenRouter) via the settings interface rather than routing through a proprietary hosted subscription.
- **Implementation & Seams:** Key storage and presence checks are handled in `src/server/keys.ts` and `src/server/stores.ts`. When a model request or job spawn encounters missing credentials, the system throws a standardized refusal envelope intercepted by UI components like `components/chat.tsx` [components/chat.tsx:1-120]() and rendered via `tests/render-cards.test.tsx` [tests/render-cards.test.tsx:81-114]().

### Chains-Primary
The topological and data-model decision establishing that reasoning chains (premises leading to conclusions via argument nodes) are the sole authoritative structural units of the world model, replacing older typed-edge and flat-event models.
- **Implementation & Seams:** Defined in `src/core/contracts/graph.ts` and realized in the derived view transformation (`src/core/graph.ts`). Rendered by graph canvas components where plain directed single-shaft arrows connect propositions through implication nodes [docs/architecture.md:40-45]().

### Compaction Gate
The runtime mechanism that halts active turn progression and blocks answer submissions while transcript compaction is actively running on a chat session, preventing race conditions between state mutation and ledger compression.
- **Implementation & Seams:** Triggered via `src/server/compaction.ts` and checked in UI components like `components/question-dock.tsx`, preventing answer `POST` requests until the compaction phase settles.

### Dock Overlay
The persistent container at the bottom of the chat interface that morphs dynamically between the ordinary chat composer, active teaching questions (`quiz`, `probe`, `ask_user_question`, `explain`), and prompt action bars.
- **Implementation & Sizing:** Managed structurally in session and chat components, owning height transitions, dictation claims, and collapse states [docs/architecture.md:50-57]().

### Fold Machine
The scroll-driven state machine controlling the collapsing and expanding behavior of the session dock and planning interface based on pixel distance thresholds from the bottom of the scroll container.
- **Implementation & Seams:** Configured via distance thresholds in session core components, allowing trackpad drift without triggering unintended structural collapses [docs/architecture.md:50-57]().

### Imp Node (Implication Node)
An intermediate reasoning junction node (`arg_...`) representing an argument inference step in a dependency chain. It acts as the convergent point for co-premises and the source point for conclusions.
- **Implementation & Seams:** Minted via `newGraphChainId` in `src/core/graph.ts`. On the canvas renderer, imp nodes are pure geometry—rendered invisibly without discs or labels and excluded from hit-testing.

### Ladder
The array of discrete calibration steps, mapping normalized slider positions or zoom ratios to physical rendering parameters (such as node sizes, edge widths, arrowhead lengths, label scales, and region blur).
- **Implementation & Seams:** Defined and mapped using pure helper functions (`fromLadderPosition`, `snapToLadder`, `toLadderPosition`) in `src/core/render-settings.ts` and consumed by settings controls in `components/graph-view.tsx` [src/core/index.ts:18-26]().

### Marginalia
The peripheral display band positioned in the right flank of the dock view that renders live execution traces, plan trees, or structural dependencies (`PlanMarginalia`).
- **Implementation & Seams:** Implemented in planning components and integrated into the chat session shell, adjusting its visibility continuously based on container width [docs/architecture.md:50-57]().

### Wake Pipeline
The asynchronous background server system responsible for delivering background job results (such as researcher briefs, visual maker assets, or demo builds) back into active chat sessions as native steer events.
- **Implementation & Seams:** Implemented in `src/server/jobs.ts` and orchestrated through composition roots in `src/server/chat-handler.ts` [src/server/chat-handler.ts:138-142](), handling re-spawns, status polling, and error recovery.

### Zero-Keys
The initial onboarding state where a newly installed or fresh instance contains no provider API keys, triggering dedicated setup calls-to-action across the client UI shell.
- **Implementation & Seams:** Handled by state hooks and verified via render tests in test suites, guiding users to configure settings before dispatching agent turns [README.md:54-56]().

Sources: `docs/architecture.md`, `src/server/chat-handler.ts`, `src/server/jobs.ts`, `src/core/index.ts`, `README.md`

---

## Jargon to Code Entity Mapping

The following diagram bridges natural language product concepts to their concrete implementation classes, files, and module paths across the codebase.

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        BYOK["BYOK / Model Refusal"]
        Wake["Wake Pipeline"]
        ImpNode["Imp Node"]
        Compaction["Compaction Gate"]
    end

    subgraph CodeSpace["Code Entity Space"]
        KeyStore["src/server/keys.ts · providerKeyPresent()"]
        JobRunner["src/server/jobs.ts · deliverJobResult()"]
        CanvasRenderer["src/core/graph.ts · newGraphChainId()"]
        CompactionEngine["src/server/compaction.ts · ensureCompacted()"]
    end

    BYOK --> KeyStore
    Wake --> JobRunner
    ImpNode --> CanvasRenderer
    Compaction --> CompactionEngine
```

Sources: `src/server/keys.ts`, `src/server/jobs.ts`, `src/core/graph.ts`, `src/server/compaction.ts`

---

## Asynchronous Protocol & Compaction Control Flow

The following diagram details the control flow when a background job completes or a user interaction triggers the compaction gate within the server turn runner.

```mermaid
sequenceDiagram
    participant Client as Client UI / Dock
    participant Handler as chat-handler.ts
    participant Compaction as compaction.ts
    participant Jobs as jobs.ts

    Client->>Handler: POST /api/chat (input event)
    Handler->>Compaction: ensureCompacted(chatId)
    alt Compaction Active
        Compaction-->>Handler: Compaction running (Gate Locked)
        Handler-->>Client: 409 / Refusal payload
    else Compaction Inactive
        Compaction-->>Handler: Ready
        Handler->>Jobs: handleChatInput() / deliverJobResult()
        Jobs-->>Client: Stream SSE Turn / Steer Event
    end
```

Sources: `src/server/chat-handler.ts`, `src/server/compaction.ts`, `src/server/jobs.ts`