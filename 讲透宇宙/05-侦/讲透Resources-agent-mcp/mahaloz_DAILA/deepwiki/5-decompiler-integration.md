<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 5 Decompiler Integration · fetched 2026-11-16 -->

# Decompiler Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



This document describes the architecture and implementation of DAILA's decompiler integration system. It explains how DAILA abstracts and interfaces with multiple decompiler platforms (IDA Pro, Ghidra, Binary Ninja, and angr-management) through a unified interface, allowing AI capabilities to be used across different reverse engineering environments.

For details on specific decompiler integrations, see:
- [IDA Pro Integration](#5.1)
- [Ghidra Integration](#5.2)
- [Binary Ninja Integration](#5.3)
- [angr-management Integration](#5.4)

## Overview

DAILA's decompiler integration is designed with a plugin-based architecture that allows it to operate within multiple decompiler environments while providing consistent AI functionality. The integration layer abstracts away decompiler-specific details, enabling DAILA to interact with decompiled code regardless of the underlying platform.

```mermaid
graph TD
    User["User"] --> Decompiler["Decompiler GUI"]
    Decompiler --> DAILA["DAILA Plugin"]
    DAILA --> DecompilerInterface["DecompilerInterface"]
    DecompilerInterface --> IDA["IDA Pro Adapter"]
    DecompilerInterface --> Ghidra["Ghidra Adapter"]
    DecompilerInterface --> BinNinja["Binary Ninja Adapter"]
    DecompilerInterface --> Angr["angr-management Adapter"]
    
    DAILA --> LiteLLMAIAPI["LiteLLMAIAPI"]
    DAILA --> VariableRenamingAPI["VariableRenamingAPI (optional)"]
    
    LiteLLMAIAPI --> AIModels["AI Models"]
    VariableRenamingAPI --> VarBERT["VarBERT Model"]
```

**Decompiler Integration Architecture**

Sources: [dailalib/__init__.py:61-78]()

## Integration Mechanism

DAILA uses a discovery mechanism to detect and connect to the appropriate decompiler environment. This is implemented through the `DecompilerInterface` class from the `libbs.api` module, which provides a uniform interface for interacting with different decompilers.

### Plugin Entry Points

Different decompilers require different entry points for plugins:

| Decompiler | Entry Point Mechanism | Implementation |
|------------|------------------------|----------------|
| IDA Pro | `PLUGIN_ENTRY` function | Called by IDA when loading plugins |
| Binary Ninja | Plugin object | Registered through Binary Ninja's plugin framework |
| Ghidra | Python script | Uses a bridge server for Python 2/3 compatibility |
| angr-management | `BasePlugin` subclass | Integrated through angr's plugin system |

Sources: [dailalib/daila_plugin.py:9-73]()

### Plugin Creation Flow

```mermaid
sequenceDiagram
    participant Decompiler as "Decompiler"
    participant Plugin as "daila_plugin.py"
    participant DAILA as "dailalib.__init__.create_plugin"
    participant Libbs as "DecompilerInterface.discover"
    
    Decompiler->>Plugin: Load plugin
    
    alt Python 2 (Ghidra)
        Plugin->>Plugin: Start GhidraBridgeServer
        Plugin->>Plugin: Run external Python process
    else Python 3 (Other decompilers)
        alt IDA Pro
            Plugin->>DAILA: PLUGIN_ENTRY()
        else angr-management
            Plugin->>Plugin: Create AngrBSPluginThunk
            Plugin->>DAILA: create_plugin()
        else Binary Ninja
            Plugin->>DAILA: create_plugin()
        end
    end
    
    DAILA->>DAILA: Initialize LiteLLMAIAPI
    DAILA->>DAILA: Create context menu actions
    DAILA->>DAILA: Check for VarBERT availability
    DAILA->>Libbs: discover(force_decompiler, plugin_name, ...)
    Libbs->>DAILA: Return decompiler interface (deci)
    DAILA->>DAILA: Initialize APIs with deci
    DAILA->>Plugin: Return deci.gui_plugin
```

**Plugin Initialization Sequence**

Sources: [dailalib/__init__.py:13-80](), [dailalib/daila_plugin.py:7-73]()

## Decompiler Interface Abstraction

The `DecompilerInterface` class serves as an abstraction layer between DAILA and the underlying decompilers. It provides a unified API for:

1. Accessing decompiled code
2. Manipulating functions and variables
3. Adding and modifying comments
4. Interacting with the GUI

```mermaid
classDiagram
    class DecompilerInterface {
        +discover(force_decompiler, plugin_name, ...) DecompilerInterface
        +info(message)
        +get_selected_function() Function
        +rename_function(func, new_name)
        +rename_variable(func, var, new_name)
        +add_comment(func, address, comment)
        +gui_plugin
    }
    
    DecompilerInterface <|-- IDADecompilerInterface
    DecompilerInterface <|-- GhidraDecompilerInterface
    DecompilerInterface <|-- BinaryNinjaDecompilerInterface
    DecompilerInterface <|-- AngrDecompilerInterface
    
    class IDADecompilerInterface {
        +implement API for IDA
    }
    
    class GhidraDecompilerInterface {
        +implement API for Ghidra
    }
    
    class BinaryNinjaDecompilerInterface {
        +implement API for Binary Ninja
    }
    
    class AngrDecompilerInterface {
        +implement API for angr-management
    }
```

**DecompilerInterface Class Hierarchy**

Sources: [dailalib/__init__.py:14-68]()

## Integration Components

The integration consists of several key components:

### 1. Context Menu System

DAILA integrates into the decompiler's UI through context menus, providing easy access to AI-powered functionality:

```mermaid
graph TD
    ContextMenu["DAILA Context Menu"]
    
    subgraph "LLM Submenu"
        LLMPrompts["LLM Prompts"]
        LLMChat["Open LLM Chat"]
        LLMSettings["Settings"]
    end
    
    subgraph "VarBERT Submenu (if available)"
        VarRenameSource["Suggest new variable names (source-like only)"]
        VarRenameAll["Suggest new variable names (for all variables)"]
    end
    
    ContextMenu --> LLMPrompts
    ContextMenu --> LLMChat
    ContextMenu --> LLMSettings
    ContextMenu --> VarRenameSource
    ContextMenu --> VarRenameAll
```

**Context Menu Structure**

Sources: [dailalib/__init__.py:25-55]()

### 2. Ghidra Bridge for Python 2/3 Compatibility

For Ghidra integration, DAILA uses a bridge approach to handle Python 2/3 compatibility issues:

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra (Python 2)"
    participant Bridge as "GhidraBridgeServer"
    participant DAILA as "DAILA Backend (Python 3)"
    
    Ghidra->>Bridge: Start bridge server
    Bridge->>DAILA: Start Python 3 process
    DAILA->>Bridge: Send commands
    Bridge->>Ghidra: Execute commands
    Ghidra->>Bridge: Return results
    Bridge->>DAILA: Pass results back
```

**Ghidra Bridge Communication**

Sources: [dailalib/daila_plugin.py:17-41]()

### 3. Plugin Registration

DAILA registers itself differently in each decompiler:

| Decompiler | Registration Method | File |
|------------|---------------------|------|
| IDA Pro | `PLUGIN_ENTRY` function | daila_plugin.py |
| Ghidra | Script with metadata comments | daila_plugin.py |
| Binary Ninja | Direct plugin loading | daila_plugin.py |
| angr-management | Plugin class + TOML metadata | plugin.toml + daila_plugin.py |

Sources: [dailalib/daila_plugin.py:1-73](), [dailalib/plugin.toml:1-13]()

## Integration Flow with AI Components

```mermaid
graph TD
    DecompilerPlugin["Decompiler Plugin (daila_plugin.py)"]
    CreatePlugin["create_plugin() in __init__.py"]
    DECI["DecompilerInterface.discover()"]
    LiteLLM["LiteLLMAIAPI"]
    VarBERT["VariableRenamingAPI (if available)"]
    MenuActions["Context Menu Actions"]
    
    DecompilerPlugin --> CreatePlugin
    CreatePlugin --> LiteLLM
    CreatePlugin --> MenuActions
    CreatePlugin --> DECI
    
    subgraph "Optional Components"
        VarBERT
    end
    
    DECI --> DecompilerAdapter["Decompiler-Specific Adapter"]
    CreatePlugin -- "if available" --> VarBERT
    
    LiteLLM -- "init_decompiler_interface()" --> DECI
    VarBERT -- "init_decompiler_interface()" --> DECI
```

**Integration Flow with AI Components**

Sources: [dailalib/__init__.py:13-80]()

## Data Flow in the Integrated Environment

```mermaid
graph TD
    User["User"] -- "Context Menu Selection" --> DAILA["DAILA Plugin"]
    
    DAILA -- "Query Function" --> DecompilerInterface["DecompilerInterface"]
    DecompilerInterface -- "Return Decompiled Code" --> DAILA
    
    DAILA -- "Format Prompt" --> AISystem["AI System (LLM/VarBERT)"]
    AISystem -- "Return Response" --> DAILA
    
    DAILA -- "Apply Changes" --> DecompilerInterface
    DecompilerInterface -- "Update Decompiler View" --> User
```

**Data Flow in Integrated Environment**

Sources: [dailalib/__init__.py:13-80]()

## Adding Support for New Decompilers

To extend DAILA to support additional decompilers, the process involves:

1. Creating a new subclass of `DecompilerInterface` that implements the required methods for the target decompiler
2. Updating the discovery mechanism to detect and instantiate the new interface
3. Implementing appropriate plugin entry points for the target decompiler

For more detailed information on extending decompiler support, see [Supporting Additional Decompilers](#8.3).

Sources: [dailalib/__init__.py:61-68](), [dailalib/daila_plugin.py:42-73]()

## Summary

DAILA's decompiler integration provides a unified framework for bringing AI-powered assistance to multiple decompiler platforms. The abstraction layers enable consistent functionality across different environments while hiding the complexity of decompiler-specific implementations. 

The integration system is designed to be extensible, allowing for additional decompilers to be supported in the future while maintaining the core functionality of DAILA's AI capabilities.

---

