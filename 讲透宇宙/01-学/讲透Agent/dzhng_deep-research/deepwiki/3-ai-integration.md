<!-- source: DeepWiki mcp.deepwiki.com · repo dzhng/deep-research · page 3 AI Integration · fetched 2026-11-13 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ai/providers.ts](src/ai/providers.ts)

</details>



This document provides a comprehensive overview of how the Deep Research system integrates with AI models and providers. It covers the supported AI providers, model configuration, selection logic, and prompt management techniques used to optimize AI interactions across the system.

For information about specific supported models, see [Supported Models and Providers](#3.1). For prompt engineering details, see [Prompt Management](#3.2).

## 1. AI Integration Overview

The Deep Research system leverages large language models (LLMs) throughout the research process for several critical functions:

- Generating search queries based on user input
- Processing and analyzing search results
- Extracting key learnings from content
- Identifying new research directions
- Generating comprehensive final reports

The AI integration layer is designed to abstract provider-specific implementation details, allowing the system to work with different LLM providers through a common interface.

```mermaid
graph TD
    subgraph "Deep Research AI Integration"
        Provider["getModel() Function"] --> |"Select"| Models
        subgraph "Models"
            OpenAI["OpenAI Models"]
            DeepSeek["Fireworks/DeepSeek"]
            Custom["Custom Models"]
        end
        PromptMgmt["trimPrompt() Function"] --> |"Optimize"| Prompts["Prompt Processing"]
    end
    
    ResearchEngine["Deep Research Engine"] --> |"Uses"| Provider
    ResearchEngine --> |"Sends"| Prompts
    
    Config["Environment Variables"] --> |"Configure"| Models
```

Sources: [src/ai/providers.ts:1-98](). This diagram shows the core AI integration components in the Deep Research system and how they relate to each other.

## 2. Supported Providers and Configuration

The system supports three provider configurations through the `providers.ts` module:

1. **OpenAI Provider** - Uses `createOpenAI()` from `@ai-sdk/openai`
2. **Fireworks Provider** - Uses `createFireworks()` from `@ai-sdk/fireworks`
3. **Custom Models** - OpenAI-compatible endpoints via custom configuration

Configuration is handled through environment variables:

| Environment Variable | Purpose | Default/Example | Code Reference |
|---------------------|---------|-----------------|----------------|
| `OPENAI_KEY` | OpenAI API authentication | Required for OpenAI | [src/ai/providers.ts:13]() |
| `OPENAI_ENDPOINT` | Custom OpenAI-compatible endpoint | `https://api.openai.com/v1` | [src/ai/providers.ts:16]() |
| `FIREWORKS_KEY` | Fireworks API authentication | Required for Fireworks | [src/ai/providers.ts:20]() |
| `CUSTOM_MODEL` | Custom model identifier | undefined | [src/ai/providers.ts:26]() |
| `CONTEXT_SIZE` | Maximum context window tokens | `128000` | [src/ai/providers.ts:67]() |

Provider Initialization Flow:

```mermaid
graph TD
    EnvCheck["Environment Variable Check"] --> OpenAICheck{"OPENAI_KEY?"}
    EnvCheck --> FireworksCheck{"FIREWORKS_KEY?"}
    EnvCheck --> CustomCheck{"CUSTOM_MODEL?"}
    
    OpenAICheck -->|"exists"| CreateOpenAI["createOpenAI()"]
    OpenAICheck -->|"missing"| OpenAIUndefined["openai = undefined"]
    
    FireworksCheck -->|"exists"| CreateFireworks["createFireworks()"]
    FireworksCheck -->|"missing"| FireworksUndefined["fireworks = undefined"]
    
    CustomCheck -->|"exists"| CreateCustom["openai(CUSTOM_MODEL)"]
    CustomCheck -->|"missing"| CustomUndefined["customModel = undefined"]
    
    CreateOpenAI --> OpenAIProvider["openai provider"]
    CreateFireworks --> FireworksProvider["fireworks provider"]
    CreateCustom --> CustomProvider["customModel"]
```

Sources: [src/ai/providers.ts:13-30]()

## 3. Model Selection Logic

The `getModel()` function implements a priority-based selection strategy with specific model configurations:

**Defined Models:**
- `customModel`: Custom OpenAI-compatible model with `structuredOutputs: true`
- `deepSeekR1Model`: Fireworks DeepSeek R1 with reasoning middleware (`extractReasoningMiddleware`)
- `o3MiniModel`: OpenAI o3-mini with `reasoningEffort: 'medium'` and `structuredOutputs: true`

**Selection Priority:**
1. `customModel` (highest priority if configured)
2. `deepSeekR1Model` (fallback if Fireworks available)
3. `o3MiniModel` (fallback if OpenAI available)
4. Throw error if no models available

getModel() Function Flow:

```mermaid
flowchart TD
    getModel["getModel()"] --> customCheck{"customModel?"}
    customCheck -->|"truthy"| returnCustom["return customModel"]
    customCheck -->|"falsy"| modelFallback["model = deepSeekR1Model ?? o3MiniModel"]
    
    modelFallback --> modelCheck{"model exists?"}
    modelCheck -->|"false"| throwError["throw new Error('No model found')"]
    modelCheck -->|"true"| returnModel["return model as LanguageModelV1"]
    
    subgraph "Model Definitions"
        direction TB
        custom["customModel = openai?.(CUSTOM_MODEL, {structuredOutputs: true})"]
        deepseek["deepSeekR1Model = wrapLanguageModel({<br/>model: fireworks('accounts/fireworks/models/deepseek-r1'),<br/>middleware: extractReasoningMiddleware({tagName: 'think'})})"]
        o3mini["o3MiniModel = openai?.('o3-mini', {<br/>reasoningEffort: 'medium',<br/>structuredOutputs: true})"]
    end
```

Sources: [src/ai/providers.ts:26-59]()

## 4. Prompt Management and Context Window Optimization

The `trimPrompt()` function manages context window limitations through token-aware text splitting:

**Key Components:**
- `encoder`: Uses `getEncoding('o200k_base')` from `js-tiktoken`
- `MinChunkSize`: Constant set to 140 characters minimum
- `RecursiveCharacterTextSplitter`: Handles intelligent text chunking
- Default `contextSize`: 128,000 tokens (configurable via `CONTEXT_SIZE`)

**Algorithm Flow:**

```mermaid
flowchart TD
    trimPrompt["trimPrompt(prompt, contextSize)"] --> emptyCheck{"prompt empty?"}
    emptyCheck -->|"true"| returnEmpty["return ''"]
    emptyCheck -->|"false"| encodeLength["length = encoder.encode(prompt).length"]
    
    encodeLength --> withinContext{"length <= contextSize?"}
    withinContext -->|"true"| returnOriginal["return prompt"]
    withinContext -->|"false"| calculateOverflow["overflowTokens = length - contextSize<br/>chunkSize = prompt.length - overflowTokens * 3"]
    
    calculateOverflow --> minSizeCheck{"chunkSize < MinChunkSize?"}
    minSizeCheck -->|"true"| returnMinSlice["return prompt.slice(0, MinChunkSize)"]
    minSizeCheck -->|"false"| createSplitter["splitter = new RecursiveCharacterTextSplitter({<br/>chunkSize, chunkOverlap: 0})"]
    
    createSplitter --> splitText["trimmedPrompt = splitter.splitText(prompt)[0] ?? ''"]
    splitText --> sameLengthCheck{"trimmedPrompt.length === prompt.length?"}
    sameLengthCheck -->|"true"| hardCut["return trimPrompt(prompt.slice(0, chunkSize), contextSize)"]
    sameLengthCheck -->|"false"| recursiveCall["return trimPrompt(trimmedPrompt, contextSize)"]
```

**Implementation Details:**
- Token estimation uses 3 characters per token average
- Recursive trimming ensures context limits are respected
- `chunkOverlap: 0` prevents duplicate content in chunks
- Fallback hard cutting prevents infinite loops

Sources: [src/ai/providers.ts:61-98]()

## 5. AI Integration Usage Pattern

The AI integration layer provides standardized access to language models across the research pipeline through two primary functions:

**Core Functions:**
- `getModel()`: Returns configured `LanguageModelV1` instance
- `trimPrompt()`: Optimizes prompts for context window limits

Research Process Integration:

```mermaid
sequenceDiagram
    participant ResearchEngine as "Deep Research Engine"
    participant ProvidersModule as "src/ai/providers.ts"
    participant ModelInstance as "LanguageModelV1"
    participant TextSplitter as "RecursiveCharacterTextSplitter"
    
    Note over ResearchEngine,ModelInstance: Model Acquisition
    ResearchEngine->>ProvidersModule: "getModel()"
    ProvidersModule->>ProvidersModule: "Check customModel || deepSeekR1Model || o3MiniModel"
    ProvidersModule->>ResearchEngine: "Return LanguageModelV1"
    
    Note over ResearchEngine,TextSplitter: Prompt Optimization
    ResearchEngine->>ProvidersModule: "trimPrompt(content, contextSize)"
    ProvidersModule->>ProvidersModule: "encoder.encode(prompt).length"
    alt "Prompt exceeds context"
        ProvidersModule->>TextSplitter: "new RecursiveCharacterTextSplitter({chunkSize})"
        TextSplitter->>ProvidersModule: "splitText(prompt)[0]"
        ProvidersModule->>ProvidersModule: "Recursive trimPrompt() if needed"
    end
    ProvidersModule->>ResearchEngine: "Return optimized prompt"
    
    Note over ResearchEngine,ModelInstance: LLM Execution
    ResearchEngine->>ModelInstance: "AI SDK generateText/generateObject"
    ModelInstance-->>ResearchEngine: "Generated response"
```

**Integration Points in Codebase:**
- Research query generation uses `getModel()` for SERP query creation
- Content processing uses both `getModel()` and `trimPrompt()` for result analysis
- Report synthesis uses `getModel()` with `trimPrompt()` for final output generation

Sources: [src/ai/providers.ts:48-98]()

## 6. Configuration Best Practices

**Environment Variable Configuration:**

| Scenario | Required Variables | Optional Variables | Notes |
|----------|-------------------|-------------------|-------|
| OpenAI Only | `OPENAI_KEY` | `CONTEXT_SIZE`, `OPENAI_ENDPOINT` | Default configuration |
| Fireworks Only | `FIREWORKS_KEY` | `CONTEXT_SIZE` | Uses DeepSeek R1 model |
| Custom Model | `OPENAI_KEY`, `CUSTOM_MODEL` | `OPENAI_ENDPOINT`, `CONTEXT_SIZE` | Requires OpenAI-compatible API |
| Hybrid Setup | `OPENAI_KEY`, `FIREWORKS_KEY` | `CUSTOM_MODEL`, `CONTEXT_SIZE` | Fireworks takes priority over OpenAI |

**Model-Specific Settings:**
- `o3MiniModel`: Uses `reasoningEffort: 'medium'` and `structuredOutputs: true`
- `deepSeekR1Model`: Wrapped with `extractReasoningMiddleware({tagName: 'think'})`
- `customModel`: Configured with `structuredOutputs: true`

**Context Size Recommendations:**
- Default: 128,000 tokens (if `CONTEXT_SIZE` not set)
- OpenAI o3-mini: Supports large context windows
- DeepSeek R1: 128,000 tokens recommended
- Custom models: Set based on specific model capabilities

**Debugging Configuration:**
```javascript
// Check which providers are initialized
console.log('OpenAI:', !!openai);
console.log('Fireworks:', !!fireworks);
console.log('Custom Model:', !!customModel);
```

Sources: [src/ai/providers.ts:13-30](), [src/ai/providers.ts:34-46](), [src/ai/providers.ts:67]()

## 7. Debugging and Troubleshooting

Common issues with AI integration and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| "No model found" error | Missing provider configuration | Configure at least one of: `OPENAI_KEY`, `FIREWORKS_KEY` |
| Truncated or incomplete responses | Context window overflow | Increase `CONTEXT_SIZE` if model supports it, or optimize prompts |
| Custom model not working | Incorrect endpoint configuration | Verify `OPENAI_ENDPOINT` and `CUSTOM_MODEL` values |
| Rate limiting errors | Too many concurrent requests | Implement request throttling or upgrade API tier |

Sources: [src/ai/providers.ts:48-58](), [src/ai/providers.ts:65-98]()

---

