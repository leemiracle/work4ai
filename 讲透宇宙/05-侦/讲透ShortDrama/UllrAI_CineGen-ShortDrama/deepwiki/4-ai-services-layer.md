<!-- source: DeepWiki mcp.deepwiki.com · repo UllrAI/CineGen-ShortDrama · page 4 AI Services Layer · fetched 2026-11-12 -->

# AI Services Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- services/geminiService.ts

</details>



The **AI Services Layer** is the core intelligence engine of CineGen, responsible for transforming raw natural language scripts into structured cinematic data and visual assets. It leverages the **Google Generative AI** (Gemini) suite through a multi-agent pipeline where different models are specialized for text analysis, image synthesis, and video generation.

The integration is centralized in `services/geminiService.ts`, which manages API authentication, model orchestration, and error handling (such as exponential backoff for rate limits).

### Multi-Agent Pipeline Overview

The production process is divided into eight specialized agents that operate sequentially or in parallel depending on the production phase.

| Agent | Role | Model Used |
| :--- | :--- | :--- |
| **Agent 1 & 2** | Script Structuring & Scene Breakdown | `gemini-2.5-flash` |
| **Agent 3** | Visual Prompt Engineering | `gemini-2.5-flash` |
| **Agent 4 & 6** | Character & Scene Asset Synthesis | `gemini-2.5-flash-image` |
| **Agent 8** | Video Preview Generation | `veo-3.1-fast-generate-preview` |

**Sources:**
- [services/geminiService.ts:50-53]()
- [services/geminiService.ts:69-70]()

### Integration Architecture

The following diagram illustrates how the `geminiService` bridges the gap between high-level user intent and concrete code entities.

**AI Service Flow: Script to Structure**

```mermaid
graph TD
    User["User Script (Text)"] --> parseScript["parseScriptToData()"]
    subgraph "geminiService.ts"
        parseScript --> client["getAiClient()"]
        client --> flashModel["Model: gemini-2.5-flash"]
        flashModel --> schema["responseSchema (JSON)"]
    end
    schema --> scriptData["Interface: ScriptData"]
    scriptData --> chars["Character[]"]
    scriptData --> scenes["Scene[]"]
    scriptData --> story["StoryParagraph[]"]

    style flashModel stroke-dasharray: 5 5
```

**Sources:**
- [services/geminiService.ts:16-19]()
- [services/geminiService.ts:54-124]()
- [services/geminiService.ts:138-155]()

### Core Service Components

#### API Configuration and Resilience
The service uses a runtime configuration pattern via `setGlobalApiKey`. To handle the high volume of requests during batch generation (e.g., generating 20 shots at once), a `retryOperation` wrapper implements exponential backoff specifically for `429 RESOURCE_EXHAUSTED` errors.

- **Global Key Management**: `setGlobalApiKey(key: string)` [services/geminiService.ts:11-13]()
- **Retry Logic**: `retryOperation<T>(operation, maxRetries, baseDelay)` [services/geminiService.ts:22-40]()

#### Structured Data Extraction
The system utilizes `responseMimeType: "application/json"` and a strict `responseSchema` to ensure that the AI output can be directly cast into TypeScript interfaces like `ScriptData` and `Shot[]`.

- **Script Ingestion**: `parseScriptToData` extracts the manifest (characters, scenes, paragraphs). [services/geminiService.ts:54-155]()
- **Shot Generation**: `generateShotList` breaks scenes into specific camera blocking. [services/geminiService.ts:157-196]()

---

### Detailed Service Areas

The AI Services Layer is further documented in the following child pages:

#### [geminiService — Script and Shot Generation (Agents 1–3)](#4.1)
Covers the logic for transforming raw text into a production-ready manifest.
- **Agent 1/2**: Script parsing with `responseSchema` and ID normalization for relational integrity.
- **Agent 2**: Sequential shot generation using a `BATCH_SIZE=1` pattern with a 1500ms delay to respect rate limits.
- **Agent 3**: Visual prompt generation that converts personality traits into descriptive physical attributes.

#### [geminiService — Image and Video Generation (Agents 4–8)](#4.2)
Covers the synthesis of visual assets.
- **Agent 4/6**: Image generation using `gemini-2.5-flash-image`, supporting base64 reference images for character consistency.
- **Agent 8**: Video synthesis using `veo-3.1-fast-generate-preview`, including the polling loop for job completion and binary URI retrieval.
- **Resilience**: Detailed implementation of `retryOperation` for handling high-concurrency asset requests.

**Sources:**
- [services/geminiService.ts:11-13]()
- [services/geminiService.ts:22-40]()
- [services/geminiService.ts:54-124]()
- [services/geminiService.ts:157-196]()

---

