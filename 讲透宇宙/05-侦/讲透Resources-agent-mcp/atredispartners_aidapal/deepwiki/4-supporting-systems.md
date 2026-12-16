<!-- source: DeepWiki mcp.deepwiki.com · repo atredispartners/aidapal · page 4 Supporting Systems · fetched 2026-11-16 -->

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_context/__init__.py](aidapal_context/__init__.py)
- [aidapal_helpers/__init__.py](aidapal_helpers/__init__.py)

</details>



The Supporting Systems in aiDAPal consist of helper modules that provide essential infrastructure and utility functions to enhance the core plugin functionality. These modular components manage contextual information for LLM queries and extract useful data to improve analysis results while keeping the main plugin code clean and focused.

This document provides an overview of these auxiliary systems. For more detailed information on specific subsystems, see:
- [Context Management](#4.1)
- [Data Reference Extraction](#4.2)

## Supporting Systems Architecture

The aiDAPal plugin relies on several supporting systems that work in conjunction with the core plugin components. These systems handle specialized tasks that would otherwise complicate the main plugin logic.

```mermaid
graph TD
    A["aiDAPal Core Plugin"] --> B["Supporting Systems"]
    B --> C["Context Management<br>(aidapal_context)"]
    B --> D["Helper Utilities<br>(aidapal_helpers)"]
    
    C --> C1["Context Gathering"]
    C --> C2["Context Formatting"]
    
    D --> D1["Data Reference Extractor"]
    D --> D2["Utility Functions"]
    
    C1 --> E["LLM Query"]
    C2 --> E
    
    D1 --> F["Enhanced Analysis"]
    D2 --> F
```

Sources: aidapal_context/__init__.py, aidapal_helpers/__init__.py

## Context Management System

The Context Management system (`aidapal_context`) is responsible for gathering, formatting, and managing the contextual information sent to the LLM for analysis. This context provides the LLM with necessary information to generate accurate and relevant suggestions for function names, comments, and variable types.

### Context Management Workflow

The following diagram illustrates how the Context Management system interacts with other components:

```mermaid
sequenceDiagram
    participant PluginCore as "Plugin Core"
    participant ContextMgmt as "Context Management"
    participant OllamaAPI as "Ollama LLM API"
    
    PluginCore->>ContextMgmt: Request Context for Analysis
    ContextMgmt->>ContextMgmt: Gather Code Context
    ContextMgmt->>ContextMgmt: Format Context
    ContextMgmt->>PluginCore: Return Formatted Context
    PluginCore->>OllamaAPI: Send Query with Context
    OllamaAPI->>PluginCore: Return Analysis Results
```

Sources: aidapal_context/__init__.py

## Helper Utilities System

The Helper Utilities system (`aidapal_helpers`) provides a collection of utility functions that support various aspects of the aiDAPal plugin's operation. A key component is the Data Reference Extractor, which enhances the context provided to the LLM by identifying and including data references within functions.

### Data Reference Extraction Process

```mermaid
graph TD
    A["Function Analysis Request"] --> B["Helper Utilities"]
    B --> C["Data Reference Extractor"]
    C --> D["Extract References from Current Function"]
    D --> E["Identify Referenced Data Types"]
    E --> F["Format Data References"]
    F --> G["Enhanced Context for LLM"]
```

Sources: aidapal_helpers/__init__.py

## Integration with Plugin Core

The supporting systems are tightly integrated with the aiDAPal Plugin Core, providing essential services that enhance the plugin's functionality:

```mermaid
graph TD
    A["IDA Pro"] --> B["aiDAPal Plugin Core"]
    
    B --> C["UI System"]
    B --> D["Ollama Integration"]
    B --> E["Supporting Systems"]
    
    E --> F["Context Management<br>(aidapal_context)"]
    E --> G["Helper Utilities<br>(aidapal_helpers)"]
    
    F --> H["LLM Queries"]
    G --> H
    
    H --> D
    D --> I["LLM Response"]
    I --> C
```

Sources: aidapal_context/__init__.py, aidapal_helpers/__init__.py

## System Components

The supporting systems are implemented in two main packages:

| Package | Purpose |
|---------|---------|
| `aidapal_context` | Manages contextual information for LLM queries, including gathering and formatting context |
| `aidapal_helpers` | Provides utility functions and the Data Reference Extractor to enhance analysis quality |

These packages are designed to be modular and extensible, allowing for easy maintenance and future enhancements to the plugin's functionality.

Sources: aidapal_context/__init__.py, aidapal_helpers/__init__.py

## Data Flow in Supporting Systems

The following diagram illustrates how data flows through the supporting systems during the analysis process:

```mermaid
flowchart LR
    A["User Action"] --> B["Plugin Core"]
    B --> C["Helper Utilities"]
    C --> D["Extract Function Information"]
    C --> E["Extract Data References"]
    
    D --> F["Context Management"]
    E --> F
    F --> G["Format Context for LLM"]
    
    G --> H["Ollama API"]
    H --> I["LLM Processing"]
    I --> J["Analysis Results"]
    J --> K["UI System"]
```

Sources: aidapal_context/__init__.py, aidapal_helpers/__init__.py

## Key Responsibilities

The supporting systems handle several critical responsibilities:

1. **Context Gathering**: Collecting relevant information about functions, data structures, and code patterns
2. **Context Formatting**: Organizing gathered information into formats optimized for LLM consumption
3. **Data Reference Extraction**: Identifying and formatting data references to enhance analysis
4. **Utility Functions**: Providing helper functions used throughout the plugin

These responsibilities ensure that the LLM receives the most useful context possible, leading to higher quality analysis results and suggestions.

Sources: aidapal_context/__init__.py, aidapal_helpers/__init__.py

---

