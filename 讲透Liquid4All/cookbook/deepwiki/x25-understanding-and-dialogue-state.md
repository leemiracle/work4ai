<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Understanding and Dialogue State · fetched 2026-11-26 -->

# Understanding and Dialogue State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/LlamaBackend+Embeddings.swift](examples/telco-triage-ios/Packages/LFMEngine/Sources/LFMEngine/OnDevice/LlamaBackend+Embeddings.swift)
- [examples/telco-triage-ios/Packages/LFMEngine/Tests/LFMEngineTests/EmbeddingPoolingTests.swift](examples/telco-triage-ios/Packages/LFMEngine/Tests/LFMEngineTests/EmbeddingPoolingTests.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift](examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/ClassifierBackedInference.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/ClassifierBackedInference.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/LFMKBEmbeddingIndex.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/LFMKBEmbeddingIndex.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/StageBGenerator.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/StageBGenerator.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoChatDispatcher.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoPolicyEngine.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoStageAClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoStageAClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/QueryUnderstandingClassifier.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/QueryUnderstandingClassifier.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift](examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift)
- [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift](examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessageRow.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatMessageRow.swift)
- [examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift](examples/telco-triage-ios/TelcoTriage/Features/Chat/ChatViewModel.swift)

</details>



## Purpose and Scope

This document details the understanding and dialogue state architecture of the Telco Triage reference application (`examples/telco-triage-ios/`). This sub-system is responsible for on-device natural language classification, multi-turn conversational tracking, explicit state-operation resolution, dialogue blackboard reduction, and deterministic fallback heuristics. 

The architecture rejects free-form conversational generation in favor of a hybrid approach: an on-device LFM2.5-350M backbone extracts semantic intent vectors via lightweight linear classifier heads, while pure Swift policy engines, reducers, and deterministic composers control execution paths, tool gating, and response formatting.

---

## 1. On-Device Inference Layer (`LFMEngine`, `ClassifierHead`, & `LlamaAdapterBackend`)

The foundation of the understanding pipeline is the on-device inference layer provided by `LFMEngine` and wrapped by `LlamaAdapterBackend` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-21](). 

### Architecture and Base Model Selection

* **Base Model**: The system loads `lfm25-350m-base-Q4_K_M` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:83](). **Critical constraint**: LoRA adapters and linear classifier heads are trained exclusively against the *Base* model, not DPO or Instruct variants. Applying adapters to DPO weights causes semantic drift and severe output degradation.
* **Embedding Pooling**: Because LFM2.5 architectures utilize convolutional final layers where last-token pooling captures only a small window (~3 tokens), the classifier pipeline relies on mean-pooled token embeddings (`meanPooledEmbeddingWithAdapter`) across all token hidden states [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:132-140]().

### `LlamaAdapterBackend` Class

`LlamaAdapterBackend` conforms to `AdapterInferenceBackend` and routes text generation and adapter application through a shared `LlamaBackend` instance [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-21](). It handles prompt translation to chat messages and ensures adapters are detached or switched cleanly via `generateWithAdapter(messages:adapterPath:maxTokens:temperature:stopSequences:clearCache:outputMode:)` [examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:33-45]().

```mermaid
graph TD
    subcall1["User Query / Chat History"] --> adapterBackend["LlamaAdapterBackend.generate"]
    adapterBackend --> llamaBackend["LShared LlamaBackend"]
    llamaBackend --> model["lfm25-350m-base-Q4_K_M GGUF"]
    model --> output["Generated Text / Hidden States"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-46"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Model/LlamaAdapterBackend.swift:16-65`

---

## 2. Shared Understanding Classifier Heads (`TelcoSharedUnderstandingClassifier` & ADR-026)

Per ADR-026, the application implements a unified understanding pass: a single forward pass through the shared `telco-shared-clf-v1` LoRA adapter projects across **nine primary linear classifier heads** (plus an optional tenth off-domain head from ADR-032) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:28-51]().

### The Nine Classifier Heads

`TelcoSharedUnderstandingClassifier` manages and executes the following heads in parallel following the backbone forward pass:

1. **`supportIntentHead`**: Classifies user goal intent (e.g., info retrieval, troubleshooting, agent handoff) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:37]().
2. **`issueComplexityHead`**: Assesses whether the issue requires local RAG, human support, or backend state [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:38]().
3. **`routingLaneHead`**: Determines the overarching routing lane (local triage, cloud assist, escalation) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:39]().
4. **`cloudRequirementsHead`**: Multi-label head indicating dependencies on live cloud systems [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:40]().
5. **`requiredToolHead`**: Identifies whether a device tool or cloud tool is necessary [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:41]().
6. **`escalationRiskHead`**: Detects churn risk, complaints, or urgent sentiment [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:42]().
7. **`piiRiskHead`**: Screens for sensitive payment or identity data (`containsPaymentIdentityData`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:43]().
8. **`transcriptQualityHead`**: Evaluates ASR uncertainty and partial input quality [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:44]().
9. **`slotCompletenessHead`**: Multi-label head tracking missing parameter slots (device, location, time, accountRef) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:45]().
10. **`topicScopeHead`** (Additive ADR-032 Pilot): Optional off-domain topic scope gate operating at a high-precision threshold of `0.97` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:46-47](), [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:22]().

```mermaid
graph TD
    Query["User Query"] --> Embed["LlamaBackend.meanPooledEmbeddingWithAdapter"]
    Embed --> SharedLoRA["telco-shared-clf-v1 LoRA Embedding Vector"]
    
    SharedLoRA --> H1["supportIntentHead"]
    SharedLoRA --> H2["issueComplexityHead"]
    SharedLoRA --> H3["routingLaneHead"]
    SharedLoRA --> H4["cloudRequirementsHead"]
    SharedLoRA --> H5["requiredToolHead"]
    SharedLoRA --> H6["escalationRiskHead"]
    SharedLoRA --> H7["piiRiskHead"]
    SharedLoRA --> H8["transcriptQualityHead"]
    SharedLoRA --> H9["slotCompletenessHead"]
    SharedLoRA --> H10["topicScopeHead (ADR-032)"]

    H1 --> Vector["TelcoSharedUnderstanding Vector"]
    H2 --> Vector
    H3 --> Vector
    H4 --> Vector
    H5 --> Vector
    H6 --> Vector
    H7 --> Vector
    H8 --> Vector
    H9 --> Vector
    H10 --> Vector

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:34-126", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-45"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:28-126`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstanding.swift:32-45`

---

## 3. Turn-Relation Strategy (`TelcoTurnRelationV4Strategy` & ADR-028)

While single-input heads categorize the current turn in isolation, conversations require tracking the *relationship between turns*. ADR-028 establishes the `TelcoTurnRelationV4Strategy` for 12-way turn classification using `telco-turn-relation-v4.gguf` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:24-47]().

### Prompt Construction and Classification Pipeline

The strategy constructs a structured prompt combining current user input, prior conversational state, and metadata before executing mean-pooling and classification [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:96-111]():

```swift
    static func classifierText(
        currentUserQuery: String,
        priorUserText: String?,
        priorAssistantText: String?,
        runtimeState: RelationalRuntimeState
    ) -> String {
        [
            "[CURRENT_USER]: \(currentUserQuery)",
            "[PRIOR_USER]: \(Self.valueOrNone(Self.summarize(priorUserText)))",
            "[PRIOR_ASSISTANT_SUMMARY]: \(Self.valueOrNone(priorAssistantText))",
            "[PRIOR_ROUTE]: \(Self.valueOrNone(runtimeState.priorRoute))",
            "[PRIOR_PAGE_ID]: \(Self.valueOrNone(runtimeState.priorPageID))",
            "[PRIOR_LINK_ID]: \(Self.valueOrNone(runtimeState.priorLinkID))",
            "[PENDING_TOOL]: \(Self.valueOrNone(runtimeState.pendingTool))",
            "[PENDING_CONFIRMATION]: \(runtimeState.pendingConfirmation ? "true" : "false")",
            "[PENDING_CLARIFICATION]: \(Self.valueOrNone(runtimeState.pendingClarification))",
            "[FRUSTRATION_COUNT]: \(runtimeState.frustrationCount)",
        ].joined(separator: "\n")
    }
```

The resulting `TelcoTurnRelation` enumeration includes categories such as `.independentNewTask`, `.continuationSameTask`, `.stepFocus`, `.clarificationAnswer`, `.confirmationYes`, `.confirmationNo`, `.repairCannotFind`, `.repairFailed`, and `.topicSwitch` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:3-16]().

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:24-166`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/RelationalHeads.swift:1-86`

---

## 4. Explicit Dialogue State Operations (`TelcoStateOperation` & ADR-029 §7)

Inspired by State-Tracking for Conversational Search (SOM-DST), ADR-029 decouples *what the user is asking* from *what should happen to the dialogue state*. 

### `TelcoStateOperation` Enum

`TelcoStateOperation` explicitly defines state modifications per turn prior to retrieval and policy execution [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:3-74]():

| State Operation | Description |
| :--- | :--- |
| `.carryoverActiveTask` | Continues active task; prior page and link remain the working set. |
| `.reuseActiveEvidence` | Reuses previously surfaced evidence (ambiguous continuation/repair) instead of re-retrieving. |
| `.retrieveWithPriorBias` | Retrieves fresh evidence, biasing ranking toward the prior page/link (step focus). |
| `.retrieveFresh` | Retrieves fresh evidence, ignoring stale context. |
| `.clearContextTopicSwitch` | User explicitly pivoted ("actually, instead..."); drops active page/link/tool. |
| `.clarificationAnswer` | Resolves pending slot and continues task. |
| `.repairCannotFind` / `.repairFailed` | Handles missing UI elements or failed instructions by reusing active task context. |
| `.confirmationYes` / `.confirmationNo` | Manages pending tool confirmations. |
| `.unsupportedBackendOrOutOfScope` | Prevents local RAG for unsupported external actions (billing/account/orders). |

### Retrieval Strategy Projection

The operation maps directly to a `TelcoRetrievalStrategy` which dictates database behavior [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:76-92]():
* `.none`: No retrieval consulted (escalation/clarification).
* `.fresh`: Fresh retrieval without context.
* `.priorBias`: Fresh retrieval biased toward prior page/link.
* `.reusePrior`: Bypasses retrieval, reusing active task prior evidence.

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoStateOperation.swift:1-127`

---

## 5. Dialogue Blackboard and Reducer (`TelcoDialogueBlackboard` & `TelcoDialogueBlackboardReducer`)

Conversation memory and control state are consolidated within `TelcoDialogueBlackboard` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-122]().

### Blackboard Structure and Immutable Reducer

The blackboard tracks active task identifiers, prior page/link IDs, pending tool confirmations, frustration counts, and a complete `auditTrail` of `TelcoBlackboardEvent` records [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-122](). 

State transitions are governed by `TelcoDialogueBlackboardReducer.reduce(_:userTurn:observedRelation:understanding:...)`, a pure functional reducer that accepts the current blackboard state alongside incoming model outcomes and outputs an updated immutable state instance [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185]().

```mermaid
graph TD
    BB["TelcoDialogueBlackboard (Turn n)"] --> Reducer["TelcoDialogueBlackboardReducer.reduce"]
    Input["User Turn + TurnRelation + Understanding"] --> Reducer
    Reducer --> NewBB["TelcoDialogueBlackboard (Turn n+1)"]
    NewBB --> RetrievalCtx["RetrievalContext (priorPageID, priorLinkID)"]
    NewBB --> Audit["Audit Trail (TelcoBlackboardEvent)"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:104-185"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:1-186`

---

## 6. Multi-Turn Heuristics (`MultiTurnHeuristics.swift`)

To guarantee deterministic behavior and protect against model hallucination on boundary turns, the dispatcher incorporates a suite of pure-function heuristics (`MultiTurnHeuristics.swift`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:1-30]():

* **`isAffirmative(_:)`**: Detects bare affirmative forms (`"yes"`, `"ok"`, `"do it"`), ignoring phrases with embedded directives [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:36-43]().
* **`isDidntWork(_:)`**: Identifies failure report patterns to increment frustration counts and trigger agent escalation [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:47-55]().
* **`hasTopicSwitchPrefix(_:)`**: Detects prefix cues like `"actually"`, `"instead"`, or `"never mind"` [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:60-65]().
* **`isShortFollowup(_:maxContentTokens:)`**: Recognizes sparse queries (bare wh-words, anaphoric pronouns, or slot-accrual prepositional phrases) requiring prior context [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:82-100]().
* **`isCannotFindRepairFollowup(_:)`**: Matches phrases indicating inability to locate on-screen guidance (`"can't find"`, `"don't see"`) [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:105-121]().
* **`isFieldLookupQuestion(_:)`**: Identifies explicit requests for local property data (e.g., Wi-Fi SSID, network name, password) which must bypass step-focus reduction [examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:127-147]().

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/MultiTurnHeuristics.swift:1-147`

---

## End-to-End Dialogue State & Understanding Flow

The following diagram bridges natural language input to code entity execution across the understanding and state stack:

```mermaid
graph TD
    NL["Natural Language Query"] --> Heuristics["MultiTurnHeuristics.isShortFollowup / isAffirmative"]
    NL --> Understanding["TelcoSharedUnderstandingClassifier.classify"]
    NL --> Relation["TelcoTurnRelationV4Strategy.classifyFromText"]

    Understanding --> StateOp["TelcoStateOperationResolver.resolve"]
    Relation --> StateOp
    Heuristics --> StateOp

    StateOp --> Reducer["TelcoDialogueBlackboardReducer.reduce"]
    Reducer --> Retrieval["BM25HierarchyRetriever + RetrievalContext"]
    Retrieval --> Policy["TelcoPolicyEngine.deriveRoute"]
    Policy --> Composer["DeterministicAnswerComposer.compose"]

    Sources: "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:128-143", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:85-114", "examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185", "examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift:48-55"
```

Sources: `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/TelcoSharedUnderstandingClassifier.swift:128-143`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoTurnRelationV4Strategy.swift:85-114`, `examples/telco-triage-ios/TelcoTriage/Core/Intelligence/Understanding/TelcoDialogueBlackboard.swift:174-185`, `examples/telco-triage-ios/TelcoTriage/Core/Composer/AnswerComposer.swift:41-55`

---

