<!-- source: DeepWiki mcp.deepwiki.com · repo atredispartners/aidapal · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [idapal.py](idapal.py)

</details>



This page provides a comprehensive overview of aiDAPal, an IDA Pro plugin that leverages locally running Large Language Models (LLMs) to enhance reverse engineering workflows. aiDAPal integrates with IDA Pro's decompiler view to analyze code and data structures, offering AI-assisted analysis while maintaining full user control over any changes made to the IDA database.

For detailed installation instructions, see [Installation and Setup](#1.1).

## System Purpose

aiDAPal serves as a bridge between modern AI language models and traditional reverse engineering tools. It aims to accelerate the understanding of complex code by generating meaningful function names, variable names, and comments based on the decompiled code's behavior. Instead of relying on cloud-based APIs, aiDAPal uses Ollama to run fine-tuned LLMs locally, preserving security and privacy during analysis.

Sources: [README.md:1-7](), [idapal.py:1-35]()

## High-Level Architecture

The following diagram illustrates the key components of the aiDAPal system and their relationships:

```mermaid
graph TD
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"] --> Plugin["aiDAPal Plugin (idapal.py)"]
        Plugin --> UISystem["UI System (idapal_qt_interface.py)"]
        Plugin --> ContextSystem["Context System (aidapal_context.py)"]
        Plugin --> HelperSystem["Helper System (aidapal_helpers.py)"]
    end
    
    subgraph "External Components"
        Plugin <--> OllamaAPI["Ollama API Server"]
        OllamaAPI <--> LLM["aiDAPal LLM Model"]
    end
    
    Plugin --> ContextMenu["Context Menu Actions"]
    ContextMenu --> FFAnalysis["Full Function Analysis"]
    ContextMenu --> SelAnalysis["Selection Analysis"]
    ContextMenu --> DataAnalysis["Data Reference Analysis"]
    
    UISystem --> ResultsDialog["Results Display Dialog"]
    UISystem --> ChangeApplier["IDA Database Updater"]
```

Sources: [idapal.py:13-20](), [README.md:40-50]()

## System Components

aiDAPal consists of four primary components that work together to analyze code and present results:

| Component | Implementation File | Description |
|-----------|---------------------|-------------|
| Plugin Core | idapal.py | Main plugin module that integrates with IDA Pro and manages the analysis workflow |
| UI System | idapal_qt_interface.py | Presents analysis results and handles user interaction for accepting/rejecting changes |
| Context System | aidapal_context.py | Manages and formats contextual information for LLM queries |
| Helper System | aidapal_helpers.py | Provides utility functions for extracting data references and additional context |

### Plugin Core

The plugin core (idapal.py) serves as the central component that coordinates the analysis process. It registers context menu actions in IDA Pro's interface and manages communication with the Ollama API. The plugin supports three main types of analysis:

1. **Full Function Analysis** - Analyzes the entire function at the current cursor position
2. **Selection Analysis** - Analyzes only the currently selected code
3. **Data Reference Analysis** - Analyzes data structures and their references throughout the code

The plugin uses Python's threading module to perform analysis asynchronously, ensuring the IDA Pro interface remains responsive during LLM queries.

Sources: [idapal.py:274-312](), [idapal.py:35-69]()

### Analysis Handlers

The plugin implements two specific handler classes to manage different types of analysis:

1. **FunctionDecompilerHandler** - Manages function and selection analysis
2. **DataAnalysisHandler** - Manages data reference analysis

These handlers are registered with IDA Pro's action system and appear in context menus within the appropriate views.

Sources: [idapal.py:206-271]()

## Workflow and Data Flow

The following diagram illustrates how data flows through the aiDAPal system during analysis:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "aiDAPal Plugin"
    participant Context as "Context System"
    participant Ollama as "Ollama API"
    participant UI as "UI System"
    
    User->>IDA: Right-click in pseudocode/disasm view
    IDA->>User: Display context menu with aiDAPal options
    User->>Plugin: Select analysis type (function/selection/data)
    
    alt Function Analysis
        Plugin->>IDA: Request decompiled function
        IDA->>Plugin: Return decompiled pseudocode
    else Selection Analysis
        Plugin->>IDA: Get selected text
        IDA->>Plugin: Return selection
    else Data Analysis
        Plugin->>IDA: Get data references
        IDA->>Plugin: Return reference information
    end
    
    Plugin->>Context: Gather additional context
    Context->>Plugin: Return formatted context
    
    Plugin->>Ollama: Send code + context for analysis
    Note over Ollama: LLM processes the query
    Ollama->>Plugin: Return analysis results (JSON)
    
    Plugin->>UI: Display results dialog
    UI->>User: Show potential changes
    User->>UI: Accept or reject changes
    
    alt User accepts changes
        UI->>IDA: Update database with new names/comments
        IDA->>User: Display updated view
    else User rejects changes
        UI->>User: Close dialog without changes
    end
```

Sources: [idapal.py:111-134](), [idapal.py:52-69](), [README.md:44-50]()

## Integration with IDA Pro

aiDAPal integrates with IDA Pro through the following mechanisms:

1. **UI Hooks** - Registers UI hooks to populate context menus in both pseudocode and disassembly views
2. **Action Handlers** - Defines custom action handlers for different analysis types
3. **Decompiler Access** - Uses the Hex-Rays decompiler API to access pseudocode
4. **Database Modification** - Updates function names, comments, and variable names in the IDA database

The plugin registers with IDA Pro's UI system to add entries to context menus, enabling users to easily access aiDAPal's functionality while working in IDA Pro.

Sources: [idapal.py:315-330](), [idapal.py:1-9]()

## Integration with Ollama

aiDAPal communicates with Ollama through its HTTP API to access LLM capabilities:

```mermaid
graph TD
    subgraph "aiDAPal Plugin"
        AsyncCall["async_call()"] --> DoAnalysis["do_analysis()"]
        DoAnalysis --> FormatPayload["Format JSON Payload"]
    end
    
    subgraph "Ollama Service"
        FormatPayload -->|"HTTP POST"| OllamaAPI["Ollama API (/api/generate)"]
        OllamaAPI --> LLMProcessing["LLM Processing"]
        LLMProcessing -->|"JSON Response"| ParseResponse["Parse JSON Response"]
    end
    
    ParseResponse --> ResultProcessing["Process Results"]
    ResultProcessing --> DisplayUI["Display UI"]
```

The plugin sends requests to the Ollama API with a JSON payload containing:
- The model name (default: "aidapal")
- The prompt (containing the code and context)
- Configuration parameters (stream: false, format: json)

The API returns a JSON response that is parsed and displayed in the aiDAPal UI.

Sources: [idapal.py:52-64](), [README.md:10-38]()

## Key User Workflows

aiDAPal supports three primary analysis workflows:

1. **Full Function Analysis**
   - Right-click in the Hex-Rays pseudocode view
   - Select "aiDAPal/aidapal/Full Function"
   - Review suggested changes in the dialog
   - Accept or reject changes

2. **Selection Analysis**
   - Select specific code in the Hex-Rays pseudocode view
   - Right-click and select "aiDAPal/aidapal/Selection"
   - Review and accept/reject changes

3. **Data Reference Analysis**
   - Navigate to a data item in the disassembly view
   - Right-click and select "aiDAPal/aidapal/Data"
   - Review and accept/reject changes to data structure annotations

For more detailed usage instructions, see [User Guide](#5).

Sources: [README.md:40-52](), [idapal.py:274-312]()

## Component Relationship Details

The following diagram shows the detailed relationships between key classes and functions in the aiDAPal system:

```mermaid
classDiagram
    class idapal {
        +models: list
        +ollama_url: string
        +aidapal_manual_juice: list
        +do_analysis(code, model_name)
        +do_show_ui(result, cur_func, data_address)
        +async_call(cur_func, model_name, extra_context, selected_code, data_address)
        +get_function_data_ref_comments(current_func_ea)
    }
    
    class FunctionDecompilerHandler {
        +model: string
        +selection: boolean
        +activate(ctx)
        +update(ctx)
    }
    
    class DataAnalysisHandler {
        +model: string
        +selection: boolean
        +activate(ctx)
        +update(ctx)
    }
    
    class MyHooks {
        +finish_populating_widget_popup(widget, popup_handle)
    }
    
    class ContextSystem {
        +manage context information
        +format context for LLM
    }
    
    class UISystem {
        +display results
        +manage user interaction
        +apply changes to IDA database
    }
    
    idapal --> FunctionDecompilerHandler: creates
    idapal --> DataAnalysisHandler: creates
    idapal --> MyHooks: creates
    idapal ..> ContextSystem: uses
    idapal ..> UISystem: uses
    FunctionDecompilerHandler ..> idapal: calls async_call
    DataAnalysisHandler ..> idapal: calls async_call
```

Sources: [idapal.py:206-271](), [idapal.py:111-134](), [idapal.py:315-330]()

## Summary

aiDAPal enhances reverse engineering workflows by leveraging locally running LLMs to analyze code and suggest meaningful names and comments. The plugin integrates seamlessly with IDA Pro's interface, provides a user-friendly experience for reviewing and accepting changes, and maintains security by processing all data locally through Ollama.

The system consists of a plugin core that manages the analysis workflow, a UI system that presents results and handles user interaction, a context system that gathers and formats contextual information, and helper utilities that extract additional data for analysis.

For installation instructions, see [Installation and Setup](#1.1). For detailed usage guidelines, refer to the [User Guide](#5).

Sources: [README.md:1-7](), [idapal.py:1-35]()

---

