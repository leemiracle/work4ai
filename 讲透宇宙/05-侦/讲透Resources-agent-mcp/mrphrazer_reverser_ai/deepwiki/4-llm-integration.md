<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 4 LLM Integration · fetched 2026-11-16 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/gpt/agent.py](reverser_ai/gpt/agent.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



This page documents how ReverserAI integrates with Large Language Models (LLMs) to provide AI-assisted function naming for reverse engineering tasks. It covers the core components that facilitate communication with local LLM models, prompt generation, and response processing. For details on specific supported models, see [Supported Models](#4.1), and for information about how this functionality is exposed in Binary Ninja, see [Binary Ninja Integration](#3).

## Overview of LLM Integration

ReverserAI's LLM integration layer provides an abstraction over local LLM models, allowing the system to leverage AI capabilities for reverse engineering tasks without requiring network connectivity or sending potentially sensitive code to external services. It consists of two primary components:

1. **LLM Agent**: A generic interface for interacting with local LLM models
2. **Function Name GPT**: A specialized component that uses the LLM Agent to generate function name suggestions

```mermaid
graph TD
    subgraph "LLM Integration"
        LLM_Agent["LLM_Agent
        (Generic LLM Interface)"]
        FunctionNameGPT["FunctionNameGPT
        (Function Naming Specialist)"]
        FunctionNameGPT -->|uses| LLM_Agent
    end
    
    subgraph "External Components"
        BNIntegration["Binary Ninja Integration"]
        HuggingFace["Hugging Face Hub"]
        LlamaLibrary["llama-cpp Library"]
        LocalModels["Local LLM Model Files"]
    end
    
    BNIntegration -->|requests naming| FunctionNameGPT
    LLM_Agent -->|downloads models from| HuggingFace
    HuggingFace -->|provides| LocalModels
    LLM_Agent -->|loads models via| LlamaLibrary
    LlamaLibrary -->|reads| LocalModels
```

Sources: [reverser_ai/gpt/agent.py:7-16](), [reverser_ai/gpt/function_name_gpt.py:4-13]()

## LLM Agent

The `LLM_Agent` class provides a generic interface for interacting with local LLM models, abstracting away the complexities of model initialization, prompt generation, and response handling.

### Configuration and Initialization

The `LLM_Agent` is designed to be highly configurable, with options for model selection, hardware utilization, and inference parameters. It automatically downloads the specified model from the Hugging Face Hub if not already present.

```mermaid
flowchart TD
    Config["Configuration Dictionary"]
    AgentInit["LLM_Agent.__init__()"]
    ModelPath["get_model_path()"]
    HFHub["Hugging Face Hub"]
    ModelFile["Local Model File"]
    LlamaInit["Llama Model Initialization"]
    
    Config -->|provides parameters| AgentInit
    AgentInit -->|calls| ModelPath
    ModelPath -->|downloads from| HFHub
    HFHub -->|provides| ModelFile
    ModelPath -->|returns path to| ModelFile
    AgentInit -->|initializes model with| LlamaInit
    ModelFile -->|loaded by| LlamaInit
```

The agent is initialized with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| n_context | Number of tokens for the context window |
| use_mmap | Whether to use memory mapping for model loading |
| n_threads | Number of CPU threads to utilize |
| n_gpu_layers | Number of model layers to offload to GPU |
| model_identifier | Identifier for the model to use |
| seed | Seed for model initialization (for reproducibility) |
| verbose | Verbosity level for model operations |
| generation_kwargs | Parameters that control model generation behavior |

Sources: [reverser_ai/gpt/agent.py:18-56]()

### Prompt Generation and Response Handling

The `LLM_Agent` provides methods for building prompts and generating responses from the model:

```mermaid
sequenceDiagram
    participant Caller as "Calling Component"
    participant Agent as "LLM_Agent"
    participant LLM as "Llama Model"
    
    Caller->>Agent: generate_response(user_prompt)
    Agent->>Agent: build_prompt(user_prompt)
    Agent->>LLM: __call__(prompt, **generation_kwargs)
    LLM-->>Agent: response
    Agent-->>Caller: processed response
```

Sources: [reverser_ai/gpt/agent.py:72-97]()

## Function Name GPT

The `FunctionNameGPT` class specializes in using LLMs to suggest function names based on decompiled code. It configures the `LLM_Agent` with parameters optimized for the function naming task and provides methods for building prompts tailored to function name suggestion.

### Configuration and Prompt Building

When initialized, `FunctionNameGPT` configures the `LLM_Agent` with specific parameters optimized for generating function names:

```mermaid
graph TD
    subgraph "FunctionNameGPT Initialization"
        Config["Configuration Dictionary"]
        ModifyConfig["Modify Configuration for Function Naming"]
        CreateAgent["Create LLM_Agent Instance"]
    end
    
    subgraph "Function Name Generation"
        BuildPrompt["build_prompt(code)"]
        QueryGPT["query_gpt_for_function_name_suggestion(code)"]
        FilterOutput["filter_output(output)"]
        GetSuggestion["get_function_name_suggestion(code)"]
    end
    
    Config -->|provides base settings| ModifyConfig
    ModifyConfig -->|sets specialized parameters| CreateAgent
    BuildPrompt -->|formats decompiled code| QueryGPT
    QueryGPT -->|calls LLM_Agent| GetSuggestion
    GetSuggestion -->|processes result with| FilterOutput
```

The `FunctionNameGPT` modifies the configuration with these specialized parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| n_context | 4000 | Sets context length limit to handle large functions |
| max_tokens | 5000 | Limits model output to prevent verbose responses |
| stop | ["</s>"] | Specifies token indicating the end of output |
| min_p | 0.1 | Sets minimum probability threshold for token generation |
| temperature | 0.8 | Controls sampling temperature for response diversity |
| repeat_penalty | 1 | Penalizes repeated token generation |

Sources: [reverser_ai/gpt/function_name_gpt.py:15-44]()

### Function Name Generation Workflow

The complete workflow for generating a function name suggestion follows this process:

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja Integration"
    participant FNGPT as "FunctionNameGPT"
    participant Agent as "LLM_Agent"
    participant LLM as "Llama Model"
    
    BN->>FNGPT: get_function_name_suggestion(decompiled_code)
    FNGPT->>FNGPT: build_prompt(decompiled_code)
    Note over FNGPT: Creates prompt with instructions to suggest a name
    FNGPT->>Agent: generate_response(prompt)
    Agent->>LLM: __call__(prompt, **generation_kwargs)
    LLM-->>Agent: raw_response
    Agent-->>FNGPT: raw_response
    FNGPT->>FNGPT: filter_output(raw_response)
    Note over FNGPT: Cleans and normalizes the suggested name
    FNGPT-->>BN: suggested_function_name
```

Sources: [reverser_ai/gpt/function_name_gpt.py:46-122]()

### Prompt Structure

The `FunctionNameGPT` uses a carefully structured prompt to instruct the LLM to generate appropriate function names:

1. It instructs the model to analyze the decompiled code and suggest a suitable function name
2. It specifies constraints (up to 20 characters, no explanations)
3. It provides an example ("add_two_values")
4. It includes the actual decompiled code to be analyzed

Sources: [reverser_ai/gpt/function_name_gpt.py:46-64]()

### Output Filtering

Once the LLM generates a response, `FunctionNameGPT` applies filtering to ensure the output is a clean, normalized function name:

1. Trims leading and trailing whitespace
2. Takes only the first line of output
3. Removes escape characters before underscores
4. Deletes backticks

This process ensures that the generated function name is suitable for use in a binary analyzer.

Sources: [reverser_ai/gpt/function_name_gpt.py:99-122]()

## End-to-End Integration Flow

The following diagram illustrates how the LLM Integration components fit into the overall ReverserAI workflow:

```mermaid
graph TD
    BN["Binary Ninja"]
    BNPlugin["ReverserAI Plugin"]
    FunctionAnalysis["Function Analysis Utils"]
    FunctionNameGPTWrapper["BinjaFunctionNameGPTWrapper"]
    FunctionNameGPT["FunctionNameGPT"]
    LLM_Agent["LLM_Agent"]
    LocalLLM["Local LLM Model"]
    
    BN --> BNPlugin
    BNPlugin --> FunctionAnalysis
    FunctionAnalysis -->|extracts HLIL| FunctionNameGPTWrapper
    FunctionNameGPTWrapper -->|formats decompiled code| FunctionNameGPT
    FunctionNameGPT -->|constructs prompt| LLM_Agent
    LLM_Agent -->|queries| LocalLLM
    LocalLLM -->|generates suggestion| LLM_Agent
    LLM_Agent -->|returns raw output| FunctionNameGPT
    FunctionNameGPT -->|filters output| FunctionNameGPTWrapper
    FunctionNameGPTWrapper -->|applies name| BNPlugin
    BNPlugin -->|updates UI| BN
```

This diagram shows the complete flow from Binary Ninja through the LLM integration layer and back, illustrating how decompiled code is processed to generate function name suggestions.

Sources: [reverser_ai/gpt/function_name_gpt.py:79-97](), [reverser_ai/gpt/agent.py:85-97]()

## Error Handling

The LLM integration provides error handling for common issues:

1. **Context Length Limits**: If the decompiled code exceeds the model's token limit, it raises a `ValueError` with an appropriate message
2. **Model Loading Issues**: The underlying `llama-cpp` library handles errors related to model loading, such as missing files or insufficient memory

Sources: [reverser_ai/gpt/function_name_gpt.py:90-97]()

## Summary

The LLM Integration layer of ReverserAI provides a robust and configurable system for leveraging the capabilities of local LLMs to assist in reverse engineering tasks. By abstracting away the complexities of LLM interaction through the `LLM_Agent` and providing specialized function naming capabilities through `FunctionNameGPT`, it enables AI-assisted function naming without requiring network connectivity or sending sensitive code to external services.

---

