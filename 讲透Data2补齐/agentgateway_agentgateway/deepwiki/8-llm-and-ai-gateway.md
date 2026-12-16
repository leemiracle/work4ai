<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 8 LLM and AI Gateway · fetched 2026-11-22 -->

# LLM and AI Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/llm/mod.rs](crates/agentgateway/src/llm/mod.rs)
- [crates/agentgateway/src/llm/model_router.rs](crates/agentgateway/src/llm/model_router.rs)
- [crates/agentgateway/src/llm/tests.rs](crates/agentgateway/src/llm/tests.rs)
- [crates/agentgateway/tests/tests/llm.rs](crates/agentgateway/tests/tests/llm.rs)

</details>



The `agentgateway` project provides a unified data plane gateway interface to diverse LLM and AI service providers, enabling policy-driven routing, request and response translation, token accounting, and observability capabilities [crates/agentgateway/src/llm/mod.rs:10-15](). This gateway acts as an AI/LLM data plane that abstracts multiple backend implementations behind a consistent interface while enforcing security, rate limiting, and content policies.

This page outlines the high-level architecture and capabilities of the LLM and AI Gateway subsystem. Detailed technical explanations and implementation specifics reside in dedicated child pages referenced throughout.

Sources: [crates/agentgateway/src/llm/mod.rs:10-15]()

---

## Overview

At its core, the gateway supports:

- **Provider Abstraction**: The `AIProvider` enum and related abstractions unify multiple LLM backends (OpenAI, Anthropic, Gemini, Vertex AI, AWS Bedrock, Azure, Copilot, and custom implementations) under a common interface [crates/agentgateway/src/llm/mod.rs:152-162]().
- **Format Translation**: Automatically converts LLM requests and responses between diverse provider formats using `RequestType` and `ResponseType` traits [crates/agentgateway/src/llm/mod.rs:10-15]().
- **AI-specific Policies**: Model aliasing, prompt enrichment, filtering, and runtime guardrails manage content safety and moderation [crates/agentgateway/src/llm/model_router.rs:38-44]().
- **Token Counting and Rate Limiting**: Client-side tokenization using `tiktoken-rs` provides accurate token cost estimation [crates/agentgateway/src/llm/mod.rs:9-9]().
- **Streaming Response Handling**: Server-Sent Events (SSE) streaming responses are supported with real-time token extraction and streaming guardrails [crates/agentgateway/src/llm/mod.rs:47-47]().
- **Virtual Models and Model Routing**: Weighted or conditional failover routing via `ModelRoute` and `VirtualModelRouting` [crates/agentgateway/src/llm/model_router.rs:20-36]().

Sources: [crates/agentgateway/src/llm/mod.rs:9-15](), [crates/agentgateway/src/llm/mod.rs:47-47](), [crates/agentgateway/src/llm/mod.rs:152-162](), [crates/agentgateway/src/llm/model_router.rs:20-44]()

---

## Core Components and Data Flow

Title: "LLMRequestProcessingDataFlowBridge"
```mermaid
graph TB
    HTTPRequest[""HTTPRequest (/v1/chat/completions)""] --> ClassifyRoute[""llm::model_router::serving_endpoint()""]
    ClassifyRoute --> AIBackend[""llm::AIBackend::select_provider()""]
    AIBackend --> NamedAIProvider[""llm::NamedAIProvider""]
    NamedAIProvider --> AIProvider[""llm::AIProvider Enum (OpenAI, Anthropic, Bedrock)""]
    AIProvider --> FormatTranslation[""Request/Response Translation (RequestType & ResponseType)""]
    FormatTranslation --> Telemetry[""Telemetry & Metrics (GenAILabels)""]
```
**Data Flow from Natural Language Space to Code Entity Space**

Sources: [crates/agentgateway/src/llm/mod.rs:80-131](), [crates/agentgateway/src/llm/model_router.rs:196-203]()

---

## 8.1 AI Gateway Architecture

The central orchestration entity translating AI gateway requests and managing backends is the `AIBackend` struct. It holds an `EndpointSet` of `NamedAIProvider` instances, each representing a unique name-bound provider endpoint [crates/agentgateway/src/llm/mod.rs:80-86](). Backend selection within `AIBackend::select_provider()` employs load balancing strategies over weighted or partitioned endpoints [crates/agentgateway/src/llm/mod.rs:101-131]().

For detailed architectural design, see [AI Gateway Architecture](#8.1).

Sources: [crates/agentgateway/src/llm/mod.rs:80-131]()

---

## 8.2 Provider Abstraction Layer

The `AIProvider` enum encapsulates backend-specific implementations, including OpenAI, Anthropic, Gemini, Vertex AI, AWS Bedrock, Azure OpenAI, Copilot, and Custom providers [crates/agentgateway/src/llm/mod.rs:152-162](). Each variant wraps request and response processing logic specific to the service's API and protocol.

For detailed provider design and implementations, see [Provider Abstraction Layer](#8.2).

Sources: [crates/agentgateway/src/llm/mod.rs:152-162]()

---

## 8.3 Request Format Translation

LLM requests arrive in various structural forms depending on the target provider and model type. The gateway uses the `RequestType` trait implemented per format to guide normalized request conversion and provider-specific payload marshaling [crates/agentgateway/src/llm/mod.rs:10-15]().

For comprehensive implementation details and golden test cases, see [Request Format Translation](#8.3).

Sources: [crates/agentgateway/src/llm/mod.rs:10-15]()

---

## 8.4 Response Format Translation

Upon receiving backend responses, the gateway applies the `ResponseType` trait to extract completion text, tool calls, token usage, and cost data, normalizing streaming and non-streaming responses into `LLMResponse` [crates/agentgateway/src/llm/mod.rs:10-15]().

For detailed conversions, streaming adaptations, and response normalization, see [Response Format Translation](#8.4).

Sources: [crates/agentgateway/src/llm/mod.rs:10-15]()

---

## 8.5 AI Policies and Prompt Guards

The gateway applies policies via `policy::Policy` to map wildcard model aliases, enforce prompt enrichment or redaction rules, and apply guardrails [crates/agentgateway/src/llm/mod.rs:19-19](). Built-in features cover PII detection, redaction, and streaming guardrail evaluation [crates/agentgateway/src/llm/mod.rs:47-47]().

For details on guard mechanisms, PII detection, and moderation, see [AI Policies and Prompt Guards](#8.5).

Sources: [crates/agentgateway/src/llm/mod.rs:19-19](), [crates/agentgateway/src/llm/mod.rs:47-47]()

---

## 8.6 Token Counting and Rate Limiting

Accurate token counting is vital for cost estimation and enforcing token-based rate limits. The gateway relies on `tiktoken-rs` via `agent_llm` for BPE tokenization and reconciling estimated tokens with actual usage returned by providers [crates/agentgateway/src/llm/mod.rs:9-15](), [crates/agentgateway/src/llm/tests.rs:67-80]().

For in-depth token counting logic and rate limit application, see [Token Counting and Rate Limiting](#8.6).

Sources: [crates/agentgateway/src/llm/mod.rs:9-15](), [crates/agentgateway/src/llm/tests.rs:67-80]()

---

## 8.7 Streaming Response Handling

Streaming AI responses use Server-Sent Events (SSE) for incremental content delivery. The gateway parses SSE chunks progressively, extracts real-time token counts, and integrates with `GuardedSseBody` for continuous guardrail evaluation [crates/agentgateway/src/llm/mod.rs:47-47]().

For comprehensive streaming handling details, see [Streaming Response Handling](#8.7).

Sources: [crates/agentgateway/src/llm/mod.rs:47-47]()

---

## 8.8 AWS AgentCore Integration

Agentgateway supports AWS Bedrock integration via specialized backend types encapsulated in `BedrockProvider`, managing AWS-specific source credentials caching and assume-role workflows [crates/agentgateway/src/llm/mod.rs:164-183]().

For details on Bedrock backend type, ARN parsing, and JWT forwarding, see [AWS AgentCore Integration](#8.8).

Sources: [crates/agentgateway/src/llm/mod.rs:164-183]()

---

## 8.9 InferencePool and Endpoint Picker Integration

The gateway routes requests to `InferencePool`s through the `Custom` provider type, enabling endpoint picker protocol (EPP) integrations and Gateway API inference extensions [crates/agentgateway/src/llm/mod.rs:161-161]().

For more information on InferencePool support and related integration, see [InferencePool and Endpoint Picker Integration](#8.9).

Sources: [crates/agentgateway/src/llm/mod.rs:161-161]()

---

## 8.10 Model Cost Catalog

Model pricing, cost per token, and usage projection are managed inside `ModelCatalog`, which feeds observability metrics for real-time cost accounting [crates/agentgateway/src/llm/mod.rs:43-43]().

For cost tracking mechanics and catalog details, see [Model Cost Catalog](#8.10).

Sources: [crates/agentgateway/src/llm/mod.rs:43-43]()

---

## 8.11 Virtual Models and Model Routing

Virtual model definitions combine, weigh, and conditionally route requests across physical models. Implemented via `ModelRoute` and `VirtualModelRouting`, this mechanism supports advanced model selection and semantic routing [crates/agentgateway/src/llm/model_router.rs:20-36](), [crates/agentgateway/src/llm/model_router.rs:177-192]().

For in-depth virtual model and routing information, see [Virtual Models and Model Routing](#8.11).

Sources: [crates/agentgateway/src/llm/model_router.rs:20-36](), [crates/agentgateway/src/llm/model_router.rs:177-192]()

---

## Core Data Structures

Title: "LLMSubsystemClassDefinitionsBridge"
```mermaid
classDiagram
    class AIBackend {
        +EndpointSet~NamedAIProvider~ providers
        +select_provider(affinity_key)
    }
    class NamedAIProvider {
        +Strng name
        +AIProvider provider
        +bool tokenize
    }
    class AIProvider {
        <<enumeration>>
        OpenAI
        Gemini
        Vertex
        Anthropic
        Bedrock
        Azure
        Copilot
        Custom
    }
    class ModelRoute {
        +String name
        +ModelVisibility visibility
        +RouteBackendReference backend
    }

    AIBackend *-- NamedAIProvider
    NamedAIProvider *-- AIProvider
```
**Mapping Natural Language Concepts to Code Entities (`AIBackend`, `NamedAIProvider`, `AIProvider`, `ModelRoute`)**

Sources: [crates/agentgateway/src/llm/mod.rs:80-162](), [crates/agentgateway/src/llm/model_router.rs:20-36]()

---

For comprehensive technical details and implementation guidance, please see the child pages:
- [AI Gateway Architecture](#8.1)
- [Provider Abstraction Layer](#8.2)
- [Request Format Translation](#8.3)
- [Response Format Translation](#8.4)
- [AI Policies and Prompt Guards](#8.5)
- [Token Counting and Rate Limiting](#8.6)
- [Streaming Response Handling](#8.7)
- [AWS AgentCore Integration](#8.8)
- [InferencePool and Endpoint Picker Integration](#8.9)
- [Model Cost Catalog](#8.10)
- [Virtual Models and Model Routing](#8.11)

---
# End of Section 8 — LLM and AI Gateway

---

