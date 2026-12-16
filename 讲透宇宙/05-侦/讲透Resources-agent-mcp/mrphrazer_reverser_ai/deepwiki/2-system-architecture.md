<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



This document provides a detailed explanation of ReverserAI's system architecture, focusing on the core components and their interactions. It explores how the system is structured to facilitate AI-assisted reverse engineering through local Large Language Models (LLMs) while maintaining modularity for potential extension to various reverse engineering platforms.

For specific details on installation, see [Installation and Setup](#1.1). For information about usage, refer to [Usage Guide](#1.3).

## Core Design Principles

ReverserAI's architecture is built on several key design principles:

1. **Separation of Concerns**: Clear division between AI functionality and reverse engineering tool integration
2. **Modularity**: Components designed to be reused and extended to other platforms
3. **Asynchronous Processing**: Background task execution to maintain UI responsiveness
4. **Resource Efficiency**: Singleton patterns and optimized configurations for managing LLM interactions
5. **Context Awareness**: Leveraging static analysis insights to enhance AI-generated results

## High-Level Architecture

```mermaid
graph TD
    User["User"] --> BN["Binary Ninja"]
    BN --> RA["ReverserAI Plugin"]
    
    subgraph "Core Components"
        RA --> BNI["Binary Ninja Integration"]
        RA --> GPTM["GPT Module"]
        
        BNI --> BT["Background Task System"]
        BNI --> FNM["Function Name Manager"]
        BNI --> UTIL["Static Analysis Utilities"]
        
        GPTM --> LLM["LLM_Agent"]
        GPTM --> FGPT["FunctionNameGPT"]
        GPTM --> FNW["FunctionNameGPTWrapper"]
    end
    
    CONFIG["Configuration"] --> RA
    
    BNI --> DECOMP["Decompiled Code"]
    DECOMP --> GPTM
    GPTM --> SUGG["Function Name Suggestions"]
    SUGG --> BNI
```

The architecture consists of two primary components:

1. **Binary Ninja Integration**: Handles all interactions with the Binary Ninja API, manages background tasks, and provides utilities for function analysis.

2. **GPT Module**: Manages LLM interactions, builds prompts, processes responses, and generates function name suggestions.

Configuration parameters control model selection, hardware utilization, and other operational settings.

Sources: [README.md:137-146]()

## Binary Ninja Integration Layer

```mermaid
classDiagram
    class BGTask {
        +bv: BinaryView
        +msg: string
        +f: function
        +__init__(bv, msg, f)
        +run()
    }
    
    class BGTaskFunction {
        +bv: BinaryView
        +msg: string
        +f: function
        +arg: any
        +__init__(bv, msg, f, arg)
        +run()
    }
    
    class BinjaFunctionNameGPTManager {
        -_binja_function_name_gpt: FunctionNameGPTWrapper
        +__init__()
        +get_instance()
    }
    
    BGTask --|> BackgroundTaskThread
    BGTaskFunction --|> BackgroundTaskThread
    BinjaFunctionNameGPTManager -- FunctionNameGPTWrapper
    
    note for BinjaFunctionNameGPTManager "Singleton pattern\nEnsures single FunctionNameGPTWrapper instance"
```

### Background Task System

The Binary Ninja Integration layer contains two key classes for asynchronous execution:

1. **BGTask**: Executes a function as a background task, preventing UI blocking during potentially lengthy operations.
   
2. **BGTaskFunction**: A specialized version for operations that need an additional argument, typically used with functions that operate on a specific Binary Ninja function object.

These background task classes are used by plugin wrapper functions to initiate asynchronous operations for:
- Renaming a single function (`plugin_wrapper_rename_function_bg`)
- Renaming all functions (`plugin_wrapper_rename_all_functions_bg`)
- Context-enriched function naming (`plugin_wrapper_context_enriched_function_naming_bg`)

Sources: [reverser_ai/binary_ninja/__init__.py:1-32](), [reverser_ai/binary_ninja/__init__.py:180-233]()

### Function Name Manager

The `BinjaFunctionNameGPTManager` implements the singleton design pattern to ensure that only one instance of `FunctionNameGPTWrapper` is created throughout the application's lifecycle. This approach:

1. Conserves resources by avoiding multiple initializations of the LLM
2. Provides a centralized access point for GPT-based function naming functionality
3. Maintains consistent state across different operations

```mermaid
sequenceDiagram
    participant Plugin as "Plugin Command"
    participant Manager as "BinjaFunctionNameGPTManager"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "LLM_Agent"
    
    Plugin->>Manager: get_instance()
    alt First call
        Manager->>Wrapper: new FunctionNameGPTWrapper()
        Wrapper->>GPT: initialize
        GPT->>LLM: initialize
    else Subsequent calls
        Manager-->>Plugin: return existing instance
    end
    Plugin->>Wrapper: apply_suggestion(function)
    Wrapper->>GPT: get_function_name_suggestion(code)
    GPT->>LLM: generate_response(prompt)
    LLM-->>GPT: return response
    GPT-->>Wrapper: return filtered name
    Wrapper->>Plugin: update function name
```

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

## GPT Module

```mermaid
classDiagram
    class FunctionNameGPT {
        +agent: LLM_Agent
        +__init__(config)
        +build_prompt(code)
        +query_gpt_for_function_name_suggestion(code)
        +get_function_name_suggestion(code)
        +filter_output(output)*
    }
    
    class LLM_Agent {
        +config
        +__init__(config)
        +build_prompt(prompt)
        +generate_response(prompt)
    }
    
    FunctionNameGPT --> LLM_Agent
```

The GPT Module is responsible for all interactions with Large Language Models. It consists of two main classes:

1. **FunctionNameGPT**: Specialized for generating function name suggestions based on decompiled code. It:
   - Builds prompts tailored for function name suggestions
   - Queries the LLM for responses
   - Filters and formats the outputs into suitable function names

2. **LLM_Agent**: Handles direct interactions with the local LLM, including:
   - Model initialization and configuration
   - Prompt formatting
   - Response generation

The module applies empirically determined parameters to balance suggestion quality and processing time, including:
- Context length limits (4000 tokens)
- Maximum token generation (5000 tokens)
- Temperature setting (0.8) for balanced creativity and precision
- Repeat penalty (1.0) to discourage repetitive outputs

Sources: [reverser_ai/gpt/function_name_gpt.py:1-123]()

## Data Flow

### Function Renaming Workflow

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja"
    participant Plugin as "ReverserAI Plugin"
    participant BGTask as "Background Task"
    participant Manager as "BinjaFunctionNameGPTManager"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "LLM_Agent"
    
    User->>BN: Select function
    User->>BN: Choose "Rename Function"
    BN->>Plugin: Trigger plugin_wrapper_rename_function_bg
    Plugin->>BGTask: Create BGTaskFunction
    BGTask->>Manager: get_instance()
    Manager->>Wrapper: Return singleton instance
    BGTask->>Wrapper: apply_suggestion(function)
    Wrapper->>BN: Get decompiled code (HLIL)
    BN-->>Wrapper: Return HLIL
    Wrapper->>GPT: get_function_name_suggestion(code)
    GPT->>GPT: build_prompt(code)
    GPT->>LLM: generate_response(prompt)
    LLM-->>GPT: Return suggestion
    GPT->>GPT: filter_output(suggestion)
    GPT-->>Wrapper: Return filtered name
    Wrapper->>BN: Update function name
    BN-->>User: Display renamed function
```

This sequence diagram illustrates the workflow when a user renames a single function. The process begins with the user selecting a function and invoking the rename command, which triggers the background task system to avoid blocking the UI. The singleton function name manager provides access to the GPT wrapper, which retrieves decompiled code, obtains a name suggestion from the GPT module, and applies the suggested name to the function.

Sources: [reverser_ai/binary_ninja/__init__.py:98-114](), [reverser_ai/binary_ninja/__init__.py:180-197]()

### Context-Enriched Function Naming

```mermaid
graph TD
    subgraph "Context Collection"
        Start["Start Context-Enriched Naming"] --> Strings["collect_string_related_functions()"]
        Start --> Symbols["collect_symbol_related_functions()"]
        Strings --> Union["Union of Collections"]
        Symbols --> Union
    end
    
    subgraph "Function Processing"
        Union --> Iterate["Iterate Through Functions"]
        Iterate --> CheckHLIL{"Has HLIL?"}
        CheckHLIL -->|"No"| NextFunction["Next Function"]
        CheckHLIL -->|"Yes"| CheckPreselected{"In Preselected Set?"}
        CheckPreselected -->|"No"| NextFunction
        CheckPreselected -->|"Yes"| CheckDerived{"Is Name Derived?"}
        CheckDerived -->|"Yes"| NextFunction
        CheckDerived -->|"No"| Rename["Apply GPT Suggestion"]
        Rename --> NextFunction
        NextFunction --> CheckMore{"More Functions?"}
        CheckMore -->|"Yes"| Iterate
        CheckMore -->|"No"| End["Naming Complete"]
    end
```

Context-enriched function naming focuses on functions that are likely to benefit most from AI-assisted naming. It:

1. Collects functions that interact with strings and symbols, which often provide meaningful context
2. Focuses renaming efforts on this subset of functions, improving efficiency
3. Applies the same GPT-based naming process to eligible functions
4. Skips functions with derived names or without HLIL output

This approach enhances the effectiveness of the AI by targeting functions with rich contextual information, which typically produces better naming suggestions.

Sources: [reverser_ai/binary_ninja/__init__.py:146-178](), [reverser_ai/binary_ninja/__init__.py:218-233]()

## Configuration System

```mermaid
flowchart TD
    User["User"] --> Config{"Configuration Sources"}
    Config --> BNSettings["Binary Ninja Settings"]
    Config --> TOMLFile["TOML Configuration File"]
    
    BNSettings --> Params["Configuration Parameters"]
    TOMLFile --> Params
    
    Params --> ModelID["model_identifier"]
    Params --> UseMMAPParam["use_mmap"]
    Params --> NThreadsParam["n_threads"]
    Params --> NGPULayersParam["n_gpu_layers"]
    Params --> SeedParam["seed"]
    Params --> VerboseParam["verbose"]
    
    ModelID --> ModelSelection{"Model Selection"}
    ModelSelection -->|"mistral-7b-instruct"| Small["5GB RAM Model"]
    ModelSelection -->|"mixtral-8x7b-instruct"| Large["25GB RAM Model"]
    
    UseMMAPParam --> MMAP{"Memory Mapping"}
    NThreadsParam --> CPU["CPU Thread Utilization"]
    NGPULayersParam --> GPU["GPU Layer Utilization"]
    
    Small --> Init["Model Initialization"]
    Large --> Init
    MMAP --> Init
    CPU --> Init
    GPU --> Init
    SeedParam --> Init
    VerboseParam --> Init
```

The configuration system provides extensive flexibility for tailoring ReverserAI to different hardware capabilities and analysis needs. Key configuration parameters include:

| Parameter | Purpose | Options |
|-----------|---------|---------|
| `model_identifier` | Selects the LLM model | `mistral-7b-instruct` (5GB RAM)<br>`mixtral-8x7b-instruct` (25GB RAM) |
| `use_mmap` | Controls memory mapping | `true`: Load model data on demand<br>`false`: Load entire model at once |
| `n_threads` | Sets CPU thread usage | `0`: Disable CPU<br>`1+`: Number of threads to use |
| `n_gpu_layers` | Controls GPU acceleration | `0`: Disable GPU<br>`1+`: Number of layers to offload to GPU |
| `seed` | Sets randomness seed | Fixed value for deterministic results |
| `verbose` | Controls logging detail | `true`/`false` |

These parameters can be set through Binary Ninja settings or a TOML configuration file, allowing users to optimize the system for their specific hardware and usage patterns.

Sources: [README.md:78-97]()

## Component Interactions and Dependencies

```mermaid
graph LR
    subgraph "Binary Ninja Integration"
        BNI["Binary Ninja Integration"]
        BGTask["Background Task System"]
        FNManager["BinjaFunctionNameGPTManager"]
        Utils["Static Analysis Utilities"]
        
        BNI --> BGTask
        BNI --> FNManager
        BNI --> Utils
    end
    
    subgraph "GPT Module"
        FNWrapper["FunctionNameGPTWrapper"]
        FGPT["FunctionNameGPT"]
        LLM["LLM_Agent"]
        
        FNWrapper --> FGPT
        FGPT --> LLM
    end
    
    FNManager --> FNWrapper
    
    subgraph "Binary Ninja"
        BINA["Binary Ninja API"]
        HLIL["HLIL Decompiler"]
        
        BINA --> HLIL
    end
    
    Utils --> BINA
    BNI --> BINA
    FNWrapper --> HLIL
```

The architecture features several key dependencies and interactions:

1. The Binary Ninja Integration component depends on:
   - Binary Ninja API for accessing binary analysis data
   - Background Task System for asynchronous operations
   - Function Name Manager for centralized access to GPT functionality
   - Static Analysis Utilities for context-enriched function analysis

2. The GPT Module depends on:
   - Binary Ninja's HLIL decompiler output for code analysis
   - LLM_Agent for interaction with local language models
   - Configuration parameters for model optimization

3. The Function Name Manager forms the bridge between these components, maintaining a singleton instance of the FunctionNameGPTWrapper to ensure efficient resource usage.

Sources: [README.md:137-146](), [reverser_ai/binary_ninja/__init__.py:1-95]()

This architecture ensures that ReverserAI can efficiently leverage local LLMs for function naming while maintaining modularity, responsiveness, and extensibility to other reverse engineering platforms.

---

