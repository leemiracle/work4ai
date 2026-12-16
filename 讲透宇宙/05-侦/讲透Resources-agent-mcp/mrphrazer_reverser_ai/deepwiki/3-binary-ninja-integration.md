<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 3 Binary Ninja Integration · fetched 2026-11-16 -->

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)

</details>



This document describes how ReverserAI integrates with Binary Ninja to provide AI-assisted reverse engineering capabilities. It covers the plugin system integration, background task management, and core components that allow for efficient AI-powered function renaming. For detailed information about function name suggestions and GPT integration, see [LLM Integration](#4).

## Overview of Integration Architecture

ReverserAI seamlessly integrates with Binary Ninja through its plugin API, providing several commands that allow users to leverage AI capabilities for reverse engineering tasks. The integration follows a modular design to ensure responsiveness during potentially lengthy LLM operations.

```mermaid
graph TD
    User["User"] --> BN["Binary Ninja UI"]
    BN --> PluginCommands["Plugin Commands"]
    
    subgraph "ReverserAI Integration"
        PluginCommands --> |"Invokes"| BackgroundTasks["Background Task System"]
        BackgroundTasks --> |"Executes"| PluginWrappers["Plugin Wrapper Functions"]
        PluginWrappers --> |"Uses"| GPTManager["BinjaFunctionNameGPTManager"]
        GPTManager --> |"Creates"| Wrapper["FunctionNameGPTWrapper"]
        Wrapper --> |"Interfaces with"| LLMSystem["GPT Module"]
        PluginWrappers --> |"Uses"| Utils["Binary Ninja Utils"]
    end
    
    BN --> |"Provides"| Settings["Binary Ninja Settings"]
    Settings --> |"Configures"| LLMSystem
    
    LLMSystem --> |"Returns"| Suggestions["Function Name Suggestions"]
    Suggestions --> |"Applied to"| BN
```

Sources: [__init__.py:1-127](), [reverser_ai/binary_ninja/__init__.py:1-234]()

## Plugin Registration

ReverserAI registers three primary commands with Binary Ninja's plugin system, each providing different function renaming capabilities.

```mermaid
graph LR
    subgraph "Plugin Registration"
        Register1["PluginCommand.register_for_function()"]
        Register2["PluginCommand.register()"]
        Register3["PluginCommand.register()"]
    end
    
    Register1 --> |"Registers"| Command1["ReverserAI\Rename Current Function"]
    Command1 --> |"Calls"| BGFunc1["plugin_wrapper_rename_function_bg"]
    
    Register2 --> |"Registers"| Command2["ReverserAI\Rename All Functions"]
    Command2 --> |"Calls"| BGFunc2["plugin_wrapper_rename_all_functions_bg"]
    
    Register3 --> |"Registers"| Command3["ReverserAI\Enhance Function Naming with Context"]
    Command3 --> |"Calls"| BGFunc3["plugin_wrapper_context_enriched_function_naming_bg"]
```

Sources: [__init__.py:10-30]()

These commands are registered in the main `__init__.py` file, which makes them available in the Binary Ninja UI. Each command maps to a specific background task wrapper function.

| Command | Description | Function |
|---------|-------------|----------|
| ReverserAI\Rename Current Function | Renames a single selected function using AI | `plugin_wrapper_rename_function_bg` |
| ReverserAI\Rename All Functions | Renames all functions in the binary using AI | `plugin_wrapper_rename_all_functions_bg` |
| ReverserAI\Enhance Function Naming with Context | Uses context-aware naming to improve accuracy | `plugin_wrapper_context_enriched_function_naming_bg` |

Sources: [__init__.py:10-30]()

## Background Task System

The background task system prevents UI blocking during potentially long-running LLM operations. Two classes derived from Binary Ninja's `BackgroundTaskThread` handle different types of operations:

```mermaid
classDiagram
    class BackgroundTaskThread {
        <<Binary Ninja>>
    }
    
    class BGTask {
        -bv: BinaryView
        -msg: str
        -f: function
        +run()
    }
    
    class BGTaskFunction {
        -bv: BinaryView
        -msg: str
        -f: function
        -arg: any
        +run()
    }
    
    BackgroundTaskThread <|-- BGTask
    BackgroundTaskThread <|-- BGTaskFunction
```

Sources: [reverser_ai/binary_ninja/__init__.py:9-58]()

- `BGTask`: Executes functions that operate on an entire binary view
- `BGTaskFunction`: Executes functions that operate on a specific function within a binary view

The background task wrappers create and start instances of these classes:

```mermaid
sequenceDiagram
    participant UI as "Binary Ninja UI"
    participant Cmd as "Plugin Command"
    participant BG as "Background Task Wrapper"
    participant Task as "BGTask/BGTaskFunction"
    participant Worker as "Worker Function"
    participant GPT as "GPT Manager"
    
    UI->>Cmd: Trigger command
    Cmd->>BG: Call bg wrapper
    BG->>Task: Create task
    Task->>Task: Start task
    Task->>Worker: Execute worker function
    Worker->>GPT: Get GPT instance
    GPT->>Worker: Apply suggestions
    Worker-->>UI: Update UI with new names
```

Sources: [reverser_ai/binary_ninja/__init__.py:180-234]()

## Function Name Manager

The `BinjaFunctionNameGPTManager` class acts as a singleton manager for the `FunctionNameGPTWrapper`, ensuring that the wrapper is initialized only once across multiple uses of the plugin. This prevents redundant initialization of the LLM, which can be resource-intensive.

```mermaid
classDiagram
    class BinjaFunctionNameGPTManager {
        -_binja_function_name_gpt: FunctionNameGPTWrapper
        +get_instance(): FunctionNameGPTWrapper
    }
    
    class FunctionNameGPTWrapper {
        <<External>>
        +apply_suggestion(function)
    }
    
    BinjaFunctionNameGPTManager --> FunctionNameGPTWrapper: creates and manages
```

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

A global instance of this manager (`manager_function_name_gpt`) is created and used across all plugin wrapper functions.

## Function Renaming Operations

ReverserAI provides three main function renaming operations, each with its own strategy:

### Single Function Renaming

```mermaid
flowchart TD
    Start["User selects function"] --> Command["Invoke 'Rename Current Function'"]
    Command --> BGWrapper["plugin_wrapper_rename_function_bg"]
    BGWrapper --> BGTask["Create BGTaskFunction"]
    BGTask --> Worker["Execute plugin_wrapper_rename_function"]
    Worker --> GetGPT["Get GPT manager instance"]
    GetGPT --> Apply["Apply suggestion to function"]
```

Sources: [reverser_ai/binary_ninja/__init__.py:98-114, 180-197]()

### Rename All Functions

```mermaid
flowchart TD
    Start["User selects command"] --> Command["Invoke 'Rename All Functions'"]
    Command --> BGWrapper["plugin_wrapper_rename_all_functions_bg"]
    BGWrapper --> BGTask["Create BGTask"]
    BGTask --> Worker["Execute plugin_wrapper_rename_all_functions"]
    Worker --> GetGPT["Get GPT manager instance"]
    GetGPT --> Traverse["Traverse functions bottom-up"]
    Traverse --> Loop["For each function"]
    Loop --> CheckHLIL{"Has HLIL?"}
    CheckHLIL -->|"No"| Next["Next function"]
    CheckHLIL -->|"Yes"| CheckDerived{"Is name derived?"}
    CheckDerived -->|"Yes"| Next
    CheckDerived -->|"No"| Apply["Apply suggestion"]
    Apply --> Next
    Next --> MoreFunctions{"More functions?"}
    MoreFunctions -->|"Yes"| Loop
    MoreFunctions -->|"No"| End["Complete"]
```

Sources: [reverser_ai/binary_ninja/__init__.py:116-143, 200-215]()

### Context-Enriched Function Naming

```mermaid
flowchart TD
    Start["User selects command"] --> Command["Invoke 'Enhance Function Naming with Context'"]
    Command --> BGWrapper["plugin_wrapper_context_enriched_function_naming_bg"]
    BGWrapper --> BGTask["Create BGTask"]
    BGTask --> Worker["Execute plugin_wrapper_context_enriched_function_naming"]
    Worker --> GetGPT["Get GPT manager instance"]
    GetGPT --> Collect["Collect context-enriched functions"]
    Collect --> SymbolFuncs["Symbol-related functions"]
    Collect --> StringFuncs["String-related functions"]
    SymbolFuncs --> Union["Union functions"]
    StringFuncs --> Union
    Union --> Loop["For each function"]
    Loop --> CheckHLIL{"Has HLIL?"}
    CheckHLIL -->|"No"| Next["Next function"]
    CheckHLIL -->|"Yes"| CheckEnriched{"Is in preselected functions?"}
    CheckEnriched -->|"No"| Next
    CheckEnriched -->|"Yes"| CheckDerived{"Is name derived?"}
    CheckDerived -->|"Yes"| Next
    CheckDerived -->|"No"| Apply["Apply suggestion"]
    Apply --> Next
    Next --> MoreFunctions{"More functions?"}
    MoreFunctions -->|"Yes"| Loop
    MoreFunctions -->|"No"| End["Complete"]
```

Sources: [reverser_ai/binary_ninja/__init__.py:146-178, 218-233]()

## Settings Integration

ReverserAI registers several settings in Binary Ninja's settings system to configure the LLM:

| Setting | Description | Default |
|---------|-------------|---------|
| reverser_ai.use_mmap | Use memory mapping for model loading | true |
| reverser_ai.n_threads | Number of CPU threads to use | 0 |
| reverser_ai.n_gpu_layers | Number of GPU layers to use | 99 |
| reverser_ai.seed | Seed for deterministic outputs | 0 |
| reverser_ai.verbose | Enable verbose logging | false |
| reverser_ai.model_identifier | Model to use (mistral-7b-instruct or mixtral-8x7b-instruct) | mistral-7b-instruct |

Sources: [__init__.py:36-126]()

These settings allow users to optimize the performance of the LLM based on their hardware capabilities and preferences. For more details on configuration options, see [Configuration Options](#1.2).

## Utility Functions

The Binary Ninja integration also includes several utility functions for analyzing functions and their relationships:

- `traverse_functions_bottom_up`: Traverses functions bottom-up, starting with leaf functions
- `is_derived_func_name`: Checks if a function name is derived (e.g., generated by Binary Ninja)
- `collect_string_related_functions`: Identifies functions that interact with strings
- `collect_symbol_related_functions`: Identifies functions that interact with symbols

These utilities support the context-enriched naming functionality by identifying relevant functions and their relationships. For more details on context-enriched function naming, see [Context-Enriched Function Naming](#3.2).

Sources: [reverser_ai/binary_ninja/__init__.py:3-6]()

## Summary

The Binary Ninja integration provides a seamless way for users to leverage the AI capabilities of ReverserAI directly within the Binary Ninja interface. Through plugin commands, background tasks, and efficient management of the GPT wrapper, the integration ensures that resource-intensive LLM operations do not block the UI while providing powerful function renaming capabilities.

---

