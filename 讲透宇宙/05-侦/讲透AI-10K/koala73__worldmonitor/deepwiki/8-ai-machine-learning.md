<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 8 AI & Machine Learning · fetched 2026-11-19 -->

# AI & Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/internal/brief-why-matters.ts](api/internal/brief-why-matters.ts)
- [api/market/v1/[rpc].ts](api/market/v1/[rpc].ts)
- [scripts/_llm-model-timeouts.d.mts](scripts/_llm-model-timeouts.d.mts)
- [scripts/_llm-model-timeouts.mjs](scripts/_llm-model-timeouts.mjs)
- [scripts/lib/brief-llm.mjs](scripts/lib/brief-llm.mjs)
- [scripts/shared/brief-llm-core.d.ts](scripts/shared/brief-llm-core.d.ts)
- [scripts/shared/brief-llm-core.js](scripts/shared/brief-llm-core.js)
- [server/_shared/llm.ts](server/_shared/llm.ts)
- [server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts](server/worldmonitor/intelligence/v1/brief-why-matters-prompt.ts)
- [server/worldmonitor/market/v1/analyze-stock.ts](server/worldmonitor/market/v1/analyze-stock.ts)
- [server/worldmonitor/market/v1/premium-stock-store.ts](server/worldmonitor/market/v1/premium-stock-store.ts)
- [shared/brief-llm-core.d.ts](shared/brief-llm-core.d.ts)
- [shared/brief-llm-core.js](shared/brief-llm-core.js)
- [tests/brief-llm-core.test.mjs](tests/brief-llm-core.test.mjs)
- [tests/brief-llm.test.mjs](tests/brief-llm.test.mjs)
- [tests/brief-why-matters-analyst.test.mjs](tests/brief-why-matters-analyst.test.mjs)
- [tests/forecast-llm-flash-routing-and-timeout.test.mjs](tests/forecast-llm-flash-routing-and-timeout.test.mjs)
- [tests/llm-usage-telemetry.test.mts](tests/llm-usage-telemetry.test.mts)
- [tests/market-implications-budget-starve.test.mjs](tests/market-implications-budget-starve.test.mjs)
- [tests/market-implications-seed-health.test.mjs](tests/market-implications-seed-health.test.mjs)
- [tests/shared-llm.test.mts](tests/shared-llm.test.mts)
- [tests/stock-dividend-profile.test.mts](tests/stock-dividend-profile.test.mts)

</details>



This document provides a high-level overview of the AI and machine learning systems in World Monitor. The system architecture balances privacy-preserving browser-side inference with high-quality cloud LLM synthesis, connected via a robust multi-tier fallback chain and structured context engineering.

For details on browser-side ONNX models, see [ML Worker & Browser-Side AI](#8.1). For API provider routing and fallbacks, see [LLM Integration & 4-Tier Fallback Chain](#8.2). For editorial prompt construction and grounding, see [Summarization & Context Engineering](#8.3).

---

## Architecture Overview

The AI system is split into a **Client-Side Inference Layer** for real-time analysis (sentiment, clustering) and a **Cloud Synthesis Layer** for natural language intelligence reporting.

**Diagram: AI System & Data Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        INSIGHTS["InsightsPanel"]
        BRIEF["WorldMonitor Brief"]
        ANALYST["Analyst Prompt (v2)"]
    end

    subgraph "Execution Layer"
        WORKER["ml.worker.ts (Transformers.js)"]
        EDGE["Vercel Edge (api/internal/brief-why-matters)"]
        RELAY["Railway (seed-forecasts.mjs)"]
    end

    subgraph "Model & Provider Space"
        subgraph "Local/Browser"
            T5["Flan-T5-small"]
            MINILM["all-MiniLM-L6-v2"]
        end
        subgraph "Cloud Providers"
            OR["OpenRouter (DeepSeek V4 Flash)"]
            GROQ["Groq (Llama-3.3-70b)"]
            OLLAMA["Ollama (Local Sidecar)"]
        end
    end

    INSIGHTS --> WORKER
    WORKER --> MINILM
    
    BRIEF --> EDGE
    EDGE --> OR
    OR -->|"Fallback"| GROQ
    
    RELAY --> OR
    
    ANALYST --> OR
```

Sources: [api/internal/brief-why-matters.ts:37-49](), [server/_shared/llm.ts:191-205](), [scripts/lib/brief-llm.mjs:105-109]()

---

## Browser-Side AI (ML Worker)

The application utilizes a dedicated Web Worker to run machine learning models directly in the user's browser using `@xenova/transformers`. This ensures that sensitive geopolitical data analysis, such as news sentiment and vector embeddings for search, can occur without mandatory cloud round-trips.

*   **Task Specialization**: The worker handles `feature-extraction` for vector search, `text-classification` for sentiment, and `token-classification` for Named Entity Recognition (NER).
*   **Local Fallback**: A browser-side `Flan-T5` model serves as the ultimate fallback for summarization if all cloud LLM providers are unreachable.

For details on model loading and vector DB integration, see [ML Worker & Browser-Side AI](#8.1).

---

## Cloud LLM Integration & Provider Chain

World Monitor employs a prioritized 4-tier provider chain to ensure high availability for intelligence synthesis. The system is designed to favor local deployments (Ollama) when available, then high-throughput cloud providers.

**Provider Chain Priority**:
1.  **Ollama**: Used for local/desktop sidecar deployments when `OLLAMA_API_URL` is set. [server/_shared/llm.ts:62-88]()
2.  **OpenRouter**: The primary cloud provider, typically routing to `deepseek/deepseek-v4-flash` for utility tasks. [server/_shared/llm.ts:103-125]()
3.  **Groq**: The secondary cloud fallback, utilizing `llama-3.3-70b-versatile`. [server/_shared/llm.ts:90-101]()
4.  **Generic/Browser**: Final fallback to generic OpenAI-compatible endpoints or local T5. [server/_shared/llm.ts:128-140]()

### Resilience and Routing
The system implements strict timeout handling, such as the `getLlmAttemptTimeoutMs` which bounds `deepseek-v4-flash` calls to 15 seconds to trigger fast failover. [server/_shared/llm.ts:5-8](). It also enforces `OPENROUTER_PROVIDER_ROUTING` to exclude specific high-latency regions. [server/_shared/llm.ts:120-123]()

For details on API management and timeout logic, see [LLM Integration & 4-Tier Fallback Chain](#8.2).

---

## Summarization & Editorial Synthesis

The AI system is responsible for transforming raw news clusters and map signals into editorial insights. This process is governed by structured context engineering to prevent hallucinations and ensure relevance.

| Component | Responsibility | Source |
|-----------|----------------|--------|
| **Why Matters** | One-sentence global stakes analysis per story. | [shared/brief-llm-core.js:21-26]() |
| **Executive Digest** | Synthesis of daily threads, signals, and numbers. | [scripts/lib/brief-llm.mjs:23-28]() |
| **Market Implications** | LLM-derived forecasts for tickers based on news. | [scripts/seed-forecasts.mjs:1-11]() |
| **Grounding Gate** | Proper-noun and date validation to prevent hallucination. | [shared/brief-llm-core.js:52-61]() |

### Context Engineering
Prompts are dynamically constructed using `buildWhyMattersUserPrompt`, which injects story metadata (Headline, Source, Severity, Category, Country) and a `briefDateLine` to ground the model in the current date. [shared/brief-llm-core.js:74-85]()

For details on world brief generation and grounding validators, see [Summarization & Context Engineering](#8.3).

**Diagram: Context Synthesis to Code Entities**

```mermaid
graph LR
    subgraph "Code Entity Space"
        STORY["StoryPayload (Object)"]
        PROMPT["buildWhyMattersUserPrompt()"]
        LLM["callLlm()"]
        CACHE["Upstash Redis (v10)"]
    end

    subgraph "Logic Flow"
        STORY -->|"Sanitize"| PROMPT
        PROMPT -->|"Execute"| LLM
        LLM -->|"Validate"| PARSE["parseWhyMatters()"]
        PARSE -->|"Persist"| CACHE
    end
```

Sources: [api/internal/brief-why-matters.ts:143-161](), [shared/brief-llm-core.js:109-123](), [scripts/lib/brief-llm.mjs:129-142]()

---

