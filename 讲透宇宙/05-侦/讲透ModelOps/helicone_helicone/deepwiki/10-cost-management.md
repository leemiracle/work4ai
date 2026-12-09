<!-- source: DeepWiki mcp.deepwiki.com · repo helicone/helicone · page 10 Cost Management · fetched 2026-11-28 -->

# Cost Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bifrost/packages/cost/providers/mappings.ts](bifrost/packages/cost/providers/mappings.ts)
- [bifrost/packages/cost/providers/openai/index.ts](bifrost/packages/cost/providers/openai/index.ts)
- [packages/__tests__/cost/ensureOnlyOne.test.ts](packages/__tests__/cost/ensureOnlyOne.test.ts)
- [packages/cost/providers/mappings.ts](packages/cost/providers/mappings.ts)
- [packages/cost/providers/openai/index.ts](packages/cost/providers/openai/index.ts)
- [packages/cost/providers/openrouter/index.ts](packages/cost/providers/openrouter/index.ts)
- [web/packages/common/auth/server/HeliconeAuthClient.ts](web/packages/common/auth/server/HeliconeAuthClient.ts)
- [web/packages/cost/providers/mappings.ts](web/packages/cost/providers/mappings.ts)
- [web/packages/cost/providers/mistral/index.ts](web/packages/cost/providers/mistral/index.ts)
- [web/packages/cost/providers/openai/index.ts](web/packages/cost/providers/openai/index.ts)
- [worker/src/packages/cost/providers/mappings.ts](worker/src/packages/cost/providers/mappings.ts)
- [worker/src/packages/cost/providers/mistral/index.ts](worker/src/packages/cost/providers/mistral/index.ts)
- [worker/src/packages/cost/providers/openai/index.ts](worker/src/packages/cost/providers/openai/index.ts)
- [worker/src/routers/gatewayRouter.ts](worker/src/routers/gatewayRouter.ts)

</details>



This document covers Helicone's cost management system, which tracks and calculates LLM usage costs across multiple providers. The system automatically detects providers based on request URLs, applies model-specific pricing, and calculates costs based on token usage for observability and billing purposes.

For information about general request observability features, see [Request Observability](#6). For billing integration and subscription management, see [Authentication & Organizations](#5.2).

## Architecture Overview

The cost management system operates across three main components: provider detection in the Worker proxy, cost calculation engines, and pricing data management. The system supports over 20 different LLM providers with model-specific pricing.

```mermaid
graph TB
    subgraph "Worker Proxy Layer"
        GatewayRouter["gatewayRouter.ts"]
        ProviderDetection["getProviderFromTargetUrl()"]
        RequestInterception["Request Interception"]
    end
    
    subgraph "Cost Calculation Engine"
        MappingsWeb["web/.../mappings.ts"]
        MappingsWorker["worker/.../mappings.ts"]
        MappingsPackages["packages/.../mappings.ts"]
        ClickhousePriceCalc["clickhousePriceCalc()"]
    end
    
    subgraph "Provider-Specific Pricing"
        OpenAIProvider["openAIProvider"]
        AnthropicProvider["anthropicProvider"]
        GoogleProvider["googleProvider"]
        OtherProviders["20+ Other Providers"]
    end
    
    subgraph "Data Storage"
        PostgreSQL[("PostgreSQL<br/>Metadata")]
        ClickHouse[("ClickHouse<br/>Analytics")]
        TokenUsage["Token Usage Data"]
    end
    
    RequestInterception --> ProviderDetection
    ProviderDetection --> GatewayRouter
    GatewayRouter --> MappingsWorker
    
    MappingsWeb --> ClickhousePriceCalc
    MappingsWorker --> OpenAIProvider
    MappingsWeb --> AnthropicProvider
    MappingsPackages --> GoogleProvider
    
    ClickhousePriceCalc --> ClickHouse
    TokenUsage --> ClickHouse
    TokenUsage --> PostgreSQL
```

**Provider Detection and Cost Calculation Flow**

Sources: [worker/src/routers/gatewayRouter.ts:79-166](), [worker/src/packages/cost/providers/mappings.ts:107-251](), [web/packages/cost/providers/mappings.ts:107-251]()

## Provider Detection System

The system uses URL pattern matching to automatically detect LLM providers from request URLs. Each provider is defined with a regex pattern and associated cost data.

```mermaid
graph LR
    subgraph "URL Patterns"
        OpenAIPattern["openAiPattern<br/>/^https:\/\/api\.openai\.com/"]
        AnthropicPattern["anthropicPattern<br/>/^https:\/\/api\.anthropic\.com/"]
        AzurePattern["azurePattern<br/>Azure OpenAI endpoints"]
        GooglePattern["googleapis<br/>Google AI endpoints"]
    end
    
    subgraph "Provider Detection"
        GetProvider["getProviderFromTargetUrl()"]
        ProvidersArray["providers[]"]
        PatternTest["pattern.test()"]
    end
    
    subgraph "Provider Objects"
        OpenAIObj["OPENAI Provider"]
        AnthropicObj["ANTHROPIC Provider"]
        AzureObj["AZURE Provider"]
        GoogleObj["GOOGLE Provider"]
    end
    
    OpenAIPattern --> GetProvider
    AnthropicPattern --> GetProvider
    AzurePattern --> GetProvider
    GooglePattern --> GetProvider
    
    GetProvider --> ProvidersArray
    ProvidersArray --> PatternTest
    PatternTest --> OpenAIObj
    PatternTest --> AnthropicObj
    PatternTest --> AzureObj
    PatternTest --> GoogleObj
```

**Provider URL Pattern Matching System**

The `providers` array in `mappings.ts` contains provider definitions with regex patterns for URL matching:

| Provider | Pattern Example | Cost Data |
|----------|----------------|-----------|
| `OPENAI` | `^https://api\.openai\.com` | Full model pricing |
| `ANTHROPIC` | `^https://api\.anthropic\.com` | Claude model costs |
| `AZURE` | Azure OpenAI domains | Inherits OpenAI pricing |
| `GOOGLE` | `googleapis\.com` | Gemini model pricing |

Sources: [worker/src/routers/gatewayRouter.ts:152-166](), [worker/src/packages/cost/providers/mappings.ts:27-70](), [worker/src/packages/cost/providers/mappings.ts:107-251]()

## Cost Calculation Framework

The cost calculation system processes token usage data using provider-specific pricing models. Costs are calculated based on prompt tokens, completion tokens, and specialized token types like audio and cache tokens.

```mermaid
graph TB
    subgraph "Token Types"
        PromptTokens["prompt_token"]
        CompletionTokens["completion_token"]
        AudioTokens["prompt_audio_token<br/>completion_audio_token"]
        CacheTokens["prompt_cache_read_token<br/>prompt_cache_write_tokens"]
    end
    
    subgraph "Model Cost Structure"
        ModelRow["ModelRow"]
        ModelOperator["model.operator<br/>(equals/includes)"]
        ModelValue["model.value<br/>(model name)"]
        CostObject["cost: { ... }"]
    end
    
    subgraph "Cost Calculation"
        ClickhouseCalc["clickhousePriceCalc()"]
        CaseStatements["CASE WHEN statements"]
        TokenMultiplication["token_count * price_per_token"]
        SumAggregation["SUM() aggregation"]
    end
    
    PromptTokens --> CostObject
    CompletionTokens --> CostObject
    AudioTokens --> CostObject
    CacheTokens --> CostObject
    
    ModelOperator --> ModelRow
    ModelValue --> ModelRow
    CostObject --> ModelRow
    
    ModelRow --> ClickhouseCalc
    ClickhouseCalc --> CaseStatements
    CaseStatements --> TokenMultiplication
    TokenMultiplication --> SumAggregation
```

**Cost Calculation Engine Architecture**

The `ModelRow` interface defines pricing for each model with different token types:

```typescript
// Example from OpenAI provider
{
  model: {
    operator: "equals",
    value: "gpt-4o",
  },
  cost: {
    prompt_token: 0.000005,
    completion_token: 0.000015,
  },
  showInPlayground: true,
}
```

Sources: [web/packages/cost/providers/openai/index.ts:8-695](), [worker/src/packages/cost/providers/openai/index.ts:8-695](), [packages/__tests__/cost/ensureOnlyOne.test.ts:30-33]()

## Provider-Specific Implementation

Each provider implements its own cost structure through dedicated provider files. The system supports fine-grained pricing for different model variants and token types.

### OpenAI Provider Implementation

```mermaid
graph TB
    subgraph "OpenAI Models"
        GPT4["gpt-4<br/>$0.03/1k prompt<br/>$0.06/1k completion"]
        GPT4O["gpt-4o<br/>$0.005/1k prompt<br/>$0.015/1k completion"]
        GPT4OMini["gpt-4o-mini<br/>$0.00015/1k prompt<br/>$0.0006/1k completion"]
        O1Models["o1-preview, o1-mini<br/>Higher reasoning costs"]
    end
    
    subgraph "Special Features"
        VisionModels["Vision Models<br/>gpt-4-vision-preview"]
        EmbeddingModels["Embedding Models<br/>text-embedding-ada-002"]
        RealtimeModels["Realtime Models<br/>Audio token pricing"]
        CacheTokens["Cache Token Support<br/>prompt_cache_read_token"]
    end
    
    subgraph "Model Details"
        ModelDetailsMap["ModelDetailsMap"]
        SearchTerms["searchTerms[]"]
        Benchmarks["benchmarks{}"]
        Capabilities["capabilities[]"]
    end
    
    GPT4 --> ModelDetailsMap
    GPT4O --> ModelDetailsMap
    VisionModels --> ModelDetailsMap
    RealtimeModels --> CacheTokens
    
    ModelDetailsMap --> SearchTerms
    ModelDetailsMap --> Benchmarks
    ModelDetailsMap --> Capabilities
```

**OpenAI Provider Cost and Model Structure**

The OpenAI provider includes detailed model information beyond just pricing:

- **Model Variants**: Different pricing for base models, fine-tuned versions, and dated releases
- **Token Types**: Support for audio tokens in realtime models and cache tokens for optimization
- **Model Details**: Comprehensive metadata including benchmarks, capabilities, and recommendations

Sources: [web/packages/cost/providers/openai/index.ts:8-1195](), [worker/src/packages/cost/providers/openai/index.ts:8-1195]()

### Multi-Provider Support

```mermaid
graph LR
    subgraph "Provider Integrations"
        OpenAI["openAIProvider<br/>50+ models"]
        Anthropic["anthropicProvider<br/>Claude variants"]
        Google["googleProvider<br/>Gemini models"]
        Azure["azureCosts<br/>+ OpenAI costs"]
    end
    
    subgraph "Specialized Providers"
        Mistral["mistralCosts<br/>Mistral models"]
        Groq["groqCosts<br/>Fast inference"]
        Together["togetherAICosts<br/>Open source models"]
        AWS["awsBedrockCosts<br/>Bedrock models"]
    end
    
    subgraph "Aggregation"
        AllCosts["allCosts = providers.flatMap()"]
        PlaygroundModels["playgroundModels<br/>showInPlayground filter"]
        ModelNames["modelNames array"]
    end
    
    OpenAI --> AllCosts
    Anthropic --> AllCosts
    Google --> AllCosts
    Azure --> AllCosts
    Mistral --> AllCosts
    Groq --> AllCosts
    Together --> AllCosts
    AWS --> AllCosts
    
    AllCosts --> PlaygroundModels
    AllCosts --> ModelNames
```

**Multi-Provider Cost Integration**

The system aggregates costs from all providers into unified data structures:

- `allCosts`: Combined array of all provider cost definitions
- `playgroundModels`: Models available in the testing playground
- `modelNames`: Complete list of supported model names for validation

Sources: [web/packages/cost/providers/mappings.ts:277-288](), [worker/src/packages/cost/providers/mappings.ts:277-288]()

## ClickHouse Cost Calculation

The system generates complex SQL queries for ClickHouse to calculate costs efficiently at query time rather than storing pre-calculated values.

```mermaid
graph TB
    subgraph "Query Generation"
        ClickhousePriceCalc["clickhousePriceCalc(table)"]
        TableParam["table parameter<br/>(request_response_log)"]
        ProviderCases["Provider CASE statements"]
    end
    
    subgraph "Cost Calculation Logic"
        ProviderSwitch["WHEN provider = 'OPENAI'"]
        ModelSwitch["WHEN model ILIKE 'gpt-4'"]
        TokenMath["price * prompt_tokens + price * completion_tokens"]
        SumAggregation["SUM() wrapper"]
    end
    
    subgraph "Performance Considerations"
        QuerySize["Query size < 220KiB limit"]
        MaxQuerySize["ClickHouse max_query_size"]
        OptimizationStrategies["Materialized columns<br/>Pre-calculated costs<br/>Aggregation-first approach"]
    end
    
    ClickhousePriceCalc --> TableParam
    TableParam --> ProviderCases
    ProviderCases --> ProviderSwitch
    ProviderSwitch --> ModelSwitch
    ModelSwitch --> TokenMath
    TokenMath --> SumAggregation
    
    SumAggregation --> QuerySize
    QuerySize --> MaxQuerySize
    MaxQuerySize --> OptimizationStrategies
```

**ClickHouse Query Generation and Performance**

The cost calculation generates massive CASE statements for each provider and model combination. The test suite ensures queries stay under ClickHouse's 256 KiB limit.

Example structure:
```sql
CASE
  WHEN (provider = 'OPENAI') THEN (
    CASE
      WHEN (model ILIKE 'gpt-4o') THEN 5000 * prompt_tokens + 15000 * completion_tokens
      WHEN (model ILIKE 'gpt-4') THEN 30000 * prompt_tokens + 60000 * completion_tokens
      ...
    END
  )
  WHEN (provider = 'ANTHROPIC') THEN (...)
END
```

Sources: [packages/__tests__/cost/ensureOnlyOne.test.ts:17-33](), [packages/cost/index.ts:3]()

## Gateway Integration

The cost management system integrates with the gateway router to track provider usage and apply cost calculations to proxied requests.

```mermaid
graph TB
    subgraph "Request Flow"
        IncomingRequest["Incoming LLM Request"]
        TargetURL["Helicone-Target-Url header"]
        ProviderDetection["getProvider()"]
        RateLimiting["rateLimitUnapprovedDomains()"]
    end
    
    subgraph "Provider Resolution"
        URLValidation["validateURL()"]
        DomainApproval["isApprovedDomain()"]
        PatternMatching["providers.find(pattern.test)"]
        ProviderResult["Provider object with costs"]
    end
    
    subgraph "Cost Context"
        ProxyForwarder["proxyForwarder()"]
        RequestLogging["Request/Response logging"]
        TokenExtraction["Extract token counts"]
        CostCalculation["Apply provider costs"]
    end
    
    IncomingRequest --> TargetURL
    TargetURL --> ProviderDetection
    ProviderDetection --> URLValidation
    URLValidation --> DomainApproval
    DomainApproval --> PatternMatching
    PatternMatching --> ProviderResult
    
    ProviderResult --> RateLimiting
    RateLimiting --> ProxyForwarder
    ProxyForwarder --> RequestLogging
    RequestLogging --> TokenExtraction
    TokenExtraction --> CostCalculation
```

**Gateway Router Cost Integration**

The `gatewayRouter` identifies providers and passes cost context through the proxy forwarding pipeline:

1. **URL Analysis**: Extract target URL from headers or fallback configuration
2. **Provider Matching**: Use regex patterns to identify LLM provider
3. **Rate Limiting**: Apply limits for unapproved domains (10K requests/day)
4. **Cost Context**: Pass provider information for downstream cost calculation

Sources: [worker/src/routers/gatewayRouter.ts:79-194](), [worker/src/routers/gatewayRouter.ts:22-24](), [worker/src/routers/gatewayRouter.ts:239-280]()

## Model Playground Integration

The cost system provides model availability data for the testing playground, filtering models based on the `showInPlayground` flag.

```mermaid
graph LR
    subgraph "Model Filtering"
        AllProviders["providers[]"]
        CostFilter["costs?.filter(showInPlayground)"]
        ModelExtraction["map(cost.model.value)"]
        PlaygroundModels["playgroundModels[]"]
    end
    
    subgraph "Playground Data"
        ModelName["model.name"]
        ProviderName["model.provider"]
        ModelCount["417 playground models"]
    end
    
    subgraph "Provider Distribution"
        OpenAIModels["50+ OpenAI models"]
        AnthropicModels["7 Claude variants"]
        AzureModels["Azure + OpenAI models"]
        OtherProviders["20+ other providers"]
    end
    
    AllProviders --> CostFilter
    CostFilter --> ModelExtraction
    ModelExtraction --> PlaygroundModels
    
    PlaygroundModels --> ModelName
    PlaygroundModels --> ProviderName
    PlaygroundModels --> ModelCount
    
    ModelCount --> OpenAIModels
    ModelCount --> AnthropicModels
    ModelCount --> AzureModels
    ModelCount --> OtherProviders
```

**Playground Model Availability System**

The playground uses filtered model data to present available models for testing:

- **Filtering Logic**: Only models with `showInPlayground: true` are available
- **Provider Context**: Each model includes its provider for proper routing
- **Cost Awareness**: Users can see relative costs when selecting models

Sources: [web/packages/cost/providers/mappings.ts:253-270](), [packages/__tests__/cost/ensureOnlyOne.test.ts:35-420]()

---

