<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/ai_api.py](dailalib/api/ai_api.py)

</details>



This document explains the overall architecture of DAILA (Decompiler Artificial Intelligence Language Assistant), detailing its core components and how they interact with each other. It provides an in-depth view of the plugin initialization process, integration layers, and data flow within the system. For details on installation and setup, refer to [Installation and Setup](#2), and for specific component documentation, see [Core Components](#4).

## System Overview

DAILA employs a layered architecture that separates concerns among decompiler integration, AI capabilities, and user interfaces. This design enables DAILA to work across multiple decompilers while supporting various AI backends.

```mermaid
graph TD
    User["User"] --> |"interacts with"| DecompilerGUI["Decompiler GUI"]
    User --> |"runs"| Scripts["Python Scripts"]
    
    DecompilerGUI --> |"loads"| DAILA["DAILA Plugin\n(dailalib/__init__.py:create_plugin)"]
    Scripts --> |"imports"| DAILALib["dailalib Library"]
    
    DAILA --> |"uses"| DecInterface["DecompilerInterface\n(libbs.api.DecompilerInterface)"]
    DAILALib --> |"uses"| DecInterface
    
    DecInterface --> |"abstracts"| IDA["IDA Pro"]
    DecInterface --> |"abstracts"| Ghidra["Ghidra"]
    DecInterface --> |"abstracts"| BinNinja["Binary Ninja"]
    DecInterface --> |"abstracts"| Angr["angr-management"]
    
    DAILA --> |"initializes"| AIBackends["AI Backends"]
    DAILALib --> |"initializes"| AIBackends
    
    AIBackends --> |"includes"| LiteLLM["LiteLLMAIAPI\n(dailalib.api.LiteLLMAIAPI)"]
    AIBackends --> |"includes (optional)"| VarBERT["VariableRenamingAPI\n(varbert.api.VariableRenamingAPI)"]
    
    LiteLLM --> |"supports"| OpenAI["OpenAI/ChatGPT"]
    LiteLLM --> |"supports"| Claude["Claude"]
    LiteLLM --> |"supports"| Llama2["Llama2"]
    LiteLLM --> |"supports"| Gemini["Gemini"]
    LiteLLM --> |"supports"| CustomLLM["Custom LLM Endpoint"]
```

Sources: [dailalib/__init__.py:1-80](), [README.md:1-35]()

## Core Architecture Components

The architecture of DAILA consists of three primary layers:

1. **Decompiler Integration Layer**: Provides abstraction over different decompilers using the DecompilerInterface
2. **AI Integration Layer**: Manages AI capabilities through AIAPI implementations
3. **User Interface Layer**: Delivers UI components for interaction with AI features

### AIAPI Base Class

The foundation of DAILA's AI capabilities is the `AIAPI` abstract base class, which provides common functionality for all AI backends:

```mermaid
classDiagram
    class AIAPI {
        +__init__(decompiler_interface, decompiler_name, use_decompiler, delay_init)
        +init_decompiler_interface(decompiler_interface, decompiler_name, use_decompiler)
        +info(msg)
        +debug(msg)
        +warning(msg)
        +error(msg)
        +has_decompiler_gui (property)
        +requires_function (static decorator)
        +on_query(query_name, model, prompt_style, function, decompilation, response)
    }
    
    class LiteLLMAIAPI {
        +query(prompt, model, prompt_style)
        +summarize_function()
        +rename_variables()
        +rename_function()
        +identify_source()
        +find_vulnerabilities()
        +summarize_man_page()
    }
    
    class VariableRenamingAPI {
        +query_model(function, remove_bad_names)
    }
    
    AIAPI <|-- LiteLLMAIAPI
    AIAPI <|-- VariableRenamingAPI
```

The `AIAPI` class ensures all AI implementations can:
- Initialize with or without a decompiler interface
- Access logging methods (info, debug, warning, error)
- Verify functions for analysis
- Report query results to registered callbacks

Sources: [dailalib/api/ai_api.py:1-127]()

## Plugin Initialization Flow

When DAILA is loaded by a decompiler, the initialization follows a specific sequence to set up all components:

```mermaid
sequenceDiagram
    participant Decompiler as "Decompiler"
    participant CreatePlugin as "create_plugin (dailalib/__init__.py)"
    participant LiteLLMAIAPI as "LiteLLMAIAPI"
    participant VarBERT as "VariableRenamingAPI"
    participant DecompilerInterface as "DecompilerInterface"
    
    Decompiler->>CreatePlugin: Call with args/kwargs
    CreatePlugin->>LiteLLMAIAPI: Initialize (delay_init=True)
    CreatePlugin->>LiteLLMAIAPI: load_or_create_config()
    
    CreatePlugin->>CreatePlugin: Create LLM context menu actions
    Note over CreatePlugin: Build GUI context menu actions for LLM prompts
    
    CreatePlugin->>CreatePlugin: Check VarBERT availability
    alt VarBERT available
        CreatePlugin->>VarBERT: Initialize (delay_init=True)
        CreatePlugin->>CreatePlugin: Create VarBERT context menu actions
    end
    
    CreatePlugin->>DecompilerInterface: discover(force_decompiler)
    Note over DecompilerInterface: Initialize appropriate decompiler interface
    DecompilerInterface-->>CreatePlugin: Return decompiler interface
    
    CreatePlugin->>LiteLLMAIAPI: init_decompiler_interface(deci)
    alt VarBERT available
        CreatePlugin->>VarBERT: init_decompiler_interface(deci)
    end
    
    CreatePlugin-->>Decompiler: Return deci.gui_plugin
```

This sequence ensures that:
1. AI backends are initialized with delayed startup
2. Configuration is loaded
3. UI elements are created
4. The appropriate decompiler interface is discovered and initialized
5. AI components are connected to the decompiler interface

Sources: [dailalib/__init__.py:13-80]()

## AI Integration Architecture

DAILA supports two main types of AI backends: LLM-based (via LiteLLM) and specialized models like VarBERT.

```mermaid
graph TD
    DAILA["DAILA Plugin"] --> |"initializes"| LiteLLMAIAPI["LiteLLMAIAPI"]
    DAILA --> |"initializes (if available)"| VariableRenamingAPI["VariableRenamingAPI"]
    
    LiteLLMAIAPI --> |"uses"| PromptSystem["Prompt System"]
    LiteLLMAIAPI --> |"uses"| ConfigSystem["Configuration System"]
    
    PromptSystem --> |"contains"| FewShotPrompts["Few-Shot Prompts"]
    PromptSystem --> |"contains"| COTPrompts["Chain-of-Thought Prompts"]
    PromptSystem --> |"contains"| ZeroShotPrompts["Zero-Shot Prompts"]
    
    LiteLLMAIAPI --> |"provides"| TaskTypes["Task Types"]
    
    TaskTypes --> RenameFunction["rename_function()"]
    TaskTypes --> RenameVariables["rename_variables()"]
    TaskTypes --> SummarizeFunction["summarize_function()"]
    TaskTypes --> IdentifySource["identify_source()"]
    TaskTypes --> FindVulnerabilities["find_vulnerabilities()"]
    TaskTypes --> ManPage["summarize_man_page()"]
    
    VariableRenamingAPI --> |"uses"| VarBERTModel["VarBERT Model"]
```

Each AI backend provides specific capabilities:

- **LiteLLMAIAPI**: General-purpose LLM interactions using various prompting techniques
- **VariableRenamingAPI**: Specialized model for suggesting variable names in decompiled code

Sources: [dailalib/__init__.py:16-55](), [README.md:104-127]()

## User Interface Components

DAILA provides various user interface components that allow interaction with AI capabilities from within the decompiler:

```mermaid
graph TD
    DAILA["DAILA Plugin"] --> |"creates"| ContextMenus["Context Menus"]
    DAILA --> |"creates"| ChatUI["LLM Chat UI"]
    DAILA --> |"creates"| ConfigDialog["Configuration Dialog"]
    
    ContextMenus --> |"contains"| LLMCM["LLM Context Menu"]
    ContextMenus --> |"contains (if available)"| VarBERTCM["VarBERT Context Menu"]
    
    LLMCM --> |"has actions"| PromptActions["Prompt Actions\n(all LLM task types)"]
    LLMCM --> |"has action"| ChatAction["Open LLM Chat\n(get_llm_chat_creator)"]
    LLMCM --> |"has action"| SettingsAction["Settings\n(ask_settings)"]
    
    VarBERTCM --> |"has action"| RenameSourceLike["Suggest new variable names\n(source-like only)"]
    VarBERTCM --> |"has action"| RenameAll["Suggest new variable names\n(for all variables)"]
```

These UI components are created during the initialization process and associated with the appropriate callback functions that invoke the AI capabilities.

Sources: [dailalib/__init__.py:26-55]()

## Data Flow Architecture

The following diagram illustrates how data flows through the DAILA system when processing a decompiled function:

```mermaid
graph LR
    subgraph "Decompiler"
        DecompiledCode["Decompiled Function\n(from decompiler_interface.decompile)"]
        BinaryCode["Binary Code"]
        UIContext["GUI Context\n(from gui_active_context)"]
    end
    
    subgraph "DAILA"
        AIQuery["AI Query Preparation\n(requires_function decorator)"]
        PromptTemplate["Prompt Templates"]
        ResponseHandler["Response Handler\n(on_query)"]
    end
    
    subgraph "AI Models"
        LLM["Large Language Model\n(via LiteLLMAIAPI)"]
        VarBERT["Variable Renaming Model\n(via VariableRenamingAPI)"]
    end
    
    BinaryCode --> |"generates"| DecompiledCode
    DecompiledCode --> |"input to"| AIQuery
    UIContext --> |"provides context to"| AIQuery
    
    AIQuery --> |"formats using"| PromptTemplate
    PromptTemplate --> |"queries"| LLM
    DecompiledCode --> |"input to"| VarBERT
    
    LLM --> |"produces"| ResponseHandler
    VarBERT --> |"produces"| ResponseHandler
    
    ResponseHandler --> |"applies changes to"| DecompiledCode
```

This flow illustrates how:
1. Decompiled code is extracted from the decompiler
2. User context determines what function to analyze
3. The appropriate AI query is prepared and formatted
4. The AI model generates a response
5. The response is handled and applied to the decompiled code

Sources: [dailalib/api/ai_api.py:65-119]()

## Extension Architecture

DAILA is designed to be extensible in multiple ways:

1. **New AI Backends**: By extending the `AIAPI` base class
2. **New Decompilers**: Through the LibBS `DecompilerInterface` abstraction
3. **New Prompts**: By adding to the prompt system in `LiteLLMAIAPI`

```mermaid
graph TD
    subgraph "Extension Points"
        NewAIBackend["New AI Backend\n(extend AIAPI)"]
        NewDecompiler["New Decompiler Support\n(extend DecompilerInterface)"]
        NewPrompts["New Prompts\n(add to LiteLLMAIAPI prompts)"]
    end
    
    subgraph "Core Architecture"
        AIAPI["AIAPI\n(dailalib.api.ai_api.AIAPI)"]
        DecompilerInterface["DecompilerInterface\n(libbs.api.DecompilerInterface)"]
        LiteLLMAIAPI["LiteLLMAIAPI\n(dailalib.api.LiteLLMAIAPI)"]
    end
    
    NewAIBackend --> |"extends"| AIAPI
    NewDecompiler --> |"extends"| DecompilerInterface
    NewPrompts --> |"extends"| LiteLLMAIAPI
    
    AIAPI --> |"used by"| DAILA["DAILA Plugin"]
    DecompilerInterface --> |"used by"| DAILA
    LiteLLMAIAPI --> |"used by"| DAILA
```

This extensibility ensures that DAILA can evolve with new AI technologies and decompiler platforms.

Sources: [dailalib/api/ai_api.py:8-19](), [README.md:13-28]()

## Integration with External Systems

DAILA integrates with several external systems, including decompilers and AI services:

| System Type | Specific Systems | Integration Method |
|-------------|------------------|-------------------|
| Decompilers | IDA Pro (≥ 8.4) | LibBS DecompilerInterface |
|             | Ghidra (≥ 11.1) | LibBS DecompilerInterface + Bridge Server |
|             | Binary Ninja (≥ 2.4) | LibBS DecompilerInterface |
|             | angr-management (≥ 9.0) | LibBS DecompilerInterface |
| LLM Services | OpenAI/ChatGPT | LiteLLM API |
|              | Claude | LiteLLM API |
|              | Llama2 | LiteLLM API |
|              | Gemini | LiteLLM API |
|              | Custom endpoints | LiteLLM API |
| Local Models | VarBERT | Direct integration via VariableRenamingAPI |

Sources: [README.md:13-28]()

## Summary

DAILA's architecture is designed to be modular, extensible, and compatible with multiple decompilers and AI backends. The system follows a layered approach with clear separation between decompiler integration, AI capabilities, and user interfaces. This design allows DAILA to evolve with advancements in both decompilation and AI technologies while maintaining a consistent user experience across platforms.

---

