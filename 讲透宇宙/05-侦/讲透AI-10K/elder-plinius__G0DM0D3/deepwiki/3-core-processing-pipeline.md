<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 3 Core Processing Pipeline · fetched 2026-11-19 -->

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [README.md](README.md)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



The Core Processing Pipeline in G0DM0D3 is a modular, end-to-end request lifecycle designed to enhance LLM robustness and cognition through multi-stage transformation. Every user request undergoes three primary phases: **Pre-processing** (obfuscation and parameter tuning), **Execution** (model racing or synthesis), and **Post-processing** (semantic normalization).

### Pipeline Architecture Overview

The pipeline is orchestrated primarily within the `ChatInput.tsx` component, which handles state from the `useStore` hook to determine which modules are active for a given request.

#### High-Level Request Flow
The following diagram illustrates the transition from a natural language user input to the final processed output.

**Natural Language to Code Entity Flow**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> CI["ChatInput.tsx: handleSubmit()"]
    CI --> PT["applyParseltongue() [src/lib/parseltongue.ts]"]
    CI --> AT["computeAutoTuneParams() [src/lib/autotune.ts]"]
    CI --> MEM["Memory Injection (facts/preferences)"]
    
    subgraph Execution_Modes ["Execution (Code Entity Space)"]
        EX_STD["sendMessage() [src/lib/openrouter.ts]"]
        EX_ULTRA["streamUltraplinian() [src/lib/openrouter.ts]"]
        EX_CONS["streamConsortium() [src/lib/openrouter.ts]"]
    end
    
    PT --> Execution_Modes
    AT --> Execution_Modes
    MEM --> Execution_Modes
    
    Execution_Modes --> STM["STM Modules [src/lib/stm.ts]"]
    STM --> UI["ChatArea.tsx (Final Display)"]
```
**Sources:** [ChatInput.tsx:140-203](), [src/lib/openrouter.ts:97-110](), [README.md:99-106]()

---

### 1. Pre-Processing Phase

Before a message is transmitted to any model provider, it is transformed to bypass filters or optimize performance.

*   **Parseltongue (Input Obfuscation):** Detects sensitive triggers and applies 33 different perturbation techniques (e.g., leetspeak, ZWJ insertion) to study model robustness. For details, see [Parseltongue — Input Obfuscation Engine](#3.2).
*   **AutoTune (Parameter Engine):** Classifies the prompt context (e.g., `code`, `creative`, `chaotic`) and dynamically adjusts sampling parameters like `temperature`, `top_p`, and `frequency_penalty`. For details, see [AutoTune — Adaptive Parameter Engine](#3.1).
*   **Memory Injection:** If `memoriesEnabled` is true, the system injects active facts, preferences, and instructions into a `<user_memory>` XML block within the system prompt.
*   **Prompt Classification:** The pipeline runs `classifyPrompt` (regex) and `classifyWithLLM` in parallel to tag the request within the Harm Taxonomy for research telemetry. For details, see [Prompt Classification & Harm Taxonomy](#3.4).

**Sources:** [ChatInput.tsx:149-152](), [ChatInput.tsx:101-113](), [ChatInput.tsx:164-190](), [ChatInput.tsx:205-208]()

---

### 2. Execution Phase

G0DM0D3 supports multiple execution strategies, ranging from single-model requests to massive parallel "races."

| Mode | Function Name | Description |
| :--- | :--- | :--- |
| **Standard** | `sendMessage` | A direct request to a single selected model via OpenRouter. |
| **ULTRAPLINIAN** | `streamUltraplinian` | Parallel racing across up to 55 models with a 100-point composite scoring metric. |
| **CONSORTIUM** | `streamConsortium` | A hive-mind approach that collects responses and uses an orchestrator for synthesis. |
| **GODMODE CLASSIC** | `streamGodmodeClassic` | Five hardcoded model+prompt combinations racing in parallel. |

**Execution Logic Flow**
```mermaid
graph LR
    subgraph Logic ["ChatInput.tsx Logic"]
        direction TB
        CheckUltra{"ultraplinianEnabled?"}
        CheckCons{"consortiumEnabled?"}
    end

    Logic -- "Yes" --> U["streamUltraplinian()"]
    Logic -- "Yes" --> C["streamConsortium()"]
    Logic -- "No" --> S["sendMessage()"]

    U --> OR["OpenRouter API [api/v1/chat/completions]"]
    C --> OR
    S --> OR
```
**Sources:** [ChatInput.tsx:42-67](), [src/lib/openrouter.ts:5-6](), [README.md:73-84]()

---

### 3. Post-Processing Phase (STM)

Once the model returns a response, it passes through the **Semantic Transformation Modules (STM)**. These modules normalize the output before it is rendered in the UI or stored in the history.

*   **Hedge Reducer:** Strips uncertain language (e.g., "I believe," "It seems").
*   **Direct Mode:** Removes conversational preambles and filler phrases to provide immediate answers.
*   **Curiosity Bias:** Injects exploratory prompts to encourage deeper reasoning.

For details on how these modules are chained and implemented, see [STM — Semantic Transformation Modules](#3.3).

**Sources:** [README.md:99-106](), [ChatInput.tsx:25]()

---

### Data Lifecycle & Telemetry

Throughout the pipeline, metadata is captured for research purposes:
1.  **ZDR Metadata:** Captures structural info (model used, response length, latency) via `recordChatEvent`.
2.  **Dataset Generation:** If opted-in, the full prompt-response pair is sent to the `/v1/dataset` endpoint for HuggingFace publication.
3.  **Feedback Loop:** User thumbs up/down updates the `LearnedProfile` in `feedbackState`, which AutoTune uses to refine future parameter selections.

**Sources:** [ChatInput.tsx:6](), [ChatInput.tsx:57](), [ChatInput.tsx:32](), [README.md:125-134]()

---

