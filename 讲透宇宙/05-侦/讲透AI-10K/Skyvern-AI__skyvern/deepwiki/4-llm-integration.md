<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 4 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/exceptions.py](skyvern/forge/sdk/api/llm/exceptions.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py](skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py)
- [skyvern/forge/sdk/api/llm/ui_tars_response.py](skyvern/forge/sdk/api/llm/ui_tars_response.py)
- [skyvern/forge/sdk/api/llm/utils.py](skyvern/forge/sdk/api/llm/utils.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_llm_output_truncation.py](tests/unit/test_llm_output_truncation.py)

</details>





## Overview

Skyvern's LLM integration provides a comprehensive, multi-provider framework for interacting with large language models in a unified and extensible manner. It abstracts provider-specific details behind common asynchronous API handlers, enabling seamless switching between different LLM providers (e.g., OpenAI, Anthropic, Azure, Bedrock, Gemini) and sophisticated routing strategies.

Key system features include:

- Multi-provider support with a centralized **configuration registry**.
- A **handler factory** that produces asynchronous LLM request-callable functions.
- Integration of **vision-capable models** supporting screenshots.
- Routing with **fallbacks and load balancing** via LiteLLM's router.
- Detailed **resource tracking** for cost and token usage.
- Rich **artifact persistence** for observability and debugging.

This page offers a high-level overview of Skyvern's LLM integration architecture and usage patterns. More detailed technical information is available in these child pages:

- [Configuration and Provider Registry](#4.1)
- [API Handler Factory and Request Flow](#4.2)
- [Router Architecture and Fallback Logic](#4.3)

---

## System Architecture

LLM integration is organized in layered components that separate configuration, handler creation, message processing, and provider communication.

### Component Architecture Diagram: LLM Integration Component Layers

```mermaid
graph TB
    subgraph "Application Layer"
        ForgeAgent["ForgeAgent<br/>forge/agent.py"]
        ActionHandler["ActionHandler<br/>webeye/actions/handler.py"]
        WorkflowService["WorkflowService<br/>sdk/workflow/service.py"]
        ScriptGenerator["ScriptGenerator<br/>sdk/script/generator.py"]
    end
    
    subgraph "Handler Factory"
        LLMAPIHandlerFactory["LLMAPIHandlerFactory<br/>api_handler_factory.py"]
        get_llm_api_handler["get_llm_api_handler()"]
        get_llm_api_handler_with_router["get_llm_api_handler_with_router()"]
        get_override_llm_api_handler["get_override_llm_api_handler()"]
    end
    
    subgraph "Configuration Layer"
        LLMConfigRegistry["LLMConfigRegistry<br/>config_registry.py"]
        LLMConfig["LLMConfig"]
        LLMRouterConfig["LLMRouterConfig"]
        Settings["Settings<br/>config.py"]
    end
    
    subgraph "Message Processing"
        llm_messages_builder["llm_messages_builder()<br/>utils.py:32-153"]
        parse_api_response["parse_api_response()<br/>utils.py:169-213"]
        json_repair["json_repair.loads()"]
    end
    
    subgraph "LiteLLM Layer"
        litellm_acompletion["litellm.acompletion()"]
        litellm_Router["litellm.Router"]
        litellm_completion_cost["litellm.completion_cost()"]
    end
    
    subgraph "Provider APIs"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Azure["Azure OpenAI"]
        Vertex["Vertex AI"]
        Bedrock["AWS Bedrock"]
        Others["Other Providers"]
    end
    
    subgraph "Observability"
        ARTIFACT_MANAGER["app.ARTIFACT_MANAGER<br/>ArtifactManager"]
        DATABASE["app.DATABASE<br/>AgentDB"]
    end
    
    ForgeAgent --> LLMAPIHandlerFactory
    ActionHandler --> LLMAPIHandlerFactory
    WorkflowService --> LLMAPIHandlerFactory
    ScriptGenerator --> LLMAPIHandlerFactory
    
    LLMAPIHandlerFactory --> get_llm_api_handler
    LLMAPIHandlerFactory --> get_llm_api_handler_with_router
    LLMAPIHandlerFactory --> get_override_llm_api_handler
    
    get_llm_api_handler --> LLMConfigRegistry
    get_llm_api_handler_with_router --> LLMConfigRegistry
    
    LLMConfigRegistry --> LLMConfig
    LLMConfigRegistry --> LLMRouterConfig
    LLMConfigRegistry --> Settings
    
    get_llm_api_handler --> llm_messages_builder
    get_llm_api_handler --> parse_api_response
    get_llm_api_handler_with_router --> llm_messages_builder
    get_llm_api_handler_with_router --> parse_api_response
    
    parse_api_response --> json_repair
    
    get_llm_api_handler --> litellm_acompletion
    get_llm_api_handler_with_router --> litellm_Router
    get_llm_api_handler --> litellm_completion_cost
    get_llm_api_handler_with_router --> litellm_completion_cost
    
    litellm_acompletion --> OpenAI
    litellm_acompletion --> Anthropic
    litellm_acompletion --> Azure
    litellm_acompletion --> Vertex
    litellm_acompletion --> Bedrock
    litellm_acompletion --> Others
    
    litellm_Router --> OpenAI
    litellm_Router --> Anthropic
    litellm_Router --> Azure
    litellm_Router --> Vertex
    litellm_Router --> Bedrock
    litellm_Router --> Others
    
    get_llm_api_handler --> ARTIFACT_MANAGER
    get_llm_api_handler --> DATABASE
    get_llm_api_handler_with_router --> ARTIFACT_MANAGER
    get_llm_api_handler_with_router --> DATABASE
```

**Layer Descriptions:**

- **Application Layer:** Core components such as `ForgeAgent`, `ActionHandler`, and the workflow service consume LLM handlers to perform tasks like action generation, selection handling, and code generation.

- **Handler Factory:** Provides factory methods to generate async LLM API handlers. Supports plain single-model handlers and more complex router-based handlers with retries and failover chains.

- **Configuration Layer:** Manages LLM provider registration and configuration via `LLMConfigRegistry`, includes environment-based settings for API keys, model names, and routing parameters.

- **Message Processing:** Utilities to build messages including handling the embedding of screenshots for vision models, and robust response parsing supporting JSON repair.

- **LiteLLM Layer:** A shared abstraction providing asynchronous completion calls, router-based model selection, and cost computation.

- **Observability:** Injects artifact creation and persists token usage and cost info to the database for monitoring and auditability.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-824](), [skyvern/forge/sdk/api/llm/config_registry.py:14-72](), [skyvern/forge/sdk/api/llm/utils.py:18-213](), [skyvern/forge/app.py:36-75]()

---

## Handler Creation and Invocation Flow

### Sequence Diagram: Handler Function Setup and Runtime Request Flow

```mermaid
sequenceDiagram
    participant App["app.py module load"]
    participant Factory["LLMAPIHandlerFactory"]
    participant Registry["LLMConfigRegistry"]
    participant Consumer["ForgeAgent / ActionHandler"]
    participant Handler["async llm_api_handler()"]
    participant LiteLLM["litellm.acompletion()"]
    participant DB["app.DATABASE"]
    
    Note over App,Registry: Setup Phase (Module Import)
    App->>Registry: register_config() calls based on ENABLE_* flags
    Registry->>Registry: Store in internal _configs dictionary
    App->>Factory: get_llm_api_handler(settings.LLM_KEY)
    Factory->>Registry: get_config(llm_key)
    Registry-->>Factory: LLMConfig or LLMRouterConfig
    Factory->>Factory: Create async handler closure with config
    Factory-->>App: Return async LLM handler function
    App->>App: Store in global constants (e.g., LLM_API_HANDLER)
    
    Note over Consumer,DB: Request Phase (Runtime)
    Consumer->>Handler: Call handler(prompt, screenshots, step)
    Handler->>Handler: Build messages via llm_messages_builder()
    Handler->>LiteLLM: Make async LLM call (acompletion)
    LiteLLM-->>Handler: Return ModelResponse
    Handler->>Handler: Extract token usage, calculate cost
    Handler->>DB: Persist metrics (update_step/update_thought)
    Handler->>Handler: Parse API response (parse_api_response)
    Handler-->>Consumer: Return parsed dict or raw response
```

**Important Notes:**

- Handler functions are created once per configured model during module import, caching configuration lookup.  
- The async handler signature matches the `LLMAPIHandler` protocol enabling consistent invocation.  
- Runtime calls manage screenshots for vision models, token extraction, request retries, and observability.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:413-817](), [skyvern/forge/app.py:36-75]()

---

## Request Lifecycle

Each LLM request follows a robust lifecycle encompassing context retrieval, prompt preparation, API invocation, response parsing, token/cost accounting, and artifact logging.

### Sequence Diagram: LLM Request Execution Lifecycle

```mermaid
sequenceDiagram
    participant Consumer["ForgeAgent / ActionHandler"]
    participant Handler["async llm_api_handler()"]
    participant Context["skyvern_context.current()"]
    participant Messages["llm_messages_builder()"]
    participant LiteLLM["litellm.acompletion()"]
    participant Provider["OpenAI / Anthropic / etc"]
    participant Parser["parse_api_response()"]
    participant Artifacts["app.ARTIFACT_MANAGER"]
    participant DB["app.DATABASE"]
    
    Consumer->>Handler: Call handler(prompt, screenshots, step)
    Handler->>Context: Retrieve SkyvernContext (for caching, href_map)
    Context-->>Handler: Context object
    
    Handler->>Artifacts: Create LLM_PROMPT artifact (raw prompt + screenshots)
    Handler->>Messages: Construct messages, encoding screenshots as base64
    Messages-->>Handler: Message list for provider
    
    Handler->>Handler: Optimize parameters (thinking budget, prompt caching)
    Handler->>Artifacts: Create LLM_REQUEST artifact (final request payload)
    
    Handler->>LiteLLM: Call litellm.acompletion() or router.acompletion()
    LiteLLM->>Provider: HTTP API call
    Provider-->>LiteLLM: JSON response
    LiteLLM-->>Handler: ModelResponse
    
    Handler->>Artifacts: Create LLM_RESPONSE artifact (raw LLM output)
    Handler->>Handler: Extract usage tokens and costs
    Handler->>DB: Persist tokens and cost to step/thought
    
    Handler->>Parser: Parse JSON response robustly (json.loads + json_repair)
    Parser-->>Handler: Parsed dictionary
    
    Handler->>Artifacts: Create LLM_RESPONSE_PARSED artifact
    Handler->>Handler: Perform href replacements in response content
    Handler->>Artifacts: Create LLM_RESPONSE_RENDERED artifact
    
    Handler->>Artifacts: Bulk create all artifacts
    Handler-->>Consumer: Return processed LLM output
```

**Lifecycle Highlights:**

- Supports embedding multiple screenshots in vision-capable messages for OpenAI and Anthropic.
- Applies configurable thinking budget optimizations for supported models.
- Injects cached system prompts for caching-enabled models.
- Robust JSON parsing includes fallback strategies to fix malformed LLM outputs.
- Artifacts cover prompt, request, raw response, parsed response, and rendered output for auditability.
- Token and cost tracking integrate with the database for performance monitoring.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:413-821](), [skyvern/forge/sdk/api/llm/utils.py:18-213]()

---

## Key Integration Patterns

### Global Handler Configuration

LLM handlers for various usage scenarios are globally instantiated in [skyvern/forge/app.py:36-75]():

```python
# Primary main loop handler
LLM_API_HANDLER = LLMAPIHandlerFactory.get_llm_api_handler(settings.LLM_KEY)

# Secondary handler for simpler tasks (SVG, simple selections)
SECONDARY_LLM_API_HANDLER = LLMAPIHandlerFactory.get_llm_api_handler(
    settings.SECONDARY_LLM_KEY or settings.LLM_KEY
)

# Specialized handlers for dropdown selection, single-click, extraction, and script generation
SELECT_AGENT_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SELECT_AGENT_LLM_KEY)
    if settings.SELECT_AGENT_LLM_KEY else SECONDARY_LLM_API_HANDLER
)

SINGLE_CLICK_AGENT_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SINGLE_CLICK_AGENT_LLM_KEY)
    if settings.SINGLE_CLICK_AGENT_LLM_KEY else SECONDARY_LLM_API_HANDLER
)

EXTRACTION_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.EXTRACTION_LLM_KEY)
    if settings.EXTRACTION_LLM_KEY else LLM_API_HANDLER
)

SCRIPT_GENERATION_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SCRIPT_GENERATION_LLM_KEY)
    if settings.SCRIPT_GENERATION_LLM_KEY else LLM_API_HANDLER
)
```

Consumers like `ForgeAgent` and `ActionHandler` utilize these handlers for corresponding needs, enabling a multi-tier model approach to optimize latency and cost.

### Runtime Model Override

Handlers can be overridden at runtime to switch LLM models per request, preserving other configuration and experimentation flags:

```python
handler = LLMAPIHandlerFactory.get_override_llm_api_handler(
    override_llm_key="OPENAI_GPT4O_MINI",
    default=app.LLM_API_HANDLER,
)
response = await handler(prompt, screenshots, step)
```

Commonly used in workflow prompt blocks for user-selected LLM models.

### Vision Model Support

Vision-enabled LLMs handle image inputs differently based on provider:

- **OpenAI-style:** Messages include `"type": "image_url"` with base64-encoded PNG data URLs.
- **Anthropic-style:** Messages include `"type": "image"` with base64 `source` dictionaries.

Non-vision models silently discard screenshots.

Sources: [skyvern/forge/app.py:36-75](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:371-383](), [skyvern/forge/sdk/api/llm/utils.py:18-91]()

---

## Router and Fallback System

### Router Configuration

When a registered LLM key corresponds to a router configuration (`LLMRouterConfig`), handlers create a `litellm.Router` instance configured with:

- Model list and metadata (tokens per minute, requests per minute)
- Redis connection info for distributed rate limiting
- Routing strategy and retry/fallback policies

Supported routing strategies include:

- `simple-shuffle`
- `least-busy`
- `usage-based-routing` (v1 & v2)
- `latency-based-routing`

Fallback chains specify primary and fallback model groups, ensuring robust failover.

Example router setup snippet:

```python
router = litellm.Router(
    model_list=[dataclasses.asdict(m) for m in llm_config.model_list],
    redis_host=llm_config.redis_host,
    redis_port=llm_config.redis_port,
    redis_password=llm_config.redis_password,
    routing_strategy=llm_config.routing_strategy,
    fallbacks=[{llm_config.main_model_group: [llm_config.fallback_model_group]}],
    num_retries=llm_config.num_retries,
    retry_after=llm_config.retry_delay_seconds,
    disable_cooldowns=llm_config.disable_cooldowns,
    allowed_fails=llm_config.allowed_fails,
    allowed_fails_policy=llm_config.allowed_fails_policy,
    cooldown_time=llm_config.cooldown_time,
    set_verbose=llm_config.set_verbose,
    enable_pre_call_checks=True,
)
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:190-214](), [skyvern/forge/sdk/api/llm/models.py:24-37]()

---

## Cost and Token Management

### Token Extraction and Cost Attribution

After receiving the model response, the system extracts:

| Token Type         | Source Attribute                                             | Supported Models                             |
|--------------------|--------------------------------------------------------------|----------------------------------------------|
| Input Tokens       | `usage.prompt_tokens`                                         | All                                          |
| Completion Tokens  | `usage.completion_tokens`                                     | All                                          |
| Reasoning Tokens   | `usage.completion_tokens_details.reasoning_tokens`            | O-series (O1, O3, O4), Gemini 2.5/3.0         |
| Cached Tokens      | `usage.prompt_tokens_details.cached_tokens` or fallback to `usage.cache_read_input_tokens` | OpenAI with caching, Vertex/Gemini             |

The system then calculates the cost using `litellm.completion_cost()` (fallbacks to 0 on errors). These metrics are written back to the database:

```python
await app.DATABASE.update_step(
    task_id=step.task_id,
    step_id=step.step_id,
    organization_id=step.organization_id,
    incremental_cost=llm_cost,
    incremental_input_tokens=prompt_tokens,
    incremental_output_tokens=completion_tokens,
    incremental_reasoning_tokens=reasoning_tokens,
    incremental_cached_tokens=cached_tokens,
)
```

For TaskV2 thoughts:

```python
await app.DATABASE.update_thought(
    thought_id=thought.observer_thought_id,
    organization_id=thought.organization_id,
    input_token_count=prompt_tokens,
    output_token_count=completion_tokens,
    thought_cost=llm_cost,
    reasoning_token_count=reasoning_tokens,
    cached_token_count=cached_tokens,
)
```

### Token Extraction and Storage Diagram

```mermaid
graph TB
    subgraph ModelResponse["ModelResponse Object"]
      usage["response.usage"]
      prompt_tokens["prompt_tokens"]
      completion_tokens["completion_tokens"]
      completion_details["completion_tokens_details"]
      prompt_details["prompt_tokens_details"]
      cache_read_tokens["cache_read_input_tokens"]
    end

    usage --> prompt_tokens
    usage --> completion_tokens
    usage --> completion_details
    usage --> prompt_details
    usage --> cache_read_tokens

    prompt_tokens --> ExtractPrompt["Extract prompt_tokens"]
    completion_tokens --> ExtractCompletion["Extract completion_tokens"]
    completion_details --> ExtractReasoning["Extract reasoning_tokens"]
    prompt_details --> ExtractCached["Extract cached_tokens"]
    cache_read_tokens --> FallbackCached["Fallback cached_tokens if zero"]

    ExtractPrompt --> DBUpdateStep["Update DB with token counts and cost"]
    ExtractCompletion --> DBUpdateStep
    ExtractReasoning --> DBUpdateStep
    ExtractCached --> DBUpdateStep
    FallbackCached --> DBUpdateStep
    
    usage --> CostCalculation["Calculate cost with litellm.completion_cost()"]
    CostCalculation --> DBUpdateStep
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:376-429]()

---

## Optimization Features

### Thinking Budget Optimization

Handlers apply constraints on reasoning token budgets to optimize cost and performance. This is configurable and adapts to the specific model:

- **Gemini models** receive exact integer `budget_tokens` parameters.
- **Anthropic models** use `reasoning_effort` flags or structured `thinking` dicts.
- Other reasoning-capable models get budget hints via `reasoning_effort="low"`.

This optimization is applied transparently during request parameter construction.

### Prompt Caching

For OpenAI-style models and Vertex AI, static system prompts can be cached and injected automatically into messages at runtime. This reduces token usage and speeds up processing by reusing known context.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:54-174](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:283-314]()

---

## Related Subsections

This page is a high-level overview. In-depth documentation is available in these child pages:

- **4.1 Configuration and Provider Registry**  
  Covers registration of LLM providers via `LLMConfigRegistry`, environment variable validation, and multi-provider setup including OpenAI, Anthropic, Gemini, Azure, Bedrock.

- **4.2 API Handler Factory and Request Flow**  
  Details the `LLMAPIHandlerFactory` implementations, message formatting functions, prompt and response artifact persistence, request lifecycle, screenshot inclusion, token accounting, error handling, and parsing.

- **4.3 Router Architecture and Fallback Logic**  
  Explains `litellm.Router` configuration and routing strategies, fallback chains, rate limiting, model cooldowns, usage tracking, and router monitoring.

---

# References to Code Locations

- `LLMAPIHandlerFactory` and handlers: [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-824]()
- `LLMConfigRegistry`: [skyvern/forge/sdk/api/llm/config_registry.py:14-72]()
- Configuration dataclasses `LLMConfig`, `LLMRouterConfig`: [skyvern/forge/sdk/api/llm/models.py:20-37]()
- Message and response utils: [skyvern/forge/sdk/api/llm/utils.py:18-213]()
- Global handler initialization: [skyvern/forge/app.py:36-75]()
- Error definitions: [skyvern/forge/sdk/api/llm/exceptions.py:1-79]()
- Vision screenshot formatting: [skyvern/forge/sdk/api/llm/utils.py:18-91]()

---

This completes the overview of Skyvern's LLM Integration subsystem with pointers to configuration, request handling, and routing details in child pages.

---

