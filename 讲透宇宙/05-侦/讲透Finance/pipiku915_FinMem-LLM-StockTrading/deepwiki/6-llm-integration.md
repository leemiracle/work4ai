<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 6 LLM Integration · fetched 2026-11-12 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)
- [puppy/chat.py](puppy/chat.py)

</details>



This document details the integration of Large Language Models (LLMs) within the FinMem trading system. It covers the unified interface for multiple LLM providers, authentication methods, request/response handling, and error management. For information about how the agent uses LLMs for decision-making, see [Agent System](#3).

## Overview

The FinMem system integrates with multiple LLM providers through a unified interface, enabling the trading agent to leverage different language models while maintaining consistent interaction patterns. The integration is primarily implemented through the `ChatOpenAICompatible` class, which provides a standardized way to communicate with various LLM APIs.

Sources: [puppy/chat.py:29-145]()

## LLM Integration Architecture

```mermaid
graph TD
    subgraph "FinMem System"
        A["LLMAgent"]
        B["BrainDB"]
    end
    
    subgraph "LLM Integration Layer"
        C["ChatOpenAICompatible"] 
    end
    
    subgraph "LLM Providers"
        D["OpenAI GPT Models"]
        E["Google Gemini Models"]
        F["TGI/Llama Models"]
    end
    
    A -->|"trading_reflection()"| C
    C -->|"guardrail_endpoint()"| D
    C -->|"guardrail_endpoint()"| E
    C -->|"guardrail_endpoint()"| F
    
    D -->|"JSON response"| C
    E -->|"JSON response"| C
    F -->|"JSON response"| C
    
    C -->|"parse_response()"| A
```

Sources: [puppy/chat.py:29-145]()

## ChatOpenAICompatible Class

The `ChatOpenAICompatible` class provides a unified interface for interacting with different LLM providers. It abstracts away the differences in API specifications, authentication methods, and response formats, allowing the agent system to work with any of the supported models without changing the core logic.

### Class Structure

```mermaid
classDiagram
    class ChatOpenAICompatible {
        +str end_point
        +str model
        +str system_message
        +dict headers
        +dict other_parameters
        +__init__(end_point, model, system_message, other_parameters)
        +parse_response(response) str
        +guardrail_endpoint() Callable
    }
    
    class LongerThanContextError {
    }
    
    LongerThanContextError --|> Exception
```

Sources: [puppy/chat.py:26-145]()

## Supported LLM Models

The integration layer supports three categories of LLM models:

| Model Type | Example | Authentication | Input Format | Output Parsing |
|------------|---------|----------------|--------------|----------------|
| OpenAI GPT | gpt-4, gpt-3.5-turbo | API Key | JSON messages array | Extract from choices[0].message.content |
| Google Gemini | gemini-pro | Google Cloud Access Token | Custom API format | Extract from candidates[0].content.parts[0].text |
| TGI/Llama | Llama models via TGI | None required | Custom prompt format | Extract from generated_text field |

Sources: [puppy/chat.py:41-71]()

## Authentication Methods

The system implements different authentication mechanisms based on the LLM provider:

```mermaid
graph TD
    A["ChatOpenAICompatible\nAuthentication"]
    
    A -->|"model.startsWith('gemini-pro')"| B["Google Cloud\nAuthentication"]
    A -->|"model.startsWith('tgi')"| C["No Authentication"]
    A -->|"Other models (GPT)"| D["API Key Authentication"]
    
    B -->|"gcloud auth print-access-token"| E["Set Bearer Token in Headers"]
    D -->|"OPENAI_API_KEY environment\nvariable"| F["Set Bearer Token in Headers"]
    C -->|"Content-Type only"| G["Set Content-Type Headers"]
```

Sources: [puppy/chat.py:41-58](), [.env:1-3]()

## Request Formatting and Handling

The `guardrail_endpoint` method formats requests differently based on the model type:

1. For Gemini models, the request is formatted with special configuration for temperature, top_p, top_k, and safety settings
2. For TGI/Llama models, a custom prompt builder (`build_llama2_prompt`) formats the conversation history in the expected format
3. For OpenAI models, a standard messages array is used

### Request/Response Flow

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Chat as ChatOpenAICompatible
    participant LLM as LLM Provider API
    
    Agent->>Chat: Call guardrail_endpoint(input)
    
    alt is Gemini Model
        Chat->>Chat: Format input for Gemini API
    else is TGI/Llama Model
        Chat->>Chat: Format with build_llama2_prompt
    else is GPT Model
        Chat->>Chat: Format as standard messages array
    end
    
    Chat->>LLM: HTTP POST request with formatted payload
    
    alt Response Status 429 (Rate Limit)
        LLM->>Chat: 429 Too Many Requests
        Chat->>Chat: Sleep and retry
        Chat->>LLM: Retry HTTP POST
    end
    
    LLM->>Chat: Response with model output
    
    Chat->>Chat: parse_response()
    
    alt is Gemini Model
        Chat->>Chat: Extract from candidates[0].content.parts[0].text
    else is TGI/Llama Model
        Chat->>Chat: Extract from generated_text
    else is GPT Model
        Chat->>Chat: Extract from choices[0].message.content
    end
    
    Chat->>Agent: Return extracted text response
```

Sources: [puppy/chat.py:73-142]()

## Error Handling

The integration layer includes specialized error handling:

1. Rate limiting detection and retry logic for 429 status codes
2. Context length detection via `LongerThanContextError` for 422 status codes with specific error messages
3. Timeout settings of 600 seconds for all requests to accommodate longer inference times

Sources: [puppy/chat.py:26-142]()

## Model Configuration

Models can be configured through environment variables and parameters passed to the `ChatOpenAICompatible` constructor:

1. The OpenAI API key is set via the `OPENAI_API_KEY` environment variable
2. For Google Gemini models, the system uses Google Cloud CLI to obtain access tokens
3. Model-specific parameters like temperature, top_p, top_k can be configured via the `other_parameters` dictionary

The relevant configuration parameters are typically specified in TOML configuration files as referenced in the system overview.

Sources: [puppy/chat.py:29-40](), [.env:1-3]()

## LLM Dependency Management

The system depends on several packages for LLM integration:

| Package | Purpose |
|---------|---------|
| httpx | HTTP client for making API requests |
| json | JSON serialization/deserialization |
| subprocess | Running gcloud CLI commands for authentication |
| openai | OpenAI API client (referenced in requirements) |
| tiktoken | Token counting for OpenAI models |

Sources: [.devcontainer/requirements.txt:1-88]()

## Integration with Data Pipeline

The LLM integration can process data from the SEC filings API and other market data sources. SEC filings are downloaded and processed through a separate pipeline before being fed to the LLM for analysis.

```mermaid
graph LR
    A["SEC API"] --> B["SEC Filing\nDownloader"]
    B --> C["Filing Data\nProcessor"]
    C --> D["Cleaned Text"]
    D --> E["MarketEnvironment"]
    E --> F["LLMAgent"]
    F --> G["ChatOpenAICompatible"]
    G --> H["LLM Provider"]
    H --> G
    G --> F
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:1-321]()

## Usage Example

When the LLMAgent needs to generate a trading decision, it constructs a prompt containing relevant memory entries and market information, then sends it to the LLM via the ChatOpenAICompatible interface. The response is parsed and used to update the agent's trading strategy.

The primary interaction point is the `guardrail_endpoint()` method, which returns a callable function that can be invoked with an input string and returns the model's response as a string.

Sources: [puppy/chat.py:73-142]()

---

