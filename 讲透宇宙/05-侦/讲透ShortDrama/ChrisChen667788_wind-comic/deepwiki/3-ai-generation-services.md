<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 3 AI Generation Services · fetched 2026-11-12 -->

# AI Generation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/api/health/providers/route.ts
- lib/character-studio.ts
- lib/config.ts
- lib/gateway-budget.ts
- lib/language-detect.ts
- lib/llm-client.ts
- lib/llm-health.ts
- lib/mckee-skill.ts
- lib/shot-quality-gate.ts
- lib/subtitle-burn.ts
- lib/tts-providers/vectorengine-tts.ts
- lib/video-export.ts
- lib/voice-routing.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- services/tts.service.ts
- tests/v12-120-llm-client-health.test.ts
- tests/v12-127-gateway-budget.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-149-engine-weather.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-229-voice-catalog.test.ts
- tests/v12-61-llm-fallback-health.test.ts
- tests/v12-75-gate-config.test.ts
- tests/v12-83-vision-fallback.test.ts
- tests/v12-94-openrouter-tier.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v6-7-provider-health.test.ts
- tests/v6-9-vectorengine-tts.test.ts
- tests/v9-7-4-voice-routing.test.ts

</details>



The AI Generation Services layer acts as the unified interface between the high-level multi-agent pipeline and the diverse ecosystem of AI providers (MiniMax, Kling, OpenAI, etc.). This layer handles model routing, quota management, quality validation, and content sanitization to ensure consistent output regardless of individual provider volatility.

## System Overview

The system abstracts individual AI capabilities into specialized services. These services are orchestrated by the `HybridOrchestrator` but operate as independent plugins that can be swapped or chained.

### AI Service Architecture

```mermaid
graph TD
    subgraph ["Natural Language Space"]
        Prompt["Story/Scene Prompt"]
        Script["Dialogue/Narrative"]
    end

    subgraph ["Code Entity Space (Services)"]
        LLM["callLLMWithFallback (lib/llm-client.ts)"]
        Video["MinimaxService / KlingService"]
        TTS["TTSService (services/tts.service.ts)"]
        Vision["scoreShotStyle (lib/shot-quality-gate.ts)"]
    end

    Prompt --> LLM
    LLM --> Script
    Script --> TTS
    Prompt --> Video
    Video --> Vision
    Vision -- "Fail (Retry)" --> Video
    Vision -- "Pass" --> Final["Final Asset"]
```
**Sources:** [lib/llm-client.ts:95-156](), [services/minimax.service.ts:114-171](), [lib/shot-quality-gate.ts:135-156]()

---

## Core Domains

### 1. Video Generation Engines
The platform integrates multiple high-end video models, primarily **MiniMax (video-01)** and **Kling (v3)**. It supports Text-to-Video (T2V), Image-to-Video (I2V), and specialized Character Consistency (S2V/Elements) modes. The system includes a `sanitizePromptForMinimax` layer to prevent safety filter triggers by replacing sensitive terms (e.g., "blood" → "red liquid") before API calls [services/minimax.service.ts:19-47]().

For details, see [Video Generation Engines](#3.1).

### 2. LLM Client & Quality Gate
All text generation is routed through `callLLMWithFallback`, which manages a multi-tier fallback chain: **Primary (DeepSeek/Claude) → OpenRouter → MiniMax** [lib/llm-client.ts:18-51](). To ensure visual quality, the `scoreShotStyle` function uses Vision LLMs to audit generated frames for "plastic" 3D textures, baked-in AI gibberish text, or anatomical distortions [lib/shot-quality-gate.ts:22-28]().

For details, see [LLM Client & Quality Gate](#3.2).

### 3. Text-to-Speech & Voice System
The `TTSService` manages a catalog of 22 distinct voices [lib/character-studio.ts:144-163](). It handles complex voice routing where internal aliases (e.g., `young_female_cn`) are mapped to provider-specific IDs like `female-shaonv` for MiniMax or `nova` for OpenAI-compatible endpoints [lib/character-studio.ts:146-149](). It also supports `language_boost` parameters for high-fidelity multi-lingual output [services/tts.service.ts:185-189]().

For details, see [Text-to-Speech & Voice System](#3.3).

### 4. Lip-Sync & Audio Processing
Lip-syncing is performed via provider routing (Kling, Sync.so, etc.). The system implements an "honest-downgrade" policy: if the target language (e.g., Russian or Korean) is not natively supported by the lip-sync model's phonemes, the system defaults to `none` to avoid uncanny valley distortions, as "no lip-sync is better than bad lip-sync" [lib/language-detect.ts:24-30](), [tests/v12-179-180-lang-quality.test.ts:10-16]().

For details, see [Lip-Sync & Audio Processing](#3.4).

---

## Provider Health & Monitoring

The system monitors the "Engine Weather" (引擎天气) to detect provider outages or credit bankruptcy.

| Component | Role | Logic Location |
| :--- | :--- | :--- |
| **Health Cache** | Tracks 429/503 errors to temporarily bypass saturated models. | [lib/llm-health.ts]() |
| **Budget Guard** | Detects 402/403 "Insufficient Balance" errors and halts routing to that gateway. | [lib/gateway-budget.ts]() |
| **Provider Probe** | Real-time endpoint testing for latency and status reporting. | [app/api/health/providers/route.ts:29-56]() |

```mermaid
graph LR
    subgraph ["Health & Budget Logic"]
        H["llm-health.ts"]
        B["gateway-budget.ts"]
    end

    Request["API Request"] --> H
    H -- "Healthy?" --> B
    B -- "Funded?" --> Call["Actual API Call"]
    Call -- "429/Timeout" --> H
    Call -- "402/403" --> B
```
**Sources:** [lib/llm-client.ts:98-101](), [lib/llm-health.ts](), [lib/gateway-budget.ts]()

---

## Shared Utilities

- **Content Sanitization**: `sanitizePromptForMinimax` replaces violent, political, or adult keywords with safe semantic equivalents [services/minimax.service.ts:19-38]().
- **Language Detection**: `detectLanguage` uses character distribution (CJK vs. Latin) to determine the narrative language and lock the LLM's output format [lib/language-detect.ts:34-42]().
- **Subtitle Styles**: `getSubtitleStyle` provides platform-specific presets (Douyin, TikTok, YouTube) including font resolution for CJK environments [lib/subtitle-burn.ts:68-98]().

**Sources:** [services/minimax.service.ts:40-47](), [lib/language-detect.ts:34-42](), [lib/subtitle-burn.ts:68-98]()

---

