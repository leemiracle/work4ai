<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Telco Triage iOS · fetched 2026-11-26 -->

# Telco Triage iOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/ARCHITECTURE.md](examples/telco-triage-ios/ARCHITECTURE.md)
- [examples/telco-triage-ios/INTEGRATION_GUIDE.md](examples/telco-triage-ios/INTEGRATION_GUIDE.md)
- [examples/telco-triage-ios/MODELS.md](examples/telco-triage-ios/MODELS.md)
- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift)
- [examples/telco-triage-ios/README.md](examples/telco-triage-ios/README.md)
- [examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift](examples/telco-triage-ios/TelcoTriage/App/TelcoTriageApp.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnit.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift](examples/telco-triage-ios/TelcoTriage/Core/RAG/RAGUnitCorpus.swift)
- [examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift](examples/telco-triage-ios/TelcoTriageTests/AnswerComposerTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/ChatViewModelIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift](examples/telco-triage-ios/TelcoTriageTests/Fixtures/TestChatHarness.swift)
- [examples/telco-triage-ios/project.yml](examples/telco-triage-ios/project.yml)

</details>



## Purpose and Scope

Telco Triage is a SwiftUI reference application demonstrating a private, on-device home internet support assistant [examples/telco-triage-ios/README.md:3-7](). It implements an **edge-first support architecture** using Liquid Foundation Models (LFMs) to handle high-volume, low-risk customer interactions entirely on-device [examples/telco-triage-ios/README.md:3-12](). 

The application showcases a "local-first" pattern where a compact **LFM2.5-350M** base model is augmented with specialized classifier heads and LoRA adapters [examples/telco-triage-ios/README.md:31-35](). This parent wiki page provides a high-level architectural overview of the Telco Triage reference app, detailing its separation of model-driven understanding from deterministic Swift policy control, local retrieval, tool execution, and pipeline tracing.

For detailed technical dives into each subsystem, refer to the child pages:
- **Understanding and Dialogue State**: See [Understanding and Dialogue State](#6.3.2.1) for classifier heads, turn-relation strategy, and blackboard state management.
- **Retrieval, Policy, and Answer Composition**: See [Retrieval, Policy, and Answer Composition](#6.3.2.2) for BM25 hierarchy retrieval, policy routing lanes, and the deterministic answer composer.
- **Chat UI, Tools, and Branding**: See [Chat UI, Tools, and Branding](#6.3.2.3) for SwiftUI chat views, tool registry, customer context, and voice integration.
- **Model Bundles, Testing, and Distribution**: See [Model Bundles, Testing, and Distribution](#6.3.2.4) for model artifacts, bootstrap scripts, and XCTest suites.

Sources: [examples/telco-triage-ios/README.md:1-20](), [examples/telco-triage-ios/ARCHITECTURE.md:1-13]()

---

## High-Level Runtime Flow

The core design principle of Telco Triage is separating model output from product control flow [examples/telco-triage-ios/ARCHITECTURE.md:84-86](). The model acts as an understanding engine that classifies intent, relation, and safety signals, while deterministic Swift code owns state, retrieval, routing policy, and answer rendering [examples/telco-triage-ios/MODELS.md:8-12]().

**Natural Language Space to Code Entity Pipeline**
```mermaid
flowchart TD
    A["Natural Language User Turn"] --> B["TelcoSupportSession<br/>examples/telco-triage-ios/Core/Orchestration/TelcoSupportSession.swift"]
    B --> C["TelcoTurnRelationV4Strategy<br/>examples/telco-triage-ios/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift"]
    C --> D["TelcoSharedUnderstandingClassifying<br/>examples/telco-triage-ios/Core/Intelligence/TelcoSharedUnderstanding.swift"]
    D --> E["TelcoDialogueBlackboard<br/>examples/telco-triage-ios/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift"]
    E --> F["BM25HierarchyRetriever<br/>examples/telco-triage-ios/Core/Retrieval/BM25HierarchyRetriever.swift"]
    F --> G["TelcoPolicyEngine<br/>examples/telco-triage-ios/Core/Intelligence/TelcoPolicyEngine.swift"]
    G --> H["DeterministicAnswerComposer<br/>examples/telco-triage-ios/Core/Composer/AnswerComposer.swift"]
    H --> I["Host UI & Session State"]
```
Sources: [examples/telco-triage-ios/README.md:28-42](), [examples/telco-triage-ios/ARCHITECTURE.md:39-53]()

---

## Model Stack and Architecture

The runtime executes on a single local base model (`lfm25-350m-base-Q4_K_M.gguf`) loaded into a shared `LlamaBackend` actor [examples/telco-triage-ios/README.md:75](), [examples/telco-triage-ios/ARCHITECTURE.md:111-131](). Adapters and classifier head projections are applied dynamically without reloading the backbone.

**Model Artifact to Code Entity Mapping**
```mermaid
classDiagram
    class LlamaBackend {
        +setAdapter(path, scale)
        +embeddings(prompt)
    }
    class ClassifierHead {
        +classify(hiddenState)
        +id2label: [Int: String]
    }
    class RAGUnitCorpus {
        +loadFromBundle()
        +unit(pageID)
    }
    class DeterministicAnswerComposer {
        +compose(query, route, evidence)
    }
    LlamaBackend --> ClassifierHead : "feeds hidden state via Accelerate"
    RAGUnitCorpus --> DeterministicAnswerComposer : "supplies canonical RAGUnit"
```
Sources: [examples/telco-triage-ios/MODELS.md:30-45](), [Packages/LFMEngine/Sources/LFMEngine/OnDevice/ClassifierHead.swift:14-116]()

### Runtime Model Inventory
| Artifact | Role / Purpose |
| :--- | :--- |
| `lfm25-350m-base-Q4_K_M.gguf` | Resident base LFM2.5-350M model [examples/telco-triage-ios/README.md:75]() |
| `telco-shared-clf-v1.gguf` | Shared support understanding adapter for multi-head classification [examples/telco-triage-ios/README.md:76]() |
| `telco-turn-relation-v4.gguf` | Stateful relation adapter for multi-turn follow-ups and repair turns [examples/telco-triage-ios/README.md:77]() |
| `telco-*_classifier_*` | Nine classifier head projections (intent, lane, tool, PII, etc.) [examples/telco-triage-ios/README.md:78-80]() |
| `rag-units-v1.json` | Canonical support corpus for local BM25 RAG [examples/telco-triage-ios/README.md:72]() |

Sources: [examples/telco-triage-ios/README.md:70-84](), [examples/telco-triage-ios/MODELS.md:30-45]()

---

## Subsystem Overview & Child Page Links

Telco Triage is organized into four main architectural domains. For full implementation details, code paths, and test coverages, see the respective child pages:

1. **Understanding and Dialogue State (`6.3.2.1`)**
   - Documents the shared understanding classifier heads, turn-relation v4 strategy, state operation resolvers, and the blackboard state machine. For details, see [Understanding and Dialogue State](#6.3.2.1).
2. **Retrieval, Policy, and Answer Composition (`6.3.2.2`)**
   - Covers the `RAGUnit` schema, `BM25HierarchyRetriever` parity guarantees, policy routing lanes, and the `DeterministicAnswerComposer`. For details, see [Retrieval, Policy, and Answer Composition](#6.3.2.2).
3. **Chat UI, Tools, and Branding (`6.3.2.3`)**
   - Details the SwiftUI chat architecture (`ChatView`, `ChatViewModel`), device tool registry, voice transcription coordinators, and brand themes. For details, see [Chat UI, Tools, and Branding](#6.3.2.3).
4. **Model Bundles, Testing, and Distribution (`6.3.2.4`)**
   - Covers model artifact packaging, `bootstrap-models.sh`, `model_manifest.json`, and the comprehensive XCTest suite (`TelcoTriageTests`). For details, see [Model Bundles, Testing, and Distribution](#6.3.2.4).

Sources: [examples/telco-triage-ios/INTEGRATION_GUIDE.md:31-70](), [examples/telco-triage-ios/ARCHITECTURE.md:68-83]()

---

