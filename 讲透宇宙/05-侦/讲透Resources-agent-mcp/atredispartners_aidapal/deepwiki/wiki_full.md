# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)

</details>



This guide provides detailed instructions for installing and configuring the aiDAPal plugin for IDA Pro. The guide covers Ollama setup, model acquisition, plugin installation, and initial configuration. For information about using the plugin after installation, see [User Guide](#5).

## Prerequisites

Before installing aiDAPal, ensure your system meets the following requirements:

- IDA Pro with Hex-Rays decompiler installed
- Python with the `requests` library installed
- Sufficient disk space for the LLM model (~4.4 GB)
- Administrative access (for Ollama installation)

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B{"All Requirements Met?"}
    B -->|No| C["Install Missing Components"]
    B -->|Yes| D["Proceed to Installation"]
    C --> B
    
    subgraph "Required Components"
        E["IDA Pro with Hex-Rays"]
        F["Python + requests library"]
        G["Ollama (will install in next step)"]
        H["4.4+ GB free disk space"]
    end
```

Sources: [README.md:9-29]()

## Installation Process Overview

The aiDAPal installation consists of three main components:

1. **Ollama Setup**: Installing the Ollama service for hosting the LLM
2. **Model Configuration**: Downloading and configuring the aiDAPal fine-tuned model
3. **Plugin Installation**: Setting up the plugin in IDA Pro

```mermaid
flowchart LR
    A["Installation Process"] --> B["1. Ollama Setup"]
    A --> C["2. Model Configuration"]
    A --> D["3. Plugin Installation"]
    
    B --> B1["Install Ollama application"]
    B --> B2["Configure Ollama service"]
    
    C --> C1["Download model weights"]
    C --> C2["Download Ollama modelfile"]
    C --> C3["Create model in Ollama"]
    
    D --> D1["Copy plugin files to IDA plugins directory"]
    D --> D2["Configure plugin settings"]
```

Sources: [README.md:9-38]()

## 1. Ollama Setup

aiDAPal uses Ollama as the backend service to interact with the LLM. Ollama provides a simple API that the plugin uses to generate analysis results.

### Installing Ollama

1. Visit the [Ollama website](https://ollama.com/) and download the appropriate version for your operating system
2. Install Ollama following the instructions for your platform
3. Verify Ollama is running by checking for the Ollama service in your system processes or task manager

### Python Dependencies

Install the required Python library:

```bash
pip install requests
```

Sources: [README.md:10-11](), [README.md:28-29]()

## 2. Model Configuration

aiDAPal requires a specific fine-tuned model to provide accurate analysis results for reverse engineering tasks.

### Downloading the Model Files

1. Download the fine-tuned weights:
   - aiDAPal model file: `aidapal-8k.Q4_K_M.gguf` (approximately 4.4 GB)
   - Source: https://huggingface.co/AverageBusinessUser/aidapal/blob/main/aidapal-8k.Q4_K_M.gguf

2. Download the Ollama modelfile:
   - File: `aidapal.modelfile`
   - Source: https://huggingface.co/AverageBusinessUser/aidapal/blob/main/aidapal.modelfile

### Creating the Model in Ollama

1. Place both downloaded files in the same directory
2. Open a terminal or command prompt in that directory
3. Execute the following command:

```bash
ollama create aidapal -f aidapal.modelfile
```

4. Verify the model was created successfully by running:

```bash
ollama list
```

You should see an entry for `aidapal` in the list:

```
NAME                       ID           SIZE   MODIFIED
aidapal:latest             d04d7b95027b 4.4 GB 2 months ago
```

```mermaid
sequenceDiagram
    participant User
    participant Filesystem
    participant Ollama
    participant OllamaRegistry
    
    User->>Filesystem: Download model files
    Note over User,Filesystem: aidapal-8k.Q4_K_M.gguf & aidapal.modelfile
    User->>Ollama: Run "ollama create aidapal -f aidapal.modelfile"
    Ollama->>Filesystem: Read model files
    Ollama->>OllamaRegistry: Register model as "aidapal"
    User->>Ollama: Run "ollama list"
    Ollama->>User: Confirm "aidapal" is registered
```

Sources: [README.md:13-27]()

## 3. Plugin Installation

### Installing the Plugin in IDA Pro

1. Download the aiDAPal plugin files from the [GitHub repository](https://github.com/atredispartners/aidapal)
2. Locate your IDA Pro plugins directory:
   - Windows: `C:\Program Files\IDA Pro X.X\plugins`
   - macOS: `/Applications/IDA Pro X.X/plugins`
   - Linux: `/opt/idapro-X.X/plugins` or custom installation path
3. Copy the following files to your IDA Pro plugins directory:
   - `idapal.py` (main plugin file)
   - `aidapal_context.py` (context management module)
   - `aidapal_helpers.py` (helper utilities)
   - `idapal_qt_interface.py` (UI components)
   - `ida-plugin.json` (plugin metadata)

```mermaid
graph TD
    A["aiDAPal Plugin Files"] --> B["idapal.py"]
    A --> C["aidapal_context.py"]
    A --> D["aidapal_helpers.py"]
    A --> E["idapal_qt_interface.py"]
    A --> F["ida-plugin.json"]
    
    subgraph "IDA Pro Plugins Directory"
        B
        C
        D
        E
        F
    end
    
    G["IDA Pro"] --> H["Loads Plugin"]
    H --> I["Registers Entry Point"]
    I --> J["idapal.py"]
```

Sources: [ida-plugin.json:1-8]()

### Plugin Configuration

The plugin is configured to use default settings that work for most users. If needed, you can customize these settings by editing the `idapal.py` file:

```python
# this list holds the list of models registered with Ollama to be accessible from the plugin.
models = ['aidapal']
# where ollama service is running
ollama_url = "http://localhost:11434/api/generate"
```

Common configuration scenarios:

| Scenario | Configuration Change |
|----------|----------------------|
| Ollama running on a different machine | Change `ollama_url` to point to the correct server (e.g., `"http://192.168.1.100:11434/api/generate"`) |
| Using a different model name | Add or change the model name in the `models` list (e.g., `models = ['my-custom-aidapal']`) |
| Using multiple models | Add all model names to the `models` list (e.g., `models = ['aidapal', 'codellama']`) |

Sources: [README.md:31-38]()

## 4. Installation Verification

To verify that the aiDAPal plugin is installed and configured correctly:

1. Launch IDA Pro
2. Open a binary file for analysis
3. Wait for the initial analysis to complete and for the Hex-Rays decompiler to generate pseudocode
4. Right-click in the Hex-Rays pseudocode view
5. Look for the aiDAPal context menu options

If the aiDAPal options appear in the context menu, the plugin is correctly installed. You can further verify by selecting one of the analysis options and checking if the results dialog appears.

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "aiDAPal Plugin"
    participant Ollama as "Ollama API"
    
    User->>IDA: Open IDA Pro
    IDA->>Plugin: Load from plugins directory
    Note over IDA,Plugin: Plugin registered with entry point "idapal.py"
    User->>IDA: Open binary file
    IDA->>IDA: Complete initial analysis
    User->>IDA: Right-click in pseudocode view
    IDA->>User: Show context menu with aiDAPal options
    User->>Plugin: Select aiDAPal analysis option
    Plugin->>Ollama: Send analysis request
    Ollama->>Plugin: Return analysis results
    Plugin->>User: Display results dialog
```

Sources: [README.md:40-52](), [ida-plugin.json:1-8]()

## System Component Architecture

The following diagram illustrates how the installed components interact:

```mermaid
graph TD
    A["IDA Pro"] --> B["aiDAPal Plugin"]
    B --> C["idapal.py"]
    B --> D["aidapal_context.py"]
    B --> E["aidapal_helpers.py"]
    B --> F["idapal_qt_interface.py"]
    
    C --> G["Ollama API"]
    G --> H["Ollama Service"]
    H --> I["aidapal LLM Model"]
    
    C --> J["Plugin Functions"]
    J --> K["Function Analysis"]
    J --> L["Data Analysis"]
    J --> M["Selection Analysis"]
```

Sources: [README.md:5-8](), [ida-plugin.json:1-8]()

## Troubleshooting

If you encounter issues during installation or setup, check these common problems:

| Issue | Possible Solution |
|-------|-------------------|
| Plugin doesn't appear in IDA Pro | Ensure all plugin files are in the correct plugins directory |
| "Module not found" error | Check that all required Python modules are installed |
| Cannot connect to Ollama | Verify Ollama is running and accessible at the configured URL |
| Model not found | Confirm the model was created in Ollama using `ollama list` |
| Slow generation results | Normal behavior on some hardware; performance depends on your system |

For ARM-based Macs (M-series), generation speed will be notably faster than on some other platforms.

Sources: [README.md:52-53]()

---

# Page: Core Plugin Architecture

# Core Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [idapal.py](idapal.py)

</details>



This page documents the core architecture of the aiDAPal plugin, explaining how its components work together to enhance reverse engineering in IDA Pro through local Large Language Models (LLMs). For details on how the plugin integrates specifically with IDA Pro's interfaces, see [Plugin Integration with IDA Pro](#2.1). For information about how aiDAPal communicates with Ollama, see [Ollama LLM Integration](#2.2).

## Plugin Structure Overview

The aiDAPal plugin is built around a modular architecture that integrates with IDA Pro's plugin system, extracts code and data context, communicates with Ollama's LLM service, and presents analysis results through a custom UI.

### Core Components Architecture

```mermaid
flowchart TD
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        PLUGIN["idapal.py<br>(Entry Point)"]
        HOOKS["UI_Hooks"]
        ACTIONS["Action Handlers"]
        CTX["Context Management"]
        HELPERS["Helper Utilities"]
    end
    
    subgraph "External Systems"
        OLLAMA["Ollama API"]
        LLM["LLM Models"]
    end
    
    subgraph "UI Layer"
        UI["idapal_qt_interface"]
    end
    
    IDA <--> PLUGIN
    PLUGIN --> HOOKS
    HOOKS --> ACTIONS
    ACTIONS --> CTX
    ACTIONS --> HELPERS
    ACTIONS --> OLLAMA
    OLLAMA --> LLM
    OLLAMA --> PLUGIN
    PLUGIN --> UI
```

Sources: [idapal.py:1-340](), [ida-plugin.json:1-9]()

## Entry Point and Initialization

aiDAPal starts with the `idapal.py` module, which is identified as the entry point in the `ida-plugin.json` metadata file. The initialization process includes:

1. Loading required IDA Pro modules
2. Registering action handlers for different analysis types
3. Installing UI hooks for context menus
4. Setting up the Ollama API integration

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "idapal.py"
    participant Hooks as "MyHooks Class"
    participant Actions as "Action Handlers"
    
    IDA->>Plugin: Load plugin (from ida-plugin.json)
    Plugin->>Plugin: Import dependencies
    Plugin->>Plugin: Configure logging
    Plugin->>Plugin: Define models and Ollama URL
    
    loop For each model
        Plugin->>Actions: Register "Full Function" action
        Plugin->>Actions: Register "Selection" action
        Plugin->>Actions: Register "Data" action
    end
    
    Plugin->>Hooks: Create UI_Hooks instance
    Plugin->>IDA: Install hooks
    
    Note over IDA, Plugin: Plugin is now loaded and ready
```

Sources: [idapal.py:1-40](), [idapal.py:273-330](), [ida-plugin.json:1-9]()

## Action Registration System

aiDAPal registers three types of actions for each configured model:

1. **Full Function Analysis** - Analyzes an entire function
2. **Selection Analysis** - Analyzes only selected code
3. **Data Analysis** - Analyzes data references

These actions are registered with IDA Pro and attached to popup menus in the pseudocode and disassembly views.

### Action Registration Process

```mermaid
flowchart LR
    subgraph "Action Registration"
        MODELS["models list"]
        REGISTER["register_action()"]
        FHANDLER["FunctionDecompilerHandler"]
        DHANDLER["DataAnalysisHandler"]
        ACTIONS["code_actions & data_actions lists"]
    end
    
    subgraph "UI Hook Integration"
        HOOKS["MyHooks class"]
        POPUP["finish_populating_widget_popup()"]
        ATTACH["attach_action_to_popup()"]
    end
    
    MODELS -->|iterate| REGISTER
    REGISTER -->|create| FHANDLER
    REGISTER -->|create| DHANDLER
    FHANDLER --> ACTIONS
    DHANDLER --> ACTIONS
    
    HOOKS -->|implements| POPUP
    POPUP -->|uses| ACTIONS
    POPUP -->|calls| ATTACH
```

Sources: [idapal.py:206-270](), [idapal.py:274-312](), [idapal.py:315-330]()

## Analysis Pipeline

When a user triggers an analysis action, aiDAPal follows a sequential pipeline to process the request:

1. Extract relevant code or data
2. Gather contextual information
3. Send to Ollama API for LLM analysis
4. Process the results
5. Display the results in a UI for user interaction

### Analysis Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Async as "async_call()"
    participant Analysis as "do_analysis()"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUI"
    
    User->>IDA: Trigger action from context menu
    IDA->>Handler: Activate handler
    Handler->>Handler: Extract code/data context
    Handler->>Async: Start async thread with context
    
    Async->>Analysis: Send formatted prompt to LLM
    Analysis->>Ollama: POST request to Ollama API
    Ollama->>Analysis: Return JSON response
    Analysis->>Async: Parse and return result
    
    Async->>UI: Execute UI request to show results
    UI->>User: Display results dialog
    User->>UI: Accept/reject suggestions
    UI->>IDA: Update database if accepted
```

Sources: [idapal.py:52-64](), [idapal.py:112-134](), [idapal.py:206-270]()

## Context Management

The plugin uses a specialized context management system to gather relevant information for LLM analysis. This includes:

1. Manual context added by the user via `aidapal_add_context()` and `aidapal_get_context()`
2. Function context from decompiled code
3. Data references extracted via `get_function_data_ref_comments()`

### Context Flow

```mermaid
flowchart TD
    subgraph "Context Sources"
        MANUAL["aidapal_manual_juice<br>(Manual Context)"]
        FUNC["Current Function Code"]
        SEL["Selected Code (if any)"]
        DREF["Data References"]
    end
    
    subgraph "Context Processing"
        ADD["aidapal_add_context()"]
        GET["aidapal_get_context()"]
        DREFS["get_function_data_ref_comments()"]
        JUICE["context_juicer"]
    end
    
    subgraph "Analysis Integration"
        ASYNC["async_call()"]
        ANALYSIS["do_analysis()"]
    end
    
    ADD -->|append to| MANUAL
    MANUAL -->|read by| GET
    FUNC -->|passed to| ASYNC
    SEL -->|optional| ASYNC
    DREF -->|gathered by| DREFS
    DREFS -->|uses| JUICE
    GET -->|provides| DREFS
    DREFS -->|provides| ASYNC
    ASYNC -->|formats prompt| ANALYSIS
```

Sources: [idapal.py:35-50](), [idapal.py:112-134](), [idapal.py:185-203]()

## Code and Data Extraction

aiDAPal provides specialized functions for extracting code and data contexts:

1. `get_hexrays_selection()` - Extracts user-selected code in the decompiler view
2. `get_data_references_query()` - Extracts references to data throughout the binary
3. `get_function_data_ref_comments()` - Gathers references to data used by a function

### Extraction Mechanisms

```mermaid
flowchart TD
    subgraph "Code Extraction"
        SEL["get_hexrays_selection()"]
        WIDGET["get_widget_lines()"]
    end
    
    subgraph "Data Reference Extraction"
        DREFS["get_data_references_query()"]
        FUNC_REFS["get_function_data_ref_comments()"]
        JUICE["context_juicer.gather_unique_data_references()"]
    end
    
    subgraph "IDA Pro APIs"
        READ_SEL["read_selection()"]
        XREFS["XrefsTo()"]
        DECOMPILE["decompile()"]
    end
    
    SEL -->|uses| READ_SEL
    SEL -->|calls| WIDGET
    
    DREFS -->|uses| XREFS
    DREFS -->|uses| DECOMPILE
    
    FUNC_REFS -->|calls| JUICE
```

Sources: [idapal.py:72-109](), [idapal.py:132-184](), [idapal.py:185-203]()

## Ollama API Integration

The plugin communicates with Ollama through a simple HTTP API:

1. The Ollama endpoint is configured at `http://127.0.0.1:11434/api/generate`
2. Requests include the model name, prompt, and configuration parameters
3. Responses are expected to be in JSON format

### API Communication Flow

```mermaid
sequenceDiagram
    participant Plugin as "aiDAPal Plugin"
    participant API as "do_analysis()"
    participant Ollama as "Ollama API"
    participant LLM as "LLM Model"
    
    Plugin->>API: Call with code context and model name
    API->>API: Format JSON payload
    API->>Ollama: POST to /api/generate
    Ollama->>LLM: Process prompt with model
    LLM->>Ollama: Generate completion
    Ollama->>API: Return JSON response
    API->>API: Parse JSON response
    API->>Plugin: Return structured result
```

Sources: [idapal.py:28-30](), [idapal.py:52-64]()

## Action Handler Implementation

The plugin uses two main handler classes to process user actions:

1. `FunctionDecompilerHandler` - Processes function and selection analysis requests
2. `DataAnalysisHandler` - Processes data reference analysis requests

Both handlers follow the IDA Pro action handler pattern by implementing `activate()` and `update()` methods.

### Handler Class Structure

```mermaid
classDiagram
    class ida_kernwin_action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class FunctionDecompilerHandler {
        -model: string
        -selection: boolean
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    class DataAnalysisHandler {
        -model: string
        -selection: boolean
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    ida_kernwin_action_handler_t <|-- FunctionDecompilerHandler
    ida_kernwin_action_handler_t <|-- DataAnalysisHandler
```

Sources: [idapal.py:206-271]()

## UI Integration

The plugin uses a custom UI class (`aiDAPalUIForm`) from the `idapal_qt_interface` module to display analysis results. The UI allows users to view and selectively apply suggested changes to:

1. Function names
2. Comments
3. Variable names and types

### UI Integration Flow

```mermaid
flowchart LR
    subgraph "Analysis Process"
        ASYNC["async_call()"]
        ANALYSIS["do_analysis()"]
        RESULT["Analysis Result"]
    end
    
    subgraph "UI Integration"
        SHOW["do_show_ui()"]
        UI["aiDAPalUI()"]
        REQUESTS["execute_ui_requests()"]
    end
    
    subgraph "IDA Pro Updates"
        UPDATE["Update IDA database"]
    end
    
    ANALYSIS -->|returns| RESULT
    RESULT -->|passed to| SHOW
    SHOW -->|creates| UI
    ASYNC -->|schedules| REQUESTS
    REQUESTS -->|executes| SHOW
    UI -->|if accepted| UPDATE
```

Sources: [idapal.py:67-69](), [idapal.py:125-129]()

## Error Handling

aiDAPal implements error handling through:

1. Logging framework to record operations and errors
2. Try/except blocks for critical operations
3. Checks for valid conditions before proceeding with operations

```
| Error Scenario | Handling Mechanism | Message |
|----------------|---------------------|---------|
| Invalid function | Check for null | not currently in a function - is ida view synced with hexrays view? |
| No selection | Check for null | no selection |
| Decompilation failure | Try/except | decompilation failed for function |
| JSON parsing error | Try/except | error unpacking response |
| No data references | Check for empty string | no data references found |
```

Sources: [idapal.py:24-25](), [idapal.py:52-64](), [idapal.py:206-270]()

## Plugin Lifecycle Management

The plugin implements proper lifecycle management:

1. Initialization when loaded by IDA Pro
2. Registration of actions and hooks
3. Proper unloading via the `unload_plugin()` function

### Plugin Lifecycle

```mermaid
flowchart TD
    subgraph "Initialization"
        LOAD["IDA loads plugin"]
        IMPORT["Import dependencies"]
        REGISTER["Register actions"]
        HOOK["Install hooks"]
    end
    
    subgraph "Operation"
        USER["User invokes actions"]
        PROCESS["Process requests"]
        DISPLAY["Display results"]
    end
    
    subgraph "Termination"
        UNLOAD["unload_plugin() called"]
        UNREG["Unregister actions"]
        UNHOOK["Remove hooks"]
    end
    
    LOAD --> IMPORT
    IMPORT --> REGISTER
    REGISTER --> HOOK
    
    HOOK --> USER
    USER --> PROCESS
    PROCESS --> DISPLAY
    
    DISPLAY --> UNLOAD
    UNLOAD --> UNREG
    UNREG --> UNHOOK
```

Sources: [idapal.py:273-340]()

## Threading Model

aiDAPal uses a threaded model to ensure the IDA Pro UI remains responsive during LLM analysis:

1. Main UI thread for user interaction
2. Background thread for LLM API calls
3. UI requests to update the interface with results

### Threading Structure

```mermaid
sequenceDiagram
    participant Main as "Main IDA Thread"
    participant Handler as "Action Handler"
    participant BG as "Background Thread"
    participant API as "Ollama API"
    participant UI as "UI Thread"
    
    Main->>Handler: User action
    Handler->>BG: Start thread with async_call
    Main->>Main: Continue UI responsiveness
    
    BG->>API: Send request to Ollama
    API->>BG: Return response
    
    BG->>Main: execute_ui_requests()
    Main->>UI: Show results dialog
    UI->>Main: Apply changes if accepted
```

Sources: [idapal.py:112-134](), [idapal.py:234-235](), [idapal.py:266-267]()

## Integration Points

aiDAPal integrates with several IDA Pro subsystems:

1. **UI Integration** - Context menus in pseudocode and disassembly views
2. **Decompiler Integration** - Access to decompiled functions
3. **Database Integration** - Reading and updating function names, comments, and types
4. **API Integration** - Using IDA APIs for cross-references and function analysis

Sources: [idapal.py:1-9](), [idapal.py:315-330]()

---

# Page: Plugin Integration with IDA Pro

# Plugin Integration with IDA Pro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida-plugin.json](ida-plugin.json)
- [idapal.py](idapal.py)

</details>



## Purpose and Scope

This document explains how the aiDAPal plugin integrates with IDA Pro's architecture and APIs. It covers the plugin initialization process, action registration, UI integration, and execution flow of the different analysis types. For information about the Ollama LLM integration that powers the analysis capabilities, see [Ollama LLM Integration](#2.2).

## Plugin Initialization Process

aiDAPal is loaded by IDA Pro based on the metadata defined in `ida-plugin.json`, which specifies the entry point for the plugin:

### Plugin Entry Point Specification

```mermaid
flowchart TD
    IDA["IDA Pro"] --> PLUGIN["Load ida-plugin.json"]
    PLUGIN --> ENTRY["Locate entry point (idapal.py)"]
    ENTRY --> EXEC["Execute plugin code"]
    EXEC --> ACTIONS["Register plugin actions"]
    EXEC --> HOOKS["Install UI hooks"]
    ACTIONS --> READY["Plugin ready for use"]
    HOOKS --> READY
```

The entry point `idapal.py` is executed when IDA Pro loads the plugin. During initialization, the plugin:

1. Imports necessary IDA Pro APIs (ida_kernwin, ida_hexrays, ida_funcs, etc.)
2. Loads its own components (UI interface, context management, helper utilities)
3. Registers a set of actions for each supported LLM model
4. Installs UI hooks to integrate these actions into IDA Pro's context menus

Sources: [ida-plugin.json:1-9](), [idapal.py:1-33]()

## Action Registration

aiDAPal registers three types of analysis actions for each model specified in the `models` list:

| Action Type | Handler Class | Description |
|-------------|--------------|-------------|
| Full Function | `FunctionDecompilerHandler` | Analyzes the entire decompiled function |
| Selection | `FunctionDecompilerHandler` | Analyzes only the selected code in pseudocode view |
| Data | `DataAnalysisHandler` | Analyzes data references to a selected data item |

### Action Registration Process

```mermaid
flowchart TD
    START["Plugin Initialization"] --> MODELS["For each model in models list"]
    
    MODELS --> FF["Register Full Function action\n(model_ff)"]
    MODELS --> SEL["Register Selection action\n(model_sel)"]
    MODELS --> DATA["Register Data action\n(model_data)"]
    
    FF --> FF_HANDLER["Create FunctionDecompilerHandler"]
    SEL --> SEL_HANDLER["Create FunctionDecompilerHandler\nwith selection=True"]
    DATA --> DATA_HANDLER["Create DataAnalysisHandler"]
    
    FF_HANDLER --> REG_FF["ida_kernwin.register_action()"]
    SEL_HANDLER --> REG_SEL["ida_kernwin.register_action()"]
    DATA_HANDLER --> REG_DATA["ida_kernwin.register_action()"]
```

The registration process creates unique action IDs for each combination of model and analysis type. For example, for the default "aidapal" model, it creates:
- `aidapal_ff` for full function analysis
- `aidapal_sel` for selection analysis
- `aidapal_data` for data analysis

Sources: [idapal.py:274-312]()

## UI Integration

aiDAPal integrates with IDA Pro's UI through the `MyHooks` class, which subclasses `ida_kernwin.UI_Hooks`. This class intercepts when context menus are being populated and adds aiDAPal's actions to them.

### Context Menu Integration

```mermaid
classDiagram
    class "ida_kernwin.UI_Hooks" {
        +finish_populating_widget_popup(widget, popup_handle)
        +...other methods...
    }
    
    class "MyHooks" {
        +finish_populating_widget_popup(widget, popup_handle)
    }
    
    "ida_kernwin.UI_Hooks" <|-- "MyHooks"
    
    note for "MyHooks" "Intercepts context menu population\nand adds aiDAPal actions"
```

The `finish_populating_widget_popup` method determines the widget type (pseudocode or disassembly view) and attaches the appropriate actions to the context menu. This creates a hierarchical menu structure:

```mermaid
graph TD
    CM["IDA Pro Context Menu"] --> AP["aiDAPal"]
    AP --> MODEL["Model (e.g., aidapal)"]
    MODEL --> FF["Full Function"]
    MODEL --> SEL["Selection"]
    MODEL --> DATA["Data"]
```

Sources: [idapal.py:315-330]()

## Action Handlers

aiDAPal implements two main action handler classes that derive from `ida_kernwin.action_handler_t`:

### Handler Class Hierarchy

```mermaid
classDiagram
    class "ida_kernwin.action_handler_t" {
        +activate(ctx)
        +update(ctx)
    }
    
    class "FunctionDecompilerHandler" {
        +model: string
        +selection: bool
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    class "DataAnalysisHandler" {
        +model: string
        +selection: bool
        +__init__(model, selection)
        +activate(ctx)
        +update(ctx)
    }
    
    "ida_kernwin.action_handler_t" <|-- "FunctionDecompilerHandler"
    "ida_kernwin.action_handler_t" <|-- "DataAnalysisHandler"
```

These handlers implement the `activate` method which is called when the user selects the corresponding action from the context menu. The handlers:

1. Extract the necessary code or data from IDA Pro
2. Gather contextual information
3. Initiate the analysis process asynchronously
4. Display the results in the aiDAPal UI

Sources: [idapal.py:206-271]()

## Analysis Workflow

When a user invokes an aiDAPal action, the following execution flow is triggered:

### Analysis Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Thread as "Background Thread"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPal UI"
    
    User->>IDA: Right-click in IDA view
    IDA->>Handler: Display context menu with aiDAPal options
    User->>Handler: Select aiDAPal action
    Handler->>Handler: activate() method called
    
    alt FunctionDecompilerHandler
        Handler->>IDA: ida_hexrays.decompile(current_ea)
        IDA->>Handler: Return pseudocode
        
        alt Selection mode
            Handler->>IDA: get_hexrays_selection()
            IDA->>Handler: Return selected text
        end
        
        Handler->>IDA: get_function_data_ref_comments()
        IDA->>Handler: Return data references
    else DataAnalysisHandler
        Handler->>IDA: get_data_references_query()
        IDA->>Handler: Return data references
    end
    
    Handler->>Thread: Launch async_call() in new thread
    Thread->>Ollama: do_analysis(code, model_name)
    Ollama->>Thread: Return analysis results
    Thread->>UI: Display aiDAPalUI form
    User->>UI: Review and accept/reject changes
    
    alt User accepts changes
        UI->>IDA: Update IDA database
        IDA->>User: Show updated view
    else User rejects changes
        UI->>User: Close dialog without changes
    end
```

The use of background threads ensures that IDA Pro's UI remains responsive during the analysis process, which can take several seconds depending on the complexity of the code and the LLM's processing time.

Sources: [idapal.py:112-130](), [idapal.py:52-64](), [idapal.py:67-69]()

## Data Extraction Methods

aiDAPal uses several methods to extract code and data from IDA Pro:

### For Function Analysis
- `ida_hexrays.decompile()` - Gets pseudocode for the current function
- `get_hexrays_selection()` - Gets selected text from pseudocode view
- `get_function_data_ref_comments()` - Gathers data references related to the function

### For Data Analysis
- `get_data_references_query()` - Builds a query containing all references to a data item

This extracted information is formatted and sent to the Ollama API for analysis.

Sources: [idapal.py:72-109](), [idapal.py:132-184](), [idapal.py:185-203]()

## Plugin Cleanup

When IDA Pro is shutting down or the plugin is being unloaded, the `unload_plugin` function is called:

```mermaid
flowchart TD
    UNLOAD["unload_plugin()"] --> UNREG["Unregister all actions"]
    UNREG --> UNHOOK["Unhook UI hooks"]
    UNHOOK --> CLEAN["Clean up resources"]
```

This ensures proper cleanup of all resources and prevents IDA Pro from encountering issues with residual hooks or action registrations.

Sources: [idapal.py:332-339]()

## Integration Components Overview

The following diagram shows how the main components of aiDAPal integrate with IDA Pro:

```mermaid
graph TD
    IDA["IDA Pro"] --> PLUGIN["idapal.py"]
    
    PLUGIN --> ACTIONS["Action Registration"]
    PLUGIN --> HOOKS["UI Hooks (MyHooks)"]
    PLUGIN --> HANDLERS["Action Handlers"]
    PLUGIN --> ANALYSIS["Analysis Functions"]
    
    ACTIONS --> IDA_ACT["IDA Action System"]
    HOOKS --> IDA_UI["IDA UI System"]
    
    HANDLERS --> FUNC["FunctionDecompilerHandler"]
    HANDLERS --> DATA["DataAnalysisHandler"]
    
    FUNC --> ASYNC["async_call()"]
    DATA --> ASYNC
    
    ASYNC --> DO_ANALYSIS["do_analysis()"]
    DO_ANALYSIS --> OLLAMA["Ollama API"]
    OLLAMA --> RESULTS["Analysis Results"]
    RESULTS --> UI["aiDAPalUI"]
    UI --> IDA_DB["IDA Database Updates"]
```

Sources: [idapal.py:1-340]()

---

# Page: Ollama LLM Integration

# Ollama LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [idapal.py](idapal.py)

</details>



## Purpose and Scope

This document details how the aiDAPal plugin interfaces with Ollama's API to leverage Large Language Models (LLMs) for reverse engineering in IDA Pro. It covers the API communication mechanism, request/response formats, and the asynchronous processing model. For information about the overall plugin architecture, see [Core Plugin Architecture](#2).

## Integration Architecture

The aiDAPal plugin communicates with a locally running Ollama service via HTTP to send decompiled code for analysis and receive structured results that can be applied to the IDA database.

### Ollama Integration Overview

```mermaid
flowchart LR
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        Plugin["aiDAPal Plugin\n(idapal.py)"]
        UI["Results UI\n(aiDAPalUI)"]
        Context["Context Management\n(aidapal_context)"]
        Helpers["Context Juicer\n(aidapal_helpers)"]
    end
    
    subgraph "Ollama Environment"
        OllamaAPI["Ollama API\n(/api/generate)"]
        LLM["LLM Model\n(aidapal)"]
    end
    
    IDA <--> Plugin
    Plugin --> Helpers
    Plugin --> Context
    Plugin -- "HTTP POST Request\n(do_analysis)" --> OllamaAPI
    OllamaAPI -- "JSON Response" --> Plugin
    OllamaAPI <--> LLM
    Plugin --> UI
```

Sources: [idapal.py:52-64](), [idapal.py:14-20]()

## Configuration Settings

The Ollama integration is configured with the following key settings:

| Setting | Default Value | Description | Code Reference |
|---------|---------------|-------------|---------------|
| `models` | `['aidapal']` | List of LLM models available for analysis | [idapal.py:28]() |
| `ollama_url` | `"http://127.0.0.1:11434/api/generate"` | URL endpoint for Ollama API | [idapal.py:30]() |

These settings determine which models appear in the context menu and where API requests are sent.

Sources: [idapal.py:28-30]()

## Communication Protocol

### API Request Process

The `do_analysis` function handles communication with Ollama's API:

```mermaid
sequenceDiagram
    participant Handler as "Action Handler"
    participant AsyncCall as "async_call"
    participant Analysis as "do_analysis"
    participant Ollama as "Ollama API"
    
    Handler->>AsyncCall: Call in thread
    AsyncCall->>Analysis: Pass code and model
    Analysis->>Analysis: Create JSON payload
    Analysis->>Ollama: POST to /api/generate
    Note over Analysis,Ollama: {"model": "aidapal", "prompt": "code", "stream": false, "format": "json"}
    Ollama->>Analysis: Return JSON response
    Analysis->>Analysis: Parse nested JSON
    Analysis->>AsyncCall: Return structured results
    AsyncCall->>Handler: Display results UI
```

Sources: [idapal.py:52-64](), [idapal.py:111-129]()

### Request Structure

The plugin sends a JSON payload to Ollama with this structure:

```json
{
    "model": "<model_name>",
    "prompt": "<code_with_context>",
    "stream": false,
    "format": "json"
}
```

The `format: "json"` parameter tells Ollama to return JSON-formatted responses that can be parsed by the plugin.

Sources: [idapal.py:54-55]()

### Response Parsing

The plugin expects a nested JSON structure that requires two-step parsing:

1. First parse: Extract the `response` field from the HTTP response
2. Second parse: Parse the JSON string contained in the `response` field

The parsing logic is implemented in [idapal.py:57-60]():

```python
t = res.json()['response']
t = json.loads(t)
return t
```

Sources: [idapal.py:57-60]()

## Asynchronous Execution Model

To maintain UI responsiveness during LLM inference, the plugin uses threading:

```mermaid
flowchart TD
    A["User Action\n(Handler.activate)"] --> B["Extract Code\n(ida_hexrays.decompile)"]
    B --> C["Gather Context\n(get_function_data_ref_comments)"]
    C --> D["Create Partial Function\n(partial)"]
    D --> E["Start Thread\n(threading.Thread)"]
    E --> F["async_call"]
    F --> G["do_analysis"]
    G --> H["Parse Response"]
    H --> I["Execute UI Request\n(ida_kernwin.execute_ui_requests)"]
    I --> J["Show Results UI\n(do_show_ui)"]
```

The key component is the `async_call` function that runs in a separate thread to prevent blocking the IDA Pro UI while waiting for the LLM to respond.

Sources: [idapal.py:206-235](), [idapal.py:111-129]()

## Error Handling

The plugin implements error handling for various failure scenarios:

| Error Scenario | Handling | Code Reference |
|----------------|----------|---------------|
| API response parsing error | Log error message | [idapal.py:62-64]() |
| No function at cursor | Show error message | [idapal.py:217-221]() |
| No selection when required | Show error message | [idapal.py:223-227]() |
| Data analysis on code | Show error message | [idapal.py:255-257]() |
| No data references found | Show error message | [idapal.py:261-263]() |

Sources: [idapal.py:62-64](), [idapal.py:217-227](), [idapal.py:255-263]()

## Context Enhancement

The plugin enhances LLM prompts with additional context to improve analysis quality:

```mermaid
flowchart TD
    A["User Action"] --> B{"Action Type"}
    B -->|"Function Analysis"| C["Extract Function\n(ida_hexrays.decompile)"]
    B -->|"Selection Analysis"| D["Extract Selection\n(get_hexrays_selection)"]
    B -->|"Data Analysis"| E["Extract References\n(get_data_references_query)"]
    
    C --> F["Gather Data References\n(get_function_data_ref_comments)"]
    F --> G["context_juicer.gather_unique_data_references"]
    F --> H["Format as Comment Block"]
    H --> I["Manual Context\n(aidapal_manual_juice)"]
    
    D --> J["Format Query"]
    H --> J
    E --> J
    
    J --> K["Send to Ollama\n(do_analysis)"]
```

Context enhancement includes:

1. Function data references gathered by `context_juicer`
2. Manual context from `aidapal_manual_juice`
3. Cross-references for data analysis scenarios

Sources: [idapal.py:185-203](), [idapal.py:35-50](), [idapal.py:132-183]()

## Action Registration and Menu Integration

The plugin dynamically registers context menu actions for each model in the `models` list:

```mermaid
flowchart TD
    A["models list\n['aidapal']"] --> B["Register Actions Loop\n(for model in models)"]
    B --> C["Register Full Function Action\n(FunctionDecompilerHandler)"]
    B --> D["Register Selection Action\n(FunctionDecompilerHandler)"]
    B --> E["Register Data Action\n(DataAnalysisHandler)"]
    
    C --> F["MyHooks.finish_populating_widget_popup"]
    D --> F
    E --> F
    
    F --> G["Pseudocode View\n(BWN_PSEUDOCODE)"]
    F --> H["Disassembly View\n(BWN_DISASM)"]
    
    G --> I["aiDAPal Context Menu"]
    H --> I
```

For each model in the `models` list, the plugin registers three actions:
1. Full Function analysis - analyzes the entire function
2. Selection analysis - analyzes only the selected code
3. Data analysis - analyzes references to the selected data

These actions are added to the context menu in the pseudocode view (for code analysis) and disassembly view (for data analysis).

Sources: [idapal.py:275-312](), [idapal.py:315-327]()

## Analysis Handlers

The plugin defines two main handler classes for interacting with Ollama:

1. `FunctionDecompilerHandler` - Handles code analysis requests (full function or selection)
2. `DataAnalysisHandler` - Handles data reference analysis requests

Both handlers follow a similar pattern:
1. Extract the relevant code or data
2. Gather additional context
3. Format the query
4. Send to Ollama asynchronously
5. Display results when ready

Sources: [idapal.py:206-271]()

## Practical Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "aiDAPal Plugin"
    participant Ollama as "Ollama API"
    participant UI as "Results UI"
    
    User->>IDA: Right-click in pseudocode view
    IDA->>User: Show context menu with aiDAPal options
    User->>Plugin: Select analysis type (Function/Selection/Data)
    
    Plugin->>Plugin: Extract code and context
    Plugin->>Ollama: Send for LLM analysis (async)
    Ollama->>Plugin: Return analysis results
    
    Plugin->>UI: Display results dialog
    UI->>User: Show suggested changes
    User->>UI: Accept/reject changes
    
    alt User accepts changes
        UI->>IDA: Update function names, comments, variables
        IDA->>User: Show updated view
    else User rejects changes
        UI->>User: Close dialog without changes
    end
```

Sources: [idapal.py:206-271](), [idapal.py:111-129](), [idapal.py:67-68]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



The User Interface System of aiDAPal provides the visual components and interaction mechanisms that allow users to review, accept, or reject AI-suggested changes to the IDA Pro database. This system bridges the gap between the LLM analysis results and the IDA Pro environment, presenting suggestions in an organized manner and handling the application of accepted changes.

For information about how the UI integrates with IDA Pro at a plugin level, see [Plugin Integration with IDA Pro](#2.1). For details on how analysis results are presented to users within the UI, see [Results Display Components](#3.1).

## UI System Architecture

The aiDAPal UI System is built on PyQt5, which is integrated with IDA Pro's native UI framework through the `ida_kernwin.PluginForm` class. The UI consists of several specialized widget classes that display different types of suggested changes.

**UI Component Hierarchy Diagram**

```mermaid
classDiagram
    class "ida_kernwin.PluginForm" {
        <<IDA Pro API>>
    }
    class "aiDAPalUIForm" {
        -ida_pal_results
        -current_func
        -current_data
        +OnCreate()
        +PopulateForm()
        +get_variable_states()
        +get_comment_state()
        +get_function_name_state()
        +on_accept_clicked()
        +do_update()
        +on_cancel_clicked()
        +OnClose()
    }
    class "FunctionNameWidget" {
        -accepted
        +accepted_state_change()
    }
    class "CommentWidget" {
        -accepted
        +accepted_state_change()
    }
    class "VariableWidget" {
        -accepted
        -checkboxes[]
        +accepted_state_change()
        +get_states()
    }
    class "aiDAPalUI" {
        -ida_pal_results
        -plg
    }
    
    "ida_kernwin.PluginForm" <|-- "aiDAPalUIForm"
    "aiDAPalUIForm" *-- "FunctionNameWidget"
    "aiDAPalUIForm" *-- "CommentWidget"
    "aiDAPalUIForm" *-- "VariableWidget"
    "aiDAPalUI" *-- "aiDAPalUIForm"
```

Sources: [idapal_qt_interface.py:152-285](), [idapal_qt_interface.py:20-150](), [idapal_qt_interface.py:287-294]()

### Core UI Components

The UI System consists of five main component classes, each responsible for a specific part of the interface:

1. **aiDAPalUI**: A wrapper class that initializes and displays the main UI form.
   - Creates the `aiDAPalUIForm` instance with analysis results
   - Shows the form as a dockable window in IDA Pro

2. **aiDAPalUIForm**: The main form class that inherits from IDA Pro's `PluginForm`.
   - Manages the overall UI layout and integration with IDA Pro
   - Coordinates between all widget components
   - Handles applying accepted changes to the IDA database
   - Contains the "Accept" and "Cancel" buttons

3. **FunctionNameWidget**: Displays a suggested function name.
   - Includes a checkbox to accept/reject the suggestion
   - Tracks its acceptance state

4. **CommentWidget**: Displays a suggested function or data comment.
   - Presents comments in a scrollable text area
   - Includes a checkbox to accept/reject the suggestion
   - Handles text wrapping for long comments

5. **VariableWidget**: Displays suggested variable name changes.
   - Shows original and suggested names in a grid layout
   - Each suggestion has its own checkbox
   - Uses a scroll area to accommodate many variable suggestions

Sources: [idapal_qt_interface.py:20-47](), [idapal_qt_interface.py:48-88](), [idapal_qt_interface.py:90-150](), [idapal_qt_interface.py:152-285](), [idapal_qt_interface.py:287-294]()

## UI Data Flow

The following diagram illustrates how data flows through the UI System, from LLM analysis results to IDA database updates:

```mermaid
flowchart TD
    A["LLM Analysis Results"] --> B["aiDAPalUI Constructor"]
    B --> C["aiDAPalUIForm Creation"]
    C --> D["PopulateForm()"]
    
    D --> E["FunctionNameWidget"]
    D --> F["CommentWidget"]
    D --> G["VariableWidget"]
    
    E --> H["User Interaction"]
    F --> H
    G --> H
    
    H --> I{{"Accept Button Clicked?"}}
    I -->|"Yes"| J["on_accept_clicked()"]
    I -->|"No"| K["on_cancel_clicked()"]
    
    J --> L["Collect Widget States"]
    L --> M["Update ida_pal_results"]
    M --> N["do_update()"]
    
    N --> O["Apply Function Name"]
    N --> P["Apply Comment"]
    N --> Q["Apply Variable Names"]
    
    O --> R["IDA Database Updated"]
    P --> R
    Q --> R
    
    K --> S["Form Closed Without Changes"]
```

Sources: [idapal_qt_interface.py:176-196](), [idapal_qt_interface.py:225-275](), [idapal_qt_interface.py:278-279]()

## UI Creation Process

The UI creation process begins when analysis results are received from the LLM. The following diagram shows the sequence of events that creates and populates the UI:

```mermaid
sequenceDiagram
    participant Plugin as "aiDAPal Plugin"
    participant UI as "aiDAPalUI"
    participant Form as "aiDAPalUIForm"
    participant FNW as "FunctionNameWidget"
    participant CW as "CommentWidget"
    participant VW as "VariableWidget"
    participant IDA as "IDA Pro API"
    
    Plugin->>UI: Create with analysis results
    UI->>Form: Create with results and context
    UI->>Form: Show("aiDAPal Results")
    Form->>IDA: FormToPyQtWidget()
    IDA-->>Form: Return parent widget
    Form->>Form: PopulateForm()
    Form->>FNW: Create with function_name
    Form->>CW: Create with comment
    Form->>VW: Create with variables
    Form->>Form: Add Accept/Cancel buttons
    Form-->>UI: UI displayed to user
```

Sources: [idapal_qt_interface.py:158-171](), [idapal_qt_interface.py:176-196](), [idapal_qt_interface.py:287-294]()

## Widget Component Details

### FunctionNameWidget

The `FunctionNameWidget` displays a suggested function name with a checkbox for accepting or rejecting the suggestion.

```mermaid
flowchart LR
    A["FunctionNameWidget"] --> B["QGroupBox: 'aiDAPal Function Name'"]
    B --> C["QCheckBox: Acceptance Control"]
    B --> D["QLabel: Suggested Function Name"]
    C -->|"stateChanged Signal"| E["accepted_state_change()"]
    E --> F["Update accepted flag"]
```

Sources: [idapal_qt_interface.py:20-47]()

### CommentWidget

The `CommentWidget` displays a suggested comment with a checkbox for accepting or rejecting the suggestion. It uses a scrollable text area to handle long comments.

```mermaid
flowchart LR
    A["CommentWidget"] --> B["QGroupBox: 'aiDAPal Comment'"]
    B --> C["QCheckBox: Acceptance Control"]
    B --> D["QScrollArea"]
    D --> E["QLabel: Comment Text with Word Wrap"]
    C -->|"stateChanged Signal"| F["accepted_state_change()"]
    F --> G["Update accepted flag"]
```

Sources: [idapal_qt_interface.py:48-88]()

### VariableWidget

The `VariableWidget` displays a grid of suggested variable name changes, each with its own checkbox. It uses a scrollable layout to accommodate many suggestions.

```mermaid
flowchart LR
    A["VariableWidget"] --> B["QGroupBox: 'aiDAPal Variables'"]
    B --> C["QScrollArea"]
    C --> D["QWidget: Container"]
    D --> E["QGridLayout"]
    E --> F["QFrame (for each variable)"]
    F --> G["QCheckBox: Acceptance Control"]
    F --> H["QLabel: Original Name"]
    F --> I["QLabel: New Name"]
    G -->|"stateChanged Signal"| J["accepted_state_change()"]
    A --> K["get_states(): Return checkbox states"]
```

Sources: [idapal_qt_interface.py:90-150]()

## Change Application Process

When the user clicks the "Accept" button, the following process occurs to apply the accepted changes to the IDA database:

```mermaid
flowchart TD
    A["on_accept_clicked()"] --> B["Collect variable states"]
    B --> C["Update ida_pal_results with accepted flags"]
    C --> D["Check function name acceptance"]
    D --> E["Check comment acceptance"]
    E --> F["do_update()"]
    
    F --> G{"Is comment accepted?"}
    G -->|"Yes"| H["Format comment with word wrapping"]
    H --> I{"Is function?"}
    I -->|"Yes"| J["Set function comment"]
    I -->|"No"| K["Set data comment"]
    
    F --> L{"Is function name accepted?"}
    L -->|"Yes"| M["Create new function name"]
    M --> N["Set function name"]
    
    F --> O{"For each accepted variable"}
    O --> P{"Is function?"}
    P -->|"Yes"| Q["Rename local variable"]
    P -->|"No"| R["Rename data variable"]
    
    J --> S["Refresh function view"]
    K --> S
    N --> S
    Q --> S
    R --> S
    S --> T["Close form"]
```

Sources: [idapal_qt_interface.py:225-275]()

## Integration with IDA Pro APIs

The UI System interacts with several IDA Pro APIs to apply changes to the database:

| Change Type | IDA Pro API Function | Purpose |
|-------------|----------------------|---------|
| Function Name | `ida_name.set_name()` | Sets a new name for a function at a specific address |
| Function Comment | `ida_funcs.set_func_cmt()` | Sets a comment for a function |
| Data Comment | `ida_bytes.set_cmt()` | Sets a comment for a data item |
| Variable Name | `ida_hexrays.rename_lvar()` | Renames a local variable in a function |
| UI Refresh | `refresh_func_ctext()` | Refreshes the function view to show changes |

The UI System uses the IDA Pro API's `FormToPyQtWidget()` method to convert IDA's native form widget into a PyQt-compatible widget, allowing the use of PyQt's rich UI components.

Sources: [idapal_qt_interface.py:242-275](), [idapal_qt_interface.py:169]()

## Example UI Data Flow

This diagram illustrates how the analysis results flow through the UI System:

```mermaid
graph TD
    subgraph "Analysis Results"
        A1["function_name: 'ExampleName'"]
        A2["comment: 'This function validates input...'"]
        A3["variables: [{'original_name': 'a1', 'new_name': 'inputBuffer'}, ...]"]
    end
    
    subgraph "UI Widgets"
        B1["FunctionNameWidget"]
        B2["CommentWidget"]
        B3["VariableWidget"]
    end
    
    subgraph "User Decisions"
        C1["Function Name: Accepted"]
        C2["Comment: Rejected"]
        C3["Variable 1: Accepted"]
        C4["Variable 2: Rejected"]
    end
    
    subgraph "IDA Database Updates"
        D1["Set function name to 'ExampleName_ADDRESS'"]
        D2["Rename variable 'a1' to 'inputBuffer'"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B3 --> C4
    
    C1 --> D1
    C3 --> D2
```

Sources: [idapal_qt_interface.py:225-275](), [idapal_qt_interface.py:18]()

## Key Technical Considerations

1. **IDA Pro Integration**: The UI System uses `ida_kernwin.PluginForm` to create dockable forms within IDA Pro, ensuring seamless integration with the IDE.

2. **Scrollable Layouts**: For potentially large content (comments and variable lists), the system implements scrollable layouts using `QScrollArea` to maintain usability regardless of content size.

3. **State Management**: Each widget maintains its own acceptance state, which is collected when the user clicks "Accept" to determine which changes to apply.

4. **IDA Database Updates**: The system uses various IDA API functions to carefully apply accepted changes to the appropriate database elements.

5. **Word Wrapping**: Long comments are automatically wrapped to 80 characters to maintain readability in IDA Pro's interface.

Sources: [idapal_qt_interface.py:69-76](), [idapal_qt_interface.py:128-135](), [idapal_qt_interface.py:245-246]()

---

# Page: Results Display Components

# Results Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



## Purpose and Scope

This document covers the UI components responsible for displaying analysis results generated by the aiDAPal plugin. These components present the LLM-generated suggestions to users in a structured, interactive format, allowing them to review and selectively accept or reject changes before they are applied to the IDA Pro database. For information about the user interaction flow, see [User Interaction Flow](#3.2).

## Component Overview

The Results Display Components are implemented using PyQt5 widgets integrated into IDA Pro's interface. They form the critical bridge between the LLM analysis and the IDA Pro database by providing a user-controlled validation layer.

```mermaid
graph TD
    A["aiDAPalUI"] --> B["aiDAPalUIForm"]
    B --> C["FunctionNameWidget"]
    B --> D["CommentWidget"]
    B --> E["VariableWidget"]
    
    C --> F["Accept/Reject\nFunction Name"]
    D --> G["Accept/Reject\nFunction Comment"]
    E --> H["Accept/Reject\nVariable Names"]
    
    F --> I["IDA Database\nUpdates"]
    G --> I
    H --> I
```

Sources: [idapal_qt_interface.py:152-295]()

## UI Component Hierarchy

The Results Display system consists of a main form (`aiDAPalUIForm`) that contains three specialized widgets for different types of suggestions:

```mermaid
classDiagram
    class aiDAPalUI {
        +ida_pal_results
        +plg: aiDAPalUIForm
        +Show()
    }
    
    class aiDAPalUIForm {
        +ida_pal_results
        +current_func
        +current_data
        +OnCreate()
        +PopulateForm()
        +get_variable_states()
        +get_comment_state()
        +get_function_name_state()
        +on_accept_clicked()
        +do_update()
        +on_cancel_clicked()
    }
    
    class FunctionNameWidget {
        +accepted: bool
        +accepted_state_change()
    }
    
    class CommentWidget {
        +accepted: bool
        +accepted_state_change()
    }
    
    class VariableWidget {
        +accepted: bool
        +checkboxes[]
        +accepted_state_change()
        +get_states()
    }
    
    aiDAPalUI --> aiDAPalUIForm : creates
    aiDAPalUIForm --> FunctionNameWidget : contains
    aiDAPalUIForm --> CommentWidget : contains
    aiDAPalUIForm --> VariableWidget : contains
```

Sources: [idapal_qt_interface.py:20-295]()

## Key UI Components

### aiDAPalUIForm

The central component that integrates all individual widgets and manages the overall UI experience. It inherits from `ida_kernwin.PluginForm` to integrate with IDA Pro's docking system.

Key responsibilities:
- Initializing the UI with LLM analysis results
- Collecting user decisions from all widgets
- Applying accepted changes to the IDA Pro database
- Managing the form lifecycle

Sources: [idapal_qt_interface.py:152-285]()

### FunctionNameWidget

Displays and manages the LLM-suggested function name.

```mermaid
graph TD
    A["FunctionNameWidget"] --> B["QGroupBox\n'aiDAPal Function Name'"]
    B --> C["QCheckBox\n(Accept/Reject)"]
    B --> D["QLabel\n(Function Name)"]
    
    C -- "stateChanged" --> E["accepted_state_change()"]
    E --> F["Update accepted status"]
```

Key features:
- Default state is "accepted" (checkbox checked)
- When checkbox state changes, the `accepted` property is updated
- Function names appear with a checkbox for accepting/rejecting

Sources: [idapal_qt_interface.py:20-47]()

### CommentWidget

Displays and manages LLM-suggested function or data comments.

```mermaid
graph TD
    A["CommentWidget"] --> B["QGroupBox\n'aiDAPal Comment'"]
    B --> C["QCheckBox\n(Accept/Reject)"]
    B --> D["QScrollArea"]
    D --> E["QLabel\n(Comment Text)"]
    
    C -- "stateChanged" --> F["accepted_state_change()"]
    F --> G["Update accepted status"]
```

Key features:
- Scrollable comment area to handle lengthy comments
- Default state is "accepted" (checkbox checked)
- When checkbox state changes, the `accepted` property is updated

Sources: [idapal_qt_interface.py:48-88]()

### VariableWidget

Displays and manages LLM-suggested variable name changes in a grid layout.

```mermaid
graph TD
    A["VariableWidget"] --> B["QGroupBox\n'aiDAPal Variables'"]
    B --> C["QScrollArea"]
    C --> D["QWidget with QGridLayout"]
    D --> E["Multiple QFrame widgets"]
    E --> F["QCheckBox\n(Accept/Reject)"]
    E --> G["QLabel\n(Original Name)"]
    E --> H["QLabel\n(New Name)"]
    
    F -- "stateChanged" --> I["accepted_state_change()"]
    I --> J["Update accepted status"]
```

Key features:
- Grid layout to efficiently display multiple variable renames
- Each variable has its own checkbox for granular control
- Scrollable area to handle many variables
- Frames to visually separate each variable entry

Sources: [idapal_qt_interface.py:90-150]()

## Data Flow Within the UI System

The results display components manage bidirectional data flow:

```mermaid
sequenceDiagram
    participant LLM as "LLM Analysis"
    participant UI as "aiDAPalUI"
    participant Form as "aiDAPalUIForm"
    participant Widgets as "UI Widgets"
    participant IDA as "IDA Pro Database"
    
    LLM->>UI: Analysis Results
    UI->>Form: Initialize with results
    Form->>Widgets: Populate with suggestions
    Widgets-->>Form: User accept/reject decisions
    Form->>Form: Collect all decisions
    Form->>IDA: Apply accepted changes
```

Sources: [idapal_qt_interface.py:152-285]()

## Implementation Details

### Initialization and Display

The UI is initialized with LLM-generated analysis results that include:
- Suggested function name
- Suggested comment
- List of suggested variable renames

```python
# Sample structure of analysis results
ida_pal_results = {
    'function_name': 'ExampleName',
    'comment': "Detailed function description...",
    'variables': [
        {'original_name': 'a1', 'new_name': 'example1'},
        {'original_name': 'a2', 'new_name': 'example2'}
    ]
}
```

The `aiDAPalUI` class creates and displays the form:

Sources: [idapal_qt_interface.py:287-294]()

### Widget Population

The `PopulateForm` method creates and arranges the widgets:

Sources: [idapal_qt_interface.py:176-196]()

### Collecting User Decisions

When the user clicks "Accept", the system:
1. Collects the state of each widget
2. Updates the `ida_pal_results` with user decisions
3. Calls `do_update()` to apply the changes to IDA Pro

Sources: [idapal_qt_interface.py:225-240]()

### Applying Changes to IDA Pro

The `do_update()` method applies the accepted changes to the IDA Pro database:

```mermaid
flowchart TD
    A["do_update()"] --> B{"Comment\naccepted?"}
    B -- "Yes" --> C["Format comment\nwith line wrapping"]
    C --> D{"Current context\nis function?"}
    D -- "Yes" --> E["Set function comment\nida_funcs.set_func_cmt()"]
    D -- "No" --> F{"Current context\nis data?"}
    F -- "Yes" --> G["Set data comment\nida_bytes.set_cmt()"]
    
    B -- "No" --> H{"Function name\naccepted?"}
    H -- "Yes" --> I["Create new name with\naddress suffix"]
    I --> J["Update function name\nida_name.set_name()"]
    
    H -- "No" --> K["Process\nvariable renames"]
    G --> K
    J --> K
    E --> K
    
    K --> L{"Variable\naccepted?"}
    L -- "Yes" --> M{"Current context\nis function?"}
    M -- "Yes" --> N["Rename local variable\nida_hexrays.rename_lvar()"]
    M -- "No" --> O{"Current context\nis data?"}
    O -- "Yes" --> P["Set data name\nida_name.set_name()"]
    
    L -- "No" --> Q["Skip\nvariable"]
    Q --> L
    
    N --> R["Refresh function\ntext view"]
    P --> R
```

Sources: [idapal_qt_interface.py:241-275]()

## Handling Edge Cases

The Results Display Components handle various edge cases:

1. **Long Comments**: Implemented with a scrollable text area to display lengthy function descriptions
2. **Many Variables**: Uses a grid layout within a scroll area to efficiently display numerous variable renames
3. **Context-Aware Updates**: Distinguishes between function and data contexts to apply the appropriate IDA API calls
4. **Cancellation**: Provides a "Cancel" button to dismiss the form without applying any changes

Sources: [idapal_qt_interface.py:65-77](), [idapal_qt_interface.py:102-140](), [idapal_qt_interface.py:241-275]()

## Integration with IDA Pro

The UI components integrate with IDA Pro through:

```mermaid
flowchart TD
    A["ida_kernwin.PluginForm"] --> B["aiDAPalUIForm"]
    B --> C["FormToPyQtWidget()"]
    C --> D["PyQt5 Widget\nHierarchy"]
    D --> E["User Interface\nComponents"]
    
    F["User Interaction"] --> G["Accept Button\nClicked"]
    G --> H["do_update()"]
    H --> I["IDA API Calls"]
    I --> J["ida_funcs.set_func_cmt()"]
    I --> K["ida_name.set_name()"]
    I --> L["ida_hexrays.rename_lvar()"]
    I --> M["ida_bytes.set_cmt()"]
```

The integration leverages IDA Pro's plugin form system to create dockable widgets that blend seamlessly with the IDA Pro interface while using PyQt5 for the actual UI implementation.

Sources: [idapal_qt_interface.py:1-9](), [idapal_qt_interface.py:164-170](), [idapal_qt_interface.py:241-275]()

---

# Page: User Interaction Flow

# User Interaction Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



## Purpose and Scope

This document details how users interact with the aiDAPal UI to review, accept, or reject suggested changes from LLM analysis. It covers the interaction sequence from when analysis results are displayed to when changes are applied to the IDA Pro database. For information about how to initiate analysis, see [User Guide](#5) and for details about the UI components themselves, see [Results Display Components](#3.1).

## Overview of the Interaction Process

The aiDAPal plugin presents analysis results through a custom UI that allows users to selectively accept or reject suggested changes before they are applied to the IDA Pro database.

### User Interaction Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant UI as "aiDAPalUIForm"
    participant IDA as "IDA Pro Database"
    
    Note over User,IDA: Results Display Phase
    UI->>User: Display suggested function name
    UI->>User: Display suggested comment
    UI->>User: Display suggested variable names
    
    Note over User,IDA: User Decision Phase
    User->>UI: Toggle checkboxes for desired changes
    User->>UI: Click "Accept" or "Cancel" button
    
    alt User clicks Accept
        UI->>UI: Process selected changes
        UI->>IDA: Update function name (if selected)
        UI->>IDA: Update function comment (if selected)
        UI->>IDA: Update variable names (if selected)
        IDA->>User: Refresh view with applied changes
    else User clicks Cancel
        UI->>User: Close dialog without changes
    end
```

Sources: [idapal_qt_interface.py:191-279]()

## Results UI Components

The aiDAPal results dialog consists of three main widget types that display suggested changes and allow user interaction:

1. **Function Name Widget** - Displays and allows toggling of suggested function name
2. **Comment Widget** - Displays and allows toggling of suggested comment
3. **Variable Widget** - Displays and allows toggling of suggested variable renames

### UI Component Hierarchy

```mermaid
graph TD
    A["aiDAPalUIForm"] --> B["FunctionNameWidget"]
    A --> C["CommentWidget"]
    A --> D["VariableWidget"]
    A --> E["Accept Button"]
    A --> F["Cancel Button"]
    
    B --> B1["Checkbox"]
    B --> B2["Function Name Label"]
    
    C --> C1["Checkbox"]
    C --> C2["Comment Text Area"]
    
    D --> D1["Variable Frames"]
    D1 --> D2["Checkboxes"]
    D1 --> D3["Original Name Labels"]
    D1 --> D4["Suggested Name Labels"]
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:176-196]()

## Interacting with Suggested Changes

### Function Name Suggestions

The Function Name Widget displays the suggested function name with a checkbox that is checked by default. Users can:

- Keep the checkbox checked to accept the suggested function name
- Uncheck the checkbox to reject the suggested function name

When accepted, the function will be renamed with the suggested name followed by an underscore and the hexadecimal address of the function entry point.

Sources: [idapal_qt_interface.py:20-46](), [idapal_qt_interface.py:256-260]()

### Comment Suggestions

The Comment Widget displays the suggested function comment with a checkbox that is checked by default. Users can:

- Keep the checkbox checked to accept the suggested comment
- Uncheck the checkbox to reject the suggested comment

When accepted, the comment will be added to the function or data item being analyzed.

Sources: [idapal_qt_interface.py:48-88](), [idapal_qt_interface.py:242-253]()

### Variable Name Suggestions

The Variable Widget displays a grid of variable rename suggestions, each with its own checkbox that is checked by default. Users can:

- Keep checkboxes checked for variable names they wish to accept
- Uncheck checkboxes for variable names they wish to reject
- Selectively accept some variable renames while rejecting others

Sources: [idapal_qt_interface.py:90-150](), [idapal_qt_interface.py:226-271]()

## Decision and Application Process

### User Decision Flow

```mermaid
flowchart TD
    A["User Reviews Suggestions"] --> B{"Accept or Cancel?"}
    
    B -->|"Accept"| C["Process Selected Changes"]
    B -->|"Cancel"| D["Close Dialog"]
    
    C --> E["Update Function Name"]
    C --> F["Update Comment"]
    C --> G["Update Selected Variables"]
    
    E --> H["Refresh IDA View"]
    F --> H
    G --> H
    
    D --> I["End Without Changes"]
```

Sources: [idapal_qt_interface.py:225-279]()

### Acceptance Process

When the user clicks the "Accept" button, the following process occurs:

1. The system collects the state of all checkboxes (accepted/rejected)
2. Rejected suggestions are set to `None` or filtered out
3. Accepted function name changes are applied to the IDA database
4. Accepted comments are formatted and added to the appropriate location
5. Accepted variable renames are applied individually
6. The IDA view is refreshed to display the changes

The variable states are collected using a method that iterates through all checkboxes in the Variable Widget and returns their states:

```
get_variable_states() -> Returns a list of boolean values representing the checked state of each variable checkbox
```

Sources: [idapal_qt_interface.py:198-209](), [idapal_qt_interface.py:225-275]()

### Database Update Logic

The following table describes how each type of accepted change is applied to the IDA database:

| Change Type | IDA Pro API Used | Description |
|-------------|------------------|-------------|
| Function Name | `ida_name.set_name()` | Sets the function name to the suggested name plus hex address |
| Function Comment | `ida_funcs.set_func_cmt()` | Sets the function comment, wrapped to 80 chars per line |
| Data Comment | `ida_bytes.set_cmt()` | Sets a comment for data items |
| Function Variables | `ida_hexrays.rename_lvar()` | Renames local variables in decompiled functions |
| Data Variables | `ida_name.set_name()` | Renames data variables |

Sources: [idapal_qt_interface.py:241-275]()

## Interaction with IDA Pro

### Changes Application Diagram

```mermaid
flowchart TD
    A["Accepted Function Name"] --> B["Build Name with Address"]
    B --> C["ida_name.set_name()"]
    
    D["Accepted Comment"] --> E["Format Comment"]
    E --> F{"Is Function?"}
    F -->|"Yes"| G["ida_funcs.set_func_cmt()"]
    F -->|"No"| H["ida_bytes.set_cmt()"]
    
    I["Accepted Variable Names"] --> J{"Is Function?"}
    J -->|"Yes"| K["ida_hexrays.rename_lvar()"]
    J -->|"No"| L["ida_name.set_name()"]
    
    C --> M["refresh_func_ctext()"]
    G --> M
    H --> M
    K --> M
    L --> M
```

Sources: [idapal_qt_interface.py:241-275]()

### Visual Feedback

After changes are applied, the `refresh_func_ctext()` method is called to update the function's decompiled view in IDA Pro, providing immediate visual feedback to the user about the applied changes.

Sources: [idapal_qt_interface.py:274]()

## Full User Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "IDA Context Menu"
    participant Plugin as "aiDAPal Plugin"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUIForm"
    participant IDA as "IDA Database"
    
    User->>ContextMenu: Right-click in IDA view
    ContextMenu->>User: Display aiDAPal options
    User->>Plugin: Select analysis type
    Plugin->>Plugin: Extract code/data context
    Plugin->>Ollama: Send for LLM analysis
    Ollama->>Plugin: Return analysis results
    Plugin->>UI: Create and display result form
    
    Note over UI,User: Interactive UI Phase
    UI->>User: Show function name suggestion
    UI->>User: Show comment suggestion
    UI->>User: Show variable name suggestions
    User->>UI: Toggle checkboxes as desired
    
    alt User Accepts Changes
        User->>UI: Click "Accept"
        UI->>UI: Process selected changes
        UI->>IDA: Update function name (if accepted)
        UI->>IDA: Update comment (if accepted)
        UI->>IDA: Update variable names (if accepted)
        IDA->>User: Refresh view with changes
    else User Rejects All Changes
        User->>UI: Click "Cancel"
        UI->>User: Close dialog without changes
    end
```

Sources: [idapal.py:67-69](), [idapal_qt_interface.py:152-295]()

---

# Page: Supporting Systems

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

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_context/context.py](aidapal_context/context.py)
- [idapal.py](idapal.py)

</details>



## Purpose and Overview

The Context Management system in aiDAPal is responsible for handling contextual information that enhances LLM queries. It collects, formats, and provides relevant program context to the LLM, allowing it to generate more accurate and useful analysis results. Context Management serves as a bridge between the IDA Pro database and the LLM, ensuring that critical information about data references, structures, and manually added developer insights are included in queries.

For information about Data Reference Extraction, which works closely with Context Management, see [Data Reference Extraction](#4.2).

Sources: [aidapal_context/context.py:7-11](), [idapal.py:16-17]()

## System Architecture

### Context Management Position in aiDAPal

```mermaid
graph TD
    IDA["IDA Pro"] --> Plugin["aiDAPal Plugin Core"]
    Plugin --> ContextMgmt["Context Management System"]
    Plugin --> LLMInterface["Ollama API Interface"]
    Plugin --> UI["UI System"]
    
    ContextMgmt --> Context["context Class"]
    ContextMgmt --> ContextJuicer["Context Juicer"]
    ContextMgmt --> ManualContext["Manual Context"]
    
    Context --> ContextAPI["Context Management API"]
    ContextJuicer --> DataRefExtraction["Data Reference Extraction"]
    
    ContextAPI --> FormatContext["Format as Comment Blocks"]
    
    FormatContext --> LLMInterface
```

Sources: [idapal.py:16-20](), [aidapal_context/context.py:7-11]()

## Core Components

### Context Class

The `context` class is the primary component of the Context Management system. Defined in `aidapal_context/context.py`, this class serves as a context manager for handling context windows in aiDAPal.

```mermaid
classDiagram
    class "context" {
        -List context
        +__init__()
        +add_context(context)
        +clear_context()
        +get_context()
        +get_context_comment_block()
    }
```

The class provides the following methods:

| Method | Purpose |
|--------|---------|
| `__init__()` | Initializes an empty context list |
| `add_context(context)` | Adds a context string to the context list |
| `clear_context()` | Clears the context list |
| `get_context()` | Returns the context array directly |
| `get_context_comment_block()` | Formats the context as a C-style comment block |

Sources: [aidapal_context/context.py:7-62]()

### Manual Context Handling

The plugin core (`idapal.py`) provides functions for manually managing context to supplement automatically extracted context:

```mermaid
graph TD
    ManualContext["Manual Context Management"] --> AddContext["aidapal_add_context()"]
    ManualContext --> GetContext["aidapal_get_context()"]
    
    AddContext --> ManualJuice["aidapal_manual_juice List"]
    GetContext --> ManualJuice
```

These functions allow users to:
- Add custom context information through `aidapal_add_context()`
- Retrieve the current manual context with `aidapal_get_context()`

Sources: [idapal.py:35-50]()

## Context Flow in Analysis Process

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "aiDAPal Plugin"
    participant CM as "Context Management"
    participant CJ as "Context Juicer"
    participant LLM as "LLM (via Ollama)"
    
    User->>Plugin: Request analysis
    Plugin->>CM: Request context
    Plugin->>CJ: Gather data references
    CJ->>Plugin: Return references
    
    Plugin->>CM: Format context as comment block
    Plugin->>Plugin: Combine context with code
    Plugin->>LLM: Send query with context
    LLM->>Plugin: Return analysis results
    Plugin->>User: Display results
```

Sources: [idapal.py:111-131](), [idapal.py:185-203]()

## Context Formatting

### Comment Block Structure

The Context Management system formats context information as C-style comment blocks. This approach ensures that the context is clearly distinguished from the code being analyzed, while still being available to the LLM.

```
/*
context item 1
context item 2
...
*/
```

This format is created by the `get_context_comment_block()` method in the `context` class:

```mermaid
graph TD
    GetBlock["get_context_comment_block()"]
    GetBlock --> Check{"Context empty?"}
    Check -->|Yes| ReturnNone["Return None"]
    Check -->|No| FormatStart["Start with '/* '"]
    FormatStart --> JoinLines["Join context items with newlines"]
    JoinLines --> FormatEnd["End with ' */'"]
    FormatEnd --> ReturnBlock["Return formatted block"]
```

Sources: [aidapal_context/context.py:47-62]()

## Integration with Data Reference Extraction

Context Management works closely with the Data Reference Extraction system to gather relevant context for analysis:

```mermaid
graph TD
    AnalysisRequest["Analysis Request"] --> AsyncCall["async_call() Function"]
    AsyncCall --> DataRefComments["get_function_data_ref_comments()"]
    
    DataRefComments --> GatherRefs["context_juicer.gather_unique_data_references()"]
    DataRefComments --> FormatComments["Format as Comment Block"]
    
    GatherRefs --> References["Function Data References"]
    
    ManualContext["aidapal_get_context()"] --> FormatComments
    
    FormatComments --> FullContext["Complete Context"]
    
    FullContext --> CombinedQuery["Code + Context for LLM"]
```

The `get_function_data_ref_comments()` function combines:
1. Manually added context (via `aidapal_get_context()`)
2. Automatically extracted data references (via `context_juicer.gather_unique_data_references()`)

Sources: [idapal.py:185-203](), [idapal.py:229-232]()

## Context Use in Analysis Workflows

### Function Analysis

When analyzing a function, context is assembled from:
1. Manual context from `aidapal_manual_juice`
2. Data references extracted from the function

```mermaid
flowchart TD
    FunctionAnalysis["Function Analysis Request"] --> DecompileFunction["Decompile Function"]
    DecompileFunction --> GetDRefs["Get Function Data References"]
    GetDRefs --> FormatContext["Format as Comment Block"]
    
    ManualContext["Manual Context"] --> FormatContext
    
    FormatContext --> CombineWithCode["Combine with Function Code"]
    CombineWithCode --> SendToLLM["Send to LLM"]
```

Sources: [idapal.py:214-235](), [idapal.py:229-231]()

### Data Analysis

For data analysis, the context focuses on references to the data:

```mermaid
flowchart TD
    DataAnalysis["Data Analysis Request"] --> GetDataRefs["get_data_references_query()"]
    GetDataRefs --> FindXrefs["Find Cross-References"]
    FindXrefs --> DecompileFunctions["Decompile Referencing Functions"]
    DecompileFunctions --> ExtractRelevantLines["Extract Lines with References"]
    ExtractRelevantLines --> FormatQuery["Format as Query with Context"]
    FormatQuery --> SendToLLM["Send to LLM"]
```

Sources: [idapal.py:241-271](), [idapal.py:132-183]()

## API Reference

### Context Class API

| Method | Parameters | Return Value | Description |
|--------|------------|--------------|-------------|
| `add_context` | `context` (string) | None | Adds a string to the context list |
| `clear_context` | None | None | Empties the context list |
| `get_context` | None | List or None | Returns the context list or None if empty |
| `get_context_comment_block` | None | String or None | Returns formatted comment block or None if empty |

Sources: [aidapal_context/context.py:21-62]()

### Plugin Core Context Functions

| Function | Parameters | Return Value | Description |
|----------|------------|--------------|-------------|
| `aidapal_add_context` | `context_value` (string) | None | Adds to global manual context |
| `aidapal_get_context` | None | String | Returns formatted manual context |
| `get_function_data_ref_comments` | `current_func_ea` (address) | String or None | Gets formatted comments for data references |

Sources: [idapal.py:37-203]()

## Implementation Details

The Context Management system uses a combination of object-oriented and procedural approaches:

1. The `context` class provides a clean, object-oriented interface for context management
2. Global functions in `idapal.py` provide access to manual context management
3. Helper functions integrate context with the analysis workflow

This hybrid approach allows for flexibility while maintaining organization of the code.

Sources: [aidapal_context/context.py:7-62](), [idapal.py:35-50]()

---

# Page: Data Reference Extraction

# Data Reference Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_helpers/context_juicer.py](aidapal_helpers/context_juicer.py)
- [idapal.py](idapal.py)

</details>



## Purpose and Scope

This document details the Data Reference Extraction system within aiDAPal. This subsystem is responsible for identifying, collecting, and formatting data references in binary code to provide essential context for LLM analysis. By extracting information about data accessed by functions, the system enhances the contextual understanding available to the LLM, leading to more accurate and meaningful suggestions.

For information about other context management components, see [Context Management](#4.1).

Sources: [idapal.py:132-183](), [idapal.py:185-203](), [aidapal_helpers/context_juicer.py:25-118]()

## System Architecture

The Data Reference Extraction system operates as a key component within the aiDAPal helper system, providing critical contextual information about data references for LLM analysis.

### Data Reference Extraction in aiDAPal Architecture

```mermaid
graph TD
    subgraph "aiDAPal System"
        A["Plugin Core"]
        B["UI System"]
        C["Context System"]
        D["Helper System"]
        
        A <--> D
        C <--> D
        
        subgraph "Data Reference Extraction"
            D1["gather_unique_data_references"]
            D2["get_data_references_query"]
            D3["get_function_data_ref_comments"]
            
            D1 --> D3
            D1 -.-> D2
            D3 --> E["Formatted Context"]
            D2 --> F["Data Query String"]
        end
        
        E --> C
        F --> C
        
        C --> G["LLM Analysis"]
        G --> B
    end
```

Sources: [idapal.py:132-183](), [idapal.py:185-203](), [aidapal_helpers/context_juicer.py:25-118]()

### Data Reference Extraction Flow

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant ExtractSys as "Data Reference Extractor"
    participant Context as "Context System"
    participant LLM as "LLM Model"
    
    User->>IDA: Select function or data for analysis
    alt Function Analysis
        IDA->>ExtractSys: Function address
        ExtractSys->>ExtractSys: gather_unique_data_references()
        ExtractSys->>ExtractSys: get_function_data_ref_comments()
        ExtractSys->>Context: Add data reference comments
    else Data Analysis
        IDA->>ExtractSys: Data address
        ExtractSys->>ExtractSys: get_data_references_query()
        ExtractSys->>Context: Add references to data object
    end
    
    Context->>LLM: Include data context in query
    LLM->>User: Provide analysis with data reference context
```

Sources: [idapal.py:132-183](), [idapal.py:185-203](), [idapal.py:229-232](), [idapal.py:260-263]()

## Core Components

The Data Reference Extraction system consists of two main components:

1. **Function Data Reference Extractor** - Extracts data references from a function
2. **Data Object Reference Extractor** - Identifies where specific data objects are referenced

### Function Data Reference Extractor

This component extracts all data references within a function and formats them as context for LLM analysis.

```mermaid
flowchart TD
    A["get_function_data_ref_comments"] --> B["gather_unique_data_references"]
    B --> C["Iterate through function instructions"]
    C --> D["Identify data references"]
    D --> E["Filter & process references"]
    E --> F["Format as comment block"]
    F --> G["Return context string"]
    
    subgraph "Reference Processing"
        E1["Check for structure members"]
        E2["Extract comments"]
        E3["Handle arrays"]
        E4["Format reference strings"]
        
        E --> E1
        E --> E2
        E --> E3
        E1 & E2 & E3 --> E4
    end
```

Sources: [idapal.py:185-203](), [aidapal_helpers/context_juicer.py:25-118]()

### Data Object Reference Extractor

This component identifies where a specific data object is referenced across the codebase.

```mermaid
flowchart TD
    A["get_data_references_query"] --> B["Identify cross-references"]
    B --> C["Filter to functions"]
    C --> D["Decompile referencing functions"]
    D --> E["Extract relevant lines"]
    E --> F["Format reference query"]
    
    subgraph "Query Construction"
        F1["Create comment header"]
        F2["Add function references"]
        F3["Add data name"]
        
        F --> F1 --> F2 --> F3
    end
```

Sources: [idapal.py:132-183]()

## Data Extraction Process

### Function Data Reference Collection

The `gather_unique_data_references` function is the core of the data reference extraction process. It performs the following operations:

1. Iterates through all instructions in a given function
2. Identifies data references from each instruction
3. Collects metadata about each referenced data object:
   - Memory address
   - Name (if available)
   - Comments
   - Structure information (if part of a structure)
   - Array information (if part of an array)

| Process Step | Implementation | Description |
|--------------|----------------|-------------|
| Function enumeration | [aidapal_helpers/context_juicer.py:41-43]() | Iterates through all instructions in the function |
| Data reference extraction | [aidapal_helpers/context_juicer.py:43-44]() | Gets all cross-references from each instruction |
| Reference filtering | [aidapal_helpers/context_juicer.py:46-63]() | Filters out irrelevant references |
| Comment extraction | [aidapal_helpers/context_juicer.py:66]() | Gets all comments associated with the reference |
| Structure detection | [aidapal_helpers/context_juicer.py:71-95]() | Detects and processes structure members |
| Array detection | [aidapal_helpers/context_juicer.py:97-107]() | Detects and processes array elements |
| Reference formatting | [aidapal_helpers/context_juicer.py:110]() | Formats reference information as a string |

Sources: [aidapal_helpers/context_juicer.py:25-118]()

### Data Reference Formatting

Function data references are formatted as a C-style comment block containing information about each reference:

```
/*
0x40A123 is global_config_table->timeout_value //size:0x4 cmt:Timeout in seconds struct_type:config_struct
0x40A130 is data_buffer[0x10] //Contains encrypted user data
*/
```

The `get_function_data_ref_comments` function creates this comment block by:
1. Calling `gather_unique_data_references` to get all references
2. Adding manual context from `aidapal_manual_juice`
3. Formatting everything as a comment block

Sources: [idapal.py:185-203]()

### Data Object Cross-Reference Collection

When analyzing a specific data object, the system uses a different approach:

1. Find all cross-references to the target data object
2. Identify the functions that reference the object
3. Decompile those functions
4. Extract the lines that reference the data object
5. Format the references as a query string

Sources: [idapal.py:132-183]()

## Integration with LLM Analysis

### Context Enhancement

The Data Reference Extraction system enhances the context available to the LLM in two ways:

1. **Function Analysis Enhancement**:
   - When analyzing a function, data references are added to the context
   - This helps the LLM understand what data the function works with
   - Example: A function manipulating global structures becomes more understandable when the LLM knows about those structures

2. **Data-Centric Analysis**:
   - When analyzing a data object, references to that object provide usage context
   - This helps the LLM understand how the data is used across the codebase
   - Example: An analysis of a configuration structure is enhanced by knowing where and how it is accessed

```mermaid
graph TD
    subgraph "Function Analysis Path"
        FA1["Function Selection"] --> FA2["Extract Function Code"]
        FA2 --> FA3["Extract Data References"]
        FA3 --> FA4["Format Context"]
        FA4 --> LLM["LLM Query"]
    end
    
    subgraph "Data Analysis Path"
        DA1["Data Selection"] --> DA2["Find Data Cross-References"]
        DA2 --> DA3["Extract Referencing Code"]
        DA3 --> DA4["Format Query"]
        DA4 --> LLM
    end
    
    LLM --> Results["Analysis Results"]
```

Sources: [idapal.py:226-235](), [idapal.py:258-267]()

### Usage in Different Analysis Types

The Data Reference Extraction system is used in different ways depending on the analysis type:

| Analysis Type | Data Reference Usage | Implementation |
|---------------|----------------------|----------------|
| Full Function | Data references are included as context | [idapal.py:229-232]() |
| Code Selection | Data references are included as context | [idapal.py:229-232]() |
| Data Analysis | References to the data object form the query | [idapal.py:260-263]() |

Sources: [idapal.py:229-232](), [idapal.py:260-263]()

## Technical Implementation Details

### Handling Special Cases

The system includes specific handling for various data types and structures:

1. **Structure Members**:
   - Detects when a reference is to a structure member
   - Extracts structure name, member name, offset, and comments
   - [aidapal_helpers/context_juicer.py:77-94]()

2. **Arrays**:
   - Detects when a reference is to an array element
   - Calculates and includes the offset into the array
   - [aidapal_helpers/context_juicer.py:97-107]()

3. **Comments**:
   - Extracts both regular and repeatable comments
   - [aidapal_helpers/context_juicer.py:11-22]()

4. **Filtering**:
   - Ignores references with default names (sub_, off_, dword_, etc.)
   - Ignores references to local variables or immediate values
   - [aidapal_helpers/context_juicer.py:46-63]()

Sources: [aidapal_helpers/context_juicer.py:11-22](), [aidapal_helpers/context_juicer.py:46-63](), [aidapal_helpers/context_juicer.py:77-107]()

### Manual Context Addition

The system also allows for manual addition of context:

1. `aidapal_add_context` - Adds custom context to the `aidapal_manual_juice` list
2. `aidapal_get_context` - Retrieves the current manual context

This allows users to add additional information about data structures or objects that might not be automatically extracted.

Sources: [idapal.py:35-50]()

## Data Structure Reference

### Data Reference Format

Data references are formatted as strings with the following information:

| Information | Format | Description |
|-------------|--------|-------------|
| Address | `0xADDRESS` | Hexadecimal address of the data |
| Name | `is NAME` | Name of the data object (if available) |
| Structure | `STRUCT->MEMBER` | Structure and member names (if applicable) |
| Array | `ARRAY[OFFSET]` | Array name and offset (if applicable) |
| Comments | `// COMMENT` | Comments associated with the data |

Sources: [aidapal_helpers/context_juicer.py:67](), [aidapal_helpers/context_juicer.py:94](), [aidapal_helpers/context_juicer.py:105-107]()

### Query Format for Data Analysis

When analyzing a specific data object, the query is formatted as follows:

```
/* DATA_NAME is referenced in the following locations:
in function FUNCTION_NAME_1: LINE_TEXT_1
in function FUNCTION_NAME_2: LINE_TEXT_2
...
*/
DATA_NAME
```

This provides the LLM with information about all places where the data object is used.

Sources: [idapal.py:176-183]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



This guide provides detailed instructions for using the aiDAPal plugin for IDA Pro. aiDAPal enhances reverse engineering workflows by leveraging locally-running Large Language Models (LLMs) to suggest meaningful function names, detailed comments, and semantically appropriate variable names.

For information about installation and setup requirements, see [Installation and Setup](#1.1).

## Basic Usage Workflow

```mermaid
flowchart LR
    A["Navigate to Target in IDA Pro"] --> B["Right-click for Context Menu"]
    B --> C["Select aiDAPal Analysis Option"]
    C --> D["Wait for LLM Processing"]
    D --> E["Review Suggestions Dialog"]
    E --> F{"Accept Changes?"}
    F -->|"Yes"| G["Apply to IDA Database"]
    F -->|"No"| H["Discard Changes"]
```

Sources: [idapal.py:112-130](), [README.md:40-52]()

## Analysis Options

aiDAPal offers three analysis options through the context menu in IDA Pro:

### Function Analysis

Function analysis is available in the Hex-Rays pseudocode view and offers two modes:

1. **Full Function** - Analyzes the entire function at the cursor position
   - Right-click in a function and select `aiDAPal/[model]/Full Function`
   - The plugin extracts the complete function code and provides context from data references

2. **Selection** - Analyzes only the selected code snippet 
   - Select code in the pseudocode view, right-click, and select `aiDAPal/[model]/Selection`
   - Useful for targeting specific sections of large functions

### Data Analysis

Data analysis examines references to data elements across the binary:

- Available in the disassembly view
- Right-click on a data element and select `aiDAPal/[model]/Data`
- The plugin collects references to this data from functions throughout the binary

```mermaid
flowchart TD
    A["aiDAPal Context Menu"] --> B["Function Analysis"]
    A --> C["Data Analysis"]
    
    B --> D["Full Function Analysis"]
    B --> E["Selection Analysis"]
    
    D --> F["Extracts Complete Function"]
    E --> G["Extracts Selected Code"]
    C --> H["Extracts Data References"]
    
    F --> I["LLM Processing"]
    G --> I
    H --> I
    
    I --> J["Results UI Dialog"]
```

Sources: [idapal.py:206-271](), [README.md:40-46]()

## Understanding the Results Dialog

After analysis completes, aiDAPal displays a results dialog with three main sections:

1. **Function Name Widget** - Suggests a meaningful name for the function
2. **Comment Widget** - Provides a detailed explanation of the function's purpose
3. **Variable Widget** - Offers improved names for local variables

Each suggestion has a checkbox that allows you to accept or reject it individually:

```mermaid
sequenceDiagram
    participant User
    participant UI as "aiDAPalUIForm"
    participant FNW as "FunctionNameWidget"
    participant CW as "CommentWidget"
    participant VW as "VariableWidget"
    participant IDA as "IDA Database"
    
    UI->>FNW: Display function name suggestion
    UI->>CW: Display comment suggestion
    UI->>VW: Display variable name suggestions
    
    User->>FNW: Toggle checkbox (accept/reject)
    User->>CW: Toggle checkbox (accept/reject)
    User->>VW: Toggle checkboxes (accept/reject)
    
    User->>UI: Click "Accept" button
    
    UI->>FNW: Get function name state
    UI->>CW: Get comment state
    UI->>VW: Get variable states
    
    UI->>IDA: Update accepted function name
    UI->>IDA: Update accepted comment
    UI->>IDA: Update accepted variable names
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-286]()

## Detailed Usage Steps

### Function Analysis Steps

1. Open your binary in IDA Pro and navigate to a function in the Hex-Rays pseudocode view
2. Right-click in the function (or on a code selection) to open the context menu
3. Navigate to `aiDAPal/[model]/Full Function` (or `Selection` if you've selected code)
4. Wait for the analysis to complete (processing time depends on your hardware)
5. In the results dialog:
   - Review the suggested function name
   - Read the proposed detailed comment
   - Examine the suggested variable name changes
6. Toggle checkboxes to accept/reject specific suggestions
7. Click "Accept" to apply checked changes or "Cancel" to discard all

When you accept changes:
- Function names are updated using the format `[suggested_name]_[address]`
- Comments are applied as function comments
- Variable names are renamed in the decompiled view

Example workflow:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Plugin as "aiDAPal Plugin"
    participant Ollama as "Ollama API"
    participant UI as "Results Dialog"
    
    User->>IDA: Navigate to function
    User->>IDA: Right-click in pseudocode view
    User->>Plugin: Select "Full Function"
    
    Plugin->>Plugin: Extract function code
    Plugin->>Plugin: Get data reference context
    Plugin->>Ollama: Send for LLM analysis
    Ollama->>Plugin: Return analysis results
    
    Plugin->>UI: Display results dialog
    User->>UI: Review suggestions
    User->>UI: Toggle checkboxes as needed
    User->>UI: Click Accept
    
    UI->>IDA: Update function name
    UI->>IDA: Update function comment
    UI->>IDA: Update variable names
    IDA->>User: Display updated function view
```

Sources: [idapal.py:204-236](), [idapal_qt_interface.py:225-275]()

### Data Analysis Steps

1. Navigate to a data element in the disassembly view
2. Right-click on the data element to open the context menu
3. Select `aiDAPal/[model]/Data`
4. Wait for the analysis to complete
5. Review the suggestions in the results dialog
6. Toggle checkboxes to accept/reject specific suggestions
7. Click "Accept" to apply checked changes or "Cancel" to discard all

When you accept changes:
- Data names are updated in the IDA database
- Comments are applied to the data element

Sources: [idapal.py:241-271](), [idapal.py:132-183]()

## Managing Context

aiDAPal automatically gathers context from data references in functions. You can also manually add context using these functions from the IDA Python console:

```python
# Add specific context information
aidapal_add_context("IMPORTANT_CONSTANT defines the encryption key")

# View all manually added context
print(aidapal_get_context())
```

This additional context will be included in subsequent analyses, helping the LLM produce more accurate results.

Sources: [idapal.py:35-50](), [idapal.py:185-203]()

## UI Components in Detail

The aiDAPal results dialog contains three main widgets, each handling a different aspect of the analysis:

| Widget Type | Purpose | User Interaction |
|-------------|---------|------------------|
| FunctionNameWidget | Displays suggested function name | Single checkbox to accept/reject |
| CommentWidget | Shows detailed function comment | Single checkbox with scrollable text area |
| VariableWidget | Lists variable rename suggestions | Multiple checkboxes (one per variable) |

Each widget has its own checkbox control that allows you to selectively apply changes:

```mermaid
classDiagram
    class aiDAPalUIForm {
        +ida_pal_results
        +current_func
        +current_data
        +PopulateForm()
        +get_variable_states()
        +get_comment_state()
        +get_function_name_state()
        +on_accept_clicked()
        +do_update()
        +on_cancel_clicked()
    }
    
    class FunctionNameWidget {
        +accepted
        +accepted_state_change()
    }
    
    class CommentWidget {
        +accepted
        +accepted_state_change()
    }
    
    class VariableWidget {
        +accepted
        +checkboxes[]
        +accepted_state_change()
        +get_states()
    }
    
    aiDAPalUIForm --> FunctionNameWidget
    aiDAPalUIForm --> CommentWidget
    aiDAPalUIForm --> VariableWidget
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-286]()

## Tips for Effective Use

1. **Start small**: Begin with simpler functions to get familiar with the quality of results
2. **Use selective analysis**: For complex functions, analyze specific sections using the Selection option
3. **Add relevant context**: Use `aidapal_add_context()` to provide domain-specific information
4. **Review suggestions carefully**: Always verify the semantic correctness of suggested names
5. **Use iteratively**: Apply changes incrementally and continue analysis based on new insights

## Troubleshooting

If you encounter issues with aiDAPal:

1. **Check Ollama service**:
   - Ensure Ollama is running (`ollama list` should show the aidapal model)
   - Verify the URL in [idapal.py:30-31]() matches your Ollama setup

2. **View processing logs**:
   - Check the IDA Pro Output window for detailed log messages
   - Look for specific error messages related to the API connection

3. **Ensure correct view**:
   - Function analysis requires the Hex-Rays pseudocode view
   - Data analysis requires the disassembly view

4. **Check decompiler**:
   - The Hex-Rays decompiler must be available and functioning

Sources: [idapal.py:22-25](), [README.md:9-38]()

## Results Interpretation

The quality of aiDAPal's suggestions depends on several factors:

- Complexity of the code being analyzed
- Quality and quantity of available context
- Clarity of the decompiled pseudocode

Remember that while the LLM is fine-tuned for reverse engineering tasks, its suggestions should always be verified by the analyst. The tool enhances rather than replaces human expertise.

---

# Page: Function Analysis

# Function Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



## Purpose and Scope

This document provides a detailed guide for analyzing functions with aiDAPal. It covers the process of using aiDAPal to analyze either entire functions or specific code selections in IDA Pro, and how to review and apply the suggested improvements. For information about analyzing data references rather than functions, see [Data Analysis](#5.2).

## Function Analysis Overview

Function Analysis in aiDAPal allows reverse engineers to leverage LLMs to automatically analyze decompiled function code and suggest improvements, including:

1. Better function names
2. Meaningful function comments
3. Improved variable names

The following diagram illustrates the function analysis workflow:

```mermaid
flowchart TD
    A["User right-clicks in IDA's pseudocode view"] --> B{"Select analysis type"}
    B -->|"aiDAPal > Full Function"| C["Analyze entire function"]
    B -->|"aiDAPal > Selection"| D["Analyze selected code"]
    
    C --> E["Extract function code"]
    D --> F["Extract selected code"]
    
    E --> G["Gather data references\nand context"]
    F --> G
    
    G --> H["Send to Ollama LLM"]
    H --> I["Process with LLM"]
    I --> J["Generate analysis results"]
    
    J --> K["Display results dialog"]
    K --> L{"User reviews suggestions"}
    L -->|"Accept"| M["Apply changes to IDA database"]
    L -->|"Reject"| N["Discard suggestions"]
    
    M --> O["Updated function view in IDA Pro"]
```

Sources: [idapal.py:206-239](), [idapal.py:112-130]()

## Starting Function Analysis

There are two main ways to analyze functions with aiDAPal:

1. **Full Function Analysis**: Analyzes the entire function where the cursor is positioned
2. **Selection Analysis**: Analyzes only the selected code within a function

### Accessing Analysis Options

Function analysis can be initiated through the context menu in IDA Pro's pseudocode view:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Menu as "Context Menu"
    participant Plugin as "aiDAPal Plugin"
    
    User->>IDA: Open decompiled function view
    User->>IDA: Right-click in pseudocode
    IDA->>Menu: Display context menu
    User->>Menu: Select "aiDAPal/aidapal/"
    Menu->>User: Show analysis options
    User->>Menu: Select "Full Function" or "Selection"
    Menu->>Plugin: Trigger analysis handler
    Plugin->>User: Begin analysis process
```

Sources: [idapal.py:315-326](), [idapal.py:275-312]()

### Requirements for Function Analysis

To successfully perform function analysis:

1. For **Full Function Analysis**:
   - You must be in the pseudocode view
   - The cursor must be positioned within a valid function

2. For **Selection Analysis**:
   - You must be in the pseudocode view
   - You must have selected a portion of the code (using click and drag)

If these conditions are not met, the plugin will display an error message.

Sources: [idapal.py:216-227]()

## Function Analysis Process

### 1. Code Extraction

When you initiate function analysis, aiDAPal:

- For Full Function: Extracts the entire decompiled function code
- For Selection: Extracts only the highlighted portion of the code

This extraction is performed by the `FunctionDecompilerHandler` class and supporting functions like `get_hexrays_selection()`.

Sources: [idapal.py:72-109](), [idapal.py:206-239]()

### 2. Context Enhancement

aiDAPal automatically enhances the code with contextual information to improve analysis quality:

- Gathers data references used by the function
- Extracts comments associated with those references
- Includes any manually added context (via `aidapal_add_context()`)

This context is formatted as a C-style comment block and prepended to the code before sending to the LLM.

Sources: [idapal.py:185-203](), [idapal.py:37-50]()

### 3. LLM Analysis

The enhanced code is sent to the Ollama API for analysis:

1. The code with context is passed to `do_analysis()`
2. A request is sent to the Ollama API with the specified model
3. The LLM processes the code and generates suggestions
4. Results are returned in JSON format containing:
   - Suggested function name
   - Comprehensive function comment
   - Variable renaming suggestions

Sources: [idapal.py:52-64](), [idapal.py:112-130]()

## Reviewing Analysis Results

After analysis is complete, aiDAPal displays the results in a dialog with three main sections:

1. **Function Name Suggestion**
2. **Function Comment Suggestion**
3. **Variable Renaming Suggestions**

### Results UI Layout

The results UI is composed of specific widget classes that allow you to review and selectively accept suggestions:

```mermaid
classDiagram
    class aiDAPalUIForm {
        +ida_pal_results
        +current_func
        +current_data
        +OnCreate()
        +PopulateForm()
        +on_accept_clicked()
        +do_update()
    }
    
    class FunctionNameWidget {
        +accepted: Boolean
        +accepted_state_change()
    }
    
    class CommentWidget {
        +accepted: Boolean
        +accepted_state_change()
    }
    
    class VariableWidget {
        +accepted: Boolean
        +checkboxes[]
        +accepted_state_change()
        +get_states()
    }
    
    aiDAPalUIForm --> FunctionNameWidget : contains
    aiDAPalUIForm --> CommentWidget : contains
    aiDAPalUIForm --> VariableWidget : contains
```

Sources: [idapal_qt_interface.py:20-150](), [idapal_qt_interface.py:152-195]()

### Reviewing and Accepting Changes

Each suggestion section includes a checkbox that allows you to:

1. **Accept the suggestion** (checkbox checked)
2. **Reject the suggestion** (checkbox unchecked)

For variable renamings, you can selectively accept or reject individual variable suggestions.

The interface provides two main buttons:
- **Accept**: Apply all checked suggestions to the IDA database
- **Cancel**: Discard all suggestions and close the dialog

Sources: [idapal_qt_interface.py:186-195](), [idapal_qt_interface.py:225-279]()

## Applying Changes to IDA Database

When you click "Accept", aiDAPal processes the selected suggestions:

1. **Function Name**: If accepted, renames the function in the IDA database
2. **Function Comment**: If accepted, adds the comment to the function
3. **Variable Names**: Renames each accepted variable

The following table summarizes how different elements are updated in the IDA database:

| Element | IDA API Call | Description |
|---------|-------------|-------------|
| Function Name | `ida_name.set_name()` | Renames the function with added address suffix for uniqueness |
| Function Comment | `ida_funcs.set_func_cmt()` | Sets the function comment with proper line wrapping |
| Variable Names | `ida_hexrays.rename_lvar()` | Renames local variables in the decompiled view |

After applying changes, aiDAPal refreshes the function view to show the updates.

Sources: [idapal_qt_interface.py:241-275]()

## Best Practices for Function Analysis

For optimal results with aiDAPal function analysis:

1. **Provide Context**: Use `aidapal_add_context()` to add critical information about structures, constants, or related functions
   ```python
   # Example of adding context
   aidapal_add_context("HANDLE is a typedef for void*")
   ```

2. **Start with Full Function**: For complex functions, start with full function analysis before focusing on specific sections

3. **Selective Acceptance**: Review each suggestion carefully and only accept those that add meaningful information

4. **Iterative Analysis**: For large functions, perform multiple focused analyses on different sections rather than analyzing everything at once

Sources: [idapal.py:37-42]()

## Troubleshooting

Common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| "Not currently in a function" error | Cursor not in decompiled function | Ensure you're in pseudocode view and cursor is within a function |
| "No selection" error | No code selected for Selection analysis | Highlight code before using Selection analysis |
| Poor analysis results | Insufficient context | Add more context with `aidapal_add_context()` |
| Function rename fails | Name conflict | Manually rename with a different name |

Sources: [idapal.py:216-227]()

## Related Features

aiDAPal offers additional analysis capabilities beyond individual function analysis:

- **Data Analysis**: For analyzing data structures and their usage (see [Data Analysis](#5.2))
- **Context Management**: For more advanced context handling (see [Context Management](#4.1))

---

# Page: Data Analysis

# Data Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_helpers/context_juicer.py](aidapal_helpers/context_juicer.py)
- [idapal.py](idapal.py)

</details>



## Purpose and Scope

This document explains the Data Analysis feature of the aiDAPal plugin, which allows users to analyze and understand data structures and variables in binaries by leveraging LLMs. Unlike function analysis (covered in [Function Analysis](#5.1)), Data Analysis focuses specifically on examining references to data items throughout the codebase to help reverse engineers understand what the data represents and how it's used.

Sources: [idapal.py:241-271]()

## Overview of Data Analysis

Data Analysis enables you to gain insights about a data element by analyzing all places where the data is referenced across the binary. When triggered on a data item, aiDAPal extracts all cross-references to that data, collects the surrounding context from each reference, and sends this information to an LLM for analysis. The results can help identify the purpose of the data structure, suggest better naming, and recommend comments.

The Data Analysis workflow is shown in the following diagram:

```mermaid
flowchart TD
    A["User selects data item in IDA disassembly view"] --> B["Right-click and select 'aiDAPal/[model_name]/Data'"]
    B --> C["Plugin extracts all references to the data"]
    C --> D["Query is constructed containing reference context"]
    D --> E["Query sent to Ollama LLM"]
    E --> F["LLM analyzes data usage patterns"]
    F --> G["Results displayed in aiDAPal UI"]
    G --> H{"User reviews suggestions"}
    H -->|"Accept"| I["IDA database updated with suggestions"]
    H -->|"Reject"| J["Changes discarded"]
```

Sources: [idapal.py:241-271](), [idapal.py:132-183]()

## Using Data Analysis Feature

To analyze a data item with aiDAPal:

1. Navigate to a data item in the IDA disassembly view
2. Right-click on the data item
3. Select `aiDAPal/[model_name]/Data` from the context menu
4. Review the analysis results in the aiDAPal UI
5. Accept or reject the suggested changes

### When to Use Data Analysis

Data Analysis is particularly useful when:

- You encounter global variables or data structures with unclear purposes
- You want to understand how a data structure is utilized across different functions
- You need insights about potential better naming for data items
- You want to add meaningful comments to data items based on their usage patterns

Sources: [idapal.py:241-271](), [idapal.py:302-312]()

## Technical Implementation

The Data Analysis feature is implemented through several key components:

```mermaid
classDiagram
    class "DataAnalysisHandler" {
        +model: string
        +selection: boolean
        +activate(ctx)
        +update(ctx)
    }
    
    class "get_data_references_query()" {
        +target_data_ea: int
        -returns: string
    }
    
    class "async_call()" {
        +cur_func: None
        +model_name: string
        +extra_context: None
        +selected_code: query
        +data_address: target_data_ea
    }
    
    "DataAnalysisHandler" --> "get_data_references_query()"
    "DataAnalysisHandler" --> "async_call()"
    "async_call()" --> "do_analysis()"
    "do_analysis()" --> "aiDAPalUI"
```

Sources: [idapal.py:241-271](), [idapal.py:132-183](), [idapal.py:112-131]()

### Component Details

#### 1. DataAnalysisHandler

The `DataAnalysisHandler` class ([idapal.py:241-271]()) handles user interaction with the Data Analysis feature. It's registered as an action in IDA Pro's context menu system and is triggered when a user selects a data item and chooses the Data Analysis option.

Key responsibilities:
- Verifies that the selected item is data, not code
- Retrieves the address and name of the selected data item
- Calls `get_data_references_query` to extract reference information
- Launches a thread to perform the analysis asynchronously

#### 2. Reference Collection and Query Construction

The `get_data_references_query` function ([idapal.py:132-183]()) is responsible for:
- Finding all cross-references (xrefs) to the target data item
- Identifying functions that reference the data
- Decompiling those functions to extract the relevant context
- Building a query string containing all references in a format suitable for LLM analysis

```mermaid
flowchart TD
    A["get_data_references_query(target_data_ea)"] --> B["Get target data name"]
    B --> C["Find all xrefs to target data"]
    C --> D["For each xref, get containing function"]
    D --> E["Decompile each function"]
    E --> F["Extract lines referencing target data"]
    F --> G["Build query string with all references"]
    G --> H["Return formatted query"]
```

Sources: [idapal.py:132-183]()

## Data Flow Process

The following diagram shows the detailed data flow during Data Analysis:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "DataAnalysisHandler"
    participant QueryBuilder as "get_data_references_query()"
    participant AsyncThread as "Threading Thread"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUI"
    
    User->>IDA: Right-click on data item
    IDA->>User: Show context menu
    User->>IDA: Select "aiDAPal/[model]/Data"
    IDA->>Handler: activate(ctx)
    Handler->>IDA: Get current screen address
    IDA->>Handler: Return data address
    Handler->>QueryBuilder: get_data_references_query(data_addr)
    
    QueryBuilder->>IDA: Get cross-references to data
    IDA->>QueryBuilder: Return xrefs
    
    loop For each xref
        QueryBuilder->>IDA: Get containing function
        IDA->>QueryBuilder: Return function info
        QueryBuilder->>IDA: Decompile function
        IDA->>QueryBuilder: Return decompiled code
        QueryBuilder->>QueryBuilder: Extract lines with data reference
    end
    
    QueryBuilder->>Handler: Return formatted query
    Handler->>AsyncThread: Start analysis thread
    AsyncThread->>Ollama: Send query to LLM
    Ollama->>AsyncThread: Return analysis results
    AsyncThread->>UI: Display results
    UI->>User: Show suggested changes
    User->>UI: Accept/reject changes
    
    alt User accepts changes
        UI->>IDA: Update database
    else User rejects changes
        UI->>User: Close without changes
    end
```

Sources: [idapal.py:241-271](), [idapal.py:132-183](), [idapal.py:112-131]()

## Query Construction Details

The query sent to the LLM is carefully constructed to provide enough context about how the data is used. The query follows this format:

```
/* [data_name] is referenced in the following locations:
in function [function_name1]: [reference_line1]
in function [function_name2]: [reference_line2]
...
*/
[data_name]
```

This structure helps the LLM understand:
1. The name of the data item
2. All functions that reference it
3. The specific lines of code where it's used
4. The patterns of usage across different functions

Sources: [idapal.py:132-183]()

## Integration with Data Reference Extraction

The Data Analysis feature is distinct from but complementary to the data reference extraction utilities in the `aidapal_helpers` module. While the Data Analysis focuses on a single data item and its references, the `context_juicer.py` module provides a more general mechanism for extracting all data references from a function.

The Data Analysis specifically uses:
- `idautils.XrefsTo()` to find cross-references to a data item
- IDA's decompiler to extract contextual information about how the data is used

Sources: [idapal.py:132-183](), [aidapal_helpers/context_juicer.py:25-118]()

## Example Use Case

Consider a global variable that appears in multiple functions but has an unclear purpose:

1. User identifies the data item in IDA's disassembly view
2. User right-clicks and selects "aiDAPal/[model]/Data"
3. aiDAPal:
   - Finds all references to the data
   - Extracts context from each reference
   - Sends consolidated information to the LLM
4. LLM analyzes usage patterns and suggests:
   - More descriptive name for the data item
   - Purpose of the data based on its usage
   - Appropriate comments explaining its role
5. User reviews suggestions in the aiDAPal UI and accepts helpful changes

This process helps transform cryptic data items into well-documented components with clear purposes.

Sources: [idapal.py:241-271](), [idapal.py:132-183]()

## Comparison with Other Analysis Types

| Feature | Data Analysis | Function Analysis | Selection Analysis |
|---------|---------------|-------------------|-------------------|
| Target | Data items (variables, structures) | Complete functions | Selected code snippets |
| Context Source | Cross-references to the data | Function body | Selected lines |
| Best Used For | Understanding global variables or data structures | Understanding complete function logic | Focusing on specific code segments |
| Trigger Location | IDA disassembly view | IDA pseudocode view | IDA pseudocode view |
| Handler Class | `DataAnalysisHandler` | `FunctionDecompilerHandler` | `FunctionDecompilerHandler` with selection=True |

Sources: [idapal.py:206-239](), [idapal.py:241-271]()

## Implementation Flow

The internal implementation flow for Data Analysis follows these steps:

```mermaid
flowchart TD
    A["DataAnalysisHandler.activate()"] --> B["Check if current address is data"]
    B -->|"Not data"| C["Error: data analysis called on code"]
    B -->|"Is data"| D["Get current address and name"]
    D --> E["get_data_references_query(cur_addr)"]
    E -->|"No references found"| F["Error: no data references found"]
    E -->|"References found"| G["Create data query"]
    G --> H["Start async thread for analysis"]
    H --> I["async_call(None, model, extra_context=None, selected_code=data_query, data_address=cur_addr)"]
    I --> J["do_analysis(data_query, model_name)"]
    J --> K["Send to Ollama API"]
    K --> L["Receive results in JSON format"]
    L --> M["Display results in aiDAPalUI"]
```

Sources: [idapal.py:241-271](), [idapal.py:112-131](), [idapal.py:52-64]()

## Technical Dependencies

Data Analysis depends on several IDA Pro APIs and internal aiDAPal components:

1. IDA Pro APIs:
   - `ida_bytes` - For checking if an address contains code or data
   - `ida_name` - For getting the name of a data item
   - `ida_hexrays` - For decompiling functions that reference the data
   - `idautils.XrefsTo` - For finding cross-references to data items

2. aiDAPal components:
   - `do_analysis` function - For sending queries to the Ollama API
   - `aiDAPalUI` class - For displaying results and handling user interaction

Sources: [idapal.py:1-9](), [idapal.py:14](), [idapal.py:52-64](), [idapal.py:67-68]()

## Summary

The Data Analysis feature provides a powerful way to understand data structures in a binary by analyzing their usage patterns across the codebase. By leveraging LLM capabilities, it can suggest meaningful names and comments for data items, helping reverse engineers more quickly understand the purpose and structure of global data in the analyzed binary.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aidapal_context/context.py](aidapal_context/context.py)
- [aidapal_helpers/context_juicer.py](aidapal_helpers/context_juicer.py)
- [idapal.py](idapal.py)
- [idapal_qt_interface.py](idapal_qt_interface.py)

</details>



This guide provides technical information for developers who want to extend or modify the aiDAPal plugin. It focuses on the internal architecture, extension points, and development approaches. For information about using the plugin as an end user, see the [User Guide](#5).

## Architecture Overview

aiDAPal is structured as a modular IDA Pro plugin with several key components that interact with each other to provide LLM-assisted reverse engineering capabilities.

```mermaid
graph TD
    A["idapal.py"] --> B["Core Plugin Functions"]
    A --> C["IDA Integration Hooks"]
    A --> D["Action Handlers"]
    A --> E["Ollama API Interface"]
    
    F["idapal_qt_interface.py"] --> G["UI Components"]
    G --> G1["aiDAPalUIForm"]
    G --> G2["FunctionNameWidget"]
    G --> G3["CommentWidget"]
    G --> G4["VariableWidget"]
    
    H["aidapal_context"] --> I["Context Class"]
    I --> I1["Context Management"]
    I --> I2["Comment Block Formatting"]
    
    J["aidapal_helpers"] --> K["context_juicer"]
    K --> K1["Data Reference Extraction"]
    
    A --> F
    A --> H
    A --> J
```

Sources: [idapal.py:1-340](), [idapal_qt_interface.py:1-295](), [aidapal_context/context.py:1-62](), [aidapal_helpers/context_juicer.py:1-119]()

## Component Responsibilities

Each component in the aiDAPal system has specific responsibilities:

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| Core Plugin | idapal.py | Entry point, IDA integration, LLM communication |
| UI System | idapal_qt_interface.py | Results display, user interaction, changes application |
| Context System | aidapal_context/context.py | Managing contextual information for LLM queries |
| Helper System | aidapal_helpers/context_juicer.py | Extracting data references and other analysis information |

Sources: [idapal.py:1-340](), [idapal_qt_interface.py:1-295](), [aidapal_context/context.py:1-62](), [aidapal_helpers/context_juicer.py:1-119]()

## Control Flow

This diagram illustrates the control flow for a typical analysis operation in aiDAPal:

```mermaid
sequenceDiagram
    participant User
    participant IDA as "IDA Pro"
    participant Handler as "Action Handler"
    participant Thread as "Worker Thread"
    participant Context as "Context System"
    participant Ollama as "Ollama API"
    participant UI as "aiDAPalUIForm"
    participant IDADb as "IDA Database"
    
    User->>IDA: Select menu option
    IDA->>Handler: activate()
    Handler->>Handler: Extract function/selection/data
    Handler->>Context: Get context for query
    Handler->>Thread: Launch async processing
    Thread->>Ollama: Send query to LLM
    Ollama->>Thread: Return analysis results
    Thread->>UI: Display results form
    UI->>User: Show suggested changes
    User->>UI: Accept/reject changes
    UI->>IDADb: Apply accepted changes
    UI->>IDA: Refresh view
```

Sources: [idapal.py:52-64](), [idapal.py:112-130](), [idapal.py:206-269](), [idapal_qt_interface.py:152-284]()

## Extension Points

aiDAPal provides several extension points for developers to customize or add functionality.

### Adding New Models

The plugin supports multiple language models through Ollama. To add a new model:

1. Add the model name to the `models` list in [idapal.py:28]()
2. Ensure the model is properly configured in Ollama
3. The plugin automatically creates menu entries for all models in the list

```mermaid
graph TD
    A["models = ['aidapal']"] --> B["Add New Model Name"]
    B --> C["Plugin Registration"]
    C --> D["Menu Registration"]
    D --> E["New Model Available in Menu"]
```

Sources: [idapal.py:28](), [idapal.py:275-312]()

### Adding Custom Context

To provide additional context to the LLM:

1. Use the global `aidapal_manual_juice` array and `aidapal_add_context()` function to add custom information
2. Extend the `context_juicer.py` file to extract additional information types

```mermaid
graph LR
    A["aidapal_add_context()"] --> B["aidapal_manual_juice"]
    B --> C["get_function_data_ref_comments()"]
    C --> D["context_block + manual_juice"]
    D --> E["LLM Query"]
```

Sources: [idapal.py:35-50](), [idapal.py:185-203](), [aidapal_context/context.py:1-62]()

### Creating Custom Analysis Handlers

To add new types of analysis:

1. Create a new handler class extending `ida_kernwin.action_handler_t`
2. Register the new action with IDA Pro
3. Add the action to the appropriate context menus

Example structure for a new handler:

```mermaid
classDiagram
    class ida_kernwin.action_handler_t {
        +activate(ctx)
        +update(ctx)
    }
    
    class NewAnalysisHandler {
        -model: string
        +__init__(model)
        +activate(ctx)
        +update(ctx)
    }
    
    ida_kernwin.action_handler_t <|-- NewAnalysisHandler
```

Sources: [idapal.py:206-239](), [idapal.py:241-271](), [idapal.py:275-312]()

## UI System

The UI system is built using Qt widgets within IDA Pro's plugin framework.

### UI Components Hierarchy

```mermaid
graph TD
    A["ida_kernwin.PluginForm"] --> B["aiDAPalUIForm"]
    B --> C["Parent QWidget"]
    C --> D["QVBoxLayout"]
    D --> E["FunctionNameWidget"]
    D --> F["CommentWidget"]
    D --> G["VariableWidget"]
    D --> H["Accept/Cancel Buttons"]
    
    E --> E1["QGroupBox"]
    E1 --> E2["QHBoxLayout"]
    E2 --> E3["QCheckBox"]
    E2 --> E4["QLabel (function name)"]
    
    F --> F1["QGroupBox"]
    F1 --> F2["QHBoxLayout"]
    F2 --> F3["QCheckBox"]
    F2 --> F4["QScrollArea with QLabel"]
    
    G --> G1["QGroupBox"]
    G1 --> G2["QVBoxLayout"]
    G2 --> G3["QScrollArea"]
    G3 --> G4["QWidget with QGridLayout"]
    G4 --> G5["Multiple QFrame widgets"]
    G5 --> G6["QHBoxLayout with elements"]
```

Sources: [idapal_qt_interface.py:20-151](), [idapal_qt_interface.py:152-287]()

### UI Result Processing

The UI system collects user decisions and applies them to the IDA Pro database:

1. Function name updates via `ida_name.set_name()`
2. Comment updates via `ida_funcs.set_func_cmt()` or `ida_bytes.set_cmt()`
3. Variable renaming via `ida_hexrays.rename_lvar()`

Sources: [idapal_qt_interface.py:225-275]()

## Ollama API Integration

aiDAPal communicates with Ollama using HTTP requests to send prompts and receive responses.

```mermaid
sequenceDiagram
    participant Plugin as "idapal.py"
    participant API as "Ollama API"
    participant LLM as "Language Model"
    
    Plugin->>API: POST /api/generate
    Note over Plugin,API: JSON payload with model, prompt, and format
    API->>LLM: Process prompt
    LLM->>API: Generate response
    API->>Plugin: Return JSON response
    Plugin->>Plugin: Parse JSON response
```

Sources: [idapal.py:52-64](), [idapal.py:30]()

## Development Workflow

When developing extensions for aiDAPal, follow this workflow:

1. Modify the relevant parts of the codebase
2. Place the updated files in IDA Pro's plugins directory
3. Restart IDA Pro or reload the plugin
4. Test the changes with various binary samples

### Debugging Tips

- Enable debug logging with `logging.basicConfig(level=logging.DEBUG)`
- Use `logging.debug()` statements to trace execution
- The IDA Pro Output window displays log messages
- Use IDA Pro's script interpreter for testing small changes

Sources: [idapal.py:22-25](), [aidapal_context/context.py:1-4](), [aidapal_helpers/context_juicer.py:1-8]()

## Example: Adding Custom Analysis Type

Here's an example of adding a new analysis type for analyzing structure members:

1. Create a new handler class in idapal.py:

```python
class StructureAnalysisHandler(ida_kernwin.action_handler_t):
    model = ''
    def __init__(self, model):
        self.model = model
        ida_kernwin.action_handler_t.__init__(self)
    
    def activate(self, ctx):
        cur_addr = idaapi.get_screen_ea()
        # Extract structure information
        # Send to LLM for analysis
        # Display results
        
    def update(self, ctx):
        return ida_kernwin.AST_ENABLE_ALWAYS
```

2. Register the action and add it to context menus following the pattern in [idapal.py:275-312]()

Sources: [idapal.py:206-271]()

## Best Practices

When extending aiDAPal, consider these best practices:

1. **Asynchronous Processing**: Use threading for time-consuming operations to keep the UI responsive
2. **Error Handling**: Implement proper error handling and logging
3. **Context Management**: Use the existing context system rather than creating custom solutions
4. **UI Consistency**: Follow the existing UI patterns for consistency
5. **IDA API Usage**: Use IDA's API functions rather than direct database manipulation

Sources: [idapal.py:112-130](), [idapal.py:52-64](), [idapal_qt_interface.py:152-284]()

## Plugin Loading and Unloading

aiDAPal registers with IDA Pro when loaded and cleans up when unloaded:

```mermaid
graph TD
    A["Plugin Loaded"] --> B["Register Models"]
    B --> C["Register Actions"]
    C --> D["Install UI Hooks"]
    
    E["Plugin Unloaded"] --> F["Unregister Actions"]
    F --> G["Unhook UI Hooks"]
```

Sources: [idapal.py:275-330](), [idapal.py:332-339]()

## Further Development

To further enhance aiDAPal, consider:

1. Supporting additional LLM backends beyond Ollama
2. Adding batch processing capabilities for multiple functions
3. Implementing custom prompt templates for specific analysis tasks
4. Creating persistent configuration options for user preferences
5. Adding support for collaborative analysis with shared context