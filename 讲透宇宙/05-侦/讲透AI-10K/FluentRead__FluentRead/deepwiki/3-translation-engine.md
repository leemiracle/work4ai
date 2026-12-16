<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 3 Translation Engine · fetched 2026-11-19 -->

# Translation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [src/core/translation/adapters/declarative.ts](src/core/translation/adapters/declarative.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/core/translation/types.ts](src/core/translation/types.ts)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)

</details>



The **Translation Engine** is the core subsystem responsible for the end-to-end lifecycle of a translation request. It manages the discovery of translatable content within the DOM via `src/core/translation` [src/core/translation/engine.ts:161-162](), coordinates session orchestration and request brokering, interfaces with machine translation and AI providers, and handles caching and error reporting.

### System Architecture

The pipeline follows a structured flow from the browser's DOM through the engine core, broker queues, and providers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOMDiscovery["DOMDiscovery"] --> TranslationCandidateCore["TranslationCandidateCore"]
    end

    subgraph "CodeEntitySpace"
        TranslationCandidateCore --> TranslationBroker["TranslationBroker"]
        TranslationBroker --> TranslationQueueSession["TranslationQueueSession"]
        TranslationQueueSession --> BackgroundService["BackgroundServiceWorker"]
    end

    subgraph "ProviderLayer"
        BackgroundService --> TranslationProviderRegistry["translationProviderRegistry"]
        TranslationProviderRegistry --> MRAIProviders["MT_AI_Providers"]
    end

    MRAIProviders --> TranslationCache["TranslationCache"]
    TranslationCache --> DomRendering["DOMRendering"]
    DomRendering --> DOMDiscovery
```
Sources: [src/core/translation/engine.ts:161-162](), [src/services/translation/queue.ts:38-39](), [src/providers/translation/registry.ts:57-62]()

---

## Core Pipeline Stages and Child Pages

This parent page provides a high-level overview of the translation engine. For granular implementation details, refer to the following child pages:

### 1. DOM Translation Core
Explores `src/core/translation` modules (`engine.ts`, `registry.ts`, `dom.ts`, `text.ts`, `layout.ts`, `serialization.ts`, `public.ts`), the adapter decision model, site adapters, and verification test harnesses.
For details, see [DOM Translation Core](#3.1).
Sources: [src/core/translation/engine.ts:161-195](), [src/core/translation/dom.ts:10-20]()

### 2. Full-Page and Hover Translation Runtime
Covers the `FullPageSession` lifecycle, visibility scheduling via `IntersectionObserver`, candidate discovery, renderer and bilingual replay, and live-text translation.
For details, see [Full-Page and Hover Translation Runtime](#3.2).
Sources: [src/features/full-page-translation/content/runtime.ts:146-152]()

### 3. Translation Transport, Broker and Queuing
Examines the translation broker, request scheduler, request snapshots, provider capabilities, prompt templates, and error taxonomy.
For details, see [Translation Transport, Broker and Queuing](#3.3).
Sources: [src/services/translation/queue.ts:38-39]()

### 4. Translation Cache
Details the Dexie/IndexedDB translation cache, cache keys, TTL/size limits, memory tiers, and cache policy bindings.
For details, see [Translation Cache](#3.4).
Sources: [src/features/full-page-translation/content/translationRequest.ts:87-89]()

### 5. Page Notices and Error Reporting
Explains how translation failures are surfaced to users through `services/translation/errors.ts`, page notices, and indicator states.
For details, see [Page Notices and Error Reporting](#3.5).
Sources: [tests/fullPageVisibilityScheduling.test.ts:93-96]()

### 6. Glossaries and Language Detection
Covers glossary models, matching, term transfer, Chinese variant conversion, and language detection utilities under `src/core/glossary` and `src/core/language`.
For details, see [Glossaries and Language Detection](#3.6).
Sources: [tests/glossary.test.ts:98-102]()

---

## Engine Entity Mapping

This table bridges high-level system concepts and code entities across the translation engine architecture.

| System Concept | Code Entity / Function | File Path |
| :--- | :--- | :--- |
| **DOM Discovery Core** | `TranslationCandidateCore` | [src/core/translation/engine.ts:161-162]() |
| **Site Adapter** | `TranslationSiteAdapter` | [src/core/translation/types.ts:33-46]() |
| **Declarative Adapter Creation** | `createDeclarativeAdapter` | [src/core/translation/adapters/declarative.ts:119-121]() |
| **Full-Page Session** | `FullPageSession` | [src/features/full-page-translation/content/runtime.ts:146-152]() |
| **Translation Queue Session** | `createTranslationQueueSession` | [src/services/translation/queue.ts:38-39]() |
| **Translation State Management** | `TranslationState` | [src/features/full-page-translation/content/state.ts:57-82]() |
| **Error Display** | `insertFailedTip` | [src/features/full-page-translation/ui/translationIndicators.ts:10-15]() |

Sources: [src/core/translation/engine.ts:161-162](), [src/core/translation/types.ts:33-46](), [src/core/translation/adapters/declarative.ts:119-121](), [src/features/full-page-translation/content/runtime.ts:146-152](), [src/services/translation/queue.ts:38-39](), [src/features/full-page-translation/content/state.ts:57-82](), [src/features/full-page-translation/ui/translationIndicators.ts:10-15]()

## Execution Sequence

The following diagram outlines the control flow from DOM node resolution through queuing and rendering.

```mermaid
sequenceDiagram
    participant BrowserDOM as "BrowserDOM"
    participant TranslationCandidateCore as "TranslationCandidateCore"
    participant FullPageSession as "FullPageSession"
    participant TranslationQueueSession as "TranslationQueueSession"
    participant Renderer as "Renderer"

    BrowserDOM->>TranslationCandidateCore: "resolveTranslationCandidate(element)"
    TranslationCandidateCore-->>FullPageSession: "TranslationCandidate"
    FullPageSession->>FullPageSession: "startFullPageTranslationProgress()"
    FullPageSession->>TranslationQueueSession: "createTranslationQueueSession()"
    TranslationQueueSession->>TranslationQueueSession: "translateTextBatch(origins)"
    TranslationQueueSession-->>FullPageSession: "translated texts"
    FullPageSession->>FullPageSession: "markTranslationComplete()"
    FullPageSession->>Renderer: "appendBilingualTranslation()"
    Renderer-->>BrowserDOM: "Rendered Translation"
```
Sources: [src/core/translation/engine.ts:161-162](), [src/features/full-page-translation/content/runtime.ts:41-44](), [src/services/translation/queue.ts:38-39](), [src/features/full-page-translation/content/renderer.ts:46-48]()

---

