<!-- source: DeepWiki mcp.deepwiki.com · repo emcie-co/parlant · page 10 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters/nlp/ollama.md](docs/adapters/nlp/ollama.md)
- [src/parlant/adapters/nlp/anthropic_service.py](src/parlant/adapters/nlp/anthropic_service.py)
- [src/parlant/adapters/nlp/aws_service.py](src/parlant/adapters/nlp/aws_service.py)
- [src/parlant/adapters/nlp/azure_service.py](src/parlant/adapters/nlp/azure_service.py)
- [src/parlant/adapters/nlp/cerebras_service.py](src/parlant/adapters/nlp/cerebras_service.py)
- [src/parlant/adapters/nlp/deepseek_service.py](src/parlant/adapters/nlp/deepseek_service.py)
- [src/parlant/adapters/nlp/gemini_service.py](src/parlant/adapters/nlp/gemini_service.py)
- [src/parlant/adapters/nlp/litellm_service.py](src/parlant/adapters/nlp/litellm_service.py)
- [src/parlant/adapters/nlp/ollama_service.py](src/parlant/adapters/nlp/ollama_service.py)
- [src/parlant/adapters/nlp/openai_service.py](src/parlant/adapters/nlp/openai_service.py)
- [src/parlant/adapters/nlp/snowflake_cortex_service.py](src/parlant/adapters/nlp/snowflake_cortex_service.py)
- [src/parlant/adapters/nlp/together_service.py](src/parlant/adapters/nlp/together_service.py)
- [src/parlant/adapters/nlp/vertex_service.py](src/parlant/adapters/nlp/vertex_service.py)
- [src/parlant/api/authorization.py](src/parlant/api/authorization.py)
- [src/parlant/api/sessions.py](src/parlant/api/sessions.py)
- [src/parlant/core/app_modules/sessions.py](src/parlant/core/app_modules/sessions.py)
- [src/parlant/core/sessions.py](src/parlant/core/sessions.py)
- [tests/api/test_sessions.py](tests/api/test_sessions.py)

</details>



This page covers advanced integration points, security mechanisms, and operational concerns for production Parlant deployments. These topics are intended for platform engineers, DevOps teams, and developers who need to customize Parlant's infrastructure, secure LLM provider integrations, or implement production-grade security.

---

## Overview

Parlant's architecture provides several extension mechanisms and operational controls to bridge the gap between natural language requirements and code execution.

**Infrastructure & Extension:**
- **Dependency Injection Container** - Parlant uses the `lagom.Container` pattern to manage service lifecycles and allow implementation swapping.
- **NLP Service Abstraction** - A unified interface for integrating with diverse LLM providers like OpenAI, Anthropic, Gemini, and local models via Ollama.
- **Authorization Policies** - Pluggable security models that distinguish between development convenience and production hardening.

**Operational Concerns (covered in subsections):**
- **NLP Provider Integration ([NLP Provider Integration](#10.1))** - Details on `NLPService` [src/parlant/core/nlp/service.py:32-67](), `SchematicGenerator` [src/parlant/core/nlp/generation.py:101-140](), and provider-specific adapters.
- **Authorization & Security ([Authorization & Security](#10.2))** - Detailed look at `AuthorizationPolicy` [src/parlant/api/authorization.py:154-174](), operation-based permissions, and rate limiting.
- **Observability & Inspection ([Observability & Inspection](#10.3))** - OpenTelemetry integration, `Tracer` [src/parlant/core/tracer.py:30-45](), and `EngineHooks` for deep system inspection.

---

## NLP Provider Integration

Parlant abstracts LLM interactions through the `NLPService`. This allows the engine to remain provider-agnostic while utilizing advanced features like structured output (JSON mode) and tool calling across different vendors.

### Bridging Natural Language to Code Entities: NLP Space

The following diagram illustrates how high-level NLP requests are mapped to specific provider implementations in the codebase.

**NLP Provider Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Intent / Prompt"]
        SchemaReq["Structured JSON Request"]
    end

    subgraph "Code Entity Space: Core Interfaces"
        NLPService["NLPService Interface<br/>src/parlant/core/nlp/service.py"]
        SchematicGen["SchematicGenerator[T]<br/>src/parlant/core/nlp/generation.py"]
    end

    subgraph "Code Entity Space: Adapters"
        OpenAI["OpenAISchematicGenerator<br/>src/parlant/adapters/nlp/openai_service.py"]
        Anthropic["AnthropicAISchematicGenerator<br/>src/parlant/adapters/nlp/anthropic_service.py"]
        Gemini["GeminiSchematicGenerator<br/>src/parlant/adapters/nlp/gemini_service.py"]
        Ollama["OllamaSchematicGenerator<br/>src/parlant/adapters/nlp/ollama_service.py"]
        LiteLLM["LiteLLMSchematicGenerator<br/>src/parlant/adapters/nlp/litellm_service.py"]
    end

    UserIntent --> NLPService
    SchemaReq --> SchematicGen
    NLPService --> OpenAI
    NLPService --> Anthropic
    NLPService --> Gemini
    NLPService --> Ollama
    NLPService --> LiteLLM
```
**Sources:** [src/parlant/core/nlp/service.py:32-67](), [src/parlant/adapters/nlp/openai_service.py:118-138](), [src/parlant/adapters/nlp/anthropic_service.py:79-91](), [src/parlant/adapters/nlp/gemini_service.py:89-102](), [src/parlant/adapters/nlp/ollama_service.py:152-172](), [src/parlant/adapters/nlp/litellm_service.py:79-101]()

For details on configuring specific providers or implementing a custom one, see [NLP Provider Integration](#10.1).

---

## Authorization & Security

Security in Parlant is handled by the `AuthorizationPolicy`, which intercepts API requests to check for permissions and enforce rate limits.

### Security Architecture

Parlant differentiates between environment types using `DevelopmentAuthorizationPolicy` [src/parlant/api/authorization.py:176-203]() and production-ready policies.

**Authorization Flow**
```mermaid
graph TD
    Request["Incoming FastAPI Request"]
    AuthPolicy["AuthorizationPolicy.authorize()<br/>src/parlant/api/authorization.py"]
    
    subgraph "Permission Check"
        OpEnum["Operation Enum<br/>(e.g., CREATE_AGENT, READ_SESSION)"]
        CheckPerm["check_permission()"]
    end
    
    subgraph "Traffic Control"
        RateLimiter["RateLimiter.check()<br/>src/parlant/api/authorization.py"]
        BasicRL["BasicRateLimiter<br/>(MovingWindow)"]
    end

    Request --> AuthPolicy
    AuthPolicy --> OpEnum
    OpEnum --> CheckPerm
    AuthPolicy --> RateLimiter
    RateLimiter --> BasicRL
```
**Sources:** [src/parlant/api/authorization.py:32-128](), [src/parlant/api/authorization.py:164-169](), [src/parlant/api/authorization.py:205-224]()

### Content Moderation
Parlant supports integration with external moderation services like Lakera Guard to prevent jailbreaks and ensure safety. This is typically configured within the `SessionModule` [src/parlant/core/app_modules/sessions.py:93-100]().

For details on setting up API keys, CORS, and rate limits, see [Authorization & Security](#10.2).

---

## Observability & Inspection

Maintaining reliability in production requires deep visibility into the agent's reasoning process and system health.

### Instrumentation Components

Parlant uses a combination of standard observability tools and custom inspection APIs:

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Tracing** | `Tracer` [src/parlant/core/tracer.py:30-45]() | Track request flow across internal services and LLM calls. |
| **Metrics** | `Meter` [src/parlant/core/meter.py:25-39]() | Monitor token usage, latency, and tool execution success rates. |
| **Health** | `HealthReporter` [src/parlant/core/health.py:25-35]() | Report status of internal components and external dependencies. |
| **Hooks** | `EngineHooks` [src/parlant/core/engines/alpha/engine.py]() | Synchronous callbacks into the engine's processing loop for custom logic. |

### Event Inspection
The `SessionModule` provides methods to wait for specific event states, such as `wait_for_event_completion` [src/parlant/core/app_modules/sessions.py:154-164]() or `wait_for_new_streaming_chunks` [src/parlant/core/app_modules/sessions.py:166-178](), which are critical for building responsive, observable frontends.

For details on OpenTelemetry integration and using the inspection tools, see [Observability & Inspection](#10.3).

---

## Advanced Session Management

In production, sessions often require manual intervention or specific lifecycle controls.

- **Session Modes**: Sessions can be set to `AUTO` or `MANUAL` [src/parlant/core/sessions.py:235-236](). In manual mode, the AI agent will not automatically respond to new events, allowing human agents to take control.
- **Consumption Offsets**: The system tracks `ConsumptionOffsets` [src/parlant/api/sessions.py:123-130]() to ensure clients can resume event streams without missing or duplicating messages.
- **Metadata & Labels**: Sessions support arbitrary `metadata` [src/parlant/core/sessions.py:250-265]() and `labels` [src/parlant/core/app_modules/sessions.py:67-73]() for integration with downstream CRM or analytics systems.

**Sources:** [src/parlant/core/sessions.py:235-265](), [src/parlant/api/sessions.py:123-130](), [src/parlant/core/app_modules/sessions.py:67-73]()

---

