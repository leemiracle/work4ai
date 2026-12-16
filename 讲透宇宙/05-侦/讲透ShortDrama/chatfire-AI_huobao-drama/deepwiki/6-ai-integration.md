<!-- source: DeepWiki mcp.deepwiki.com · repo chatfire-AI/huobao-drama · page 6 AI Integration · fetched 2026-11-12 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- backend/src/routes/aiConfigs.ts
- backend/src/utils/transform.ts
- frontend/app/composables/useApi.ts

</details>



This document provides a comprehensive overview of the AI service integration architecture in Huobao Drama. It covers the configuration management system, provider abstraction layer, and the factory pattern used to create AI clients for text, image, and video generation.

For detailed information about specific generation workflows, see:
- AI Service Configuration: [AI Service Configuration](#6.1)
- Text generation (script, character extraction, storyboard splitting): [Text Generation](#6.2)
- Image generation (character portraits, scene backgrounds): [Image Generation](#6.3)  
- Video generation (async task processing, polling): [Video Generation](#6.4)
- Video client implementation details: [6.5](#6.5)

For configuration through the user interface, see [AI Configuration Interface](#5.3).

---

## System Overview

The AI integration system is designed around a **provider-agnostic architecture** that allows the platform to work with multiple AI service providers through a unified interface. The system manages provider configurations, selects appropriate clients based on service type and model, and handles provider-specific request/response formats transparently.

The architecture consists of three primary layers:

1.  **Configuration Layer**: Database-backed storage of provider credentials and settings using `ai_service_configs` [backend/src/db/schema.ts:161-178]().
2.  **Service Layer**: Backend routes and services that manage configurations and act as a client factory.
3.  **Agent Layer**: Mastra-powered agents (e.g., `extractor`, `storyboard_breaker`) that utilize the underlying AI services for specific domain tasks [README.md:91-101]().

**AI Service Entity Mapping**

```mermaid
graph TB
    subgraph "Frontend Space (Vue/Nuxt)"
        UI["aiConfigAPI<br/>useApi.ts"]
    end
    
    subgraph "Code Entity Space (Backend)"
        Route["aiConfigs.ts<br/>Hono Routes"]
        Schema["aiServiceConfigs<br/>Drizzle Schema"]
        AgentSchema["agentConfigs<br/>Drizzle Schema"]
        
        subgraph "AI Providers (Adapters)"
            URL["url.ts<br/>joinProviderUrl"]
            Probe["buildProbe()<br/>Connection Tester"]
        end
    end
    
    subgraph "Data Space (SQLite)"
        DB_AI["table: ai_service_configs"]
        DB_Agent["table: agent_configs"]
    end

    UI -->|"/api/v1/ai-configs"| Route
    Route -->|CRUD| Schema
    Route -->|Presets| AgentSchema
    Schema --> DB_AI
    AgentSchema --> DB_Agent
    Route -->|Builds URL| URL
    Route -->|Tests API| Probe
```

**Sources:** [frontend/app/composables/useApi.ts:101-108](), [backend/src/routes/aiConfigs.ts:125-168](), [backend/src/db/schema.ts:161-190]()

---

## Configuration Management

AI configurations are stored in the `ai_service_configs` table. Each entry defines a provider's capabilities for a specific `service_type` (text, image, video, or audio).

### Configuration Schema

| Field | Code Identifier | Description |
|-------|-----------------|-------------|
| `service_type` | `serviceType` | Type: `text`, `image`, `video`, `audio` [backend/src/routes/aiConfigs.ts:11-16]() |
| `provider` | `provider` | e.g., `openai`, `chatfire`, `volcengine`, `gemini`, `minimax` |
| `base_url` | `baseUrl` | API base URL for the provider |
| `api_key` | `apiKey` | Authentication credential |
| `model` | `model` | JSON array of supported model strings [backend/src/routes/aiConfigs.ts:154]() |
| `priority` | `priority` | Higher value indicates preferred selection [backend/src/routes/aiConfigs.ts:155]() |

### Huobao Presets
The system includes a "Huobao Preset" feature that automatically configures recommended providers (Chatfire, Gemini, Volcengine, MiniMax) and initializes the 5 core Mastra agents with default models [backend/src/routes/aiConfigs.ts:11-26]().

**Sources:** [backend/src/routes/aiConfigs.ts:171-218](), [backend/src/db/schema.ts:161-178]()

---

## Provider Integration & Probing

The system uses a flexible URL joining and header construction logic to support various provider API structures (OpenAI-compatible, Google Gemini, Alibaba DashScope, ByteDance Volcengine).

### Connection Testing (Probing)
Before saving a configuration, the system can "probe" the provider to ensure the API key and URL are valid. The `buildProbe` function constructs the correct HTTP request based on the provider's specific API requirements [backend/src/routes/aiConfigs.ts:52-123]().

**Provider Probe Logic**

```mermaid
graph TD
    Start["buildProbe(service, provider, url, model, key)"]
    
    CheckProvider{"Provider Type?"}
    
    Gemini["Gemini"]
    OpenAI["OpenAI / Chatfire / OpenRouter"]
    Ali["Alibaba (Ali)"]
    Volc["Volcengine"]
    Mini["MiniMax"]
    Vidu["Vidu"]

    Gemini -->|"POST /v1beta/models/{m}:generateContent"| End
    OpenAI -->|"GET /v1/models"| End
    Ali -->|"POST /api/v1/services/aigc/..."| End
    Volc -->|"POST /api/v3/contents/generations/tasks"| End
    Mini -->|"POST /v1/t2a_v2 (or video/image)"| End
    Vidu -->|"POST /ent/v2/img2video"| End

    End["Return { method, url, headers, body }"]
```

**Sources:** [backend/src/routes/aiConfigs.ts:52-123](), [backend/src/services/adapters/url.ts:1-15]()

---

## AI Agents (Mastra Integration)

Huobao Drama utilizes the Mastra framework to orchestrate complex AI workflows. There are 5 built-in agents, each assigned a specific role in the drama production pipeline [README.md:91-101]().

| Agent ID | Responsibility |
|----------|----------------|
| `script_rewriter` | Converts raw novels/text into formatted drama scripts |
| `extractor` | Identifies characters and scenes from scripts, handling deduplication |
| `storyboard_breaker` | Breaks scripts down into individual visual storyboard sequences |
| `voice_assigner` | Automatically assigns TTS voices to characters based on descriptions |
| `grid_prompt_generator` | Generates specialized prompts for character/scene/grid image generation |

These agents are configured via the `agent_configs` table, which links an agent type to a specific AI model (e.g., `gemini-3-pro-preview`) [backend/src/routes/aiConfigs.ts:18-26]().

**Sources:** [backend/src/db/schema.ts:180-190](), [README.md:91-101]()

---

## Service Capabilities

### Text & Image Generation
- **Text**: Primarily uses OpenAI-compatible endpoints or Gemini. Supports system prompts and structured output for extraction.
- **Image**: Supports DALL-E (OpenAI), Gemini, and Chatfire. Handles both single image generation and the "Grid Image" system for consistent character/scene generation.

### Video & Audio Generation
- **Video**: Supports asynchronous generation with polling. Providers include MiniMax, Volcengine (Doubao-Seedance), Vidu, and Alibaba.
- **Audio (TTS)**: Primarily integrated with MiniMax for high-quality character voice synthesis [backend/src/routes/aiConfigs.ts:15]().

**Sources:** [README.md:103-110](), [backend/src/routes/aiConfigs.ts:11-16]()

---

