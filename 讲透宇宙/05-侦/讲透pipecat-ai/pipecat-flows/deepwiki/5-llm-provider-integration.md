<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 5 LLM Provider Integration · fetched 2026-11-25 -->

# LLM Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/llm_switching.py](examples/llm_switching.py)
- [src/pipecat_flows/adapters.py](src/pipecat_flows/adapters.py)

</details>



## Purpose and Scope

This page documents how Pipecat Flows integrates with different Large Language Model (LLM) providers through an adapter system. It covers provider initialization, the adapter architecture that normalizes function formats, and runtime provider switching capabilities.

Pipecat Flows uses an `LLMAdapter` to normalize interactions between the flow manager and Pipecat's universal `LLMContext` [src/pipecat_flows/adapters.py:7-16]().

For details on how the adapter system fits into the overall flow execution lifecycle, see [Core Architecture](#3). For details on runtime provider changes, see [LLM Switching](#5.2).

---

## Supported Providers

Pipecat Flows supports multiple LLM providers. All examples in the repository support OpenAI, Anthropic, Google Gemini, and AWS Bedrock to demonstrate cross-platform compatibility [README.md:53-55]().

### Provider Matrix

| Provider | Primary LLM Service | Required Environment Variables |
|----------|---------------------|--------------------------------|
| OpenAI | `OpenAILLMService` | `OPENAI_API_KEY` |
| Anthropic | `AnthropicLLMService` | `ANTHROPIC_API_KEY` |
| Google Gemini | `GoogleLLMService` | `GOOGLE_API_KEY` |
| AWS Bedrock | `AWSBedrockLLMService` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION` |

**Sources:** [examples/llm_switching.py:48-53](), [env.example:11-19](), [examples/README.md:74-82]()

---

## Adapter Architecture

The `LLMAdapter` class normalizes function and message formats across different providers [src/pipecat_flows/adapters.py:33-39](). It primarily handles function name extraction, formatting functions into `ToolsSchema`, and summary generation [src/pipecat_flows/adapters.py:11-16]().

### LLM to Code Entity Mapping

The following diagram shows how high-level provider concepts map to internal code entities used by the `LLMAdapter`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Request"]
        FuncDesc["Function Description"]
        ConvSumm["Conversation Summary"]
    end

    subgraph "Code Entity Space"
        FSchema["FlowsFunctionSchema"]
        TSchema["ToolsSchema"]
        LContext["LLMContext"]
        LMsg["LLMContextMessage"]
        Adapter["LLMAdapter"]
    end

    UserIntent --> LContext
    FuncDesc --> FSchema
    FSchema -- "format_functions()" --> TSchema
    ConvSumm -- "format_summary_message()" --> LMsg
    Adapter -- "generate_summary()" --> ConvSumm
    TSchema -- "used in" --> Adapter
```

**Sources:** [src/pipecat_flows/adapters.py:33-44](), [src/pipecat_flows/adapters.py:79-82](), [src/pipecat_flows/types.py:30-30]()

### Core Adapter Interface

| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `format_functions` | Normalizes function schemas for the LLM | Converts `FlowsFunctionSchema` to standard `FunctionSchema` [src/pipecat_flows/adapters.py:41-78]() |
| `format_summary_message` | Formats text into a developer message | Uses OpenAI-style role: "developer" [src/pipecat_flows/adapters.py:79-91]() |
| `generate_summary` | Out-of-band inference for summarization | Calls `llm.run_inference()` with a temporary context [src/pipecat_flows/adapters.py:93-122]() |

---

## Function Format Normalization

Different LLM providers use different formats for function definitions. The `LLMAdapter` handles the translation between Pipecat Flows' internal schemas and the provider's expected input.

### Normalization Flow

```mermaid
graph LR
    subgraph "Internal Schema"
        FFS["FlowsFunctionSchema"]
    end

    subgraph "Adapter Logic"
        AF["LLMAdapter.format_functions()"]
    end

    subgraph "Pipecat Standard"
        PS["FunctionSchema"]
        TS["ToolsSchema"]
    end

    FFS --> AF
    AF -- "Extract properties" --> PS
    PS -- "Wrap in" --> TS
    TS -- "LLMSetToolsFrame" --> Pipeline["Pipecat Pipeline"]
```

**Sources:** [src/pipecat_flows/adapters.py:41-78](), [src/pipecat_flows/types.py:30-30]()

When `format_functions` is called, it iterates through provided schemas. If it encounters a `FlowsFunctionSchema`, it extracts the `name`, `description`, `properties`, and `required` fields to create a standard Pipecat `FunctionSchema` [src/pipecat_flows/adapters.py:59-69](). If no functions are provided, it returns `NOT_GIVEN` [src/pipecat_flows/adapters.py:53-54]().

---

## Provider-Specific Considerations

While the adapter provides a unified interface, certain behaviors are provider-specific:

*   **Summarization Roles**: Summary messages are formatted as `developer` role messages [src/pipecat_flows/adapters.py:91]().
*   **Context Strategy**: Some providers handle `ContextStrategy.RESET_WITH_SUMMARY` more effectively by utilizing the out-of-band `generate_summary` method which uses `llm.run_inference` [src/pipecat_flows/adapters.py:93-118]().
*   **Switching Guarantees**: When switching providers during a tool call, the switch frame must be pushed `UPSTREAM` from the aggregator to ensure the new LLM receives the tool result [examples/llm_switching.py:110-116]().

For a detailed breakdown of provider quirks and adapter translations, see [Provider-Specific Considerations](#5.3).

---

## Runtime Provider Switching

Pipecat Flows supports dynamic switching between providers (e.g., OpenAI to Anthropic) using the `LLMSwitcher` [examples/llm_switching.py:9-10]().

The `switch_llm` function demonstrates how to trigger this change by pushing a `ManuallySwitchServiceFrame` [examples/llm_switching.py:89-118](). This requires a shared `LLMContext` and an `LLMContextAggregatorPair` to maintain conversation state across different LLM services [examples/llm_switching.py:184-193]().

For implementation details on using `LLMSwitcher`, see [LLM Switching](#5.2).

**Sources:** [examples/llm_switching.py:34-44](), [examples/llm_switching.py:114-116]()

---

