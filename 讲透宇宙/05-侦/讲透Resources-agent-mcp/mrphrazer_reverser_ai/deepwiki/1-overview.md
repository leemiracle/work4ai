<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)

</details>



This page provides an introduction to ReverserAI, an open-source framework for AI-assisted reverse engineering using local large language models (LLMs). The document covers the core functionality, high-level architecture, and key components of the system. For detailed installation instructions, see [Installation and Setup](#1.1), and for usage guidance, see [Usage Guide](#1.3).

## Purpose and Scope

ReverserAI is designed to enhance reverse engineering tasks by leveraging locally-hosted LLMs, offering a balance between performance and confidentiality. The system currently focuses on automatically suggesting semantically meaningful function names from decompiler output, with its architecture supporting future expansion to additional reverse engineering capabilities.

The core design principles include:

- Offline operation to ensure data privacy and security
- Integration with reverse engineering platforms (currently Binary Ninja)
- Optimization for consumer-grade hardware
- Enhancement of AI-based analysis through static analysis techniques

Sources: [README.md:1-19](), [README.md:21-34]()

## System Architecture

ReverserAI implements a modular architecture that separates LLM functionality from platform-specific integration, enabling future extension to other reverse engineering tools beyond Binary Ninja.

### High-Level Architecture

```mermaid
graph TD
    User["User"] --> BN["Binary Ninja"]
    BN --> Plugin["ReverserAI Plugin"]
    
    subgraph "Core Components"
        Plugin --> BNInt["Binary Ninja Integration"]
        Plugin --> GPTMod["GPT Module"]
        
        BNInt --> BGTask["Background Task Manager"]
        BNInt --> FuncAnalysis["Function Analysis Utils"]
        
        GPTMod --> LLMAgent["LLM_Agent"]
        GPTMod --> FuncNameGPT["FunctionNameGPT"]
    end
    
    subgraph "Models"
        LLMAgent --> ModelSelection["Local LLM Models"]
        ModelSelection --> Mistral["mistral-7b-instruct (5GB RAM)"]
        ModelSelection --> Mixtral["mixtral-8x7b-instruct (25GB RAM)"]
    end
    
    Config["Configuration"] --> Plugin
    
    BNInt --> HLIL["Decompiled HLIL Code"]
    HLIL --> GPTMod
    GPTMod --> Names["Function Name Suggestions"]
    Names --> BNInt
```

The architecture follows a clear separation of concerns:

1. **Binary Ninja Integration**: Handles interaction with the Binary Ninja API, manages background tasks, and provides function analysis utilities
2. **GPT Module**: Leverages local LLM models to process decompiled code and generate function name suggestions
3. **Configuration System**: Controls model selection, hardware utilization, and operational parameters

Sources: [README.md:136-146](), [plugin.json:1-29]()

## Component Relationships

```mermaid
graph LR
    BN["Binary Ninja UI"] --> Plugin["ReverserAI Plugin"]
    
    subgraph "Binary Ninja Integration"
        Plugin --> BGTaskManager["BinjaBackgroundTaskManager"]
        Plugin --> GPTManager["BinjaFunctionNameGPTManager"]
        BGTaskManager --> RenameFunction["RenameFunctionTask"]
        BGTaskManager --> RenameAll["RenameAllFunctionsTask"]
        BGTaskManager --> ContextEnriched["ContextEnrichedFunctionNamingTask"]
    end
    
    subgraph "GPT Components"
        GPTManager --> FNWrapper["FunctionNameGPTWrapper"]
        FNWrapper --> HLIL["HLIL Extractor"]
        FNWrapper --> FNameGPT["FunctionNameGPT"]
        FNameGPT --> PromptBuilder["Prompt Builder"]
        FNameGPT --> OutputFilter["Output Filter"]
        FNameGPT --> Agent["LLM_Agent"]
    end
    
    Agent --> LocalLLM["Local LLM"]
    Config["Configuration"] --> FNWrapper
    Config --> Agent
    
    HLIL --> PromptBuilder
    PromptBuilder --> Agent
    Agent --> OutputFilter
```

Sources: [README.md:136-146]()

## Key Features

### Function Renaming

ReverserAI's primary functionality is to automatically suggest semantically meaningful function names based on decompiled code. The system processes High-Level Intermediate Language (HLIL) representation from Binary Ninja and uses LLMs to generate appropriate function names.

The function renaming workflow:

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja"
    participant Plugin as "ReverserAI Plugin"
    participant BGTask as "Background Task"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "Local LLM"
    
    User->>BN: Select "Rename Function"
    BN->>Plugin: Trigger plugin command
    Plugin->>BGTask: Create background task
    BGTask->>Wrapper: Get function name suggestion
    Wrapper->>Wrapper: Extract HLIL output
    Wrapper->>GPT: Request name suggestion
    GPT->>GPT: Build prompt with HLIL
    GPT->>LLM: Query model
    LLM-->>GPT: Return suggestion
    GPT->>GPT: Filter output
    GPT-->>Wrapper: Return suggested name
    Wrapper->>BN: Apply function name
    BN->>BN: Update display
    BGTask-->>User: Complete renaming process
```

Sources: [README.md:60-77]()

### Context-Enriched Function Naming

ReverserAI enhances AI-based analysis by incorporating static analysis techniques to provide richer context for function naming.

```mermaid
graph TD
    Start["Start Context-Enriched Naming"] --> CollectFuncs["Collect Related Functions"]
    
    subgraph "Function Collection"
        CollectFuncs --> StringRelated["String-Related Functions"]
        CollectFuncs --> SymbolRelated["Symbol-Related Functions"]
        StringRelated --> PreselectedFuncs["Preselected Functions"]
        SymbolRelated --> PreselectedFuncs
    end
    
    PreselectedFuncs --> TraverseBottomUp["Traverse Functions Bottom-Up"]
    
    subgraph "Function Analysis"
        TraverseBottomUp --> CheckHLIL{"Has HLIL?"}
        CheckHLIL -->|Yes| CheckDerived{"Is Name Derived?"}
        CheckHLIL -->|No| NextFunc["Next Function"]
        CheckDerived -->|Yes| GPTRename["Request GPT Name Suggestion"]
        CheckDerived -->|No| NextFunc
    end
    
    GPTRename --> ApplyName["Apply Suggested Name"]
    ApplyName --> NextFunc
    
    NextFunc --> CheckMore{"More Functions?"}
    CheckMore -->|Yes| TraverseBottomUp
    CheckMore -->|No| Complete["Naming Complete"]
```

The system focuses on functions that can benefit most from contextual information, such as those with:
- Related string references
- Symbol interactions
- Specific call patterns

Sources: [README.md:125-133]()

## Supported Models and Requirements

ReverserAI currently supports two main models:

| Model | RAM Requirement | Speed | Use Case |
|-------|-----------------|-------|----------|
| `mistral-7b-instruct` | ~5GB | Faster | Quick processing, limited resources |
| `mixtral-8x7b-instruct` | ~25GB | Slower | Complex analysis, higher accuracy |

The system is optimized for consumer-grade hardware with at least 16GB RAM and 12 CPU threads. GPU acceleration, especially on Apple silicon devices, can significantly improve performance.

Configuration options include:
- Model selection
- Memory mapping
- CPU thread count
- GPU layer utilization
- Random seed setting
- Verbose logging

Sources: [README.md:54-57](), [README.md:78-96]()

## Future Directions

ReverserAI is designed as an extensible framework with potential for:

1. Support for additional reverse engineering platforms (IDA, Ghidra)
2. Expanded functionality beyond function naming (code explanations, bug detection)
3. Performance optimizations and model improvements
4. Network-based operation for improved performance

Source: [README.md:148-163]()

---

