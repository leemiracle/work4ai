<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Response Processing and Storage · fetched 2026-11-13 -->

# Response Processing and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/output-classifier.ts](src/sdk/output-classifier.ts)
- [src/sdk/parser.ts](src/sdk/parser.ts)
- [src/sdk/prompts.ts](src/sdk/prompts.ts)
- [src/services/worker/session/GeneratorExitHandler.ts](src/services/worker/session/GeneratorExitHandler.ts)
- [tests/sdk/output-classifier.test.ts](tests/sdk/output-classifier.test.ts)
- [tests/sdk/parse-summary.test.ts](tests/sdk/parse-summary.test.ts)
- [tests/sdk/parser.test.ts](tests/sdk/parser.test.ts)
- [tests/sdk/pg-isolation.ts](tests/sdk/pg-isolation.ts)
- [tests/sdk/prompts.test.ts](tests/sdk/prompts.test.ts)
- [tests/worker/agents/response-processor.test.ts](tests/worker/agents/response-processor.test.ts)
- [tests/worker/poison-respawn.test.ts](tests/worker/poison-respawn.test.ts)

</details>



This page describes how `claude-mem` converts raw XML text produced by AI agents into structured records that are stored in SQLite, indexed in ChromaDB, and broadcast to connected web UI clients. It covers the `ResponseProcessor`, the `parser` module, and the recovery mechanisms for poisoned or invalid agent outputs.

For how prompts are constructed that cause agents to emit this XML, see [3.3.2 Prompt Generation and Context](). For how agents are selected and how they stream responses, see [3.3.1 Agent Selection and Fallback]().

---

## Pipeline Overview

Every agent implementation (Claude, Gemini, OpenRouter) delegates post-response work to a central orchestrator: `processAgentResponse` in [src/services/worker/agents/ResponseProcessor.ts:22-33](). This function handles the transition from unstructured agent text to persistent system state.

**Diagram: Response Processing Pipeline**

```mermaid
flowchart TD
  A["Agent yields text response"]
  B["processAgentResponse()"]
  C["parseAgentXml()"]
  D["sessionStore.ensureMemorySessionIdRegistered()"]
  E["sessionStore.storeObservations()"]
  F["sessionManager.confirmClaimedMessages()"]
  G["dbManager.getChromaSync().syncObservation()"]
  H["broadcastObservation()"]
  I["dbManager.getChromaSync().syncSummary()"]
  J["broadcastSummary()"]
  K["updateFolderClaudeMdFiles()"]
  L["updateCursorContextForProject()"]
  M["notifyTelegram()"]

  A --> B
  B --> C
  B --> D
  B --> E
  E --> F
  E --> G
  E --> H
  E --> I
  E --> J
  G --> K
  I --> L
  E --> M
```

Sources: [src/services/worker/agents/ResponseProcessor.ts:22-205](), [src/services/worker/agents/ResponseProcessor.ts:222-240]()

---

## XML Parsing

The `parser` module extracts structured data from agent responses using regex-based scanning. It supports both `<observation>` blocks for granular tool-use tracking and `<summary>` blocks for session-level progress.

### ParsedObservation

`parseObservationBlocks()` in [src/sdk/parser.ts:91-176]() scans for every `<observation>...</observation>` block.

| Field | XML element | Type | Notes |
|---|---|---|---|
| `type` | `<type>` | `string` | Validated against `ModeConfig.observation_types`; falls back to first valid type [src/sdk/parser.ts:109-121]() |
| `title` | `<title>` | `string \| null` | [src/sdk/parser.ts:101]() |
| `subtitle` | `<subtitle>` | `string \| null` | [src/sdk/parser.ts:102]() |
| `facts` | `<facts><fact>...` | `string[]` | [src/sdk/parser.ts:104]() |
| `narrative` | `<narrative>` | `string \| null` | [src/sdk/parser.ts:103]() |
| `concepts` | `<concepts><concept>...` | `string[]` | Observation type is removed from concepts to prevent redundancy [src/sdk/parser.ts:123-130]() |
| `files_read` | `<files_read><file>...` | `string[]` | [src/sdk/parser.ts:106]() |
| `files_modified` | `<files_modified><file>...` | `string[]` | [src/sdk/parser.ts:107]()

Sources: [src/sdk/parser.ts:15-24](), [src/sdk/parser.ts:91-176]()

### ParsedSummary and Skip Signals

`parseAgentXml()` in [src/sdk/parser.ts:45-89]() detects two types of summary-related content:

1. **Skip signal**: Detects `<skip_summary reason="..."/>`, returning a summary object with `skipped: true` [src/sdk/parser.ts:52-68]().
2. **Summary block**: Extracts fields like `request`, `investigated`, and `learned` via `parseSummaryBlock()` [src/sdk/parser.ts:178-193]().

Sources: [src/sdk/parser.ts:26-35](), [src/sdk/parser.ts:178-193]()

---

## Validation and Recovery

The processor implements safeguards against model hallucinations and quota limits.

### Quota and Invalid Output Handling
If an agent returns non-XML output (prose or garbage), the system resets the `consecutiveInvalidOutputs` counter and evaluates the content [tests/worker/poison-respawn.test.ts:64-94]().
- **Quota Limits**: If the output is classified as a quota-limit prose (e.g., provider errors), the generator is paused, and messages are reset to pending [tests/worker/poison-respawn.test.ts:126-158](). This is handled by `handleGeneratorExit` in [src/services/worker/session/GeneratorExitHandler.ts:28-67]().
- **Benign Prose**: Ordinary non-XML output is confirmed as a no-op batch, resetting respawn debt to prevent infinite loops [tests/worker/poison-respawn.test.ts:64-94]().

### Non-XML Classification
The system uses `classifyObserverOutput` and `previewOutput` to diagnose why a model failed to produce valid XML [src/sdk/output-classifier.ts:40-50](). If the output is benign prose or an idle response, the system calls `sessionManager.confirmClaimedMessages()` to clear the queue [tests/worker/poison-respawn.test.ts:86-87](). Specific functions like `isQuotaLimitedObserverOutput` [src/sdk/output-classifier.ts:57-84](), `isAuthFailureObserverOutput` [src/sdk/output-classifier.ts:124-157](), and `isContextOverflowObserverOutput` [src/sdk/output-classifier.ts:103-121]() are used to detect specific types of non-XML output that require special handling.

Sources: [src/sdk/output-classifier.ts:40-50](), [src/sdk/output-classifier.ts:57-84](), [src/sdk/output-classifier.ts:103-121](), [src/sdk/output-classifier.ts:124-157](), [tests/worker/poison-respawn.test.ts:64-94](), [tests/worker/poison-respawn.test.ts:126-158](), [src/services/worker/session/GeneratorExitHandler.ts:28-67]()

---

## Storage and Data Integrity

The `storeObservations()` method in `SessionStore` commits the parsed data to the SQLite database.

### Claim-Confirm Pattern
To ensure no observation is lost during a crash, the system uses a claim-confirm pattern:
1. **Claim**: Messages are claimed from the buffer and marked as `processing` in `SessionMessageBuffer`.
2. **Confirm**: Only after successful DB storage does `processAgentResponse` call `sessionManager.confirmClaimedMessages()` to delete them from the queue [tests/worker/poison-respawn.test.ts:86-87]().
3. **Rollback**: If `memorySessionId` is not yet captured, messages are reset to `pending` via `sessionManager.resetProcessingToPending()` to be retried in the next generator pass [tests/worker/poison-respawn.test.ts:150-151]().

### Subagent Attribution
Observations are labeled with `agent_type` and `agent_id` (e.g., `claude-code` or specific subagent IDs). These values are carried from the `ActiveSession` state [src/services/worker/agents/ResponseProcessor.ts:118-122]().

Sources: [src/services/worker/agents/ResponseProcessor.ts:110-144](), [src/services/worker/SessionManager.ts:151-181](), [tests/worker/poison-respawn.test.ts:86-87](), [tests/worker/poison-respawn.test.ts:150-151]()

---

## Code Entity Map

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph TD
  subgraph "Natural Language Concept"
    N1["XML Extraction"]
    N2["Data Persistence"]
    N3["Recovery Logic"]
    N4["UI Updates"]
    N5["Image Payload Stripping"]
    N6["Oversized Field Truncation"]
  end

  subgraph "Code Entity (src/)"
    C1["parseAgentXml()"]
    C2["SessionStore.storeObservations()"]
    C3["processAgentResponse()"]
    C4["broadcastObservation()"]
    C5["stripImagePayloads()"]
    C6["truncateObservationField()"]
  end

  N1 --- C1
  N2 --- C2
  N3 --- C3
  N4 --- C4
  N5 --- C5
  N6 --- C6
```

Sources: [src/sdk/parser.ts:45](), [src/services/worker/agents/ResponseProcessor.ts:22](), [src/services/worker/agents/ObservationBroadcaster.ts:19](), [src/sdk/prompts.ts:171](), [src/sdk/prompts.ts:200]()

**Diagram: Response Logic Flow**

```mermaid
graph TD
  subgraph "src/services/worker/agents/ResponseProcessor.ts"
    R1["processAgentResponse()"]
    R2["classifyObserverOutput()"]
    R3["syncAndBroadcast()"]
  end

  subgraph "src/sdk/output-classifier.ts"
    OC1["classifyObserverOutput()"]
    OC2["isQuotaLimitedObserverOutput()"]
    OC3["isAuthFailureObserverOutput()"]
    OC4["isContextOverflowObserverOutput()"]
  end

  subgraph "src/services/worker/SessionManager.ts"
    S1["confirmClaimedMessages()"]
    S2["resetProcessingToPending()"]
  end

  subgraph "src/services/worker/session/GeneratorExitHandler.ts"
    GEH1["handleGeneratorExit()"]
  end

  R1 -- "Raw Agent Output" --> OC1
  OC1 -- "Classify Output" --> R2
  R2 -- "Quota Limited" --> OC2
  R2 -- "Auth Failure" --> OC3
  R2 -- "Context Overflow" --> OC4
  OC2 --> S2
  OC3 --> S2
  OC4 --> S2
  S2 -- "Aborts Generator" --> GEH1
  R1 -- "Valid XML" --> S1
  R1 -- "Persistence & Broadcast" --> R3
```

Sources: [src/services/worker/agents/ResponseProcessor.ts:22-144](), [src/services/worker/SessionManager.ts:151-181](), [src/sdk/output-classifier.ts:40-50](), [src/sdk/output-classifier.ts:57-84](), [src/sdk/output-classifier.ts:103-121](), [src/sdk/output-classifier.ts:124-157](), [src/services/worker/session/GeneratorExitHandler.ts:28-67]()

---

