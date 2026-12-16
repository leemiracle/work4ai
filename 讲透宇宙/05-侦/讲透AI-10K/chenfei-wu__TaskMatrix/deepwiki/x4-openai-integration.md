<!-- source: DeepWiki mcp.deepwiki.com · repo chenfei-wu/TaskMatrix · extra page OpenAI Integration · fetched 2026-11-19 -->

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LowCodeLLM/src/openAIWrapper.py](LowCodeLLM/src/openAIWrapper.py)

</details>



This document covers the integration of OpenAI's language models into the LowCodeLLM system. It details how the system interfaces with both the standard OpenAI API and Azure OpenAI Service, configuration options, and the implementation of the wrapper that manages these interactions. For information about the broader LowCodeLLM architecture, see [LowCodeLLM Architecture](#1.2.1).

## Overview

The LowCodeLLM system leverages OpenAI's language models to power both its planning and execution components. This integration is facilitated through a dedicated wrapper class that abstracts the complexities of API interactions and provides a consistent interface regardless of whether the standard OpenAI API or Azure OpenAI Service is used.

Sources: [LowCodeLLM/src/openAIWrapper.py:1-64]()

## Architecture

The OpenAI integration sits at a critical junction in the LowCodeLLM system, providing the language model capabilities that drive both the planning and execution phases.

### Integration Position in LowCodeLLM

```mermaid
flowchart TD
    subgraph "LowCodeLLM System"
        API["API Server"]
        LCLLM["lowCodeLLM Orchestrator"]
        
        API --> LCLLM
        
        subgraph "LLM Components"
            PLLM["planningLLM"]
            ELLM["executingLLM"]
            LCLLM --> PLLM
            LCLLM --> ELLM
        end
        
        subgraph "OpenAI Integration"
            OW["OpenAIWrapper"]
            PLLM --> OW
            ELLM --> OW
        end
        
        OW --> |"Standard"| OpenAI["OpenAI API"]
        OW --> |"Azure"| AzureOpenAI["Azure OpenAI Service"]
    end
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-36]()

### Request Flow Through OpenAIWrapper

```mermaid
sequenceDiagram
    participant LLM as "planningLLM/executingLLM"
    participant OW as "OpenAIWrapper"
    participant API as "OpenAI/Azure API"
    
    LLM->>OW: run(prompt)
    OW->>OW: _post_request_chat(messages)
    
    alt use_azure == true
        OW->>API: openai.ChatCompletion.create(engine=engine, ...)
    else use_azure == false
        OW->>API: openai.ChatCompletion.create(model=chat_model_id, ...)
    end
    
    API-->>OW: response
    OW->>OW: Extract content from response
    OW-->>LLM: content, success_flag
```

Sources: [LowCodeLLM/src/openAIWrapper.py:37-63]()

## Implementation Details

The OpenAI integration is implemented through the `OpenAIWrapper` class, which provides a simplified interface to interact with OpenAI's APIs.

### OpenAIWrapper Class

The `OpenAIWrapper` class handles:
1. Configuration for API interactions
2. Selection between standard OpenAI and Azure OpenAI
3. Request formatting and submission
4. Response processing and error handling

```mermaid
classDiagram
    class OpenAIWrapper {
        -key: string
        -use_azure: boolean
        -api_base: string
        -api_version: string
        -engine: string
        -chat_model_id: string
        -temperature: float
        -max_tokens: int
        -top_p: float
        -time_out: int
        +__init__(temperature)
        +run(prompt): tuple
        -_post_request_chat(messages): tuple
    }
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-36]()

## Configuration

The `OpenAIWrapper` supports two configuration modes:

### Standard OpenAI API Configuration

When using the standard OpenAI API, the wrapper is configured with:
- API key from environment variable `OPENAIKEY`
- Default model: `gpt-3.5-turbo`
- Configurable temperature (set during initialization)
- Fixed parameters:
  - max_tokens: 2048
  - top_p: 1
  - time_out: 7

### Azure OpenAI Service Configuration

When using Azure OpenAI Service, additional environment variables are required:
- `USE_AZURE`: Set to 'true' to use Azure OpenAI
- `API_BASE`: The base URL for Azure OpenAI API
- `API_VERSION`: Azure OpenAI API version
- `MODEL`: The deployment name of your model in Azure

The configuration is determined at initialization time based on environment variables:

| Environment Variable | Purpose | Required For |
|---------------------|---------|-------------|
| `OPENAIKEY` | OpenAI API key | Both standard and Azure |
| `USE_AZURE` | Flag to use Azure ('true' or 'false') | Required to enable Azure |
| `API_BASE` | Azure OpenAI endpoint URL | Azure only |
| `API_VERSION` | Azure OpenAI API version | Azure only |
| `MODEL` | Deployment name in Azure | Azure only |

Sources: [LowCodeLLM/src/openAIWrapper.py:8-36]()

## API Usage

The OpenAIWrapper provides a simple interface to interact with the OpenAI APIs:

### Making Requests

To use the wrapper, initialize it with a temperature value and call the `run` method with a prompt:

```python
wrapper = OpenAIWrapper(temperature=0.7)
response, success = wrapper.run(prompt)
```

Where `prompt` is formatted according to the OpenAI Chat API requirements (an array of message objects).

### Response Handling

The `run` method returns a tuple containing:
1. The response content (string) or an empty string if the request failed
2. A boolean indicating success or failure

Sources: [LowCodeLLM/src/openAIWrapper.py:37-63]()

## Error Handling

The `OpenAIWrapper` implements basic error handling:

- All exceptions during API calls are caught
- In case of an error, the wrapper returns an empty string and a failure flag
- No detailed error information is returned to the caller
- API timeouts are not explicitly handled beyond the default OpenAI library behavior

Sources: [LowCodeLLM/src/openAIWrapper.py:61-63]()

## Integration with LowCodeLLM Components

The `OpenAIWrapper` is used by both the planning and executing LLM components:

```mermaid
flowchart TD
    subgraph "LowCodeLLM Components Using OpenAI"
        PLLM["planningLLM"]
        ELLM["executingLLM"]
        
        subgraph "Shared OpenAI Interface"
            OW["OpenAIWrapper"]
            PLLM --> |"Create workflow"| OW
            ELLM --> |"Execute tasks"| OW
        end
        
        OW --> |"API Requests"| OpenAI["OpenAI APIs"]
    end
    
    subgraph "Configuration Sources"
        ENV["Environment Variables"]
        ENV --> OW
    end
```

Sources: [LowCodeLLM/src/openAIWrapper.py:7-63]()

---

