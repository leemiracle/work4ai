<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Model Bundles, Testing, and Distribution · fetched 2026-11-26 -->

# Model Bundles, Testing, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telco-triage-ios/TelcoTriage/Resources/telco-support-intent_classifier_weights.bin](examples/telco-triage-ios/TelcoTriage/Resources/telco-support-intent_classifier_weights.bin)
- [examples/telco-triage-ios/TelcoTriageTests/Fixtures/phone_flow_validation_v1.json](examples/telco-triage-ios/TelcoTriageTests/Fixtures/phone_flow_validation_v1.json)
- [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift](examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift](examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift](examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift)
- [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift](examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift)
- [examples/telco-triage-ios/bootstrap-models.sh](examples/telco-triage-ios/bootstrap-models.sh)
- [examples/telco-triage-ios/hf/README.md](examples/telco-triage-ios/hf/README.md)
- [examples/telco-triage-ios/hf/model_manifest.json](examples/telco-triage-ios/hf/model_manifest.json)
- [examples/telco-triage-ios/hf/prepare-hf-bundle.sh](examples/telco-triage-ios/hf/prepare-hf-bundle.sh)
- [examples/telco-triage-ios/hf/upload-hf-bundle.sh](examples/telco-triage-ios/hf/upload-hf-bundle.sh)

</details>



## Purpose and Scope
This document details the model bundles, resource artifact packaging, deployment scripts, Hugging Face staging pipelines, and XCTest validation suites for the **Telco Triage iOS** reference application (`examples/telco-triage-ios/`) [examples/telco-triage-ios/hf/README.md:17-20](). It covers how classifier projections are stored, how models and resources are synchronized via `bootstrap-models.sh` [examples/telco-triage-ios/bootstrap-models.sh:1-138](), the Hugging Face packaging pipeline (`prepare-hf-bundle.sh` and `upload-hf-bundle.sh`), the machine-readable contract (`model_manifest.json`), and the comprehensive XCTest regression and policy test suites.

Sources: `examples/telco-triage-ios/hf/README.md`, `examples/telco-triage-ios/bootstrap-models.sh`

---

## 1. Classifier Artifacts and Resource Layout
The Telco Triage app relies on a set of on-device classifier projection triplets for support intent, routing lane, required tool, cloud requirements, issue complexity, escalation risk, PII risk, transcript quality, slot completeness [examples/telco-triage-ios/hf/README.md:52-55](), and turn relation [examples/telco-triage-ios/hf/README.md:54-55](). Each classifier head is stored as three distinct files:
- `{head}_classifier_weights.bin` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()
- `{head}_classifier_bias.bin` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()
- `{head}_classifier_meta.json` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:78-87]()

These binary files store the linear classification weights mapped on top of the base LFM embeddings or adapter GGUF states (`lfm25-350m-base-Q4_K_M.gguf`, `telco-shared-clf-v1.gguf`, `telco-turn-relation-v4.gguf`, `telco-dialogue-repair-v4.gguf`, `telco-tool-selector-v3.gguf`) [examples/telco-triage-ios/hf/README.md:51-60]().

| Artifact Type | Filename Pattern | Runtime Role |
| --- | --- | --- |
| Base GGUF | `lfm25-350m-base-Q4_K_M.gguf` | On-device generative base model [examples/telco-triage-ios/hf/README.md:51]() |
| Adapter GGUF | `telco-shared-clf-v1.gguf`, `telco-turn-relation-v4.gguf`, etc. | Task-specific adapter states [examples/telco-triage-ios/hf/README.md:52-60]() |
| Classifier Triplet | `telco-*_classifier_{weights.bin,bias.bin,meta.json}` | Linear projection weights and metadata for intent & routing heads [examples/telco-triage-ios/hf/README.md:53]() |
| Corpus & Schema | `rag-units-v1.json`, `telco_shared_clf_schema.json` | Canonical RAG units and classifier label schemas [examples/telco-triage-ios/hf/README.md:60-62]() |

Sources: `examples/telco-triage-ios/hf/README.md`, `examples/telco-triage-ios/hf/prepare-hf-bundle.sh`

---

## 2. Model Bootstrapping (`bootstrap-models.sh`)
Because large GGUF model files are gitignored, local builds require a bootstrapping step to populate `TelcoTriage/Resources/Models/` and `TelcoTriage/Resources/` from a local model directory [examples/telco-triage-ios/bootstrap-models.sh:12-21]().

The script `examples/telco-triage-ios/bootstrap-models.sh` performs the following operations:
1. Validates the existence of the source directory (`TELCO_MODELS_DIR`, defaulting to `./models/telco`) [examples/telco-triage-ios/bootstrap-models.sh:18-62]().
2. Copies required base and adapter GGUFs into `TelcoTriage/Resources/Models/` [examples/telco-triage-ios/bootstrap-models.sh:112-114]().
3. Copies required JSON schemas and RAG corpuses into `TelcoTriage/Resources/` [examples/telco-triage-ios/bootstrap-models.sh:116-118]().
4. Iterates through all mandatory classifier heads (`TELCO_HEADS` and `TURN_RELATION_HEADS`), copying their `weights.bin`, `bias.bin`, and `meta.json` triplets [examples/telco-triage-ios/bootstrap-models.sh:120-126]().
5. Gracefully copies optional heads (such as `telco-topic-scope`) when present [examples/telco-triage-ios/bootstrap-models.sh:128-130]().

```mermaid
graph TD
    SourceDir["SRC: models/telco"] -->|bootstrap-models.sh| CheckDir["Check Directory Exists"]
    CheckDir -->|Copy GGUFs| ModFolder["TelcoTriage/Resources/Models"]
    CheckDir -->|Copy Triplets & JSON| ResFolder["TelcoTriage/Resources"]
    ModFolder --> Xcode["Xcode Build Pipeline"]
    ResFolder --> Xcode
```
*Figure 1: Model Bootstrapping Data Flow*
Sources: `examples/telco-triage-ios/bootstrap-models.sh`

---

## 3. Hugging Face Bundle Pipeline and Manifest
The distribution pipeline for Telco Triage consists of a staging script (`prepare-hf-bundle.sh`), an upload script (`upload-hf-bundle.sh`), and a machine-readable specification (`model_manifest.json`) [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:1-130](), [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73](), [examples/telco-triage-ios/hf/model_manifest.json:1-106]().

### Staging & Manifest Contract
`prepare-hf-bundle.sh` aggregates all required GGUFs, classifier weight/bias/meta files, RAG units (`rag-units-v1.json`), page link tables (`page-link-table-v1.json`), schemas, README, and `model_manifest.json` into a staging bundle (`.hf-bundle/telco-triage-ios`) [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:15-118](). It then computes SHA-256 checksums for all files, writing them to `checksums.sha256` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:119-125]().

The `model_manifest.json` defines the contractual package structure:
```json
{
  "pack_id": "telco-triage-ios-current-runtime",
  "pack_version": "0.3.0",
  "runtime_architecture": "stateful_relation_shared_understanding_bm25_policy_composer",
  "ios_example_path": "examples/telco-triage-ios"
}
```
*(See `examples/telco-triage-ios/hf/model_manifest.json` for full specification items including `core_loop`, `required_models`, `online_qa_runtime`, and `quality_gates`)* [examples/telco-triage-ios/hf/model_manifest.json:1-106]().

### Upload Pipeline
`upload-hf-bundle.sh` authenticates against Hugging Face (`hf auth login` or `HF_TOKEN`) and uploads the bundle directory to `HF_REPO_ID` (e.g., `LiquidAI/TelcoTriage-POC`), deleting deprecated legacy GGUFs and indexes on remote during refresh cycles [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73]().

```mermaid
graph TD
    LocalModels["Local model files"] -->|prepare-hf-bundle.sh| StagingDir[".hf-bundle/telco-triage-ios"]
    StagingDir -->|Compute SHA256| Checksums["checksums.sha256"]
    StagingDir -->|upload-hf-bundle.sh| HFRepo["Hugging Face Repository: LiquidAI/TelcoTriage"]
    Checksums --> HFRepo
```
*Figure 2: Hugging Face Bundle Staging and Upload Pipeline*
Sources: `examples/telco-triage-ios/hf/prepare-hf-bundle.sh`, `examples/telco-triage-ios/hf/upload-hf-bundle.sh`, `examples/telco-triage-ios/hf/model_manifest.json`

---

## 4. XCTest Suites and Quality Gates
The Telco Triage iOS test suite (`TelcoTriageTests/`) contains rigorous unit, parity, and simulation test targets to guarantee deterministic behavior across policy engines, state resolvers, multi-turn interactions, and regression fixtures [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:1-24](), [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:1-48](), [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:1-71]().

### Key Test Suites
1. **`TelcoPolicyEngineTests.swift`**: Tests the authoritative `TelcoPolicyEngine` decision lattice [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:4-14](). Evaluates risk-ordered policy rungs: sensitive data PII blocking [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:28-35](), explicit human handoff [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:39-57](), affective escalation corroboration gates [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:68-85](), repair budgets [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:96-135](), and backend routing [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:138-148]().
2. **`TelcoStateOperationResolverTests.swift`**: Pin-tests the explicit dialogue state-operation resolver (`TelcoStateOperationResolver.resolve`) covering independent new tasks, repair failures, topic switches, and short-turn clarification guards [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift:4-48]().
3. **`MultiTurnIntegrationTests.swift`**: Swift parity tests for Step 5b multi-turn acceptance fixtures (`multi_turn_acceptance_v1.jsonl`) using an in-test simulator (`Step5bParityTurnSimulator`) that verifies multi-turn state propagation without mocking dispatcher core logic [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:4-79]().
4. **`MultiTurnRetrievalAugmentationTests.swift`**: Validates `RetrievalContext`, `ColBERTRetriever.composeEncodingPayload`, conversation state caching, and understanding router augmentation [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift:4-29]().
5. **`PhoneFlowValidationTests.swift`**: Runs opt-in 50-conversation phone-flow probe evaluations when enabled via `PHONE_FLOW_EVAL=1` or presence of `/tmp/enable-phone-flow-eval`, tracking pass rates, latency p50/p95, and failure diagnostics [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:5-156]().

### Bridging Natural Language Space to Code Entity Space
To map real-world customer support situations and natural language inputs to concrete Swift code entities, consider the following mapping diagrams.

```mermaid
graph TD
    NL_PII["Natural Language: 'My card number is 4111...'"] -->|Evaluated by| Code_PIIRisk["TelcoPolicyEngineTests.test_paymentIdentityData_blocksToOutOfScope()"]
    Code_PIIRisk -->|Invokes| Policy_Eval["TelcoPolicyEngine.decide()"]
    Policy_Eval -->|Returns Route| Route_Out["Route: .outOfScope (Reason: pii_block)"]

    NL_Escalate["Natural Language: 'Speak to live agent'"] -->|Evaluated by| Code_Agent["TelcoPolicyEngineTests.test_explicitHumanPhrase_routesLiveAgent()"]
    Code_Agent -->|Invokes| Policy_Eval2["TelcoPolicyEngine.decide()"]
    Policy_Eval2 -->|Returns Route| Route_Live["Route: .liveAgent (Reason: explicit_handoff)"]
```
*Figure 3: Natural Language Policy Scenarios Mapped to `TelcoPolicyEngineTests` Code Entities*
Sources: `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift`

```mermaid
graph TD
    NL_MultiTurn["Natural Language Sequence: S1 -> S2 -> S3"] -->|Tested in| Code_MultiTurn["MultiTurnIntegrationTests.swift"]
    Code_MultiTurn -->|Executes Simulator| SimEngine["Step5bParityTurnSimulator"]
    SimEngine -->|Calls Dispatcher| Dispatcher["TelcoChatDispatcher.dispatch()"]
    Dispatcher -->|Retrieves via| Retriever["BM25HierarchyRetriever"]
    Dispatcher -->|Composes via| Composer["DeterministicAnswerComposer"]
    Dispatcher -->|Returns Result| DispatchResult["TelcoDispatchResult (Route, PageID, LinkID)"]
```
*Figure 4: Multi-Turn Conversation Scenarios Mapped to Dispatcher and Parity Simulator Entities*
Sources: `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift`

Sources: `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift`, `examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift`

---

## Summary of File Citations
- `examples/telco-triage-ios/hf/README.md` [examples/telco-triage-ios/hf/README.md:1-139]()
- `examples/telco-triage-ios/hf/prepare-hf-bundle.sh` [examples/telco-triage-ios/hf/prepare-hf-bundle.sh:1-130]()
- `examples/telco-triage-ios/hf/upload-hf-bundle.sh` [examples/telco-triage-ios/hf/upload-hf-bundle.sh:1-73]()
- `examples/telco-triage-ios/hf/model_manifest.json` [examples/telco-triage-ios/hf/model_manifest.json:1-106]()
- `examples/telco-triage-ios/bootstrap-models.sh` [examples/telco-triage-ios/bootstrap-models.sh:1-138]()
- `examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift` [examples/telco-triage-ios/TelcoTriageTests/TelcoPolicyEngineTests.swift:1-148]()
- `examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/PhoneFlowValidationTests.swift:1-185]()
- `examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/MultiTurnIntegrationTests.swift:1-160]()
- `examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift` [examples/telco-triage-ios/TelcoTriageTests/MultiTurnRetrievalAugmentationTests.swift:1-163]()
- `examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift` [examples/telco-triage-ios/TelcoTriageTests/TelcoStateOperationResolverTests.swift:1-161]()

---

