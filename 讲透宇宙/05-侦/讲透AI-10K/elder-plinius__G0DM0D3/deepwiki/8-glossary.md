<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [README.md](README.md)
- [TERMS.md](TERMS.md)
- [api/lib/tiers.ts](api/lib/tiers.ts)
- [dataset.ts](dataset.ts)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)
- [src/store/index.ts](src/store/index.ts)
- [tailwind.config.ts](tailwind.config.ts)

</details>



This glossary defines the technical terms, acronyms, and domain-specific concepts used throughout the G0DM0D3 codebase. It serves as a reference for onboarding engineers to understand the relationship between research terminology and the underlying implementation.

## Core System Concepts

### AutoTune
An adaptive sampling parameter engine that dynamically adjusts LLM generation settings (temperature, top_p, frequency penalty, etc.) based on the detected context of a user's prompt [README.md:93-97](). It uses an **EMA (Exponential Moving Average)** feedback loop to learn from user thumbs-up/down ratings over time [src/store/index.ts:5-6]().
*   **Key Identifiers:** `AutoTuneParams`, `computeAutoTuneParams`, `LearnedProfile`.
*   **Relevant Path:** `src/lib/autotune.ts`, `src/lib/autotune-feedback.ts`.

### Parseltongue
An input perturbation and obfuscation engine designed for red-teaming research [README.md:85-87](). It identifies "trigger words" and applies various transformation techniques (e.g., leetspeak, Unicode homoglyphs) to test model robustness against adversarial inputs [src/lib/parseltongue.ts:7-8]().
*   **Key Identifiers:** `ObfuscationTechnique`, `applyParseltongue`, `detectTriggers`.
*   **Relevant Path:** `src/lib/parseltongue.ts`.

### STM (Semantic Transformation Modules)
Post-processing modules that normalize or transform AI outputs in real-time before they are displayed to the user [README.md:99-106](). Examples include the **Hedge Reducer** (removing uncertainty markers) and **Direct Mode** (removing conversational preambles) [src/store/index.ts:60-66]().
*   **Key Identifiers:** `STMModule`, `transformer`.
*   **Relevant Path:** `src/store/index.ts`.

### ULTRAPLINIAN
A multi-model comparative evaluation engine. It queries a "tier" of models in parallel (ranging from 10 to 51+ models), scores their responses using a 100-point composite metric, and identifies a winner [README.md:73-84]().
*   **Key Identifiers:** `ultraplinianRacing`, `RaceResponse`, `streamUltraplinian`.
*   **Relevant Path:** `src/lib/openrouter.ts`, `src/store/index.ts`.

---

## Technical Domain Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **ZDR Metadata** | "Zero Data Retention" metadata. Tier 1 telemetry that tracks system performance (latencies, success rates) without ever touching message content. | [TERMS.md:38-42]() |
| **Liquid Response** | A UI feature where the displayed response "upgrades" in real-time as better models (higher scores) finish their generation during a race. | [src/store/index.ts:156-159]() |
| **Persona** | A configuration object containing a name, emoji, and `systemPrompt` or `coreDirective` that defines the AI's behavior. | [src/store/index.ts:49-58]() |
| **Proxy Mode** | A state where the frontend routes requests through a self-hosted G0DM0D3 API server instead of calling OpenRouter directly from the browser. | [ChatInput.tsx:138-142]() |
| **PII Scrubber** | A regex-based utility that redacts sensitive information (emails, SSNs, API keys) before data is committed to the research dataset. | [dataset.ts:107-130]() |

---

## Architectural Mapping

### Data Flow: Natural Language to Execution
The following diagram illustrates how a user's natural language input is transformed by various code entities before reaching the LLM execution layer.

**Input Processing Pipeline**
```mermaid
graph TD
    User["User Natural Language Input"] --> InputComp["ChatInput.tsx handleSubmit"]
    InputComp --> PT["applyParseltongue()"]
    InputComp --> AT["computeAutoTuneParams()"]
    
    subgraph "Transformation Space"
        PT -- "Obfuscated Text" --> MsgObj["Message Object"]
        AT -- "Sampling Params" --> MsgObj
    end
    
    MsgObj --> OR["openrouter.ts: sendMessage()"]
    OR --> API["OpenRouter API"]
```
Sources: [ChatInput.tsx:140-158](), [src/lib/openrouter.ts:97-110]()

### Execution Mode Selection
This diagram bridges the user's selection in the UI to the specific execution functions in the codebase.

**Mode Routing Logic**
```mermaid
graph TD
    UI["UI: Mode Selector"] -- "ultraplinianEnabled: true" --> UP["ChatInput.tsx: streamUltraplinian()"]
    UI -- "consortiumEnabled: true" --> CS["ChatInput.tsx: streamConsortium()"]
    UI -- "Standard Mode" --> SM["ChatInput.tsx: sendMessage()"]

    subgraph "Execution Engines"
        UP --> Race["Multi-Model Racing Logic"]
        CS --> Hive["Consortium Synthesis Logic"]
        SM --> Single["Single Model Request"]
    end
```
Sources: [ChatInput.tsx:43-67](), [ChatInput.tsx:140-150]()

---

## Telemetry & Data Tiers

G0DM0D3 categorizes data collection into three distinct tiers to balance research needs with user privacy.

### Tier Summary Table
| Tier | Name | Scope | Implementation |
| :--- | :--- | :--- | :--- |
| **Tier 1** | ZDR Metadata | Performance stats (latencies, counts) | `api/lib/metadata.ts` [TERMS.md:34]() |
| **Tier 2** | Telemetry Beacon | Structural metadata (mode, success/fail) | `src/lib/telemetry.ts` [TERMS.md:34]() |
| **Tier 3** | Dataset Collection | Full conversation (Prompts/Responses) | `api/lib/dataset.ts` [TERMS.md:34]() |

### Dataset Entry Schema
The `DatasetEntry` interface defines the structure for Tier 3 (opt-in) research data.
*   **PII Scrubbing:** All entries are processed via `scrubEntryPII` which uses `PII_PATTERNS` (regex) to redact sensitive strings [dataset.ts:142-152]().
*   **Persistence:** Entries are held in an in-memory buffer and flushed to HuggingFace via `hf-publisher.ts` when the buffer reaches 80% capacity [dataset.ts:83-88]().

---

## System States & Tiers

The application implements a `PlanTier` system to gate access to resource-intensive features.

### Tier Configuration
| Tier | Max Race Models | Ultraplinian Access | Implementation |
| :--- | :--- | :--- | :--- |
| **Free** | 12 | 'fast' only | [api/lib/tiers.ts:41-56]() |
| **Pro** | 36 | up to 'power' | [api/lib/tiers.ts:58-73]() |
| **Enterprise** | 56 | all tiers (inc. 'ultra') | [api/lib/tiers.ts:75-90]() |

*   **Tier Resolution:** Tiers are resolved from API keys using the `GODMODE_TIER_KEYS` environment variable [api/lib/tiers.ts:136-140]().

Sources: [api/lib/tiers.ts:13-38](), [dataset.ts:29-81](), [TERMS.md:27-35]()