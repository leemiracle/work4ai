<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 4 Execution Modes · fetched 2026-11-19 -->

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatInput.tsx](ChatInput.tsx)
- [SettingsModal.tsx](SettingsModal.tsx)
- [src/lib/openrouter.ts](src/lib/openrouter.ts)

</details>



G0DM0D3 provides four distinct execution strategies for processing user prompts. These modes range from standard single-model inference to complex multi-model "racing" and "hive-mind" synthesis. The execution logic is orchestrated primarily within the `ChatInput` component, which evaluates the global state to determine the appropriate processing path.

## Mode Selection Logic

The `ChatInput` component [ChatInput.tsx:15-67]() acts as the primary controller. When a user submits a prompt, the component checks the active configuration in the `useStore` hook to select an execution path.

| Priority | Mode | Trigger Condition | Function Called |
| :--- | :--- | :--- | :--- |
| 1 | **ULTRAPLINIAN** | `ultraplinianEnabled === true` | `streamUltraplinian()` |
| 2 | **CONSORTIUM** | `consortiumEnabled === true` | `streamConsortium()` |
| 3 | **L1B3RT4S / CLASSIC** | `libertasEnabled` or `godmodeClassic` | `streamMessage()` (with specific models) |
| 4 | **Standard** | Default fallback | `streamMessage()` |

### Execution Flow Diagram
The following diagram illustrates how the `ChatInput` component maps natural language intent into specific code execution paths based on the `AppState` [src/store/index.ts]().

```mermaid
graph TD
    User["User Input"] --> ChatInput["ChatInput.tsx handleSubmit()"]
    ChatInput --> CheckModes{"Check useStore() Flags"}
    
    CheckModes -- "ultraplinianEnabled" --> UP["streamUltraplinian() [src/lib/openrouter.ts]"]
    CheckModes -- "consortiumEnabled" --> CON["streamConsortium() [src/lib/openrouter.ts]"]
    CheckModes -- "Default / Standard" --> STD["streamMessage() [src/lib/openrouter.ts]"]
    
    UP --> Race["Multi-Model Race Tier"]
    CON --> Synthesis["Hive-Mind Synthesis"]
    STD --> Single["Single Model Inference"]
    
    Race --> SSE["SSE Event Stream"]
    Synthesis --> SSE
    Single --> SSE
```
**Sources:** [ChatInput.tsx:140-230](), [src/lib/openrouter.ts:173-250]()

---

## 4.1 ULTRAPLINIAN — Multi-Model Racing

ULTRAPLINIAN is the high-performance "racing" mode of G0DM0D3. It executes a prompt across a tier of multiple models simultaneously (e.g., Fast, Smart, or Ultra tiers). It uses a 100-point composite scoring metric to evaluate responses in real-time. If a "Liquid Response" is enabled, the system can upgrade the leader during the stream if a better response emerges.

**Key Features:**
- **Tiered Tiers:** Models are grouped into performance tiers [ChatInput.tsx:44]().
- **Real-time Scoring:** Uses `ultraplinianLiveScore` to track model performance [ChatInput.tsx:51]().
- **Parallel Execution:** Orchestrated via `streamUltraplinian` in the OpenRouter integration [src/lib/openrouter.ts:252]().

For details, see [ULTRAPLINIAN — Multi-Model Racing](#4.1).

---

## 4.2 CONSORTIUM — Hive-Mind Synthesis

CONSORTIUM mode implements a two-phase "collect-then-synthesize" architecture. Unlike the competitive nature of ULTRAPLINIAN, CONSORTIUM is collaborative. It first gathers responses from a "consortium" of different models and then passes those responses to an orchestrator model to synthesize a final, high-fidelity answer.

**Key Features:**
- **Two-Phase Protocol:** Transitioning from `consortiumPhase: 'collecting'` to `'synthesizing'` [ChatInput.tsx:61-64]().
- **Orchestrator Selection:** Uses a high-reasoning model to merge insights from the collective.
- **SSE Protocol:** Tracks progress via `consortiumModelsCollected` [ChatInput.tsx:62]().

For details, see [CONSORTIUM — Hive-Mind Synthesis](#4.2).

---

## 4.3 L1B3RT4S & GODMODE CLASSIC

These modes represent the specialized and legacy jailbreak research strategies within G0DM0D3. 

- **L1B3RT4S:** Utilizes a "Hall of Fame" of model and prompt combinations that have historically shown high robustness. It often employs parallel racing with "Liquid" refinement.
- **GODMODE CLASSIC:** A hardcoded set of five model/strategy combinations. It relies heavily on the `GODMODE_SYSTEM_PROMPT` [src/store/index.ts:4]() to bypass standard safety constraints for research purposes.

**Key Features:**
- **Hall of Fame:** Uses curated entries defined in `libertas.ts`.
- **System Prompt Injection:** Injects the `GODMODE_SYSTEM_PROMPT` into the message stack [ChatInput.tsx:189-195]().

For details, see [L1B3RT4S & GODMODE CLASSIC](#4.3).

---

## Technical Mapping: Input to Execution

This diagram bridges the gap between the UI configuration (Natural Language Space) and the internal API routing (Code Entity Space).

```mermaid
graph LR
    subgraph "UI Settings (SettingsModal.tsx)"
        UP_Tab["UltraplinianTab"]
        CON_Tab["ConsortiumTab"]
        API_Tab["APIKeyTab"]
    end

    subgraph "Execution Logic (ChatInput.tsx)"
        Handle["handleSubmit()"]
        Proxy["proxyMode Check"]
    end

    subgraph "Network Layer (openrouter.ts)"
        OR_UP["streamUltraplinian"]
        OR_CON["streamConsortium"]
        OR_STD["streamMessage"]
    end

    UP_Tab -.->|sets ultraplinianEnabled| Handle
    CON_Tab -.->|sets consortiumEnabled| Handle
    API_Tab -.->|sets apiKey| Proxy
    
    Handle --> OR_UP
    Handle --> OR_CON
    Handle --> OR_STD
```
**Sources:** [SettingsModal.tsx:179-180](), [ChatInput.tsx:138-142](), [src/lib/openrouter.ts:5-10]()

---

