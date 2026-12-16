<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 2 Core SDK · fetched 2026-11-13 -->

# Core SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/__init__.py](litellm/__init__.py)
- [litellm/constants.py](litellm/constants.py)
- [litellm/cost_calculator.py](litellm/cost_calculator.py)
- [litellm/litellm_core_utils/get_llm_provider_logic.py](litellm/litellm_core_utils/get_llm_provider_logic.py)
- [litellm/litellm_core_utils/get_supported_openai_params.py](litellm/litellm_core_utils/get_supported_openai_params.py)
- [litellm/litellm_core_utils/litellm_logging.py](litellm/litellm_core_utils/litellm_logging.py)
- [litellm/litellm_core_utils/llm_cost_calc/utils.py](litellm/litellm_core_utils/llm_cost_calc/utils.py)
- [litellm/llms/openai_like/providers.json](litellm/llms/openai_like/providers.json)
- [litellm/main.py](litellm/main.py)
- [litellm/model_prices_and_context_window_backup.json](litellm/model_prices_and_context_window_backup.json)
- [litellm/provider_endpoints_support_backup.json](litellm/provider_endpoints_support_backup.json)
- [litellm/proxy/_new_secret_config.yaml](litellm/proxy/_new_secret_config.yaml)
- [litellm/proxy/_types.py](litellm/proxy/_types.py)
- [litellm/proxy/common_request_processing.py](litellm/proxy/common_request_processing.py)
- [litellm/proxy/litellm_pre_call_utils.py](litellm/proxy/litellm_pre_call_utils.py)
- [litellm/proxy/proxy_server.py](litellm/proxy/proxy_server.py)
- [litellm/proxy/public_endpoints/provider_create_fields.json](litellm/proxy/public_endpoints/provider_create_fields.json)
- [litellm/proxy/schema.prisma](litellm/proxy/schema.prisma)
- [litellm/proxy/utils.py](litellm/proxy/utils.py)
- [litellm/router.py](litellm/router.py)
- [litellm/types/router.py](litellm/types/router.py)
- [litellm/types/utils.py](litellm/types/utils.py)
- [litellm/utils.py](litellm/utils.py)
- [model_prices_and_context_window.json](model_prices_and_context_window.json)
- [provider_endpoints_support.json](provider_endpoints_support.json)
- [pyproject.toml](pyproject.toml)
- [tests/code_coverage_tests/check_licenses.py](tests/code_coverage_tests/check_licenses.py)
- [tests/code_coverage_tests/liccheck.ini](tests/code_coverage_tests/liccheck.ini)
- [tests/code_coverage_tests/license_cache.json](tests/code_coverage_tests/license_cache.json)
- [tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py](tests/unit/litellm_core_utils/llm_cost_calc/test_llm_cost_calc_utils.py)
- [tests/unit/litellm_core_utils/test_litellm_logging.py](tests/unit/litellm_core_utils/test_litellm_logging.py)
- [tests/unit/proxy/test_common_request_processing.py](tests/unit/proxy/test_common_request_processing.py)
- [tests/unit/proxy/test_litellm_pre_call_utils.py](tests/unit/proxy/test_litellm_pre_call_utils.py)
- [tests/unit/test_cost_calculator.py](tests/unit/test_cost_calculator.py)
- [tests/unit/test_utils.py](tests/unit/test_utils.py)
- [uv.lock](uv.lock)

</details>



The LiteLLM Core SDK is a Python library that provides a unified interface for calling 100+ language models through a single, OpenAI-compatible API. The SDK enables direct integration of LLM capabilities into Python applications without requiring a separate proxy server or database. It handles provider abstraction, response normalization, token counting, cost calculation, and streaming for all supported providers.

**Scope**: This page provides a high-level overview of the Python SDK for direct LLM integration. For deep technical details, parameter reference, and implementation code, follow the links to each child page below.

## Architecture Overview

The Core SDK operates as a stateless, lightweight wrapper around provider APIs. Unlike proxy deployments, the SDK has no persistent state requirement and can be imported directly into any Python script or application.

Title: LiteLLM SDK Internal Request Flow
```mermaid
graph TB
    subgraph "ApplicationLayer"
        App["Python Application"]
    end
    
    subgraph "LiteLLM_Core_SDK"
        Entry["litellm.completion() / litellm.acompletion()"]
        ProvDetect["get_llm_provider()"]
        Transform["Provider Transformation BaseConfig"]
        HTTP["HTTP Handlers HTTPHandler / AsyncHTTPHandler"]
        Response["Response Normalization convert_to_model_response_object()"]
        Cost["Cost Calculation completion_cost()"]
    end
    
    subgraph "Provider_APIs"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Vertex["Vertex AI API"]
        Bedrock["AWS Bedrock"]
        Others["100+ Providers"]
    end
    
    App --> Entry
    Entry --> ProvDetect
    ProvDetect --> Transform
    Transform --> HTTP
    HTTP --> OpenAI
    HTTP --> Anthropic
    HTTP --> Vertex
    HTTP --> Bedrock
    HTTP --> Others
    OpenAI --> Response
    Anthropic --> Response
    Vertex --> Response
    Bedrock --> Response
    Others --> Response
    Response --> Cost
    Cost --> App
```

Sources: [litellm/main.py:1-201](), [litellm/__init__.py:1-100](), [litellm/utils.py:1-200]()

---

## 2.1. Completion Functions and Core APIs

The SDK exposes top-level functions for chat completions, embeddings, and other operations, supporting both synchronous and asynchronous execution modes via `litellm.completion()` [litellm/main.py:965-1507](), `litellm.acompletion()` [litellm/main.py:374-806](), and `litellm.embedding()` [litellm/main.py:3623-3886](). 

For parameter reference, usage patterns, and exception handling details, see [Completion Functions and Core APIs](#2.1).

Sources: [litellm/main.py:374-1507](), [litellm/utils.py:143-144]()

---

## 2.2. Responses API

LiteLLM includes a unified Responses API (`litellm.responses` / `litellm.aresponses`) designed for multi-turn conversation flows, structured data transformation, and streaming response wrapping. This API is built on the `ResponsesAPIResponse` [litellm/types/llms/openai.py:57-57]() Pydantic model, which provides a consistent structure for handling LLM outputs.

For detailed documentation on the streaming model, transformation layers, and state handling, see [Responses API](#2.2).

Sources: [litellm/litellm_core_utils/litellm_logging.py:101-101](), [litellm/types/llms/openai.py:57-57]()

---

## 2.3. Router and Load Balancing

The `Router` class [litellm/router.py:49-49]() distributes inference requests across multiple LLM deployments and instances. It manages health checks, automatic retries, and high availability by delegating execution logic to the underlying core engine.

Title: Natural Language to Code Entity Mapping for Routing
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        LB["Load Balancer"]
        CoreEngine["Router Engine"]
        Strat["Routing Strategy Selection"]
    end
    
    subgraph "CodeEntitySpace"
        RouterClass["litellm.router.Router"]
        RouterCoreClass["litellm.router_core.RouterCore"]
        StrategyModule["litellm.router_strategy"]
    end
    
    LB --> RouterClass
    CoreEngine --> RouterCoreClass
    Strat --> StrategyModule
```

Sources: [litellm/router.py:1-30](), [litellm/router_core.py:1-20]()

### 2.3.1. Routing Strategies

The router supports advanced deployment selection algorithms, including `simple-shuffle`, `least-busy`, `latency-based`, `usage-based`, complexity router, and auto-router configurations [litellm/constants.py:13-34](). These strategies are defined within the `litellm.router_strategy` module [litellm/router.py:136-152]().

For detailed configuration examples and strategy breakdowns, see [Router and Load Balancing](#2.3).

Sources: [litellm/constants.py:13-34](), [litellm/router.py:49-49](), [litellm/router.py:136-152]()

---

## 2.4. Provider Integrations

LiteLLM normalizes requests and responses across more than 100 LLM providers through a unified abstraction layer.

### 2.4.1. Provider Detection and Model Configuration

The SDK detects target providers using model name prefixes (e.g., `anthropic/claude-3`) and resolves pricing, constraints, and features via `model_prices_and_context_window.json` [model_prices_and_context_window.json:1-41]().

### 2.4.2. Google Vertex AI and Gemini Integration

Covers Google Vertex AI and Google AI Studio integrations, handling message transformations, tool calling, reasoning tokens, and context caching.

### 2.4.3. Anthropic and AWS Bedrock Integration

Covers Anthropic Claude and AWS Bedrock models, parameter mapping, prompt caching breakpoints, and provider-specific configurations.

### 2.4.4. OpenAI and Azure OpenAI Integration

Covers OpenAI and Azure OpenAI endpoints, GPT model parameter transformations, Azure-specific authentication headers, and compatibility layers.

### 2.4.5. Other Provider Families

Surveys additional provider integrations (Databricks, Fireworks, xAI, Ollama, Mistral, openai-like) and shared transformation patterns.

For provider-specific implementation details, see [Provider Integrations](#2.4).

Sources: [model_prices_and_context_window.json:1-41](), [litellm/utils.py:143-144]()

---

## 2.5. Response Handling and Streaming

Response normalization ensures that output from any provider is structured into standard Pydantic models (`ModelResponse` [litellm/types/utils.py:194-194]() and `ModelResponseStream` [litellm/types/utils.py:168-168]()), processing streaming chunks and event payloads uniformly. The `ModelResponse` class is a core component for consistent output across various LLM providers.

For details on chunk parsing and stream transformation wrappers, see [Response Handling and Streaming](#2.5).

Sources: [litellm/types/utils.py:194-195](), [litellm/types/utils.py:168-168]()

---

## 2.6. Cost Calculation and Model Pricing

Cost calculation integrates token counting utilities (`token_counter`) [litellm/utils.py:42-49]() with pricing metadata stored in `model_prices_and_context_window.json` [model_prices_and_context_window.json:1-41](). It tracks input tokens, output tokens, cache read/write costs, and reasoning token expenses [litellm/litellm_core_utils/litellm_logging.py:47-53](). The `CostPerToken` [litellm/types/utils.py:170-177]() TypedDict defines the structure for pricing information.

For detailed documentation on pricing metadata management and billing logic, see [Cost Calculation and Model Pricing](#2.6).

Sources: [model_prices_and_context_window.json:1-41](), [litellm/litellm_core_utils/litellm_logging.py:47-53](), [litellm/utils.py:42-49](), [litellm/types/utils.py:170-177]()

---

## 2.7. Extended SDK APIs

Beyond text completions and embeddings, LiteLLM provides programmatic SDK APIs for image generation (`image_generation()`) [litellm/main.py:2511-2732](), audio transcription (`transcription()`) [litellm/main.py:3055-3246](), video generation, reranking, fine-tuning, batch operations, evaluations, and OCR.

For full API signatures and usage guides, see [Extended SDK APIs](#2.7).

Sources: [litellm/main.py:2511-3246]()

---

