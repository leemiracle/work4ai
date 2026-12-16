<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dailalib/__init__.py](dailalib/__init__.py)
- [setup.cfg](setup.cfg)

</details>



The Decompiler Artificial Intelligence Language Assistant (DAILA) is a unified interface for integrating AI systems into decompilers. It provides a consistent way to use various AI models, including Large Language Models (LLMs) and specialized machine learning models, within different decompiler environments. For detailed installation instructions, see [Installation and Setup](#2).

## Purpose and Scope

DAILA serves as a bridge between decompilers and AI capabilities, enabling reverse engineers to leverage artificial intelligence for tasks such as code understanding, variable and function renaming, vulnerability detection, and source code identification. The system operates as both a graphical plugin for decompilers and a scriptable API for automation.

```mermaid
graph TD
    subgraph "Decompilers"
        IDA["IDA Pro (≥ 8.4)"]
        Ghidra["Ghidra (≥ 11.1)"]
        BinNinja["Binary Ninja (≥ 2.4)"]
        Angr["angr-management (≥ 9.0)"]
    end

    subgraph "DAILA System"
        DecompilerInterface["DecompilerInterface"]
        LiteLLMAIAPI["LiteLLMAIAPI"]
        VariableRenamingAPI["VariableRenamingAPI"]
        PromptSystem["Prompt System"]
    end

    subgraph "AI Models"
        LLMs["LLMs (via LiteLLM)"]
        VarBERT["VarBERT Model"]
    end

    IDA & Ghidra & BinNinja & Angr --> DecompilerInterface
    DecompilerInterface --> LiteLLMAIAPI & VariableRenamingAPI
    LiteLLMAIAPI --> PromptSystem
    PromptSystem --> LLMs
    VariableRenamingAPI --> VarBERT
```

Sources: [README.md:1-29](), [dailalib/__init__.py:13-80]()

## Key Features

DAILA offers several key capabilities to enhance reverse engineering workflows:

| Feature | Description |
|---------|-------------|
| Multi-decompiler support | Works with IDA Pro, Ghidra, Binary Ninja, and angr-management |
| LLM integration | Access to various LLMs through LiteLLM (OpenAI, Claude, Llama2, Gemini, etc.) |
| Variable renaming | Specialized model (VarBERT) for variable name prediction |
| GUI integration | Context menus for easy access to AI features |
| Scriptable API | Programmatic access for automation and custom workflows |
| Prompt system | Pre-configured prompts for common reverse engineering tasks |

Sources: [README.md:13-29](), [README.md:103-121]()

## System Architecture

DAILA implements a modular architecture that abstracts decompiler-specific details and provides a consistent interface across environments:

```mermaid
flowchart TD
    User["User"] --> GUIPlugin["DAILA GUI Plugin"]
    User --> ScriptAPI["DAILA Script API"]
    
    subgraph "DAILA Core System"
        GUIPlugin --> DecompilerInterface["DecompilerInterface"]
        ScriptAPI --> DecompilerInterface
        DecompilerInterface --> AIBackends["AI Backends"]
        AIBackends --> LiteLLM["LiteLLMAIAPI"]
        AIBackends --> VarBERT["VariableRenamingAPI"]
        LiteLLM --> PromptSystem["Prompt System"]
    end
    
    subgraph "Decompiler Integration"
        DecompilerInterface --> IDA["IDA Interface"]
        DecompilerInterface --> Ghidra["Ghidra Interface"]
        DecompilerInterface --> BinNinja["Binary Ninja Interface"] 
        DecompilerInterface --> Angr["angr-management Interface"]
    end
    
    subgraph "External AI Services"
        LiteLLM --> OpenAI["OpenAI/ChatGPT"]
        LiteLLM --> Claude["Claude"]
        LiteLLM --> CustomLLM["Custom LLM Endpoint"]
    end
```

Sources: [dailalib/__init__.py:13-80](), [README.md:13-29]()

## Plugin Initialization Flow

When DAILA is loaded by a decompiler, it follows this initialization sequence:

```mermaid
sequenceDiagram
    participant Decompiler
    participant DAILAPlugin as "create_plugin()"
    participant LiteLLMAIAPI
    participant VarBERT as "VariableRenamingAPI"
    participant DecompilerInterface
    
    Decompiler->>DAILAPlugin: Initialize plugin
    DAILAPlugin->>LiteLLMAIAPI: Initialize with delay_init=True
    DAILAPlugin->>LiteLLMAIAPI: load_or_create_config()
    DAILAPlugin->>DAILAPlugin: Create LLM context menu actions
    
    alt VarBERT available
        DAILAPlugin->>VarBERT: Initialize with delay_init=True
        DAILAPlugin->>DAILAPlugin: Create VarBERT context menu actions
    end
    
    DAILAPlugin->>DecompilerInterface: discover(...)
    DecompilerInterface-->>DAILAPlugin: Return decompiler interface
    
    DAILAPlugin->>LiteLLMAIAPI: init_decompiler_interface(deci)
    alt VarBERT available
        DAILAPlugin->>VarBERT: init_decompiler_interface(deci)
    end
    
    DAILAPlugin-->>Decompiler: Return GUI plugin
```

Sources: [dailalib/__init__.py:13-80]()

## Supported AI Capabilities

DAILA provides access to the following AI-powered features:

### LLM-based Capabilities

- **Function summarization**: Generate concise descriptions of decompiled functions
- **Variable renaming**: Suggest meaningful names for variables based on usage patterns
- **Function renaming**: Infer function purposes and suggest appropriate names
- **Source identification**: Identify potential origin libraries of decompiled functions
- **Vulnerability detection**: Highlight potential security issues in decompiled code
- **Man page generation**: Create documentation for library functions
- **Custom prompting**: Allow users to create custom prompts for specific tasks

### VarBERT Capabilities

- **Variable renaming**: Specialized model for predicting variable names in decompiled code
- **Source-like naming**: Option to only rename variables that have source-like usage patterns
- **Full renaming**: Option to rename all variables in a function

Sources: [README.md:103-121](), [dailalib/__init__.py:38-55]()

## Integration Methods

DAILA can be used in two primary ways:

### GUI Integration

In supported decompilers, DAILA adds context menu entries that can be accessed by right-clicking within a function view. These menus provide access to the various AI capabilities.

### Scripting API

DAILA can also be used programmatically through its Python API:

```python
from dailalib import LiteLLMAIAPI
from libbs.api import DecompilerInterface

deci = DecompilerInterface.discover()
ai_api = LiteLLMAIAPI(decompiler_interface=deci)
for function in deci.functions:
    summary = ai_api.summarize_function(function)
```

Sources: [README.md:59-85]()

## Technical Foundation

DAILA is built on several key technologies:

- **LibBS**: A library that provides abstract interfaces to different decompilers
- **LiteLLM**: A unified API for accessing various LLM providers
- **VarBERT**: A specialized model for variable renaming in decompiled code
- **Jinja2**: Used for prompt templating
- **PySide6**: Used for GUI components in the full installation

The system is designed with modularity in mind, allowing for the addition of new decompilers, AI backends, and prompt templates.

Sources: [setup.cfg:15-33](), [README.md:13-29]()

---

