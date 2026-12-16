# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/installer.py](dailalib/installer.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)
- [setup.cfg](setup.cfg)

</details>



This document guides users through the process of installing and configuring DAILA (Decompiler Artificial Intelligence Language Assistant) for various decompilers. It covers package installation, plugin setup for different decompilers, and initial configuration settings. For information about the overall system architecture, see [System Architecture](#3).

## Prerequisites

Before installing DAILA, ensure you have:

1. Python 3.10 or newer
2. One of the supported decompilers:
   - IDA Pro (version 8.4 or newer)
   - Ghidra (version 11.1 or newer)
   - Binary Ninja (version 2.4 or newer)
   - angr-management (version 9.0 or newer)
3. Internet connection for initial installation and model downloads

## Installation Methods

DAILA can be installed in several ways, depending on your needs and environment constraints.

### Standard Installation

DAILA offers two installation modes: light (without VarBERT) and full (with VarBERT).

#### Light Installation (Without VarBERT)

This is the basic installation that includes the DAILA library and plugin without the VarBERT model for variable renaming:

```bash
pip3 install dailalib && daila --install
```

This installs the following packages:
- dailalib (main package)
- litellm (for LLM API access)
- tiktoken (for token counting)
- Jinja2 (for templating)
- libbs (for decompiler abstraction)

#### Full Installation (With VarBERT)

If you want to use the local VarBERT models for variable renaming:

```bash
pip3 install 'dailalib[full]' && daila --install
```

This installs everything in the light installation plus:
- varbert (version 2.3.0 or newer)
- PySide6-Essentials (for GUI components)

The installer will also automatically download the VarBERT models during setup.

Sources: [setup.cfg:15-34](), [README.md:30-42](), [dailalib/installer.py:74-89]()

### Installation Process Flow

```mermaid
flowchart TD
    Start["Start Installation"] --> InstallChoice["Choose Installation Type"]
    InstallChoice -->|"Light (no VarBERT)"| LightInstall["pip install dailalib"]
    InstallChoice -->|"Full (with VarBERT)"| FullInstall["pip install 'dailalib[full]'"]
    
    LightInstall --> RunInstaller["Run 'daila --install'"]
    FullInstall --> RunInstaller
    
    RunInstaller --> DetectDecompilers["Detect Installed Decompilers"]
    
    DetectDecompilers --> InstallIDA["Install for IDA Pro"]
    DetectDecompilers --> InstallGhidra["Install for Ghidra"]
    DetectDecompilers --> InstallBinja["Install for Binary Ninja"]
    DetectDecompilers --> InstallAngr["Install for angr-management"]
    
    InstallIDA & InstallBinja & InstallAngr --> CopyPlugin["Copy daila_plugin.py to Decompiler Plugins Directory"]
    InstallGhidra --> CopyPlugin
    
    InstallAngr --> ConfigAngr["Create DAILA Directory and Copy plugin.toml"]
    
    CopyPlugin & ConfigAngr --> CheckVarBERT{"VarBERT Installed?"}
    
    CheckVarBERT -->|"Yes"| DownloadModels["Download VarBERT Models"]
    CheckVarBERT -->|"No"| FinishInstall["Finish Installation"]
    
    DownloadModels --> FinishInstall
```

Sources: [dailalib/installer.py:1-90](), [README.md:30-42]()

### Manual Installation

If the automatic installation fails, you can install DAILA manually:

1. Install the Python package: `pip3 install dailalib`
2. Copy the [daila_plugin.py]() file to your decompiler's plugin directory:
   - For IDA Pro: Copy to IDA plugins directory
   - For Binary Ninja: Copy to Binary Ninja plugins directory
   - For angr-management: Create a DAILA directory and copy both the plugin file and plugin.toml
   - For Ghidra: Copy to Ghidra scripts directory

Sources: [README.md:54-57](), [dailalib/daila_plugin.py:1-74]()

### Docker Container Installation

For installations on machines without internet access (like secure networks) or for a reproducible environment, DAILA provides a Docker container:

1. To build the container yourself:
   ```bash
   docker build . -t daila
   ```

2. Alternatively, pull the pre-built image (x86_64 Linux only):
   ```bash
   docker pull mahaloz/daila:latest
   ```

3. Run the container with X11 forwarding for GUI access:
   ```bash
   docker run -it --rm -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix mahaloz/daila:latest
   ```

The container includes DAILA and Ghidra. Once inside the container, you can launch Ghidra from `/tools/ghidra_10.4_PUBLIC/ghidraRun`.

Sources: [README.md:87-101]()

## Decompiler-Specific Setup

### IDA Pro, Binary Ninja, and angr-management

For these decompilers, the plugin is automatically loaded after installation. No further configuration is needed beyond the standard installation steps.

### Ghidra Setup

Ghidra requires additional steps due to its architecture:

1. Start Ghidra and open a binary
2. Go to `Windows > Script Manager` menu
3. Search for `daila` and enable the script

Additional Ghidra requirements:
- `python3` must be available in your system path (the plugin launches Python 3 from within Python 2)
- You may need to enable `$USER_HOME/ghidra_scripts` as a valid scripts path in Ghidra

To use DAILA in Ghidra:
1. Go to `Tools > DAILA > Start DAILA Backend` to launch the backend server
2. After the backend is running, you can use the context menu features

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Ghidra" as Ghidra
    participant "DAILA Plugin (Python 2)" as Plugin
    participant "DAILA Backend (Python 3)" as Backend
    participant "GhidraBridge" as Bridge
    
    User->>Ghidra: Launch Ghidra
    User->>Ghidra: Open binary
    User->>Ghidra: Start DAILA Backend
    Ghidra->>Plugin: Execute daila_plugin.py
    
    Plugin->>Bridge: Start GhidraBridgeServer
    Note over Bridge: Runs in background
    
    Plugin->>Backend: Launch Python 3 process with "daila -s ghidra"
    Note over Backend: Launches dailalib with Ghidra support
    
    Backend->>Bridge: Connect to GhidraBridgeServer
    Backend->>Ghidra: Add context menus via Bridge
    
    User->>Ghidra: Right-click in function
    Ghidra->>Bridge: Send request
    Bridge->>Backend: Forward request
    Backend->>Bridge: Send response
    Bridge->>Ghidra: Update display
```

Sources: [README.md:44-53](), [dailalib/daila_plugin.py:7-41]()

## Initial Configuration

After installation, you need to configure DAILA for your specific needs.

### LLM API Configuration

DAILA uses LiteLLM to connect to various language model providers. To use commercial LLMs like OpenAI's GPT models or Anthropic's Claude, you need to configure API keys:

1. Set API keys through the DAILA Settings interface in the decompiler
2. Alternatively, set environment variables like `OPENAI_API_KEY` before starting the decompiler

The first time you use DAILA, it will prompt you to configure your preferred LLM provider.

### Available LLM Providers

DAILA supports any LLM provider supported by LiteLLM, including:

| Provider | Models | API Key Environment Variable |
|----------|--------|------------------------------|
| OpenAI | GPT-3.5, GPT-4 | `OPENAI_API_KEY` |
| Anthropic | Claude | `ANTHROPIC_API_KEY` |
| Google | Gemini | `GOOGLE_API_KEY` |
| Meta | Llama 2 | varies by host |
| Custom | Any OpenAI-compatible endpoint | configurable in Settings |

Sources: [README.md:104-111]()

### VarBERT Model Configuration

If you've installed the full version with VarBERT support, the models are automatically downloaded during installation. The VarBERT models are used for variable renaming in decompilation.

You can verify VarBERT installation by checking for the VarBERT option in the context menu when right-clicking in a function.

Sources: [dailalib/installer.py:81-89]()

## Plugin Architecture

The following diagram shows how the DAILA plugin integrates with different decompilers:

```mermaid
flowchart TD
    subgraph "User Interface"
        ContextMenu["Context Menu Options"]
        Settings["Settings Dialog"]
        Chat["LLM Chat Interface"]
    end
    
    subgraph "DAILA Plugin"
        Plugin["daila_plugin.py"]
        CreatePlugin["create_plugin()"]
    end
    
    subgraph "DAILA Library"
        LibDAILA["dailalib"]
        LiteLLMAPI["LiteLLMAIAPI"]
        VarBERTAPI["VariableRenamingAPI"]
        LibBS["libbs.DecompilerInterface"]
    end
    
    subgraph "Decompilers"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
        BinNinja["Binary Ninja"]
        Angr["angr-management"]
    end
    
    subgraph "AI Models"
        LLMProviders["LLM Providers (OpenAI, Claude, etc.)"]
        VarBERTModel["VarBERT Model"]
    end
    
    Plugin -->|"Calls"| CreatePlugin
    CreatePlugin -->|"Initializes"| LibDAILA
    LibDAILA -->|"Uses"| LiteLLMAPI
    LibDAILA -->|"Uses (if available)"| VarBERTAPI
    LibDAILA -->|"Discovers"| LibBS
    
    IDA & BinNinja & Angr -->|"Loads"| Plugin
    Ghidra -->|"Loads via Python 2"| Plugin
    
    LibBS -->|"Abstracts"| IDA & Ghidra & BinNinja & Angr
    
    LiteLLMAPI -->|"API Calls"| LLMProviders
    VarBERTAPI -->|"Local Inference"| VarBERTModel
    
    Plugin -->|"Creates"| ContextMenu & Settings & Chat
```

Sources: [dailalib/daila_plugin.py:1-74](), [setup.cfg:1-34]()

## Verifying Installation

To verify that DAILA has been installed correctly:

1. Start your decompiler and open a binary
2. Right-click in a function
3. You should see DAILA options in the context menu
4. For Ghidra, first go to `Tools > DAILA > Start DAILA Backend`

If you don't see the context menu or encounter errors, check:
- Python version (should be 3.10+)
- Installation logs for errors
- For Ghidra, ensure Python 3 is in your PATH

## Troubleshooting

Common issues and solutions:

1. **No DAILA context menu**: Verify that the plugin was installed correctly. For Ghidra, ensure you've started the DAILA backend.

2. **API key errors**: Set your API key through the DAILA Settings interface or as an environment variable.

3. **VarBERT not available**: If you want VarBERT capabilities, reinstall using the full installation command: `pip install 'dailalib[full]' && daila --install`

4. **Ghidra bridge errors**: Ensure Python 3 is available in your system PATH and that you've enabled the scripts directory.

Sources: [README.md:44-53](), [dailalib/installer.py:74-80]()

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/ai_api.py](dailalib/api/ai_api.py)
- [dailalib/api/litellm/litellm_api.py](dailalib/api/litellm/litellm_api.py)

</details>



This page provides a technical overview of the main components that make up the DAILA (Decompiler Artificial Intelligence Language Assistant) system. It covers the core APIs, integration points, and initialization flow that enable DAILA's AI capabilities in decompiler environments.

For detailed information about specific components, see:
- [LiteLLM API](#4.1)
- [Prompt System](#4.2)
- [VarBERT Integration](#4.3)
- [Configuration System](#4.4)
- [LLM Chat UI](#4.5)

For information about how DAILA integrates with different decompilers, see [Decompiler Integration](#5).

## Component Architecture Overview

DAILA's architecture is organized around several key components that work together to provide AI assistance in decompilation tasks.

```mermaid
graph TD
    subgraph "DAILA Core Components"
        AIAPI["AIAPI\nBase Class"] --> LiteLLMAIAPI["LiteLLMAIAPI"]
        AIAPI --> VariableRenamingAPI["VariableRenamingAPI\n(Optional - VarBERT)"]
        
        LiteLLMAIAPI --> Prompts["Prompt System"]
        LiteLLMAIAPI --> Config["Configuration System"]
        LiteLLMAIAPI --> ModelAccess["LLM Access Layer"]
        
        VariableRenamingAPI --> VarBERTModel["VarBERT Model Access"]
        
        Prompts --> TaskPrompts["Task-Specific Prompts"]
        Config --> ConfigStorage["Config File Storage"]
        Config --> SettingsUI["Settings Dialog"]
        
        DecompInterface["DecompilerInterface"]
    end
    
    Plugin["create_plugin()"] --> LiteLLMAIAPI
    Plugin --> VariableRenamingAPI
    Plugin --> DecompInterface
    
    ModelAccess --> LLMEndpoints["LLM Endpoints\n(OpenAI, Claude, etc.)"]
```

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/litellm/litellm_api.py:21-31](), [dailalib/api/ai_api.py:8-33]()

## AIAPI Base Class

The `AIAPI` serves as the foundation for all AI components in DAILA. It provides common functionality for:
- Interfacing with decompilers
- Logging messages
- Function context management
- Callback handling

### Key Features

- **Decompiler Interface Management**: Handles initialization and discovery of decompiler interfaces
- **Logging**: Provides standardized logging methods (info, debug, warning, error)
- **Function Context Management**: Includes decorators to ensure API calls have the necessary function context
- **Callback System**: Supports asynchronous callbacks for query events

```mermaid
classDiagram
    class AIAPI {
        +DecompilerInterface _dec_interface
        +String _dec_name
        +Boolean _delay_init
        +List query_callbacks
        +init_decompiler_interface()
        +info(msg)
        +debug(msg)
        +warning(msg)
        +error(msg)
        +has_decompiler_gui
        +requires_function(decorator)
        +on_query(query_name, model, prompt_style, function, decompilation, response)
    }
    
    class LiteLLMAIAPI {
        +Dict prompts_by_name
        +String model
        +String prompt_style
        +String api_key
        +DAILAConfig config
        +load_or_create_config()
        +query_model(prompt, model, max_tokens)
        +estimate_token_amount(content, model)
        +ask_settings()
    }
    
    class VariableRenamingAPI {
        +query_model()
    }
    
    AIAPI <|-- LiteLLMAIAPI
    AIAPI <|-- VariableRenamingAPI
```

Sources: [dailalib/api/ai_api.py:8-126]()

## LiteLLM API Component

The `LiteLLMAIAPI` class is the primary AI interface for interacting with large language models. It extends the base `AIAPI` class and provides specialized functionality for working with various LLM providers.

### Key Features

- **Multiple Model Support**: Interfaces with OpenAI, Claude, Gemini, and custom endpoints
- **Configuration Management**: Loads, saves, and manages user configuration
- **Context Menu Integration**: Dynamically generates context menu entries for prompt types
- **Token Management**: Includes utilities to estimate and manage token usage
- **Cost Calculation**: Tracks and calculates API usage costs

### API Key Management

The `LiteLLMAIAPI` class intelligently manages API keys for different model providers:

| Model Type | Environment Variable |
|------------|---------------------|
| OpenAI     | OPENAI_API_KEY      |
| Claude     | ANTHROPIC_API_KEY   |
| Gemini     | GEMINI_API_KEY      |
| Perplexity | PERPLEXITY_API_KEY  |
| Vertex     | VERTEX_API_KEY      |

Sources: [dailalib/api/litellm/litellm_api.py:21-320]()

## VarBERT Integration

The VariableRenamingAPI component is an optional integration that provides specialized variable renaming capabilities using the VarBERT model. Unlike the generic LLM-based approaches, VarBERT is specifically trained for variable renaming in decompiled code.

### Initialization and Detection

DAILA automatically detects if the VarBERT package is installed and only enables this functionality if available. Users without VarBERT installed will receive a message suggesting they reinstall with the `full` option.

```python
# Detection logic in create_plugin
VARBERT_AVAILABLE = True
try:
    import varbert
except ImportError:
    VARBERT_AVAILABLE = False

# Only initialize if available
if VARBERT_AVAILABLE:
    from varbert.api import VariableRenamingAPI
    var_api = VariableRenamingAPI(delay_init=True)
    # Context menu actions for VarBERT are added here
```

Sources: [dailalib/__init__.py:38-55]()

## Plugin Initialization Flow

The `create_plugin` function serves as the entry point for initializing DAILA in a decompiler environment. It handles the initialization of all core components and their integration with the decompiler interface.

```mermaid
sequenceDiagram
    participant Decompiler as "Decompiler"
    participant Plugin as "create_plugin()"
    participant LiteLLM as "LiteLLMAIAPI"
    participant VarBERT as "VariableRenamingAPI"
    participant DecompInterface as "DecompilerInterface"
    
    Decompiler->>Plugin: Initialize DAILA plugin
    
    Plugin->>LiteLLM: Initialize with delay_init=True
    Plugin->>LiteLLM: load_or_create_config()
    Plugin->>Plugin: Create LLM context menu actions
    
    alt VarBERT Available
        Plugin->>VarBERT: Initialize with delay_init=True
        Plugin->>Plugin: Create VarBERT context menu actions
    end
    
    Plugin->>DecompInterface: discover(force_decompiler, plugin_name="DAILA")
    DecompInterface-->>Plugin: Return decompiler interface (deci)
    
    Plugin->>LiteLLM: init_decompiler_interface(deci)
    alt VarBERT Available
        Plugin->>VarBERT: init_decompiler_interface(deci)
    end
    
    Plugin-->>Decompiler: Return deci.gui_plugin
```

### Key Steps

1. **Initialize LiteLLMAIAPI**: Create the LLM API with delayed initialization
2. **Load Configuration**: Load existing configuration or create default
3. **Create Context Menus**: Set up context menu actions for LLM prompts and chat
4. **Check for VarBERT**: Optionally initialize VarBERT integration if available
5. **Discover Decompiler**: Determine the decompiler environment and create interface
6. **Connect Components**: Initialize APIs with the decompiler interface
7. **Return Plugin**: Return the GUI plugin for the decompiler

Sources: [dailalib/__init__.py:13-80]()

## Configuration System

The configuration system manages user preferences and API settings through the `DAILAConfig` class. Configuration is persisted between sessions in a config file.

### Managed Settings

- **Model Selection**: Which LLM to use for queries
- **API Keys**: Secure storage of API keys for different providers
- **Prompt Style**: Configure prompt format (few-shot, zero-shot, etc.)
- **Custom Endpoints**: Support for custom LLM API endpoints

### Configuration Dialog

The configuration dialog provides a graphical interface for users to modify settings. It's accessible through the context menu via the "Settings..." option.

Sources: [dailalib/api/litellm/litellm_api.py:283-320]()

## LLM Query System

The LLM query system handles communication with language models through a standardized interface.

### Query Flow

1. **Prompt Creation**: Format input as a prompt using templates
2. **Token Management**: Estimate and adjust for token limits
3. **API Request**: Send request to the appropriate model API
4. **Response Processing**: Process and return the model's response
5. **Cost Tracking**: Calculate and track API usage costs

### Dynamic Method Access

The `LiteLLMAIAPI` class uses dynamic attribute access to expose prompts as methods:

```python
def __getattribute__(self, item):
    # this is how we can access the prompt functions
    if item in object.__getattribute__(self, "prompts_by_name"):
        prompt_obj = self.prompts_by_name[item]
        prompt_obj.ai_api = self
        return prompt_obj.query_model
    else:
        return object.__getattribute__(self, item)
```

This allows prompt types to be accessed as direct methods of the API instance.

Sources: [dailalib/api/litellm/litellm_api.py:95-105](), [dailalib/api/litellm/litellm_api.py:174-215]()

## Component Interactions

The core components interact in several key ways to provide DAILA's functionality:

1. **Plugin → APIs**: The plugin initializes and connects the AI APIs
2. **APIs → DecompilerInterface**: APIs use the decompiler interface to access and modify code
3. **APIs → Config**: APIs load and apply user configuration
4. **LiteLLMAIAPI → Prompt System**: LLM API uses the prompt system to format queries
5. **UI → APIs**: UI actions trigger API calls for various tasks

These interactions enable the seamless integration of AI capabilities with the decompiler workflow.

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/ai_api.py:33-44]()

---

# Page: LiteLLM API

# LiteLLM API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/__init__.py](dailalib/api/litellm/__init__.py)
- [dailalib/api/litellm/litellm_api.py](dailalib/api/litellm/litellm_api.py)

</details>



The LiteLLM API component provides DAILA's core interface to Large Language Models (LLMs). It serves as a unified abstraction layer for accessing various commercial and self-hosted language models, handling configuration, token management, prompt formatting, and cost estimation.

For information about the prompt system that works with the LiteLLM API, see [Prompt System](#4.2).

## Core Components and Architecture

The LiteLLM API is primarily implemented through the `LiteLLMAIAPI` class, which extends the base `AIAPI` class. It provides a flexible interface for configuring and querying different language models through a consistent API.

```mermaid
classDiagram
    class "AIAPI" {
        <<abstract>>
        +init_decompiler_interface()
    }
    class "LiteLLMAIAPI" {
        -_api_key: str
        -model: str
        -prompt_style: str
        -fit_to_tokens: bool
        -chat_use_ctx: bool
        -custom_endpoint: str
        -custom_model: str
        -config: DAILAConfig
        +query_model()
        +estimate_token_amount()
        +content_fits_tokens()
        +fit_decompilation_to_token_max()
        +llm_cost()
        +ask_settings()
    }
    class "Prompts" {
        +name: str
        +description: str
        +query_model()
    }
    class "DAILAConfig" {
        +api_key: str
        +model: str
        +prompt_style: str
        +custom_endpoint: str
        +custom_model: str
        +save()
        +load()
    }
    
    AIAPI <|-- LiteLLMAIAPI
    LiteLLMAIAPI *-- "many" Prompts : prompts_by_name
    LiteLLMAIAPI --> DAILAConfig : manages
```

The LiteLLM API fits into the broader DAILA system as follows:

```mermaid
flowchart TD
    subgraph "DAILA Plugin"
        ContextMenus["Context Menus"]
        Settings["Settings Dialog"]
    end
    
    subgraph "LiteLLM API Integration"
        LiteLLMAIAPI["LiteLLMAIAPI class"]
        PromptSystem["Prompt System"]
        Config["Configuration Management"]
    end
    
    subgraph "LLM Providers"
        OpenAI["OpenAI (GPT-4, GPT-4o)"]
        Claude["Anthropic (Claude)"]
        Gemini["Google (Gemini)"]
        Perplexity["Perplexity (Sonar)"]
        CustomLLM["Custom LLM Endpoint"]
    end
    
    ContextMenus --> LiteLLMAIAPI
    Settings --> Config
    LiteLLMAIAPI --> PromptSystem
    LiteLLMAIAPI --> Config
    
    LiteLLMAIAPI --> OpenAI
    LiteLLMAIAPI --> Claude
    LiteLLMAIAPI --> Gemini
    LiteLLMAIAPI --> Perplexity
    LiteLLMAIAPI --> CustomLLM
```

Sources: [dailalib/api/litellm/litellm_api.py:21-41](). [dailalib/api/litellm/__init__.py:1-36]()

## Supported Models and Default Configuration

The LiteLLM API supports various language models with different token limits and pricing structures:

| Model | Token Limit | Prompt Price ($/M tokens) | Completion Price ($/M tokens) |
|-------|------------|--------------------------|------------------------------|
| gpt-4o | 8,000 | $2.50 | $10.00 |
| gpt-4o-mini | 16,000 | $0.15 | $0.60 |
| gpt-4-turbo | 128,000 | $10.00 | $30.00 |
| claude-3.5-sonnet | 200,000 | $3.00 | $15.00 |
| gemini-2.0-flash | 1,000,000 | $0.10 | $0.40 |
| sonar/sonar-pro | 127,072 | $0.15 | $0.60 |

The default model is `gpt-4o` as defined in the module constants.

Sources: [dailalib/api/litellm/__init__.py:1-36]()

## Initialization and Configuration

The `LiteLLMAIAPI` class is initialized with several parameters that control its behavior:

```python
def __init__(
    self,
    api_key: Optional[str] = None,
    model: str = DEFAULT_MODEL,
    prompt_style: str = "few-shot",
    prompts: Optional[list] = None,
    fit_to_tokens: bool = False,
    chat_use_ctx: bool = True,
    chat_event_callbacks: Optional[dict] = None,
    custom_endpoint: Optional[str] = None,
    custom_model: Optional[str] = None,
    use_config: bool = True,
    **kwargs
)
```

The initialization process:
1. Sets default values for API key, model, and other parameters
2. Loads existing configuration if `use_config` is True
3. Imports and registers available prompts
4. Updates global tracking variables for threading support

Configuration management is handled through the `DAILAConfig` class, with the `load_or_create_config()` method loading settings from a saved file or creating a new configuration.

Sources: [dailalib/api/litellm/litellm_api.py:24-71](), [dailalib/api/litellm/litellm_api.py:73-93]()

## API Key Management

The LiteLLM API provides intelligent API key management through property getters and setters:

```mermaid
flowchart TD
    Start["api_key property accessed"] --> CheckModel{"Is model set?"}
    CheckModel -- "No" --> ReturnNone["Return None"]
    CheckModel -- "Yes" --> ModelCheck{"Which model?"}
    
    ModelCheck -- "OpenAI models" --> ReturnOpenAI["Return OPENAI_API_KEY env var"]
    ModelCheck -- "Claude models" --> ReturnClaude["Return ANTHROPIC_API_KEY env var"]
    ModelCheck -- "Gemini models" --> ReturnGemini["Return GEMINI_API_KEY env var"]
    ModelCheck -- "Perplexity models" --> ReturnPerplexity["Return PERPLEXITY_API_KEY env var"]
    ModelCheck -- "Other models" --> ReturnNone
    
    SetAPI["api_key property set"] --> SaveAPI["Save value to _api_key"] 
    --> CheckModelSet{"Which model is active?"}
    
    CheckModelSet -- "OpenAI models" --> SetOpenAI["Set OPENAI_API_KEY env var"]
    CheckModelSet -- "Claude models" --> SetClaude["Set ANTHROPIC_API_KEY env var"]
    CheckModelSet -- "Gemini models" --> SetGemini["Set GEMINI_API_KEY env var"]
    CheckModelSet -- "Perplexity models" --> SetPerplexity["Set PERPLEXITY_API_KEY env var"]
    CheckModelSet -- "Other models" --> LogError["Log error message"]
```

The API ensures that the correct environment variable is set based on the selected model, providing seamless integration with different LLM providers.

Sources: [dailalib/api/litellm/litellm_api.py:107-140]()

## Querying Language Models

The `query_model` method is the core function for interacting with language models:

```python
def query_model(
    self,
    prompt: str,
    model: Optional[str] = None,
    max_tokens=None,
):
```

The method:
1. Checks if the API key is set or a custom endpoint is configured
2. Determines which model to use
3. Calls the LiteLLM completion API to get a response
4. Extracts the answer from the response
5. Calculates the cost of the query
6. Returns the answer and estimated cost

For custom endpoints, the cost is reported as 0 since pricing information isn't available.

Sources: [dailalib/api/litellm/litellm_api.py:174-215]()

## Token Management and Optimization

The LiteLLM API provides several utilities for token management:

1. **Token Estimation**: The `estimate_token_amount` static method calculates the number of tokens in a given text using the appropriate tokenizer.

2. **Token Limit Checking**: The `content_fits_tokens` method checks if content fits within the token limit for a specific model.

3. **Content Trimming**: The `fit_decompilation_to_token_max` method intelligently trims decompiled code to fit within token limits while preserving essential context.

```mermaid
flowchart TD
    Start["fit_decompilation_to_token_max()"] --> FitsCheck{"Content fits?"}
    FitsCheck -- "Yes" --> ReturnAsIs["Return content as is"]
    FitsCheck -- "No" --> Split["Split into lines"]
    Split --> Trim["Keep function prototype, 
    beginning and end, 
    replace middle with '// ...'"]
    Trim --> Recursive["Call recursively with trimmed content"]
    Recursive --> Return["Return optimized content"]
```

Sources: [dailalib/api/litellm/litellm_api.py:217-241]()

## Custom Endpoints and Model Selection

The LiteLLM API supports custom LLM endpoints through the `custom_endpoint` property, allowing integration with self-hosted models:

```python
@custom_endpoint.setter
def custom_endpoint(self, value):
    custom_endpoint = value.strip() if isinstance(value, str) else None
    if not custom_endpoint:
        self._custom_endpoint = None
        _l.info(f"Custom endpoint disabled, defaulting to online API")
        return
    if not (custom_endpoint.lower().startswith("http://") or custom_endpoint.lower().startswith("https://")):
        self._custom_endpoint = None
        _l.error("Invalid endpoint format")
        return
    self._custom_endpoint = custom_endpoint.strip()
    _l.info(f"Custom endpoint set to {self._custom_endpoint}")
```

When using a custom endpoint, the API properly formats the model name and handles the API key requirements differently:

1. For custom endpoints, a dummy API key is used
2. A longer timeout is configured (300 seconds versus 60 seconds for cloud endpoints)
3. The model name is properly formatted, especially for OpenAI-compatible endpoints

Sources: [dailalib/api/litellm/litellm_api.py:156-172](), [dailalib/api/litellm/litellm_api.py:174-196]()

## Cost Estimation

The `llm_cost` static method calculates the estimated cost of a query based on:

1. The model used
2. Number of prompt tokens
3. Number of completion tokens

The method uses predefined price information in the `LLM_COST` dictionary to calculate costs in USD.

Sources: [dailalib/api/litellm/litellm_api.py:244-253](), [dailalib/api/litellm/__init__.py:22-36]()

## Configuration UI Integration

The LiteLLM API provides a settings dialog through the `ask_settings` and `open_config_dialog` methods. This dialog allows users to:

1. Select a model
2. Configure API keys
3. Choose a prompt style
4. Set up custom endpoints
5. Specify a custom model

The dialog adapts to different decompilers, creating a new application window if necessary (particularly for Ghidra).

```mermaid
sequenceDiagram
    participant User as "User"
    participant DAILA as "DAILA Plugin"
    participant LiteLLM as "LiteLLMAIAPI"
    participant UI as "ConfigDialog"
    participant Config as "DAILAConfig"
    
    User->>DAILA: Open settings
    DAILA->>LiteLLM: ask_settings()
    LiteLLM->>LiteLLM: Check decompiler type
    LiteLLM->>UI: open_config_dialog()
    
    alt Ghidra
        UI->>UI: Create QApplication
    end
    
    UI->>UI: Show config dialog
    User->>UI: Update settings
    UI->>Config: Update configuration
    UI->>LiteLLM: Return new config
    
    LiteLLM->>LiteLLM: load_or_create_config(new_config)
    LiteLLM->>Config: save()
    LiteLLM->>DAILA: Display success message
```

Sources: [dailalib/api/litellm/litellm_api.py:284-320]()

## Dynamic Prompt Access

The `LiteLLMAIAPI` class uses Python's attribute system to provide dynamic access to prompts:

```python
def __dir__(self):
    return list(super().__dir__()) + list(self.prompts_by_name.keys())

def __getattribute__(self, item):
    # this is how we can access the prompt functions
    if item in object.__getattribute__(self, "prompts_by_name"):
        prompt_obj: "Prompt" = self.prompts_by_name[item]
        prompt_obj.ai_api = self
        return prompt_obj.query_model
    else:
        return object.__getattribute__(self, item)
```

This implementation allows prompt objects to be accessed as if they were methods of the `LiteLLMAIAPI` class, providing a clean API for prompt-based functionality.

Sources: [dailalib/api/litellm/litellm_api.py:95-105]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/config_dialog.py](dailalib/api/litellm/config_dialog.py)
- [dailalib/api/litellm/prompt_type.py](dailalib/api/litellm/prompt_type.py)
- [dailalib/api/litellm/prompts/__init__.py](dailalib/api/litellm/prompts/__init__.py)
- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)
- [dailalib/configuration.py](dailalib/configuration.py)

</details>



This page documents the Prompt System component of DAILA, which is responsible for formatting interactions with Large Language Models (LLMs) for various reverse engineering tasks. The Prompt System provides a framework for creating, managing, and utilizing different types of prompts to assist with tasks such as function renaming, variable renaming, summarization, vulnerability detection, and more.

For information about the LiteLLM API that interfaces with this prompt system, see [LiteLLM API](#4.1).

## Architecture Overview

The Prompt System is designed around a central `Prompt` class that serves as a bridge between decompiled code and LLM capabilities. It supports multiple prompting styles and predefined templates for common reverse engineering tasks.

### Prompt System Architecture

```mermaid
graph TD
    subgraph "Prompt System"
        Prompt["Prompt Class"]
        PromptTemplates["Template Storage"]
        PromptLoading["Template Loading"]
        PromptRendering["Template Rendering"]
        ResponseProcessing["Response Processing"]
        ResultCallbacks["Result Callbacks"]
    end

    subgraph "External Components"
        LiteLLMAPI["LiteLLM API"]
        DecompilerInterface["Decompiler Interface"]
        ConfigSystem["Configuration System"]
    end

    LiteLLMAPI --> Prompt
    Prompt --> PromptTemplates
    Prompt --> PromptLoading
    PromptLoading --> PromptRendering
    PromptRendering --> LiteLLMAPI
    LiteLLMAPI --> ResponseProcessing
    ResponseProcessing --> ResultCallbacks
    ResultCallbacks --> DecompilerInterface
    ConfigSystem -- "Selects prompt style" --> PromptLoading
    DecompilerInterface -- "Provides decompilation" --> Prompt
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-256](), [dailalib/api/litellm/prompts/__init__.py:1-84]()

## Core Components

### The Prompt Class

The `Prompt` class is the primary building block of the Prompt System. It encapsulates the logic for loading templates, rendering them with context-specific information, querying the LLM, and processing the response.

```mermaid
classDiagram
    class Prompt {
        +String name
        +String template_name
        +String desc
        +String last_rendered_template
        +bool json_response
        +String response_key
        +bool number_lines
        +function gui_result_callback
        +LiteLLMAIAPI ai_api
        +_load_template(prompt_style)
        +query_model(context, function, dec_text)
        +rename_function(result, function, ai_api)
        +rename_variables(result, function, ai_api)
        +comment_function(result, function, ai_api)
        +comment_vulnerability(result, function, ai_api)
        +comment_man_page(result, function, ai_api, context)
    }
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-165]()

### Prompt Types

The system defines several prompt types for common reverse engineering tasks. Each prompt type is associated with a template and a result callback that determines how the LLM's response is used to update the decompiler interface.

| Prompt Name | Template Name | Description | Result Callback |
|-------------|---------------|-------------|----------------|
| summarize | SUMMARIZE_FUNCTION | Summarizes a function | comment_function |
| identify_source | IDENTIFY_SOURCE | Identifies source of function | comment_function |
| rename_variables | RENAME_VARIABLES | Suggests variable names | rename_variables |
| rename_function | RENAME_FUNCTION | Suggests a function name | rename_function |
| find_vulnerabilities | FIND_VULN | Finds vulnerabilities | comment_vulnerability |
| man_page | MAN_PAGE | Summarizes library call | comment_man_page |

Sources: [dailalib/api/litellm/prompts/__init__.py:45-84]()

### Prompt Styles

The Prompt System supports three different prompting styles that influence how templates are structured:

| Style | Constant | Description |
|-------|----------|-------------|
| Zero-shot | `PromptType.ZERO_SHOT` | Direct prompting without examples |
| Few-shot | `PromptType.FEW_SHOT` | Prompting with examples (default) |
| Chain-of-thought | `PromptType.COT` | Multi-expert reasoning approach |

Sources: [dailalib/api/litellm/prompt_type.py:1-9]()

## Prompt Templates

Prompt templates are stored in separate files depending on their style, with `few_shot_prompts.py` containing templates for both zero-shot and few-shot styles, and `cot_prompts.py` containing templates for chain-of-thought style.

### Template Structure

Templates are stored as multi-line strings with Jinja2 template syntax. The general structure includes:

1. A task description
2. Optional example(s) that may be conditionally included based on the prompt style
3. Input context (decompiled code)
4. Output format guidelines

Example template excerpt for function renaming:

```
# Task
You are a decompiled C expert that renames functions. When given a function, you rename it according to the
meaning of the function or its use. You specify which function you are renaming by its name.

{% if few_shot %}
# Example
Here is an example. Given the following code:
...
{% endif %}

# Example
Given the following code:
```
{{ decompilation }}
```

You respond with:
```

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:1-380](), [dailalib/api/litellm/prompts/cot_prompts.py:1-541]()

## Template Processing Flow

The following diagram illustrates how a prompt is processed from template selection to result handling:

```mermaid
sequenceDiagram
    participant User as "User"
    participant LLMAPI as "LiteLLM API"
    participant Prompt as "Prompt Class"
    participant Template as "Template System"
    participant LLM as "LLM Provider"
    participant DI as "Decompiler Interface"
    
    User->>LLMAPI: Trigger action (e.g., rename function)
    LLMAPI->>Prompt: query_model(function, context)
    Prompt->>LLMAPI: Check model and prompt style
    
    alt No model or style set
        LLMAPI->>User: Ask for model/style
        User->>LLMAPI: Select model/style
    end
    
    Prompt->>Template: _load_template(prompt_style)
    Template-->>Prompt: Return Jinja2 template
    
    Prompt->>Prompt: Render template with decompilation
    Note over Prompt: Template.render(decompilation=...)
    
    Prompt->>LLM: Query model
    LLM-->>Prompt: Return response
    
    alt JSON response
        Prompt->>Prompt: Extract JSON data
    end
    
    Prompt->>LLMAPI: on_query callback
    
    alt GUI result callback exists
        Prompt->>DI: Apply result (rename/comment)
        DI-->>User: Updated decompiler view
    end
```

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165]()

## Response Processing

The Prompt System handles different types of responses from LLMs:

1. **JSON responses**: Processed and used for structured information like variable/function renames
2. **Text responses**: Used for comments and explanations

Special processing is applied depending on the task:

| Task | Processing | Function |
|------|------------|----------|
| Rename Function | Maps function name to new name | `rename_function` |
| Rename Variables | Maps variable names to new names | `rename_variables` |
| Summarize Function | Adds comment to function | `comment_function` |
| Find Vulnerabilities | Formats vulnerability information | `comment_vulnerability` |
| Man Page | Formats library call information | `comment_man_page` |

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255]()

## Configuration

The Prompt System's behavior can be configured through the DAILA Configuration dialog, which allows users to select their preferred prompt style.

```mermaid
graph TD
    subgraph "Configuration System"
        DAILAConfig["DAILAConfig"]
        ConfigDialog["DAILAConfigDialog"]
        PromptStyleSetting["prompt_style setting"]
    end
    
    subgraph "Prompt System"
        PromptType["PromptType"]
        PromptLoading["Template Loading"]
    end
    
    DAILAConfig -- "stores" --> PromptStyleSetting
    ConfigDialog -- "modifies" --> PromptStyleSetting
    PromptStyleSetting -- "determines" --> PromptLoading
    PromptType -- "defines available options" --> PromptStyleSetting
```

Sources: [dailalib/configuration.py:9-32](), [dailalib/api/litellm/config_dialog.py:23-160]()

## Integration with LiteLLM API

The Prompt System is tightly integrated with the LiteLLM API, which provides:

1. The actual communication with LLM providers
2. Configuration management for models and API keys
3. Token management and optimization

The LiteLLM API initializes a set of predefined prompts and passes itself as the `ai_api` parameter to each prompt, allowing the prompts to query LLMs and access the decompiler interface.

Sources: [dailalib/api/litellm/prompts/__init__.py:45-84](), [dailalib/api/litellm/prompts/prompt.py:58-78]()

## Use in Decompiler Context

The primary use of the Prompt System is to provide context-aware prompting for various reverse engineering tasks. When a user selects a function in the decompiler and requests an action (e.g., "Rename Function"), the system:

1. Extracts the decompiled code
2. Selects the appropriate prompt template
3. Renders the template with the decompiled code
4. Queries the LLM
5. Processes the response
6. Updates the decompiler interface accordingly

This process is handled by the `query_model` method of the `Prompt` class, which uses decorators like `@AIAPI.requires_function` to ensure the necessary context is available.

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165]()

## Extending the Prompt System

The Prompt System can be extended by:

1. Adding new prompt templates to the appropriate files
2. Creating new prompt types in `__init__.py`
3. Implementing new result callbacks for specific tasks

For more information on extending the Prompt System, see [Extending the Prompt System](#8.2).

---

# Page: VarBERT Integration

# VarBERT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)

</details>



## Purpose and Scope

This document details the integration of VarBERT within the DAILA system. VarBERT is a specialized machine learning model designed for suggesting meaningful variable names in decompiled code. Unlike the LLM-based approaches (covered in [LiteLLM API](#4.1)), VarBERT provides targeted variable renaming functionality using a dedicated neural network model that can run locally on a user's machine.

The document covers VarBERT's integration architecture, functionality, setup process, and usage within DAILA.

## Overview

VarBERT serves as a specialized component in DAILA's AI toolkit, focusing exclusively on variable renaming tasks. While DAILA's LLM-based components can perform multiple reverse engineering assistance tasks, VarBERT delivers focused, efficient variable name predictions that can significantly improve code readability without requiring network access or API keys.

```mermaid
graph TD
    User["User"] --> DecompilerGUI["Decompiler GUI"]
    DecompilerGUI --> VarBERTMenu["VarBERT Context Menu"]
    
    subgraph "VarBERT System"
        VarBERTMenu --> VarRenameAPI["VariableRenamingAPI"]
        VarRenameAPI --> VarBERTModel["VarBERT Neural Model"]
        VarBERTModel --> PredictionEngine["Name Prediction Engine"]
    end
    
    PredictionEngine --> DecompVars["Decompiled Variables"]
    DecompVars --> RenamedVars["Renamed Variables"]
```

Sources: [dailalib/__init__.py:38-55]()

## Integration Architecture

VarBERT is integrated into DAILA as an optional component that must be explicitly installed. The system will function without VarBERT, but with reduced capabilities. The integration follows a similar pattern to other DAILA components, with abstraction layers ensuring consistent interfaces across different decompilers.

```mermaid
graph TD
    subgraph "DAILA Plugin Initialization"
        CreatePlugin["create_plugin()"]
        CheckVarBERT["Check VarBERT Availability"]
        InitVarAPI["Initialize VariableRenamingAPI"]
        CreateMenus["Create Context Menus"]
        RegisterDeci["Register with DecompilerInterface"]
    end
    
    subgraph "Execution Flow"
        UserAction["User Selects VarBERT Action"]
        GetContext["Get Current Function"]
        ProcessVars["Process Variables"]
        PredictNames["Predict New Names"]
        ApplyNames["Apply New Names"]
    end
    
    CreatePlugin --> CheckVarBERT
    CheckVarBERT -- "Available" --> InitVarAPI
    CheckVarBERT -- "Not Available" --> LogMessage["Log Installation Message"]
    InitVarAPI --> CreateMenus
    CreateMenus --> RegisterDeci
    
    UserAction --> GetContext
    GetContext --> ProcessVars
    ProcessVars --> PredictNames
    PredictNames --> ApplyNames
```

Sources: [dailalib/__init__.py:38-55](), [dailalib/__init__.py:71-78]()

### Component Structure

The VarBERT integration consists of several key components:

1. **Availability Check**: DAILA checks if the `varbert` package is installed before attempting to use it.
2. **VariableRenamingAPI**: The main interface for interacting with the VarBERT model.
3. **Context Menu Actions**: Two distinct actions for variable renaming are added to the decompiler GUI.
4. **Decompiler Interface Connection**: VarBERT is connected to the decompiler interface to access and modify variables.

Sources: [dailalib/__init__.py:38-78]()

## Installation and Setup

VarBERT is not included in the basic DAILA installation. Users must explicitly install the full version of DAILA to gain access to VarBERT functionality:

```
pip install dailalib[full]
```

When VarBERT is not available, DAILA will log a message informing users about the optional installation:

```
VarBERT not installed, reinstall with `pip install dailalib[full]` to enable local models.
```

No additional configuration is needed after installation. VarBERT will be automatically detected and integrated into the DAILA interface on restart.

Sources: [dailalib/__init__.py:71-72]()

## Functionality

VarBERT provides two distinct modes for variable renaming:

1. **Source-like Variable Renaming**: Suggests new names only for variables that are likely to have meaningful names in source code. This focuses on variables that represent important program concepts while ignoring temporary or compiler-generated variables.

2. **All Variables Renaming**: Suggests new names for all variables in the decompiled function, including those that might be temporaries or have limited scope.

Both modes analyze the context and usage patterns of variables to suggest appropriate names that reflect their purpose in the code.

```mermaid
graph TD
    DecompiledFunc["Decompiled Function"] --> VarExtraction["Variable Extraction"]
    VarExtraction --> FilteringDecision["Filtering Decision"]
    
    FilteringDecision -- "Source-like Only Mode" --> SourceLikeFilter["Filter Out Temporaries"]
    FilteringDecision -- "All Variables Mode" --> NoFilter["No Filtering"]
    
    SourceLikeFilter --> VarBERTModel["VarBERT Neural Model"]
    NoFilter --> VarBERTModel
    
    VarBERTModel --> PredictedNames["Predicted Variable Names"]
    PredictedNames --> RenameOperation["Rename in Decompiler"]
```

Sources: [dailalib/__init__.py:51-55]()

### Implementation Details

The implementation of VarBERT integration uses a callback mechanism to handle different renaming modes:

1. A callback factory function `make_callback` creates specialized callbacks for each renaming mode.
2. The parameter `predict_for_all_variables` controls whether all variables or only source-like variables are processed.
3. The actual renaming is performed by the `query_model` method of the `VariableRenamingAPI` class.

This design allows both renaming modes to use the same underlying model while providing different user-facing behaviors.

Sources: [dailalib/__init__.py:51-55]()

## User Interface Integration

VarBERT's functionality is exposed through the decompiler's context menu system. Two menu items are added under the "DAILA/VarBERT" submenu:

| Menu Item | Description | Functionality |
|-----------|-------------|---------------|
| Suggest new variable names (source-like only) | Focuses on renaming variables that likely represent meaningful program concepts | Only renames variables that appear to be important in the original source code |
| Suggest new variable names (for all variables) | Attempts to rename all variables in the current scope | Renames all variables, including temporaries |

When activated, these menu items trigger the variable renaming process on the currently selected function in the decompiler.

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "Decompiler Context Menu"
    participant VarBERTAPI as "VariableRenamingAPI"
    participant VarBERTModel as "VarBERT Model"
    participant Decompiler
    
    User->>ContextMenu: Right-click in function view
    User->>ContextMenu: Select "DAILA/VarBERT/..." option
    ContextMenu->>VarBERTAPI: Invoke query_model()
    VarBERTAPI->>Decompiler: Get current function
    Decompiler-->>VarBERTAPI: Return function data
    VarBERTAPI->>VarBERTAPI: Extract variables
    
    alt Source-like only mode
        VarBERTAPI->>VarBERTAPI: Filter for source-like variables
    end
    
    VarBERTAPI->>VarBERTModel: Request name predictions
    VarBERTModel-->>VarBERTAPI: Return predicted names
    VarBERTAPI->>Decompiler: Apply new variable names
    Decompiler-->>User: Show updated function
```

Sources: [dailalib/__init__.py:51-55]()

## Integration with Decompiler Interface

Like other DAILA components, VarBERT integrates with different decompilers through the `DecompilerInterface` abstraction layer. This allows it to work consistently across IDA Pro, Ghidra, Binary Ninja, and angr-management without requiring decompiler-specific code.

The integration is initialized conditionally, only if VarBERT is available:

```mermaid
graph LR
    subgraph "DAILA Plugin Initialization"
        CheckVarBERT["Check VarBERT Availability"]
        CreateVarAPI["Create VariableRenamingAPI"]
        InitDeci["Initialize Decompiler Interface"]
    end
    
    CheckVarBERT -- "Available" --> CreateVarAPI
    CreateVarAPI --> InitDeci
    CheckVarBERT -- "Not Available" --> Skip["Skip VarBERT Initialization"]
```

Sources: [dailalib/__init__.py:38-49](), [dailalib/__init__.py:77-78]()

## Relationship to Other DAILA Components

VarBERT operates as a complementary component to DAILA's LLM-based features. While both can assist with variable renaming, they approach the problem differently:

1. **LLMs** (via LiteLLMAIAPI):
   - Use general natural language understanding 
   - Require network access and API keys
   - Can explain reasoning and handle complex contexts
   - Can perform many different tasks beyond renaming

2. **VarBERT**:
   - Uses a specialized neural model for variable naming
   - Runs locally without network requirements
   - Focuses exclusively on variable naming
   - Optimized for speed and efficiency in this specific task

This makes VarBERT particularly valuable for:
- Users without reliable network access
- Situations requiring quick variable renaming without context-switching
- Privacy-sensitive reverse engineering tasks
- Batch processing of many functions

Sources: [dailalib/__init__.py:16-78]()

## Summary

VarBERT integration provides DAILA with specialized, local variable renaming capabilities that complement its LLM-based features. The integration is designed to be optional but seamless when available, providing users with additional tools for improving decompiled code readability without requiring network access or API keys.

The two distinct renaming modes (source-like only and all variables) give users flexibility in how they approach variable renaming, allowing them to focus either on the most important variables or on comprehensive renaming of all variables in a function.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/config_dialog.py](dailalib/api/litellm/config_dialog.py)
- [dailalib/api/litellm/litellm_api.py](dailalib/api/litellm/litellm_api.py)
- [dailalib/api/litellm/prompt_type.py](dailalib/api/litellm/prompt_type.py)
- [dailalib/configuration.py](dailalib/configuration.py)

</details>



The Configuration System in DAILA manages user preferences and API settings for LLM (Large Language Model) interactions. This document explains how configuration data is stored, loaded, and modified across the DAILA system, including its integration with the LiteLLM API and user interface components.

## Overview

The Configuration System provides a centralized way to manage settings that affect how DAILA interacts with AI models. It handles storing configuration persistently, presenting a UI for users to modify settings, and making those settings available throughout the system.

## Core Components

The Configuration System consists of three primary components:

1. **Configuration Class**: A data structure that holds and persists configuration values
2. **Configuration Dialog**: A UI component that allows users to view and edit settings
3. **Configuration Integration**: Code that applies configuration values throughout the system

### Configuration Class

The `DAILAConfig` class is the central data structure for configuration management:

```mermaid
classDiagram
    class DAILAConfig {
        +save_location: Path
        +model: str
        +api_key: str
        +prompt_style: str
        +custom_endpoint: str
        +custom_model: str
        +__init__(save_location)
    }
    BSConfig <|-- DAILAConfig
```

This class is responsible for:
- Storing configuration values in memory
- Persisting configuration to disk in TOML format
- Loading configuration from disk
- Providing default values for new installations

Sources: [dailalib/configuration.py:9-32]()

### Configurable Settings

The Configuration System manages the following settings:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| `model` | LLM model selection | "gpt-4o" |
| `api_key` | API key for selected model | "THISISAFAKEAPIKEY" |
| `prompt_style` | Prompt formatting style | "few-shot" |
| `custom_endpoint` | Optional custom API endpoint URL | "" |
| `custom_model` | Optional custom model name | "" |

The `prompt_style` can be one of three values defined in `PromptType`: "zero-shot", "few-shot", or "chain-of-thought".

Sources: [dailalib/configuration.py:26-31](), [dailalib/api/litellm/prompt_type.py:2-9]()

## Configuration Flow

The following diagram illustrates how configuration data flows through the DAILA system:

```mermaid
graph TD
    User["User"] --> |"Opens settings"| ConfigDialog["DAILAConfigDialog"]
    ConfigDialog --> |"Modifies"| ConfigObj["DAILAConfig object"]
    ConfigObj --> |"Saves to"| ConfigFile["TOML file in user_config_dir"]
    ConfigFile --> |"Loads from"| ConfigObj
    ConfigObj --> |"Updates"| LiteLLMAPI["LiteLLMAIAPI properties"]
    LiteLLMAPI --> |"Uses in"| AIInteractions["LLM interactions"]
    
    subgraph "Configuration Application"
        LiteLLMAPI --> |"Sets"| ModelSelection["active_model"]
        LiteLLMAPI --> |"Sets"| PromptStyle["active_prompt_style"]
        LiteLLMAPI --> |"Sets"| CustomEndpoint["active_custom_endpoint"]
        LiteLLMAPI --> |"Sets environment var"| APIKeys["Model-specific API keys"]
    end
```

Sources: [dailalib/api/litellm/litellm_api.py:73-93](), [dailalib/api/litellm/litellm_api.py:107-172]()

## Configuration Loading and Initialization

When the `LiteLLMAIAPI` is initialized, it creates a `DAILAConfig` instance and attempts to load existing configuration:

```mermaid
sequenceDiagram
    participant LLMAPI as LiteLLMAIAPI
    participant Config as DAILAConfig
    participant FS as File System
    
    LLMAPI->>Config: new DAILAConfig()
    Note over LLMAPI,Config: Created with default values
    
    alt use_config is True
        LLMAPI->>LLMAPI: load_or_create_config()
        LLMAPI->>Config: config.load()
        Config->>FS: Check if file exists at save_location
        
        alt Configuration file exists
            FS-->>Config: Load TOML data
            Config-->>LLMAPI: Return loaded data
            LLMAPI->>LLMAPI: Update properties from config
            LLMAPI->>LLMAPI: Update global state variables
        else No configuration file
            Config-->>LLMAPI: Return false
            Note over LLMAPI: Continues with defaults
        end
    end
```

Global state variables (`active_model`, `active_prompt_style`, `active_custom_endpoint`) are used to maintain configuration state across different threads and components.

Sources: [dailalib/api/litellm/litellm_api.py:36-71](), [dailalib/api/litellm/litellm_api.py:73-93]()

## Configuration UI

The user interface for modifying configuration is provided by the `DAILAConfigDialog` class:

```mermaid
classDiagram
    class DAILAConfigDialog {
        -DAILAConfig config
        -QComboBox _llm_model_edit
        -QLineEdit _api_key_edit
        -QComboBox _prompt_style_edit
        -QLineEdit _custom_endpoint_edit
        -QLineEdit _custom_model_edit
        +__init__(config, parent)
        +_init_middle_widgets()
        +_init_close_btn_widgets()
        +_on_ok_clicked()
        +_on_cancel_clicked()
        +parse_api_key(api_key_or_path)
        +config_dialog_exec()
    }
```

The dialog is triggered by calling the `ask_settings()` method on a `LiteLLMAIAPI` instance, which displays a modal dialog allowing users to modify settings.

Sources: [dailalib/api/litellm/config_dialog.py:23-160](), [dailalib/api/litellm/litellm_api.py:284-300]()

### Configuration Dialog Flow

When a user modifies configuration through the UI:

```mermaid
sequenceDiagram
    participant User
    participant API as LiteLLMAIAPI
    participant Dialog as DAILAConfigDialog
    participant Config as DAILAConfig
    
    User->>API: ask_settings()
    API->>API: open_config_dialog()
    API->>Dialog: new DAILAConfigDialog(config)
    Dialog->>User: Display dialog with current settings
    User->>Dialog: Modify settings
    User->>Dialog: Click "OK"
    Dialog->>Dialog: _on_ok_clicked()
    Dialog->>Config: Update configuration properties
    Dialog-->>API: Return modified config
    API->>API: load_or_create_config(new_config)
    API->>Config: config.save()
    Config-->>User: Display success message
```

The dialog contains fields for all configurable settings and handles validation of inputs, such as parsing API keys from files when a file path is provided.

Sources: [dailalib/api/litellm/config_dialog.py:133-160](), [dailalib/api/litellm/litellm_api.py:284-300]()

## Configuration Application

Once configuration is loaded, it affects the system in several ways:

1. **API Key Management**: The system sets appropriate environment variables based on the selected model
2. **Model Selection**: The configured model determines which AI provider is used for queries
3. **Prompt Style**: Affects how prompts are formatted before being sent to the LLM
4. **Custom Endpoint**: Allows routing requests to self-hosted or alternative LLM providers
5. **Custom Model**: Allows specifying a model name when using custom endpoints

### API Key Management

The `api_key` property in `LiteLLMAIAPI` includes special handling to set the appropriate environment variable based on the selected model:

```mermaid
graph TD
    ModelCheck["model check"] --> |"OpenAI models"| OpenAIKey["Set OPENAI_API_KEY"]
    ModelCheck --> |"Claude models"| AnthropicKey["Set ANTHROPIC_API_KEY"]
    ModelCheck --> |"Gemini models"| GeminiKey["Set GEMINI_API_KEY"]
    ModelCheck --> |"Perplexity models"| PerplexityKey["Set PERPLEXITY_API_KEY"]
    ModelCheck --> |"Vertex models"| VertexKey["Set VERTEX_API_KEY"]
```

This ensures that the correct API key is used regardless of which model the user has selected.

Sources: [dailalib/api/litellm/litellm_api.py:107-140]()

## Integration with LLM Querying

The configuration directly affects how model queries are performed:

```mermaid
graph TD
    QueryModel["query_model()"] --> CheckEndpoint["Check for custom_endpoint"]
    
    CheckEndpoint --> |"Has custom endpoint"| UseCustom["Use custom_model and endpoint"]
    CheckEndpoint --> |"No custom endpoint"| UseStandard["Use standard model API"]
    
    UseCustom --> CallLiteLLM["Call litellm completion"]
    UseStandard --> CallLiteLLM
    
    CallLiteLLM --> GetResponse["Process response"]
```

When querying a model, the system checks if a custom endpoint is configured and selects the appropriate model and endpoint based on the configuration.

Sources: [dailalib/api/litellm/litellm_api.py:174-215]()

## Summary

The Configuration System provides a flexible way to manage user preferences and API settings throughout DAILA. It uses a combination of persistent storage, UI components, and runtime property management to ensure configuration is consistently applied. The system supports a variety of LLM providers through model-specific API key handling and allows advanced users to configure custom endpoints for self-hosted models.

Sources: [dailalib/configuration.py:9-32](), [dailalib/api/litellm/litellm_api.py:21-320](), [dailalib/api/litellm/config_dialog.py:23-160]()

---

# Page: LLM Chat UI

# LLM Chat UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/llm_chat/__init__.py](dailalib/llm_chat/__init__.py)
- [dailalib/llm_chat/binja.py](dailalib/llm_chat/binja.py)
- [dailalib/llm_chat/ida.py](dailalib/llm_chat/ida.py)
- [dailalib/llm_chat/llm_chat_ui.py](dailalib/llm_chat/llm_chat_ui.py)

</details>



The LLM Chat UI provides an interactive interface for communicating with Large Language Models (LLMs) directly within the decompiler environment. This component allows reverse engineers to ask questions about the currently analyzed code and receive AI-powered assistance without leaving their decompilation workflow.

For information about the underlying LLM API implementation, see [LiteLLM API](#4.1).

## Overview

The LLM Chat UI implements a chat-style interface similar to modern messaging applications, providing a familiar experience for users communicating with AI assistants. It integrates seamlessly with supported decompilers, appearing as a dockable panel within the decompiler GUI.

```mermaid
flowchart TD
    subgraph "User Interface"
        UI["LLMChatClient"] --> ChatArea["Chat Message Area"]
        UI --> InputArea["Input Text Area"]
        UI --> SendButton["Send Button"]
    end
    
    subgraph "Background Processing"
        Thread["LLMThread"] --> LiteLLM["litellm Library"]
        LiteLLM --> Models["LLM Service\n(OpenAI/Claude/etc)"]
    end
    
    subgraph "Decompiler Integration"
        Factory["get_llm_chat_creator()"] --> IdaIntegration["IDA Integration"]
        Factory -.-> BinjaIntegration["Binary Ninja Integration\n(Currently Disabled)"]
    end
    
    UI -- "Creates" --> Thread
    Thread -- "Signals response" --> UI
    IdaIntegration -- "Creates" --> UI
    BinjaIntegration -- "Creates" --> UI
```

Sources: [dailalib/llm_chat/llm_chat_ui.py](). [dailalib/llm_chat/__init__.py](). [dailalib/llm_chat/ida.py](). [dailalib/llm_chat/binja.py]().

## Core Components

The LLM Chat UI consists of several key components working together:

### LLMChatClient

The `LLMChatClient` class forms the core of the chat UI, implementing the visual chat interface and handling user interactions.

```mermaid
classDiagram
    class LLMChatClient {
        -ai_api: LiteLLMAIAPI
        -model: str
        -custom_endpoint: str
        -context: Context
        -chat_history: list
        -thread: LLMThread
        +add_message(text, is_user)
        +send_message(add_text, role)
        +receive_message(assistant_message)
        +closeEvent(event)
    }
    
    class LLMThread {
        -chat_history: list
        -model_name: str
        -custom_endpoint: str
        -api_key: str
        +run()
        +response_received: pyqtSignal
    }
    
    LLMChatClient --> LLMThread: creates
```

Sources: [dailalib/llm_chat/llm_chat_ui.py:27-184]().

Key features of `LLMChatClient`:

- Creates a Qt-based UI with chat message display area and input controls
- Manages chat history and conversation context
- Supports automatic inclusion of currently analyzed function's decompiled code as context
- Handles threading to prevent UI blocking during LLM requests
- Provides styled message bubbles to distinguish between user and assistant messages

The `LLMThread` class handles asynchronous communication with the LLM service using the `litellm` library, which supports multiple LLM providers.

Sources: [dailalib/llm_chat/llm_chat_ui.py:187-216]().

## Decompiler Integration

The LLM Chat UI integrates with supported decompilers through adapter classes. Currently, IDA Pro is fully supported, with partial support for Binary Ninja (currently disabled).

```mermaid
flowchart TD
    subgraph "Integration Factory"
        Factory["get_llm_chat_creator()"]
    end
    
    subgraph "IDA Integration"
        IdaWrapper["LLMChatWrapper"] --> IdaAddFunc["add_llm_chat_to_ui()"]
    end
    
    subgraph "Binary Ninja Integration"
        BinjaDockWidget["LLMChatClientDockWidget"] --> BinjaAddFunc["add_llm_chat_to_ui()"]
    end
    
    Factory -- "Creates IDA integration" --> IdaAddFunc
    Factory -- "Creates Binja integration\n(Currently disabled)" --> BinjaAddFunc
    
    IdaAddFunc -- "Docks in" --> IdaUI["IDA UI\n(Pseudocode-A or IDA View-A)"]
    BinjaAddFunc -- "Docks in" --> BinjaUI["Binary Ninja UI\n(Right Dock Area)"]
```

Sources: [dailalib/llm_chat/__init__.py:11-25](). [dailalib/llm_chat/ida.py:19-61](). [dailalib/llm_chat/binja.py:159-181]().

### IDA Integration

For IDA Pro, the `LLMChatWrapper` class creates a dockable widget that hosts the `LLMChatClient`. This widget is positioned to the right of the pseudocode or assembly view, making it easily accessible during analysis.

Sources: [dailalib/llm_chat/ida.py:19-61]().

### Binary Ninja Integration

Binary Ninja integration uses the `LLMChatClientDockWidget` class, which extends Binary Ninja's dock widget system to host the chat interface. However, this integration is currently disabled due to an issue (#85 in the GitHub repository).

Sources: [dailalib/llm_chat/binja.py:159-181](). [dailalib/llm_chat/__init__.py:17-19]().

## User Interface Features

The LLM Chat UI provides a user-friendly interface with the following elements:

1. **Chat Message Area**: A scrollable area displaying the conversation history
2. **Input Text Area**: A text box for typing messages to the LLM
3. **Send Button**: Submits the current message to the LLM

Messages are displayed in a chat bubble style, with user messages aligned to the right and assistant responses to the left, making conversations easy to follow.

### Message Styling

```mermaid
flowchart TB
    subgraph "Message Display"
        direction LR
        subgraph "User Message"
            direction TB
            UserBubble["Message Bubble\nRight-aligned\nBackground: #DCF8C6"]
        end
        
        subgraph "Assistant Message"
            direction TB
            AssistantBubble["Message Bubble\nLeft-aligned\nBackground: #FFFFFF"]
        end
    end
```

Sources: [dailalib/llm_chat/llm_chat_ui.py:96-131]().

## Context-Aware Conversations

One of the key features of the LLM Chat UI is its ability to incorporate the current decompilation context into the conversation automatically.

```mermaid
sequenceDiagram
    participant User
    participant ChatUI as "LLMChatClient"
    participant Decompiler
    participant LLM as "LLM Service"
    
    User->>ChatUI: Open LLM Chat
    activate ChatUI
    
    alt Context is enabled
        ChatUI->>Decompiler: Get current function
        Decompiler-->>ChatUI: Return decompiled function
        ChatUI->>ChatUI: Format function with line numbers
        ChatUI->>ChatUI: Prepare context prompt
        ChatUI->>LLM: Send system prompt with function code
        LLM-->>ChatUI: Return greeting with function name
    else Context is disabled
        ChatUI->>LLM: Send generic greeting prompt
        LLM-->>ChatUI: Return generic greeting
    end
    
    User->>ChatUI: Send question about code
    ChatUI->>LLM: Forward question with conversation history
    LLM-->>ChatUI: Return answer
    ChatUI-->>User: Display answer
    
    deactivate ChatUI
```

Sources: [dailalib/llm_chat/llm_chat_ui.py:77-94](). [dailalib/llm_chat/llm_chat_ui.py:15-24]().

When the chat UI is initialized with context enabled, it:

1. Retrieves the currently active function from the decompiler
2. Formats the decompiled code with line numbers
3. Inserts the code into a system prompt template
4. Sends this prompt to the LLM before any user interaction
5. The LLM responds with a greeting that acknowledges the function being analyzed

This context awareness helps the LLM provide more relevant answers about the specific code being analyzed.

## LLM Communication

The LLM Chat UI communicates with LLM services through the `litellm` library, which supports multiple LLM providers including OpenAI, Claude, Llama2, Gemini, and custom endpoints.

```mermaid
sequenceDiagram
    participant UI as "LLMChatClient"
    participant Thread as "LLMThread"
    participant LiteLLM as "litellm Library"
    participant LLMService as "LLM Service"
    
    UI->>Thread: Create thread with chat history
    activate Thread
    Thread->>LiteLLM: completion() with model, messages
    activate LiteLLM
    LiteLLM->>LLMService: API request
    LLMService-->>LiteLLM: API response
    LiteLLM-->>Thread: Return response
    deactivate LiteLLM
    Thread->>UI: Signal response_received
    deactivate Thread
    UI->>UI: Display response
```

Sources: [dailalib/llm_chat/llm_chat_ui.py:133-184](). [dailalib/llm_chat/llm_chat_ui.py:187-216]().

Key aspects of LLM communication:

1. **Asynchronous Processing**: LLM requests are processed in a separate thread to prevent UI freezing
2. **Signal-Slot Mechanism**: PyQt's signal-slot mechanism is used to safely update the UI when responses are received
3. **Error Handling**: Errors from the LLM service are caught and displayed to the user
4. **Custom Endpoints**: Support for both standard LLM providers and custom endpoints via configuration
5. **Timeouts**: Different timeout values for standard vs. custom endpoints to accommodate varying response times

## Event Callbacks

The LLM Chat UI supports event callbacks to notify the AI API of chat events, enabling integration with other components or custom logging:

```python
# Example of how send and receive callbacks are triggered
if self.ai_api:
    send_callback = self.ai_api.chat_event_callbacks.get("send", None)
    if send_callback:
        send_callback(user_text, model=self.model)
```

Sources: [dailalib/llm_chat/llm_chat_ui.py:139-142](). [dailalib/llm_chat/llm_chat_ui.py:168-171]().

Two callback types are available:
- `send`: Triggered when a user sends a message
- `receive`: Triggered when an LLM response is received

## Usage

The LLM Chat UI is typically accessed via a context menu item in the decompiler interface. When selected, it opens a dockable panel containing the chat interface. The panel is positioned to the right of the main decompiler view.

The factory function `get_llm_chat_creator()` returns a function that creates the appropriate chat UI component for the current decompiler. This function handle is then associated with menu items or other UI elements that can trigger the chat interface.

Sources: [dailalib/llm_chat/__init__.py:11-25]().

## Technical Details

| Component | Technology | Purpose |
|-----------|------------|---------|
| UI Framework | PyQt5 | Provides the UI widgets and event handling |
| LLM Integration | litellm | Abstracts communication with different LLM providers |
| Threading | QThread | Ensures responsive UI during LLM requests |
| Styling | QSS (Qt Style Sheets) | Formats message bubbles and UI elements |
| Decompiler Integration | Adapter pattern | Adapts the UI to different decompilers |

The LLM Chat UI is designed to be decompiler-agnostic, with adapter classes handling the specifics of each decompiler's UI system. Currently, IDA Pro is the primary supported decompiler, with partial support for Binary Ninja.

---

# Page: Decompiler Integration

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

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/llm_chat/__init__.py](dailalib/llm_chat/__init__.py)
- [dailalib/llm_chat/binja.py](dailalib/llm_chat/binja.py)
- [dailalib/llm_chat/ida.py](dailalib/llm_chat/ida.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



This page documents how DAILA integrates with IDA Pro, providing detailed information about the architecture, initialization process, and user interface components. For information about other decompiler integrations, see [Ghidra Integration](#5.2), [Binary Ninja Integration](#5.3), and [angr-management Integration](#5.4).

## Plugin Architecture

DAILA integrates with IDA Pro through a plugin system that leverages IDA's native plugin API. The integration establishes connections between DAILA's AI capabilities and IDA's user interface and decompilation framework.

```mermaid
graph TD
    ida["IDA Pro"] --> plugin_entry["PLUGIN_ENTRY()"]
    plugin_entry --> create_plugin["create_plugin()"]
    create_plugin --> ai_api["AIAPI"]
    create_plugin --> dec_interface["DecompilerInterface"]
    dec_interface --> ida_adapter["IDA Pro Adapter"]
    ai_api --> ui["UI Components"]
    ui --> menus["Context Menus"]
    ui --> chat["LLM Chat UI"]
```

Sources: [dailalib/daila_plugin.py:69-73]()

## Plugin Initialization

When IDA Pro loads the DAILA plugin, it follows this initialization sequence:

1. IDA Pro calls the `PLUGIN_ENTRY` function defined in `daila_plugin.py`
2. `PLUGIN_ENTRY` calls `create_plugin` from the dailalib library
3. `create_plugin` initializes the AI APIs and discovers the decompiler interface
4. The plugin creates context menus and other UI components specific to IDA Pro

```mermaid
sequenceDiagram
    participant ida as "IDA Pro"
    participant plugin_entry as "PLUGIN_ENTRY()"
    participant create_plugin as "create_plugin()"
    participant dec_interface as "DecompilerInterface"
    participant ai_api as "AIAPI"
    
    ida->>plugin_entry: Load plugin
    plugin_entry->>create_plugin: Call
    create_plugin->>dec_interface: discover()
    dec_interface-->>create_plugin: Return IDA interface
    create_plugin->>ai_api: Initialize with IDA interface
    ai_api->>ai_api: Create UI components
    create_plugin-->>ida: Return plugin
```

Sources: [dailalib/daila_plugin.py:9-11](), [dailalib/daila_plugin.py:69-73]()

## Decompiler Detection

DAILA identifies when it's running within IDA Pro by attempting to import the `idaapi` module, which is specific to the IDA Pro environment:

```python
try:
    import idaapi
    has_ida = True
except ImportError:
    has_ida = False
```

This detection mechanism allows DAILA to conditionally load IDA-specific components.

Sources: [dailalib/daila_plugin.py:44-48]()

## UI Components

### LLM Chat UI

DAILA adds a dedicated LLM Chat window to IDA Pro that enables users to interact with large language models directly from the IDA interface. This window is implemented as a dockable widget that seamlessly integrates with IDA's UI.

```mermaid
graph TD
    add_chat_ui["add_llm_chat_to_ui()"] --> chat_wrapper["LLMChatWrapper"]
    chat_wrapper --> twidget["idaapi.create_empty_widget()"]
    chat_wrapper --> chat_client["LLMChatClient"]
    add_chat_ui --> display_widget["idaapi.display_widget()"]
    add_chat_ui --> dock_position["idaapi.set_dock_pos()"]
```

The UI implementation details include:

1. Creation of an empty widget using `idaapi.create_empty_widget()`
2. Instantiation of the `LLMChatClient` within the widget
3. Display of the widget using `idaapi.display_widget()`
4. Docking the widget to the right of "Pseudocode-A" (or "IDA View-A" if pseudocode is not available)

Sources: [dailalib/llm_chat/ida.py:19-41](), [dailalib/llm_chat/ida.py:43-62]()

## LLM Chat Flow

When a user triggers the LLM Chat feature in IDA Pro, the following interaction flow occurs:

```mermaid
sequenceDiagram
    participant user as "User"
    participant ai_api as "AIAPI"
    participant get_creator as "get_llm_chat_creator()"
    participant add_chat as "add_llm_chat_to_ui()"
    participant chat_wrapper as "LLMChatWrapper"
    participant ida_ui as "IDA Pro UI"
    
    user->>ai_api: Open LLM Chat
    ai_api->>get_creator: Get chat creator
    get_creator->>get_creator: Detect IDA Pro
    get_creator-->>ai_api: Return IDA-specific chat creator
    ai_api->>add_chat: Call chat creator
    add_chat->>chat_wrapper: Create wrapper
    chat_wrapper->>chat_wrapper: Create and setup UI
    add_chat->>ida_ui: Display widget in IDA
    ida_ui-->>user: Show LLM Chat UI
```

Sources: [dailalib/llm_chat/__init__.py:11-25](), [dailalib/llm_chat/ida.py:43-62]()

## Code Organization

The IDA Pro integration is implemented across several files in the DAILA codebase:

| File | Purpose |
|------|---------|
| `dailalib/daila_plugin.py` | Contains the plugin entry point (`PLUGIN_ENTRY`) for IDA Pro |
| `dailalib/llm_chat/__init__.py` | Determines the appropriate LLM chat implementation based on decompiler detection |
| `dailalib/llm_chat/ida.py` | Contains IDA Pro-specific implementation of the LLM chat UI |

```mermaid
graph TD
    daila_plugin["dailalib/daila_plugin.py"] --> plugin_entry["PLUGIN_ENTRY()"]
    plugin_entry --> create_plugin["create_plugin()"]
    create_plugin --> llm_chat_init["dailalib/llm_chat/__init__.py"]
    llm_chat_init --> get_creator["get_llm_chat_creator()"]
    get_creator --> llm_chat_ida["dailalib/llm_chat/ida.py"]
    llm_chat_ida --> add_chat["add_llm_chat_to_ui()"]
    add_chat --> chat_wrapper["LLMChatWrapper"]
```

Sources: [dailalib/daila_plugin.py:69-73](), [dailalib/llm_chat/__init__.py:11-25](), [dailalib/llm_chat/ida.py:43-62]()

## IDA Pro-Specific Considerations

DAILA's integration with IDA Pro includes several technical considerations:

1. **UI Framework**: Uses PyQt5 for UI components, compatible with IDA Pro's UI system
2. **Script Timeout Handling**: Disables the "Running Python script" wait box that can cause IDA to freeze:

```python
# disable the annoying "Running Python script" wait box that freezes IDA at times
idaapi.set_script_timeout(0)
```

Sources: [dailalib/llm_chat/ida.py:16]()

## Features and Usage

IDA Pro users can access the following DAILA features:

1. **LLM Chat**: Interactive chat interface for reverse engineering assistance
2. **Function and Variable Renaming**: AI-powered suggestions for better code identifiers
3. **Code Summarization**: Automatic generation of function summaries
4. **Vulnerability Detection**: Analysis for potential security issues
5. **Man Page Generation and Source Identification**: Documentation generation and source code origin identification

These features can be accessed through context menus or the dedicated LLM Chat interface added to IDA Pro by DAILA.

For detailed information on these capabilities, see:
- [Function and Variable Renaming](#6.1)
- [Code Summarization](#6.2)
- [Vulnerability Detection](#6.3)
- [Man Page Generation and Source Identification](#6.4)

Sources: [dailalib/llm_chat/ida.py](), [dailalib/daila_plugin.py]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



This document explains how DAILA (Decompiler Artificial Intelligence Language Assistant) integrates with the Ghidra decompiler. It covers the architecture, installation, setup, and usage of DAILA within Ghidra's environment. For information about integration with other decompilers, see [IDA Pro Integration](#5.1), [Binary Ninja Integration](#5.3), or [angr-management Integration](#5.4).

## Overview

DAILA's integration with Ghidra is unique among supported decompilers due to Ghidra's use of Python 2, while DAILA requires Python 3. To bridge this compatibility gap, DAILA uses a client-server architecture with a bridge server that communicates between Ghidra's Python 2 environment and DAILA's Python 3 components.

## Architecture

The Ghidra integration follows a bridge-based architecture to overcome the Python version incompatibility:

```mermaid
flowchart LR
    subgraph "Ghidra"
        GhidraPy2["Ghidra Python 2 Environment"]
        GhidraScript["DAILA Ghidra Script"]
        GhidraAPI["Ghidra API"]
    end

    subgraph "DAILA Bridge"
        GhidraBridge["GhidraBridgeServer"]
    end

    subgraph "DAILA Backend"
        DAILAPy3["DAILA Python 3 Process"]
        LiteLLMAPI["LiteLLM API"]
        VarBERTAPI["VarBERT API"]
    end

    GhidraScript --> GhidraPy2
    GhidraPy2 --> GhidraAPI
    GhidraPy2 --> GhidraBridge
    GhidraBridge --> DAILAPy3
    DAILAPy3 --> LiteLLMAPI
    DAILAPy3 --> VarBERTAPI
```

Sources: [dailalib/daila_plugin.py:18-41]()

### Integration Flow

The sequence of operations during Ghidra integration:

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra (Python 2)"
    participant Bridge as "GhidraBridgeServer"
    participant DAILA as "DAILA Backend (Python 3)"
    participant AI as "AI Services"

    Ghidra->>Ghidra: User loads DAILA script
    Ghidra->>Bridge: Start GhidraBridgeServer
    Note over Bridge: Runs in background
    Ghidra->>DAILA: Launch DAILA backend subprocess
    Note over DAILA: Runs with "daila -s ghidra" command
    DAILA->>Bridge: Connect to bridge
    DAILA->>AI: Initialize AI services
    
    loop User Interactions
        Ghidra->>Bridge: Send decompiler context
        Bridge->>DAILA: Forward context
        DAILA->>AI: Request AI analysis
        AI->>DAILA: Return results
        DAILA->>Bridge: Send results
        Bridge->>Ghidra: Apply results to decompiler
    end
```

Sources: [dailalib/daila_plugin.py:22-41]()

## Installation and Setup

### Prerequisites

- Ghidra (any version)
- Python 3.8+ (installed separately from Ghidra)
- DAILA package installed in your Python 3 environment

### Installation Steps

1. Install DAILA in your Python 3 environment:
   ```
   pip install daila
   ```

2. Copy or symlink the DAILA Ghidra plugin script to your Ghidra scripts directory:
   - Default location: `$USER_HOME/ghidra_scripts`

3. Configure Ghidra to recognize the DAILA script:
   - Open Ghidra
   - Go to `Window > Script Manager`
   - Click the "Script Directories" button
   - Ensure your scripts directory is listed

## Usage

### Starting DAILA in Ghidra

1. Open your binary in Ghidra and analyze it
2. Go to `Window > Script Manager`
3. Find `daila_plugin.py` in the script list
4. Double-click to run the script, or right-click and select "Run"
5. Alternatively, use the Ghidra menu path: `Tools > DAILA > Start DAILA Backend`

Once started, DAILA will:
1. Launch the GhidraBridgeServer in the background
2. Start the DAILA backend as a separate Python 3 process
3. Connect the two systems to enable communication

### Using DAILA Features

After successful startup, DAILA functionality will be available through context menus in the decompiler view. Right-click on functions, variables, or code blocks to access DAILA features:

- Function analysis and renaming
- Variable renaming
- Code summarization
- Vulnerability detection
- Man page generation
- Source identification

## Technical Details

### Bridge Implementation

The Ghidra integration relies on a bridge server to connect Ghidra's Python 2 environment with DAILA's Python 3 components.

```mermaid
flowchart TD
    subgraph "GhidraBridgeServer"
        Server["Py2 Server Process"]
        Socket["Socket Communication"]
        MessageHandling["Message Serialization/Deserialization"]
    end

    subgraph "DAILA Ghidra Script"
        PluginEntry["daila_plugin.py"]
        Detection["Python Version Detection"]
    end

    subgraph "DAILA Backend"
        BackendProcess["Python 3 Process"]
        CommandExec["Command Execution"]
        DecompilerIF["Decompiler Interface"]
    end

    Detection --> |"If Python 2"| Server
    Server --> Socket
    Socket <--> BackendProcess
    PluginEntry --> |"Starts"| CommandExec
    CommandExec --> |"dailalib -s ghidra or daila -s ghidra"| BackendProcess
    BackendProcess --> DecompilerIF
    MessageHandling --> Socket
```

Sources: [dailalib/daila_plugin.py:22-33]()

### Plugin Entry Point

When the DAILA script is executed in Ghidra, it detects the Python version and takes the appropriate path:

- In Python 2 (Ghidra's environment):
  1. Imports `GhidraBridgeServer` from vendored libraries
  2. Starts the bridge server in the background
  3. Launches the DAILA backend with the appropriate command
  
- In Python 3 environments (handles other decompilers):
  1. Checks for IDA Pro or angr-management
  2. Creates the plugin directly if not in those environments

Sources: [dailalib/daila_plugin.py:18-57]()

### Command Execution

When launching the DAILA backend from Ghidra, the script tries multiple approaches:

1. First, it attempts to use the shell command: `daila -s ghidra`
2. If that fails, it falls back to a Python module import: `python -m dailalib -s ghidra`

This ensures compatibility across different installation methods.

Sources: [dailalib/daila_plugin.py:25-30]()

## Limitations and Known Issues

### Python Version Compatibility

- The bridge approach introduces some overhead compared to direct integration
- Error messages may appear in different locations (bridge server vs. Ghidra console)
- Performance may be slightly slower than with decompilers that support Python 3 natively

### Startup Requirements

- Both Python 2 (for Ghidra) and Python 3 (for DAILA) must be properly installed
- The `daila` command or `dailalib` module must be accessible from Ghidra's environment
- If the backend process fails to start, check Python 3 PATH configuration within Ghidra

Sources: [dailalib/daila_plugin.py:38-41]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| "Failed to run the Python3 backed" | Python 3 not in PATH | Add Python 3 to system PATH variable |
| Bridge server fails to start | Port conflict | Close other applications using the default port |
| DAILA features not appearing | Backend process crashed | Check console for error messages and restart |
| Slow response times | Bridge communication overhead | Ensure network stack is functioning properly |

If the plugin doesn't appear to be working correctly, you can check:

1. Ghidra's console output for error messages
2. Whether the GhidraBridgeServer is running in the background
3. If the DAILA backend process is running (in process list)

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/llm_chat/__init__.py](dailalib/llm_chat/__init__.py)
- [dailalib/llm_chat/binja.py](dailalib/llm_chat/binja.py)
- [dailalib/llm_chat/ida.py](dailalib/llm_chat/ida.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



This document describes how DAILA integrates with Binary Ninja, providing AI-assisted reverse engineering capabilities within the Binary Ninja decompiler environment. The integration enables users to interact with large language models (LLMs) and leverage specialized AI tools like VarBERT directly from the Binary Ninja interface.

For information about integration with other decompilers, see [IDA Pro Integration](#5.1), [Ghidra Integration](#5.2), or [angr-management Integration](#5.4).

## Integration Architecture

DAILA's Binary Ninja integration follows the same general pattern as other decompiler integrations, using the `DecompilerInterface` abstraction to bridge between DAILA's core functionality and Binary Ninja's API. The plugin initializes DAILA's AI components and adds context menu actions for accessing AI features directly within Binary Ninja.

```mermaid
graph TD
    subgraph "DAILA Plugin"
        plugin[daila_plugin.py]
        create["create_plugin()"]
        daila_core["DAILA Core Components"]
    end
    
    subgraph "Binary Ninja UI"
        bv["BinaryView"]
        context_menus["Context Menus"]
        dock_handlers["Dock Widgets"]
    end
    
    subgraph "DAILA-Binja Bridge"
        binja_interface["Binary Ninja\nDecompilerInterface"]
        ui_components["UI Components\n(BinjaDockWidget, etc.)"]
    end
    
    plugin --> create
    create --> daila_core
    daila_core --> binja_interface
    binja_interface --> bv
    daila_core --> ui_components
    ui_components --> dock_handlers
    daila_core --> context_menus
```

Sources: [dailalib/daila_plugin.py:9-11](), [dailalib/llm_chat/binja.py:138-152]()

## Plugin Initialization

The DAILA plugin is initialized during Binary Ninja's plugin loading process. The initialization flow is as follows:

1. Binary Ninja loads `daila_plugin.py`
2. The plugin detects it's not running in IDA or angr-management and calls `create_plugin()`
3. The plugin initializes the AI backends (LiteLLMAIAPI and optionally VariableRenamingAPI)
4. The plugin discovers Binary Ninja as the current decompiler through `DecompilerInterface.discover()`
5. The plugin creates context menu actions for different AI features

```mermaid
sequenceDiagram
    participant BinaryNinja
    participant Plugin as daila_plugin.py
    participant DAILA as create_plugin
    participant Backends as "AI Backends"
    participant Interface as "DecompilerInterface"
    
    BinaryNinja->>Plugin: Load plugin
    Plugin->>DAILA: create_plugin()
    DAILA->>Backends: Initialize LiteLLMAIAPI
    DAILA->>Backends: Initialize VariableRenamingAPI (if available)
    DAILA->>Interface: discover()
    Interface-->>DAILA: Return Binary Ninja interface
    DAILA->>Backends: init_decompiler_interface(binja_interface)
    DAILA->>DAILA: Create context menu actions
    DAILA-->>Plugin: Return plugin instance
```

Sources: [dailalib/daila_plugin.py:9-11](), [dailalib/daila_plugin.py:55-56]()

## User Interface Integration

### Context Menus

DAILA adds context menu entries to Binary Ninja's interface, allowing users to access various AI-assisted features directly when working with decompiled functions. These context menu items typically include:

- **LLM Features**: Function renaming, summarization, vulnerability detection, etc.
- **VarBERT Features**: Specialized variable renaming (if VarBERT is available)
- **Chat UI**: Access to the LLM chat interface

### LLM Chat UI

The LLM Chat UI is implemented as a dock widget in Binary Ninja. The widget is created using Binary Ninja's dock system and can be shown or hidden as needed.

```mermaid
classDiagram
    class BinjaWidgetBase {
        -main_window
        -menu_bar
        -tool_menu
        +add_tool_menu_action()
    }
    
    class BinjaDockWidget {
        +toggle()
    }
    
    class LLMChatClientDockWidget {
        -ai_api
        -data
    }
    
    class LLMChatClient {
        -ai_api
    }
    
    BinjaDockWidget --|> QWidget
    BinjaDockWidget --|> DockContextHandler
    BinjaDockWidget --> BinjaWidgetBase
    
    LLMChatClientDockWidget --|> BinjaDockWidget
    LLMChatClientDockWidget --> LLMChatClient
```

Sources: [dailalib/llm_chat/binja.py:138-169]()

## UI Component Implementation

The Binary Ninja UI integration leverages Binary Ninja's Dock Widget system to add DAILA's interface elements. The implementation includes several key components:

1. **BinjaWidgetBase**: A utility class that provides access to Binary Ninja's main window, menu bar, and tool menu.
2. **BinjaDockWidget**: A class that extends QWidget and DockContextHandler to create dockable widgets within Binary Ninja.
3. **LLMChatClientDockWidget**: A specialized dock widget that hosts the LLM chat interface.

The `add_llm_chat_to_ui` function is responsible for adding the LLM chat UI to Binary Ninja:

```mermaid
graph TD
    subgraph "add_llm_chat_to_ui Function"
        get_handler["Get Active Dock Handler"]
        add_widget["Add LLM Chat Dock Widget"]
        create_widget["Create Widget"]
        position["Position on Right Side"]
    end
    
    subgraph "Widget Creation"
        client_dock["LLMChatClientDockWidget"]
        llm_client["LLMChatClient"]
        layout["QVBoxLayout"]
    end
    
    add_llm_chat_to_ui --> get_handler
    get_handler --> add_widget
    add_widget --> create_widget
    add_widget --> position
    
    create_widget --> client_dock
    client_dock --> llm_client
    client_dock --> layout
    layout --> llm_client
```

Sources: [dailalib/llm_chat/binja.py:172-181]()

## Current Status and Limitations

As of the current implementation, there are some limitations in the Binary Ninja integration:

1. **LLM Chat Support**: According to a comment in the code, LLM Chat support for Binary Ninja is temporarily disabled due to an open issue (#85).

2. **Widget Management**: The integration implements a system to properly handle widget creation and destruction, preventing potential crashes when a Binary Ninja tab is closed.

```mermaid
graph TD
    subgraph "Widget Lifecycle Management"
        create["create_widget()"]
        destroy["destroy_widget()"]
        tracking["dockwidgets Global List"]
    end
    
    create --> tracking
    tracking --> destroy
    destroy --> tracking
```

Sources: [dailalib/llm_chat/__init__.py:17-19](), [dailalib/llm_chat/binja.py:51-99]()

## Integration Workflow

The following diagram illustrates the typical workflow when using DAILA within Binary Ninja:

```mermaid
sequenceDiagram
    participant User
    participant BinaryNinja as "Binary Ninja"
    participant DAILA as "DAILA Plugin"
    participant AIBackend as "AI Backend"
    
    User->>BinaryNinja: Open binary file
    BinaryNinja->>DAILA: Load plugin
    User->>BinaryNinja: Navigate to function
    User->>BinaryNinja: Right-click on function
    BinaryNinja->>DAILA: Show context menu
    User->>DAILA: Select AI action
    DAILA->>BinaryNinja: Get function details
    DAILA->>AIBackend: Send query
    AIBackend-->>DAILA: Return AI response
    DAILA->>BinaryNinja: Update UI with results
    User->>DAILA: Open LLM Chat (if enabled)
    DAILA->>BinaryNinja: Add dock widget
    User->>DAILA: Chat with LLM
```

Sources: [dailalib/daila_plugin.py:9-11](), [dailalib/llm_chat/binja.py:172-181]()

## Technical Implementation Details

The Binary Ninja integration relies on several Binary Ninja-specific components:

1. **DockHandler and DockContextHandler**: Used to add and manage dock widgets in the Binary Ninja UI
2. **UIContext and UIAction**: Used for interaction with Binary Ninja's UI system
3. **BinaryView**: Binary Ninja's representation of the loaded binary

The integration also uses Qt components (PySide6) for the actual UI widgets:

- QWidget
- QDockWidget
- QVBoxLayout
- QMenu

Sources: [dailalib/llm_chat/binja.py:1-24](), [dailalib/llm_chat/binja.py:138-169]()

---

# Page: angr-management Integration

# angr-management Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



This document describes how DAILA (Decompiler Artificial Intelligence Language Assistant) integrates with angr-management, the GUI interface for the angr binary analysis framework. For information about integrations with other decompilers, see [IDA Pro Integration](#5.1), [Ghidra Integration](#5.2), or [Binary Ninja Integration](#5.3).

## Overview

DAILA integrates with angr-management through its plugin system, enabling users to access AI-powered decompilation assistance features directly within the angr-management interface. The integration follows the same architectural pattern used for other decompiler integrations, utilizing angr-management's built-in plugin loading mechanism.

### Integration Architecture

```mermaid
graph TD
    AM["angr-management"] --> |"loads via plugin system"| APT["AngrBSPluginThunk"]
    APT --> |"initializes"| DP["DAILA Plugin"]
    DP --> |"accesses decompiler"| DI["DecompilerInterface"]
    DI --> |"connects to"| ADI["angr DecompilerInterface Implementation"]
    ADI --> |"interacts with"| AM
    DP --> |"uses"| LLMAPI["LiteLLMAIAPI"]
    DP --> |"optionally uses"| VRAPI["VariableRenamingAPI"]
```

Sources: [dailalib/daila_plugin.py:49-66]()

## Plugin Detection and Registration

DAILA automatically detects whether it's running within angr-management using a runtime import check. The plugin identifies itself to angr-management through the `plugin.toml` metadata file.

```mermaid
flowchart TD
    DP["daila_plugin.py"] --> IC["Import Check"]
    IC --> |"angr-management present"| PLT["Create AngrBSPluginThunk class"]
    IC --> |"angr-management not present"| OTHER["Other decompilers']
    
    subgraph "Plugin Registration"
        TM["plugin.toml"]
        TM --> MD["Metadata"]
        MD --> N["name: DAILA_plugin"]
        MD --> V["version: 0.0.0"]
        MD --> MV["min_angr_version: 9.0.0.0"]
        MD --> EP["entrypoints: daila_plugin.py"]
    end
    
    PLT --> TM
```

The plugin detection works through a simple try-except mechanism:

```python
try:
    import angrmanagement
    has_angr = True
except ImportError:
    has_angr = False
```

Sources: [dailalib/daila_plugin.py:49-53](), [dailalib/plugin.toml:1-13]()

## Plugin Implementation

The angr-management integration is implemented using a plugin thunk pattern. The `AngrBSPluginThunk` class serves as a lightweight wrapper that inherits from angr-management's `BasePlugin` class and initializes the main DAILA functionality.

```mermaid
classDiagram
    class "BasePlugin" {
        +__init__(workspace)
        +teardown()
    }
    
    class "AngrBSPluginThunk" {
        -workspace
        -plugin
        +__init__(workspace)
        +teardown()
    }
    
    BasePlugin <|-- AngrBSPluginThunk
```

The implementation of `AngrBSPluginThunk` is straightforward:

```python
class AngrBSPluginThunk(BasePlugin):
    def __init__(self, workspace):
        super().__init__(workspace)
        globals()["workspace"] = workspace
        self.plugin = create_plugin()

    def teardown(self):
        pass
```

This class:
1. Inherits from angr-management's `BasePlugin`
2. Stores the workspace reference globally (making it accessible to the DAILA core)
3. Initializes the DAILA plugin via `create_plugin()`
4. Implements a minimal `teardown()` method as required by the BasePlugin interface

Sources: [dailalib/daila_plugin.py:57-66]()

## Initialization Flow

When angr-management loads the DAILA plugin, the following initialization sequence occurs:

```mermaid
sequenceDiagram
    participant AM as "angr-management"
    participant DP as "daila_plugin.py"
    participant APT as "AngrBSPluginThunk"
    participant CP as "create_plugin()"
    
    AM->>DP: Import plugin module
    DP->>DP: Detect angr-management
    AM->>APT: Create plugin instance with workspace
    APT->>APT: Store workspace reference
    APT->>CP: Call create_plugin()
    CP->>CP: Initialize DAILA core components
    CP->>CP: Create UI elements and actions
    CP-->>APT: Return plugin instance
    APT-->>AM: Plugin ready
```

During the initialization process, DAILA:
1. Detects that it's running within angr-management
2. Creates an instance of `AngrBSPluginThunk`
3. The plugin thunk initializes the core DAILA functionality
4. DAILA connects to angr-management through its decompiler interface

Sources: [dailalib/daila_plugin.py:57-66](), [dailalib/daila_plugin.py:9-11]()

## Integration Points

Through the angr-management plugin system, DAILA integrates at several key points:

| Integration Point | Description |
|-------------------|-------------|
| Decompiled Code Views | Accesses decompiled functions for analysis |
| Context Menus | Adds DAILA options to function and variable context menus |
| Function List | Retrieves function information for processing |
| Variable Information | Accesses variable data for renaming and analysis |

These integration points allow DAILA to provide its complete feature set within angr-management:

| Feature | Description |
|---------|-------------|
| Function Renaming | Suggests better names for functions based on their behavior |
| Variable Renaming | Suggests better names for variables using LLM or VarBERT |
| Code Summarization | Generates natural language summaries of functions |
| Vulnerability Detection | Identifies potential security issues in code |
| Source Identification | Attempts to identify library origins of functions |
| Man Page Generation | Creates documentation in man page style |
| LLM Chat Interface | Provides direct interaction with LLMs |

## Requirements

The angr-management integration has the following requirements:

- angr-management version 9.0.0.0 or higher
- Python 3 environment (Python 2 is not supported)
- Properly configured AI backends (API keys, model selection)

Sources: [dailalib/plugin.toml:11-12]()

## Plugin Loading Sequence

When angr-management starts, it loads plugins using the following sequence:

```mermaid
flowchart TD
    AM["angr-management starts"] --> DP["Discover plugins"]
    DP --> PD["Parse plugin.toml files"]
    PD --> LP["Load plugin entry points"]
    LP --> ID["Import daila_plugin.py"]
    ID --> CD["Create plugin instance"]
    CD --> RD["Register plugin with angr-management"]
    RD --> UI["DAILA UI elements appear"]
```

Sources: [dailalib/plugin.toml:11-13](), [dailalib/daila_plugin.py:57-66]()

## Technical Implementation Notes

The angr-management integration leverages angr-management's plugin system to provide a seamless user experience. Key technical aspects include:

1. The plugin is defined in [dailalib/plugin.toml]() and implemented in [dailalib/daila_plugin.py]()
2. Plugin detection uses a runtime import check for `angrmanagement`
3. The plugin inherits from angr-management's `BasePlugin` class
4. The plugin initializes DAILA through the `create_plugin()` function
5. Workspace access is maintained through a global reference

This design ensures that DAILA can efficiently integrate with angr-management while maintaining the same core functionality available in other decompiler integrations.

Sources: [dailalib/daila_plugin.py:9-11](), [dailalib/daila_plugin.py:57-66](), [dailalib/plugin.toml:1-13]()

---

# Page: AI Capabilities

# AI Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This page provides an overview of the AI-powered capabilities integrated into DAILA (Decompiler Artificial Intelligence Language Assistant). DAILA leverages various AI models and techniques to assist reverse engineers in understanding and analyzing decompiled code.

For information about installation and setup of these AI capabilities, see [Installation and Setup](#2).

## Overview of AI Integration

DAILA integrates two main types of AI systems:

1. **Large Language Models (LLMs)**: General-purpose models accessed through the LiteLLM API that perform multiple analysis tasks
2. **VarBERT**: A specialized model specifically designed for variable renaming

These AI capabilities are designed to work within the decompiler's context, analyzing functions, variables, and code patterns to provide insights and improvements to decompiled code.

```mermaid
graph TD
    User["User"] --> Decompiler["Decompiler Interface"]
    Decompiler --> AISystem["DAILA AI System"]
    
    subgraph "AI Models"
        AISystem --> LiteLLMAIAPI["LiteLLM API"]
        AISystem --> VariableRenamingAPI["VarBERT"]
        
        LiteLLMAIAPI --> OpenAI["OpenAI/ChatGPT"]
        LiteLLMAIAPI --> Claude["Claude"]
        LiteLLMAIAPI --> Llama2["Llama2"]
        LiteLLMAIAPI --> Gemini["Gemini"]
        LiteLLMAIAPI --> CustomLLM["Custom LLM Endpoint"]
    end
    
    subgraph "Prompt Engineering"
        LiteLLMAIAPI --> PromptSystem["Prompt System"]
        PromptSystem --> FewShot["Few-Shot Prompts"]
        PromptSystem --> ChainOfThought["Chain-of-Thought (COT)"]
        PromptSystem --> ZeroShot["Zero-Shot Prompts"]
    end
    
    subgraph "AI Tasks"
        LiteLLMAIAPI --> FunctionRenaming["Function Renaming"]
        LiteLLMAIAPI --> VariableSummarization["Variable Summarization"]
        LiteLLMAIAPI --> CodeSummarization["Code Summarization"]
        LiteLLMAIAPI --> VulnerabilityDetection["Vulnerability Detection"]
        LiteLLMAIAPI --> ManPageGeneration["Man Page Generation"]
        LiteLLMAIAPI --> SourceIdentification["Source Identification"]
        VariableRenamingAPI --> SpecializedVarRenaming["Specialized Variable Renaming"]
    end
    
    subgraph "Results Integration"
        FunctionRenaming & VariableSummarization & CodeSummarization & VulnerabilityDetection & ManPageGeneration & SourceIdentification & SpecializedVarRenaming --> ResultProcessor["Result Processor"]
        ResultProcessor --> DecompilerUpdate["Decompiler Updates"]
    end
    
    DecompilerUpdate --> Decompiler
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-165](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-287]()

## AI Workflow in DAILA

The following diagram illustrates how AI capabilities are integrated into the DAILA workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant DEC as "Decompiler"
    participant DAILA as "DAILA Plugin"
    participant Prompt as "Prompt System"
    participant LLM as "LLM/AI Model"
    participant Result as "Result Processor"
    
    User->>DEC: Select decompiled function
    User->>DAILA: Trigger AI action
    DAILA->>DEC: Extract function context
    DAILA->>Prompt: Create prompt with context
    Prompt->>Prompt: Apply prompt template
    Prompt->>LLM: Submit prompt to model
    LLM->>Result: Return analysis result
    Result->>Result: Process response (JSON/text)
    Result->>DEC: Update decompilation view
    DEC->>User: Display updated information
```

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165]()

## Supported AI Capabilities

DAILA offers several AI-powered capabilities to assist with reverse engineering tasks. Each capability uses specialized prompts designed for specific tasks.

| Capability | Description | Implementation |
|------------|-------------|----------------|
| Function Renaming | Suggests meaningful names for functions based on their behavior | `Prompt.rename_function` |
| Variable Renaming | Suggests better names for variables based on usage patterns | `Prompt.rename_variables` and VarBERT |
| Code Summarization | Provides high-level descriptions of function behavior | Comment-based summarization |
| Vulnerability Detection | Identifies potential security issues in code | `Prompt.comment_vulnerability` |
| Man Page Generation | Creates documentation similar to Unix man pages | `Prompt.comment_man_page` |
| Source Identification | Attempts to identify original source of decompiled functions | Source matching via LLMs |

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-381]()

### Function and Variable Renaming

Function and variable renaming is one of the core AI capabilities in DAILA. This feature analyzes decompiled code to suggest more meaningful names that reflect the purpose and behavior of functions and variables.

```mermaid
graph TD
    subgraph "Function Renaming Process"
        F1["Decompiled Function"] --> F2["Extract Function Context"]
        F2 --> F3["Generate Prompt"]
        F3 --> F4["Query LLM"]
        F4 --> F5["Parse JSON Response"]
        F5 --> F6["Apply New Function Name"]
    end
    
    subgraph "Variable Renaming Sources"
        V1["Decompiled Function"] --> V2["LLM-based Renaming"] & V3["VarBERT Renaming"]
        V2 --> V4["Parse Variable Names"]
        V3 --> V5["Generate Variable Names"]
        V4 & V5 --> V6["Apply New Variable Names"]
    end
```

Function renaming is implemented through the `Prompt.rename_function` method [dailalib/api/litellm/prompts/prompt.py:167-176](), which:
1. Extracts the suggested name from the LLM response
2. Creates a new `Function` object with the suggested name
3. Updates the decompiler interface with the new function name

Variable renaming is implemented through both:
1. LLM-based renaming via `Prompt.rename_variables` [dailalib/api/litellm/prompts/prompt.py:177-183]()
2. VarBERT-specific renaming for specialized variable name suggestions

Sources: [dailalib/api/litellm/prompts/prompt.py:167-183](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-83]()

### Code Summarization and Analysis

DAILA provides code summarization and analysis capabilities to help understand decompiled functions:

```mermaid
graph LR
    subgraph "Code Analysis Capabilities"
        C1["Decompiled Function"] --> C2["Function Summarization"]
        C1 --> C3["Algorithm Identification"]
        C1 --> C4["Vulnerability Detection"]
        C1 --> C5["Source Identification"]
        
        C2 & C3 & C4 & C5 --> C6["Generate Comments"]
        C6 --> C7["Update Decompiler View"]
    end
```

Function summarization analyzes the decompiled code to provide a high-level description of:
- The function's purpose
- Input/output behavior
- Algorithms used
- Potential edge cases

Vulnerability detection specifically looks for security issues such as:
- Buffer overflows
- Use-after-free
- Command injection
- Integer overflows
- Format string vulnerabilities

Source identification attempts to match the decompiled code with known open-source projects or standard library functions.

Sources: [dailalib/api/litellm/prompts/prompt.py:185-232](), [dailalib/api/litellm/prompts/few_shot_prompts.py:85-170](), [dailalib/api/litellm/prompts/few_shot_prompts.py:171-282]()

### Man Page Generation

DAILA can generate man page-style documentation for functions, especially when analyzing calls to standard libraries or well-known functions:

```mermaid
graph TD
    M1["Code with Function Call"] --> M2["Extract Function Context"]
    M2 --> M3["Identify Target Function"]
    M3 --> M4["Generate Man Page Prompt"]
    M4 --> M5["Query LLM"]
    M5 --> M6["Parse Response"]
    M6 --> M7["Format Man Page"]
    M7 --> M8["Insert as Comment"]
```

The man page generation is implemented through the `Prompt.comment_man_page` method [dailalib/api/litellm/prompts/prompt.py:233-255](), which:

1. Extracts information about the target function
2. Generates a structured man page with:
   - Function name and signature
   - Parameter descriptions
   - Return value
   - Overall function description
3. Formats and inserts this as a comment in the decompiler

Sources: [dailalib/api/litellm/prompts/prompt.py:233-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

## Prompt Engineering in DAILA

DAILA uses sophisticated prompt engineering techniques to improve AI model performance on reverse engineering tasks. The system supports three main prompt styles:

1. **Few-Shot Prompts**: Provide examples to guide the model
2. **Chain-of-Thought (COT) Prompts**: Guide the model through a reasoning process
3. **Zero-Shot Prompts**: Direct prompting without examples

```mermaid
graph TD
    subgraph "Prompt System Architecture"
        P1["Prompt Class"] --> P2["Template Loading"]
        P1 --> P3["Context Integration"]
        P1 --> P4["Model Querying"]
        P1 --> P5["Response Processing"]
        
        P2 --> PS1["Few-Shot Templates"]
        P2 --> PS2["COT Templates"]
        P2 --> PS3["Zero-Shot Templates"]
        
        PS1 & PS2 & PS3 --> FT["Specialized Task Templates"]
        
        FT --> T1["Function Renaming"]
        FT --> T2["Variable Renaming"]
        FT --> T3["Summarization"]
        FT --> T4["Vulnerability Detection"]
        FT --> T5["Man Page Generation"]
        FT --> T6["Source Identification"]
    end
```

The prompt system is implemented through the `Prompt` class [dailalib/api/litellm/prompts/prompt.py:17-165](), which handles:

1. Loading appropriate templates based on prompt style
2. Integrating decompiled code into the template
3. Handling token limits for large functions
4. Managing the LLM response processing
5. Implementing result callbacks to update the decompiler

Example prompt templates are defined in:
- Few-shot prompts: [dailalib/api/litellm/prompts/few_shot_prompts.py]()
- Chain-of-thought prompts: [dailalib/api/litellm/prompts/cot_prompts.py]()

Sources: [dailalib/api/litellm/prompts/prompt.py:17-57](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-381](), [dailalib/api/litellm/prompts/cot_prompts.py:1-541]()

## Response Handling and Integration

AI responses in DAILA are processed and integrated into the decompiler interface using specialized handler methods:

```mermaid
graph LR
    subgraph "Response Processing Pipeline"
        R1["AI Response"] --> R2["Response Validation"]
        R2 --> R3["JSON Parsing"]
        R3 --> R4["Result Extraction"]
        R4 --> H1["Handler Selection"]
        
        H1 --> H2["rename_function"]
        H1 --> H3["rename_variables"]
        H1 --> H4["comment_function"]
        H1 --> H5["comment_vulnerability"]
        H1 --> H6["comment_man_page"]
        
        H2 & H3 & H4 & H5 & H6 --> U1["Decompiler Interface Update"]
    end
```

Response handling includes:
1. Validation to ensure responses are not empty
2. Parsing JSON (for structured responses)
3. Extracting relevant fields
4. Applying changes through the appropriate handler method

Each task has a specialized handler method:
- `Prompt.rename_function`: Updates function names
- `Prompt.rename_variables`: Updates variable names
- `Prompt.comment_function`: Adds general function comments
- `Prompt.comment_vulnerability`: Formats vulnerability information
- `Prompt.comment_man_page`: Formats and adds man page documentation

Sources: [dailalib/api/litellm/prompts/prompt.py:105-165](), [dailalib/api/litellm/prompts/prompt.py:167-255]()

## Conclusion

DAILA's AI capabilities provide powerful tools for reverse engineering by automating the analysis and understanding of decompiled code. These capabilities leverage both general-purpose LLMs and specialized models like VarBERT, with a sophisticated prompt system designed specifically for reverse engineering tasks.

For more details on specific AI features, see:
- [Function and Variable Renaming](#6.1)
- [Code Summarization](#6.2)
- [Vulnerability Detection](#6.3)
- [Man Page Generation and Source Identification](#6.4)

---

# Page: Function and Variable Renaming

# Function and Variable Renaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This page documents DAILA's capabilities for renaming functions and variables in decompiled code. Meaningful names for program elements are crucial for reverse engineering, and DAILA offers AI-powered approaches to suggest contextually appropriate names based on code semantics and behavior.

## Overview

DAILA provides two distinct mechanisms for suggesting improved names:

1. **LLM-based renaming**: Leverages large language models (OpenAI GPT, Claude, Llama, etc.) to suggest descriptive names based on function behavior and variable usage patterns.

2. **VarBERT-based renaming**: Uses a specialized model specifically trained for variable renaming that focuses on generating source-like variable names.

```mermaid
graph TD
    User("User") -->|"Selects code"| DecompilerGUI("Decompiler GUI")
    DecompilerGUI -->|"Function renaming"| LLM("LiteLLM API")
    DecompilerGUI -->|"Variable renaming"| LLM
    DecompilerGUI -->|"Variable renaming"| VarBERT("VarBERT API")
    
    LLM -->|"Sends prompt with code"| LLMBackend("LLM Service (OpenAI/Claude/etc)")
    LLM -->|"Processes response"| DecompInterface("Decompiler Interface")
    
    VarBERT -->|"Analyzes variables"| VarBERTModel("VarBERT Model")
    VarBERT -->|"Returns predictions"| DecompInterface
    
    DecompInterface -->|"Updates names"| DecompiledCode("Decompiled Code")
```

**Diagram: DAILA Renaming Systems Overview**

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/litellm/prompts/prompt.py:167-183]()

## Renaming Architecture

DAILA's renaming functionality is built on a multi-layered architecture that coordinates between user interfaces, prompt systems, and AI models.

```mermaid
flowchart TD
    subgraph "User Interface"
        ContextMenus["Context Menus"]
        ContextMenus -->|"LLM"| FunctionRenameAction["Rename Function"]
        ContextMenus -->|"LLM"| VarRenameAction["Rename Variables"]
        ContextMenus -->|"VarBERT"| VarBERTSourceAction["Rename Source-like Variables"]
        ContextMenus -->|"VarBERT"| VarBERTAllAction["Rename All Variables"]
    end

    subgraph "Prompt System"
        PromptTemplates["Prompt Templates"]
        PromptTemplates -->|"Few-Shot"| FewShotPrompts["Few-Shot Templates"]
        PromptTemplates -->|"Chain-of-Thought"| CoTPrompts["Chain-of-Thought Templates"]
        PromptTemplates -->|"Zero-Shot"| ZeroShotPrompts["Zero-Shot Templates"]
    end

    subgraph "AI Models"
        AIBackends["AI Backends"]
        AIBackends --> LiteLLMAPI["LiteLLM API"]
        AIBackends --> VarBERTAPI["VarBERT API"]
        
        LiteLLMAPI --> OpenAI["OpenAI/GPT"]
        LiteLLMAPI --> Claude["Claude"]
        LiteLLMAPI --> OtherLLMs["Other LLMs"]
        
        VarBERTAPI --> VarBERTModel["VarBERT Model"]
    end

    subgraph "Decompiler Integration"
        DecompilerInterface["Decompiler Interface"]
        DecompilerInterface --> IDA["IDA Pro"]
        DecompilerInterface --> Ghidra["Ghidra"]
        DecompilerInterface --> BinNinja["Binary Ninja"]
        DecompilerInterface --> Angr["angr-management"]
    end

    ContextMenus --> PromptTemplates
    PromptTemplates --> AIBackends
    AIBackends --> DecompilerInterface
```

**Diagram: DAILA Renaming Architecture**

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/litellm/prompts/prompt.py:17-165]()

## LLM-based Renaming

### Function Renaming

The function renaming capability analyzes the decompiled function code and uses LLMs to generate meaningful function names that reflect the function's purpose and behavior.

```mermaid
sequenceDiagram
    participant User
    participant DecompGUI as "Decompiler GUI"
    participant LiteLLMAPI as "LiteLLM API"
    participant PromptSystem as "Prompt System"
    participant LLM as "LLM Service"
    participant DecompInterface as "Decompiler Interface"
    
    User->>DecompGUI: Select function
    User->>DecompGUI: Request "Rename Function"
    DecompGUI->>LiteLLMAPI: Call rename_function prompt
    LiteLLMAPI->>DecompInterface: Get function decompilation
    DecompInterface-->>LiteLLMAPI: Return decompiled code
    LiteLLMAPI->>PromptSystem: Generate prompt with decompiled code
    PromptSystem-->>LiteLLMAPI: Return formatted prompt
    LiteLLMAPI->>LLM: Query with prompt
    LLM-->>LiteLLMAPI: Return JSON with suggested name(s)
    LiteLLMAPI->>Prompt.rename_function: Process response
    Prompt.rename_function->>DecompInterface: Update function name
    DecompInterface->>DecompGUI: Update display
    DecompGUI-->>User: Show renamed function
```

**Diagram: Function Renaming Process Flow**

Sources: [dailalib/api/litellm/prompts/prompt.py:168-176](), [dailalib/api/litellm/prompts/few_shot_prompts.py:1-40]()

The function renaming process:

1. User selects a function in the decompiler and requests renaming
2. DAILA captures the decompiled function code
3. The system constructs a prompt using the appropriate template (few-shot, chain-of-thought, etc.)
4. The LLM generates a suggested name based on function behavior
5. DAILA updates the function name in the decompiler

An example JSON response from the LLM looks like:
```
{
    "sub_404000": "fibonacci",
}
```

### Variable Renaming

Variable renaming works similarly but focuses on identifying appropriate names for local variables based on their usage within a function.

```mermaid
sequenceDiagram
    participant User
    participant DecompGUI as "Decompiler GUI"
    participant LiteLLMAPI as "LiteLLM API"
    participant PromptSystem as "Prompt System"
    participant LLM as "LLM Service"
    participant DecompInterface as "Decompiler Interface"
    
    User->>DecompGUI: Select function
    User->>DecompGUI: Request "Rename Variables"
    DecompGUI->>LiteLLMAPI: Call rename_variables prompt
    LiteLLMAPI->>DecompInterface: Get function decompilation
    DecompInterface-->>LiteLLMAPI: Return decompiled code
    LiteLLMAPI->>PromptSystem: Generate prompt with decompiled code
    PromptSystem-->>LiteLLMAPI: Return formatted prompt
    LiteLLMAPI->>LLM: Query with prompt
    LLM-->>LiteLLMAPI: Return JSON with suggested variable names
    LiteLLMAPI->>Prompt.rename_variables: Process response
    Prompt.rename_variables->>DecompInterface: Update variable names
    DecompInterface->>DecompGUI: Update display
    DecompGUI-->>User: Show renamed variables
```

**Diagram: Variable Renaming Process Flow**

Sources: [dailalib/api/litellm/prompts/prompt.py:178-183](), [dailalib/api/litellm/prompts/few_shot_prompts.py:42-82]()

The variable renaming process:

1. User selects a function in the decompiler and requests variable renaming
2. DAILA captures the decompiled function code with variable references
3. The system constructs a prompt for the LLM
4. The LLM analyzes variable usage patterns and suggests appropriate names
5. DAILA updates all variable references in the decompiler

An example JSON response for variable renaming:
```
{
  "v1": "counter",
  "v2": "buffer_ptr",
  "a1": "input_string"
}
```

## VarBERT-based Renaming

VarBERT provides a specialized approach to variable renaming that leverages a model specifically trained for this task. It offers two modes:

1. **Source-like variable renaming**: Focuses on variables that have likely meaningful semantics
2. **All variables renaming**: Attempts to rename all variables regardless of usage pattern

```mermaid
sequenceDiagram
    participant User
    participant DecompGUI as "Decompiler GUI"
    participant VarBERTAPI as "VarBERT API"
    participant VarBERTModel as "VarBERT Model"
    participant DecompInterface as "Decompiler Interface"
    
    User->>DecompGUI: Select function
    User->>DecompGUI: Request "VarBERT Rename"
    Note over DecompGUI,VarBERTAPI: Either "source-like only" or "all variables"
    DecompGUI->>VarBERTAPI: Call query_model
    VarBERTAPI->>DecompInterface: Get function decompilation
    DecompInterface-->>VarBERTAPI: Return decompiled code
    VarBERTAPI->>VarBERTModel: Process variables
    Note over VarBERTAPI,VarBERTModel: Optional filter for source-like vars
    VarBERTModel-->>VarBERTAPI: Return predicted names
    VarBERTAPI->>DecompInterface: Update variable names
    DecompInterface->>DecompGUI: Update display
    DecompGUI-->>User: Show renamed variables
```

**Diagram: VarBERT Renaming Process**

Sources: [dailalib/__init__.py:45-55]()

## Prompt Templates

DAILA uses different prompt templates to guide the LLM in generating appropriate names. These templates are specialized for different renaming tasks and prompt engineering approaches.

### Few-Shot Prompts

Few-shot prompts provide examples to help the LLM understand the task better. Below is a simplified representation of how these templates are structured:

| Prompt Template | Description | Example Output |
|-----------------|-------------|----------------|
| RENAME_FUNCTION | Provides context and examples of function renaming | `{"sub_404000": "fibonacci"}` |
| RENAME_VARIABLES | Provides context and examples of variable renaming | `{"v1": "counter", "a1": "size"}` |

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:1-82]()

### Chain-of-Thought Prompts

Chain-of-thought (COT) prompts encourage the LLM to reason step-by-step, simulating the analysis of multiple experts to arrive at better names.

| Prompt Template | Description | Expert Analysis Steps |
|-----------------|-------------|----------------------|
| RENAME_FUNCTION | Simulates 3 experts analyzing function purpose | 1. C Programming Expert<br>2. Reverse Engineering Expert<br>3. Cybersecurity Analyst |
| RENAME_VARIABLES | Simulates 3 experts analyzing variable usage | 1. C Programming Expert<br>2. Reverse Engineering Expert<br>3. Cybersecurity Analyst |

Sources: [dailalib/api/litellm/prompts/cot_prompts.py:37-202]()

## User Interface Integration

The function and variable renaming capabilities are integrated into the decompiler interface through context menu entries, making them easily accessible during reverse engineering.

```mermaid
graph TD
    ContextMenu["Decompiler Context Menu"] --> DAILA[DAILA Menu]
    
    DAILA --> LLMMenu["LLM Submenu"]
    DAILA --> VarBERTMenu["VarBERT Submenu"]
    
    LLMMenu --> RenameFunction["Rename Function"]
    LLMMenu --> RenameVariables["Rename Variables"]
    LLMMenu --> OtherLLMActions["Other LLM Actions..."]
    
    VarBERTMenu --> RenameSourceLike["Suggest new variable names (source-like only)"]
    VarBERTMenu --> RenameAll["Suggest new variable names (for all variables)"]
```

**Diagram: DAILA Context Menu Integration**

Sources: [dailalib/__init__.py:26-55]()

## Implementation Details

The renaming functionality is implemented through several key components:

1. **Context Menu Registration**: 
   - LLM functions are registered in [dailalib/__init__.py:26-34]()
   - VarBERT functions are registered in [dailalib/__init__.py:50-55]()

2. **Prompt Processing**:
   - The `Prompt` class in [dailalib/api/litellm/prompts/prompt.py]() handles template loading, rendering, and LLM interaction

3. **Renaming Callbacks**:
   - `rename_function` static method [dailalib/api/litellm/prompts/prompt.py:168-176]()
   - `rename_variables` static method [dailalib/api/litellm/prompts/prompt.py:178-183]()

## Usage

To use DAILA's renaming capabilities:

1. **Function Renaming**:
   - Select a function in the decompiler
   - Right-click to open the context menu
   - Navigate to DAILA/LLM/rename_function
   - Wait for the LLM to process and suggest a new name

2. **Variable Renaming via LLM**:
   - Select a function in the decompiler
   - Right-click to open the context menu
   - Navigate to DAILA/LLM/rename_variables
   - Wait for the LLM to process and suggest new variable names

3. **Variable Renaming via VarBERT**:
   - Select a function in the decompiler
   - Right-click to open the context menu
   - Choose either:
     - DAILA/VarBERT/varbert_rename_vars (for source-like variables only)
     - DAILA/VarBERT/varbert_rename_vars_all (for all variables)
   - Wait for VarBERT to suggest new variable names

For information about other AI capabilities in DAILA, such as code summarization or vulnerability detection, see [AI Capabilities](#6).

Sources: [dailalib/__init__.py:26-55]()

---

# Page: Code Summarization

# Code Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



## Purpose and Scope

Code Summarization in DAILA (Decompiler Artificial Intelligence Language Assistant) is a feature that generates high-level descriptions of decompiled functions to aid in understanding their purpose and behavior. This capability allows reverse engineers to quickly grasp the functionality of complex functions without manually analyzing each line of code. The summarization includes identifying the function's primary purpose and detecting known algorithms within the code.

For related functionality such as renaming functions and variables, see [Function and Variable Renaming](#6.1). For identifying potential vulnerabilities in code, see [Vulnerability Detection](#6.3).

## How Code Summarization Works

Code Summarization in DAILA follows a structured process that leverages AI models to analyze decompiled code and generate meaningful summaries that help with comprehension.

### Code Summarization Workflow

```mermaid
graph TD
    A["Decompiled Function"] -->|"Selected by User"| B["DAILA Plugin"]
    B -->|"Extract Code"| C["Prompt Preparation"]
    C -->|"Format with Template"| D["query_model()"]
    D -->|"via LiteLLM API"| E["Large Language Model"]
    E -->|"Generate JSON Response"| F["Response Processing"]
    F -->|"comment_function()"| G["Function with Comment"]
```

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165](), [dailalib/api/litellm/prompts/prompt.py:186-194]()

The workflow consists of these steps:
1. A user selects a decompiled function in the decompiler interface
2. DAILA extracts the decompiled code and prepares it for analysis
3. The code is formatted using a specialized prompt template for summarization
4. The formatted prompt is sent to an LLM via the `query_model()` method
5. The LLM generates a structured summary in JSON format
6. DAILA processes the response and adds it as a comment to the function using `comment_function()`

## Components Involved in Code Summarization

The Code Summarization feature is implemented through several interconnected components:

### Component Architecture

```mermaid
classDiagram
    class Prompt {
        +name: str
        +template_name: str
        +last_rendered_template
        +ai_api: LiteLLMAIAPI
        +query_model()
        +comment_function()
    }
    
    class LiteLLMAIAPI {
        +model: str
        +prompt_style: PromptType
        +_dec_interface
        +query_model()
        +fit_decompilation_to_token_max()
    }
    
    class PromptType {
        +FEW_SHOT
        +ZERO_SHOT
        +COT
    }
    
    class Function {
        +name: str
        +addr: int
        +type: str
    }
    
    class Comment {
        +addr: int
        +comment: str
        +func_addr: int
        +decompiled: bool
    }
    
    Prompt --> LiteLLMAIAPI: "Uses"
    LiteLLMAIAPI --> PromptType: "Has"
    LiteLLMAIAPI --> Function: "Processes"
    LiteLLMAIAPI --> Comment: "Creates"
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-45](), [dailalib/api/litellm/prompts/prompt.py:186-194]()

### Key Components

| Component | Description | File Location |
|-----------|-------------|--------------|
| `Prompt` | Base class for all prompt types, handles template rendering and model queries | [dailalib/api/litellm/prompts/prompt.py:17-166]() |
| `SUMMARIZE_FUNCTION` | Template specifically designed for function summarization | [dailalib/api/litellm/prompts/few_shot_prompts.py:85-124]() |
| `comment_function()` | Static method that adds the generated summary as a comment | [dailalib/api/litellm/prompts/prompt.py:186-194]() |
| `PromptType` | Enum defining different prompting styles (Few-Shot, Zero-Shot, Chain-of-Thought) | [dailalib/api/litellm/prompt_type.py]() |

## Prompt Templates for Code Summarization

DAILA uses specialized prompt templates to guide AI models in generating useful summaries. These templates are tailored for different prompting strategies.

### Few-Shot Summarization Template

The few-shot approach provides examples to help the model understand the expected output format:

```
# Task
You are decompiled C expert that summarizes code. When given code, you summarize at a high level what the function does
and you identify if known algorithms are used in the function.

You eventually respond with a valid json. As an example:
## Answer 
{
    "summary": "This function computes the fibonacci sequence. It takes an integer as an argument and returns the fibonacci number at that index.",
    "algorithms": ["fibonacci"]
}
```

This template includes an example if few-shot prompting is enabled, followed by the actual decompiled code to summarize.

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:85-124]()

### Chain-of-Thought Summarization Template

For more complex functions, DAILA also offers a Chain-of-Thought (COT) approach:

```
# TASK
Identify and behave as three different experts that are appropriate to answering this question.

All experts will be asked to summarizes the code. When given code, they summarize at a high level what the function does
and identify if known algorithms are used in the function.
```

This template guides the model through a process of multi-expert reasoning, ultimately arriving at a consensus summary.

Sources: [dailalib/api/litellm/prompts/cot_prompts.py:205-257]()

## Response Processing

When the AI model returns a summary, DAILA processes it and creates a comment for the function.

### Response Format

The AI model returns a JSON structure with the following fields:

```json
{
    "summary": "This function implements a binary search algorithm on a sorted array. It takes a target value and searches for it by repeatedly dividing the search space in half.",
    "algorithms": ["binary search"]
}
```

### Comment Creation Process

```mermaid
sequenceDiagram
    participant P as "Prompt.query_model()"
    participant AI as "AI Model"
    participant CF as "comment_function()"
    participant DI as "DecompilerInterface"
    
    P->>AI: Send formatted prompt
    AI->>P: Return JSON response
    P->>CF: Call with result, function, api
    CF->>CF: Process JSON response
    CF->>DI: Create Comment object
    CF->>DI: Add to comments[function.addr]
    Note over DI: Function now has summary comment
```

Sources: [dailalib/api/litellm/prompts/prompt.py:186-194]()

The `comment_function()` method processes the AI response and adds it as a comment to the function:

1. It checks if there's an existing comment for the function
2. If there is, it appends the new summary to it
3. If not, it creates a new comment
4. The comment is stored in the decompiler interface's comments dictionary

## Example Output

Here's what a typical code summarization looks like when added to a decompiled function:

```
/*
Summary: This function implements a quick sort algorithm to sort an array of integers. 
It selects a pivot element, partitions the array around the pivot, and then recursively 
sorts the sub-arrays.

Algorithms: ["quick sort"]
*/
```

This comment provides immediate insights into the function's purpose and the algorithm it implements, making it easier for reverse engineers to understand the code at a glance.

## Practical Usage

Code summarization can be particularly valuable in several reverse engineering scenarios:

| Scenario | Benefit |
|----------|---------|
| Large Codebases | Quickly understand the purpose of numerous functions |
| Complex Algorithms | Identify known algorithms without manual analysis |
| Legacy Code | Generate documentation for undocumented functions |
| Malware Analysis | Understand functionality without running the code |
| Team Collaboration | Share insights about code functionality |

By leveraging AI to generate these summaries, DAILA significantly reduces the cognitive load in understanding decompiled code, allowing reverse engineers to focus on more complex analytical tasks.

---

# Page: Vulnerability Detection

# Vulnerability Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This document describes the vulnerability detection capabilities of DAILA. The system leverages large language models to analyze decompiled functions and identify potential security vulnerabilities. For information about other AI-assisted code analysis features, see [Function and Variable Renaming](#6.1), [Code Summarization](#6.2), and [Man Page Generation and Source Identification](#6.4).

## Overview

DAILA's vulnerability detection feature allows reverse engineers to quickly identify potential security issues in decompiled code. The system uses specialized prompts to instruct LLMs to analyze code for vulnerabilities, prioritize the most critical issues, and provide detailed explanations of the problems found.

```mermaid
flowchart TD
    User["User"] --> |"Selects function"| DecompFunc["Decompiled Function"]
    DecompFunc --> |"Right-click > Find Vulnerabilities"| DAILAPlugin["DAILA Plugin"]
    DAILAPlugin --> |"Prepares function context"| AIQuery["AI Query"]
    AIQuery --> |"Formats with vulnerability template"| Prompt["Vulnerability Prompt"]
    Prompt --> |"Sends to LLM"| LLM["Large Language Model"]
    LLM --> |"Returns analysis"| Response["Vulnerability Analysis"]
    Response --> |"Processes results"| CommentVuln["comment_vulnerability()"]
    CommentVuln --> |"Formats as comment"| FormattedCmt["Formatted Comment"]
    FormattedCmt --> |"Adds to decompiler"| DecompFunc
```

Sources: [dailalib/api/litellm/prompts/prompt.py:197-231]()

## Implementation Details

### Prompt System

DAILA uses two types of prompts for vulnerability detection:

1. **Few-Shot Prompt**: A straightforward prompt with an example to guide the model.
2. **Chain-of-Thought (COT) Prompt**: A more complex prompt that simulates three different experts analyzing the code.

Both prompts instruct the model to:
- Identify only the most important vulnerabilities (ignoring minor issues like resource leaks)
- Include line numbers for each vulnerability
- Provide a detailed description explaining each issue
- Return results in a specific JSON format

```mermaid
flowchart LR
    subgraph "Vulnerability Detection Prompts"
        FewShot["Few-Shot Vulnerability Prompt"] --> |"Includes example"| SimplePrompt["Simple vulnerability analysis"]
        COT["Chain-of-Thought Vulnerability Prompt"] --> |"Simulates experts"| ExpertPrompt["Multi-expert vulnerability analysis"]
    end
    
    subgraph "Common Elements"
        VulnFormat["JSON Response Format"]
        LineNumbers["Line Number Tracking"]
        Description["Detailed Vulnerability Description"]
    end
    
    FewShot & COT --> VulnFormat & LineNumbers & Description
    
    subgraph "Response Processing"
        VulnResponse["AI Response"] --> VulnJSON["Parsed JSON"] 
        VulnJSON --> |"comment_vulnerability()"| FormattedComment["Formatted Comment"]
    end
```

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:171-280](), [dailalib/api/litellm/prompts/cot_prompts.py:314-441]()

### Expected Response Format

The vulnerability detection system expects the AI to return a JSON object with specific fields:

| Field | Type | Description |
|-------|------|-------------|
| `vulnerabilities` | Array of strings | List of vulnerabilities with line numbers (e.g., "buffer-overflow (10-11)") |
| `description` | String | Detailed explanation of each vulnerability and its potential impact |

Example response:
```json
{
    "vulnerabilities": ["buffer-overflow (47-50)", "use-after-free (62-73)"],
    "description": "The code contains a buffer overflow vulnerability at lines 47-50 where user input is used without validation for memory allocation. Additionally, there is a use-after-free issue at lines 62-73 where memory is freed but potentially accessed in subsequent iterations."
}
```

Sources: [dailalib/api/litellm/prompts/prompt.py:197-231](), [dailalib/api/litellm/prompts/few_shot_prompts.py:171-180]()

### Response Processing

When the AI returns its analysis, the `comment_vulnerability` method processes the response:

1. Extracts the vulnerability list and description from the JSON
2. Formats them into a human-readable comment
3. Adjusts line numbers in the comment to account for the new comment lines
4. Adds the formatted comment to the decompiled function

```mermaid
sequenceDiagram
    participant DAILA as "DAILA Plugin"
    participant Prompt as "Prompt System"
    participant LLM as "LLM API"
    participant CommentVuln as "comment_vulnerability()"
    participant Decompiler as "Decompiler Interface"
    
    DAILA->>Prompt: Call with decompiled function
    Prompt->>LLM: Send vulnerability detection prompt
    LLM-->>Prompt: Return vulnerability analysis (JSON)
    Prompt->>CommentVuln: Process result
    
    CommentVuln->>CommentVuln: Format vulnerabilities into sections
    CommentVuln->>CommentVuln: Adjust line numbers
    CommentVuln->>Decompiler: Create and add comment
    Decompiler-->>DAILA: Update decompiled view
```

Sources: [dailalib/api/litellm/prompts/prompt.py:197-231]()

## Usage Example

When a user wants to detect vulnerabilities in a function:

1. The user selects a decompiled function in their decompiler interface
2. Right-clicks and selects the "Find Vulnerabilities" option from the DAILA context menu
3. DAILA sends the function's decompiled code to the configured LLM with the vulnerability detection prompt
4. The LLM analyzes the code and returns potential vulnerabilities
5. DAILA processes the response and adds a formatted comment to the function

The resulting comment typically looks like:

```
Vulnerabilities:
- buffer-overflow (47-50)
- use-after-free (62-73)

Vuln Analysis:
The code contains a buffer overflow vulnerability where user input from argv[1] 
is used directly to allocate memory without validation. Additionally, there is a 
use-after-free issue where objects are freed but potentially accessed in subsequent 
loop iterations.
```

## Technical Details

### Prompt Template

The vulnerability detection prompt instructs the AI to behave as a "decompiled C expert" who can identify vulnerabilities in code. It emphasizes focusing only on important issues and ignoring minor problems like resource leaks.

The few-shot prompt includes an example to demonstrate the expected analysis format, while the chain-of-thought prompt simulates three different experts (typically a C/C++ programming expert, a reverse engineering expert, and a cybersecurity analyst) analyzing the code from different perspectives.

### Line Number Adjustment

When adding vulnerability comments to a function, DAILA automatically adjusts the line numbers referenced in the comment to account for the added comment lines. This ensures that line number references in the vulnerability description remain accurate after the comment is inserted.

```
// Find all the line numbers in the comment of form 'lines 23-24' or '-23' or '23-'
nums = set(re.findall("lines (\d+)", rendered)) | set(re.findall("-(\d+)", rendered)) | \
    set(re.findall("(\d+)-", rendered))
// replace the largest digit numbers first
sorted_nums = sorted(nums, key=lambda x: int(x), reverse=True)
for num in sorted_nums:
    _n = int(num, 0)
    new_num = str(_n + bs_cmt_lines - 2)
    rendered = rendered.replace(num, new_num)
```

Sources: [dailalib/api/litellm/prompts/prompt.py:222-229]()

### Integration with Decompiler Interface

The vulnerability detection feature integrates with the decompiler through DAILA's DecompilerInterface abstraction. When a vulnerability comment is created, it's added to the function at the appropriate address through this interface.

The comment is created as a structured Comment object with:
- The address of the function
- The formatted vulnerability analysis text
- A reference to the function address

Sources: [dailalib/api/litellm/prompts/prompt.py:212-217]()

## Best Practices

1. **Verify Results**: Always manually verify the vulnerabilities identified by the AI, as false positives or missed vulnerabilities are possible.

2. **Use with Complex Functions**: The vulnerability detection feature is most valuable for complex functions where manual inspection might miss subtle issues.

3. **Combine with Other Features**: For comprehensive analysis, use vulnerability detection alongside other DAILA features like code summarization and variable renaming.

4. **Provide Context**: The more context available to the AI (such as surrounding functions or full program understanding), the more accurate its vulnerability detection will be.

---

# Page: Man Page Generation and Source Identification

# Man Page Generation and Source Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This document details two essential reverse engineering assistance features in DAILA: Man Page Generation and Source Identification. These capabilities help reverse engineers understand library functions and identify potential sources of decompiled code. For other AI capabilities such as function renaming or vulnerability detection, see [AI Capabilities](#6).

## Overview

```mermaid
flowchart LR
    subgraph "User Interaction"
        User["Reverse Engineer"]
        Code["Decompiled Function"]
    end

    subgraph "DAILA Features"
        ManGen["Man Page Generation"]
        SourceID["Source Identification"]
    end

    subgraph "Output"
        ManDoc["Function Documentation"]
        SourceLink["Source Code Link"]
    end

    User -->|"Selects function/line"| Code
    Code -->|"Input to"| ManGen
    Code -->|"Input to"| SourceID
    ManGen -->|"Produces"| ManDoc
    SourceID -->|"Produces"| SourceLink
    ManDoc -->|"Added as comment"| Code
    SourceLink -->|"Added as comment"| Code
```

Sources: [dailalib/api/litellm/prompts/prompt.py:234-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:126-169](), [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

## Man Page Generation

### Purpose and Functionality

The Man Page Generation feature creates documentation for standard library or well-known functions identified in decompiled code. This helps reverse engineers quickly understand the purpose, parameters, and return values of functions without having to look them up separately.

When a function is selected, DAILA prompts an LLM to generate a man page-style documentation that includes:
- Function name
- Arguments and their types
- Return type
- Function description

This information is then added as a comment in the decompiler interface.

### Implementation

```mermaid
sequenceDiagram
    participant User as "User"
    participant DecompUI as "Decompiler Interface"
    participant Prompt as "Prompt System"
    participant LLM as "LiteLLMAIAPI"
    participant Response as "Response Handler"
    
    User->>DecompUI: Select line with function call
    DecompUI->>Prompt: Pass line context and function
    Prompt->>Prompt: Load MAN_PAGE template
    Prompt->>LLM: Send template with context
    LLM->>Response: Return man page JSON
    Response->>Response: Format man page text
    Response->>DecompUI: Add as comment at address
    DecompUI->>User: Display documentation
```

Sources: [dailalib/api/litellm/prompts/prompt.py:234-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

### Man Page Prompt Structure

The Man Page generation uses a specific prompt template that instructs the LLM to focus on the selected function call and generate appropriate documentation. The system attempts to determine if the function is from a standard library or well-known API and only generates documentation for those functions, not for user-defined functions.

```mermaid
flowchart TD
    subgraph "Man Page Prompt Components"
        Task["Task Definition"]
        Context["Function Context"]
        Focus["Line Focus"]
        Format["Response Format"]
    end

    subgraph "Prompt Assembly"
        Template["MAN_PAGE Template"]
    end

    subgraph "LLM Processing"
        Analysis["Function Analysis"]
        Documentation["Documentation Generation"]
    end

    Task -->|"Defines task"| Template
    Context -->|"Provides"| Template
    Focus -->|"Highlights"| Template
    Format -->|"Specifies"| Template
    
    Template -->|"Sent to"| Analysis
    Analysis -->|"Produces"| Documentation
    Documentation -->|"JSON Format"| Result["Result JSON"]
```

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

### Response Handling

When the LLM responds with a man page, DAILA processes the response through the `comment_man_page` method. This method:

1. Extracts the function name, arguments, return value, and description
2. Formats them into a readable man page format
3. Adds the formatted text as a comment at the selected location
4. Handles existing comments by appending to them rather than overwriting

Sources: [dailalib/api/litellm/prompts/prompt.py:234-255]()

### Example Man Page Response

The following table shows the structure of a typical man page response from the LLM:

| Field | Description | Example |
|-------|-------------|---------|
| function | Name of the function | "snprintf" |
| args | List of arguments with types | ["str (char *)", "size (size_t)", "format (const char *)", "..."] |
| return | Return type | "int" |
| description | Function description | "The snprintf() function formats and stores a series of characters..." |

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:362-367]()

## Source Identification

### Purpose and Functionality

The Source Identification feature attempts to identify the original source code repository or library from which a decompiled function might have originated. This helps reverse engineers:

1. Find reference implementations
2. Understand the broader context of the function
3. Identify potential license implications

### Implementation

```mermaid
sequenceDiagram
    participant User as "User"
    participant DecompUI as "Decompiler Interface"
    participant Prompt as "Prompt System"
    participant LLM as "LiteLLMAIAPI"
    participant Response as "Response Handler"
    
    User->>DecompUI: Select function
    DecompUI->>Prompt: Pass function code
    Prompt->>Prompt: Load IDENTIFY_SOURCE template
    Prompt->>LLM: Send decompiled function
    LLM->>Response: Return source identification
    Response->>Response: Format source information
    Response->>DecompUI: Add as function comment
    DecompUI->>User: Display source information
```

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:126-169](), [dailalib/api/litellm/prompts/cot_prompts.py:259-311]()

### Source Identification Approaches

DAILA supports two approaches for source identification:

1. **Few-Shot Prompting**: Provides examples of how to identify sources to guide the LLM
2. **Chain-of-Thought (COT) Prompting**: Uses a multi-expert reasoning approach for more challenging identifications

The system is designed to be conservative in its identifications, providing source information only when there is high confidence.

```mermaid
flowchart TD
    subgraph "Source Identification Methods"
        FewShot["Few-Shot Prompting"]
        COT["Chain-of-Thought"]
    end

    subgraph "Input Processing"
        Function["Decompiled Function"]
        Analysis["Code Pattern Analysis"]
    end

    subgraph "Output Generation"
        SourceRepo["Source Repository Link"]
        Version["Version Information"]
        Empty["Empty Response (Uncertain)"]
    end

    Function -->|"Analyzed by"| FewShot & COT
    FewShot -->|"Performs"| Analysis
    COT -->|"Performs multi-expert"| Analysis
    
    Analysis -->|"High confidence"| SourceRepo
    Analysis -->|"When available"| Version
    Analysis -->|"Low confidence"| Empty
    
    SourceRepo & Version -->|"Combined in"| Result["Result JSON"]
```

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:126-169](), [dailalib/api/litellm/prompts/cot_prompts.py:259-311]()

### Example Source Identification Response

The following table shows the structure of a typical source identification response:

| Field | Description | Example |
|-------|-------------|---------|
| link | URL to the source repository | "https://www.gnu.org/software/coreutils/" |
| version | Version information (when available) | "5.10" or empty string |

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:133-136]()

## Integration with DAILA

### Context Menu Integration

Both Man Page Generation and Source Identification are exposed through the DAILA context menu in supported decompilers. Man Page Generation is typically triggered by right-clicking on a specific line containing a function call, while Source Identification is triggered by right-clicking on a function.

### Prompt System Integration

```mermaid
flowchart TD
    subgraph "DAILA Components"
        PromptSystem["PromptSystem"]
        LiteLLMAIAPI["LiteLLMAIAPI"]
        DecompilerInterface["DecompilerInterface"]
    end
    
    subgraph "Prompt Templates"
        FewShotTemplates["FewShotTemplates"]
        COTTemplates["COTTemplates"]
    end
    
    subgraph "Task-Specific Prompts"
        IDENTIFY_SOURCE["IDENTIFY_SOURCE Prompt"]
        MAN_PAGE["MAN_PAGE Prompt"]
    end
    
    subgraph "Response Handlers"
        comment_man_page["comment_man_page"]
        comment_function["comment_function"]
    end
    
    PromptSystem -->|"Contains"| FewShotTemplates & COTTemplates
    FewShotTemplates -->|"Defines"| IDENTIFY_SOURCE & MAN_PAGE
    COTTemplates -->|"Defines COT version of"| IDENTIFY_SOURCE & MAN_PAGE
    
    IDENTIFY_SOURCE -->|"Uses"| comment_function
    MAN_PAGE -->|"Uses"| comment_man_page
    
    comment_man_page & comment_function -->|"Update"| DecompilerInterface
    LiteLLMAIAPI -->|"Manages"| PromptSystem
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-255](), [dailalib/api/litellm/prompts/few_shot_prompts.py:126-169](), [dailalib/api/litellm/prompts/few_shot_prompts.py:282-381]()

### Handling Multiple Decompilers

DAILA's Man Page Generation and Source Identification work across all supported decompilers (IDA Pro, Ghidra, Binary Ninja, and angr-management) through the DecompilerInterface abstraction layer. This ensures consistent functionality regardless of the decompiler being used.

## Configuration and Customization

Both features can be configured through DAILA's general configuration system:

1. **Model Selection**: Different LLMs may have different capabilities in generating accurate man pages or identifying sources
2. **Prompt Style**: Choose between Few-Shot and Chain-of-Thought approaches
3. **Context Collection**: Controls how much context from the surrounding code is included

## Limitations

While these features provide valuable assistance, they have some inherent limitations:

1. **Source Identification Accuracy**: Depends on how distinctive the code patterns are and the LLM's knowledge base
2. **Library Coverage**: Man page generation is most accurate for common libraries and standard functions
3. **LLM Knowledge Cutoff**: The LLM may not be aware of libraries or functions released after its training cutoff date

## Practical Usage

### When to Use Man Page Generation

- When encountering unfamiliar library functions
- When you need to quickly understand a function's parameters and return values
- When analyzing complex APIs with many parameters

### When to Use Source Identification

- When analyzing potential open source components
- When trying to find documentation for complex algorithms
- When determining the provenance of code for legal or security analysis

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/binsync_plugin/__init__.py](dailalib/binsync_plugin/__init__.py)
- [dailalib/binsync_plugin/ai_bs_user.py](dailalib/binsync_plugin/ai_bs_user.py)
- [dailalib/binsync_plugin/openai_bs_user.py](dailalib/binsync_plugin/openai_bs_user.py)
- [dailalib/binsync_plugin/varmodel_bs_user.py](dailalib/binsync_plugin/varmodel_bs_user.py)

</details>



## Purpose and Scope

This document covers advanced features and integrations available in DAILA beyond its core functionality. The main focus of this page is on the BinSync integration, which enables collaborative reverse engineering with AI assistance. For information about core AI capabilities and basic decompiler integration, see [AI Capabilities](#6) and [Decompiler Integration](#5).

## BinSync Integration

### Overview

BinSync is a collaborative reverse engineering framework that allows multiple analysts to work simultaneously on the same binary. DAILA extends this capability by providing specialized AI users that can analyze code and suggest improvements automatically, working alongside human analysts in the BinSync environment.

```mermaid
graph TD
    subgraph "BinSync Framework"
        BSController["BSController"]
        GitClient["Git Client"]
        State["State Objects"]
    end
    
    subgraph "DAILA BinSync Integration"
        AIBSUser["AIBSUser Base Class"]
        OpenAIBSUser["OpenAIBSUser"]
        VARModelBSUser["VARModelBSUser"]
        add_ai_user_to_project["add_ai_user_to_project()"]
    end
    
    subgraph "DAILA Core"
        LiteLLMAIAPI["LiteLLMAIAPI"]
        VariableRenamingAPI["VariableRenamingAPI"]
    end
    
    AIBSUser --> BSController
    OpenAIBSUser --> AIBSUser
    VARModelBSUser --> AIBSUser
    
    add_ai_user_to_project --> OpenAIBSUser
    add_ai_user_to_project --> VARModelBSUser
    
    OpenAIBSUser --> LiteLLMAIAPI
    VARModelBSUser --> VariableRenamingAPI
    
    BSController --> GitClient
    BSController --> State
```

Sources: [dailalib/binsync_plugin/__init__.py](), [dailalib/binsync_plugin/ai_bs_user.py](), [dailalib/binsync_plugin/openai_bs_user.py](), [dailalib/binsync_plugin/varmodel_bs_user.py]()

### AI BinSync User Types

DAILA provides multiple types of AI users that can be added to a BinSync project:

| User Type | Class | Default Username | Purpose |
|-----------|-------|------------------|---------|
| Base AI User | `AIBSUser` | `ai_user` | Abstract base class for AI-powered BinSync users |
| OpenAI User | `OpenAIBSUser` | `chatgpt_user` | Uses OpenAI models for function renaming, source identification, summarization, etc. |
| VarBERT User | `VARModelBSUser` | `varmodel_user` | Specializes in variable renaming using VarBERT model |

Sources: [dailalib/binsync_plugin/ai_bs_user.py:26-30](), [dailalib/binsync_plugin/openai_bs_user.py:12-13](), [dailalib/binsync_plugin/varmodel_bs_user.py:10-11]()

## Using BinSync AI Users

### Adding an AI User to a Project

The main entry point for adding an AI user to a BinSync project is the `add_ai_user_to_project()` function:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AddFunc as "add_ai_user_to_project()"
    participant AIUser as "AI User Object"
    participant BinSync as "BinSync Controller"
    participant AI as "AI Backend"
    
    User->>AddFunc: "Call with params"
    
    alt headless mode
        AddFunc->>AddFunc: "_headlessly_add_ai_user()"
    else interactive mode
        alt model is GPT or None
            AddFunc->>AIUser: "Create OpenAIBSUser"
        else model is VARModel
            AddFunc->>AIUser: "Create VARModelBSUser"
        end
        
        AddFunc->>AIUser: "add_ai_user_to_project()"
        AIUser->>AIUser: "_collect_decompiled_functions()"
        AIUser->>BinSync: "get_state()"
        AIUser->>AIUser: "_query_and_commit_changes()"
        
        loop for each function
            AIUser->>AI: "Query AI for suggestions"
            AI-->>AIUser: "Return suggestions"
            AIUser->>BinSync: "commit_state()"
        end
        
        AIUser->>BinSync: "push()"
    end
```

Sources: [dailalib/binsync_plugin/__init__.py:11-34](), [dailalib/binsync_plugin/ai_bs_user.py:88-106]()

### Key Parameters

When adding an AI user to a project, you can customize its behavior with these parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `openai_api_key` | str | API key for OpenAI (or compatible) service |
| `binary_path` | Path | Path to the binary being analyzed |
| `bs_proj_path` | Path | Path to the BinSync project (optional) |
| `username` | str | Username for the AI user (defaults to type-specific default) |
| `base_on` | str | Username to base AI changes on (optional) |
| `headless` | bool | Whether to run in headless mode |
| `model` | str | Model to use (e.g., "gpt-4", "VARModel") |
| `range_str` | str | Range of addresses to analyze (format: "start-end") |

Sources: [dailalib/binsync_plugin/__init__.py:11-34](), [dailalib/binsync_plugin/ai_bs_user.py:31-44]()

## Implementation Details

### Function Analysis Process

The process of analyzing and improving functions through the BinSync AI integration follows these steps:

1. Collection of decompiled functions that meet size criteria
2. Filtering functions based on address range (if specified)
3. AI analysis of each function
4. Committing changes to the BinSync state
5. Pushing changes to the BinSync repository

```mermaid
flowchart TD
    Start["Add AI User to Project"] --> CollectFuncs["_collect_decompiled_functions()"]
    CollectFuncs --> FilterSize["Filter by Function Size"]
    FilterSize --> FilterRange["Filter by Address Range"]
    FilterRange --> Decompile["Decompile Functions"]
    Decompile --> QueryAI["Query AI for Each Function"]
    
    subgraph "AI Analysis"
        QueryAI --> RenameFunc["Rename Function"]
        QueryAI --> IDSource["Identify Source"]
        QueryAI --> Summarize["Summarize Function"]
        QueryAI --> RenameVars["Rename Variables"]
        QueryAI --> RetypeVars["Retype Variables"]
        QueryAI --> FindVulns["Find Vulnerabilities"]
    end
    
    RenameFunc & IDSource & Summarize & RenameVars & RetypeVars & FindVulns --> CommitState["Commit State to BinSync"]
    CommitState --> Push["Push Changes"]
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py:109-154](), [dailalib/binsync_plugin/ai_bs_user.py:156-185]()

### OpenAI-Specific AI Commands

The `OpenAIBSUser` class implements the following AI commands for decompiled functions:

| Command | Description | Effect |
|---------|-------------|--------|
| `RENAME_FUNCS_CMD` | Suggests better function names | Updates function names in BinSync state |
| `ID_SOURCE_CMD` | Identifies potential source code origin | Adds comment with source information |
| `SUMMARIZE_CMD` | Summarizes function purpose | Adds comment with summary |
| `RENAME_VARS_CMD` | Suggests better variable names | Updates variable names in BinSync state |
| `RETYPE_VARS_CMD` | Suggests better variable types | Updates variable types in BinSync state |
| `FIND_VULN_CMD` | Identifies potential vulnerabilities | Adds comment with vulnerability information |

Sources: [dailalib/binsync_plugin/openai_bs_user.py:19-129]()

### VARModel-Specific Functionality

The `VARModelBSUser` class focuses specifically on variable renaming:

```mermaid
sequenceDiagram
    participant VARUser as "VARModelBSUser"
    participant VarAPI as "VariableRenamingAPI"
    participant State as "BinSync State"
    
    VARUser->>VarAPI: "predict_variable_names(decompilation, func)"
    VarAPI-->>VARUser: "Return updated_func"
    
    alt updated_func is not None
        VARUser->>VARUser: "Count changes"
        VARUser->>State: "set_function(updated_func)"
    end
```

Sources: [dailalib/binsync_plugin/varmodel_bs_user.py:10-40]()

## Headless Mode Operation

DAILA supports running the BinSync AI integration in headless mode, which is useful for automated processing without a GUI. This is implemented by spawning a separate Python process:

```mermaid
sequenceDiagram
    participant Caller as "Calling Code"
    participant HeadlessFunc as "_headlessly_add_ai_user()"
    participant Subprocess as "Python Subprocess"
    participant MainFunc as "_headless_main()"
    participant AddFunc as "add_ai_user_to_project()"
    
    Caller->>HeadlessFunc: "Call with parameters"
    HeadlessFunc->>HeadlessFunc: "Prepare command-line arguments"
    HeadlessFunc->>Subprocess: "Launch Python subprocess"
    Subprocess->>MainFunc: "Execute script with arguments"
    MainFunc->>AddFunc: "Call with parsed arguments"
    AddFunc-->>MainFunc: "Return"
    MainFunc-->>Subprocess: "Exit"
    Subprocess-->>HeadlessFunc: "Return subprocess handle"
    HeadlessFunc-->>Caller: "Return subprocess handle"
```

Sources: [dailalib/binsync_plugin/__init__.py:37-63](), [dailalib/binsync_plugin/__init__.py:66-85]()

## Implementation Considerations

### Function Size Limitations

The BinSync AI integration applies size filters to functions to ensure efficient processing:

- Minimum function size: 0xFF (255) bytes
- Maximum function size: 0xFFFF (65,535) bytes

Functions outside this range are skipped during analysis.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:27-28](), [dailalib/binsync_plugin/ai_bs_user.py:164-165]()

### Token Length Management

For large functions, DAILA ensures that the decompiled code fits within token limits of the language models:

```python
decompiled_functions[func.addr] = (LiteLLMAIAPI.fit_decompilation_to_token_max(decompilation), func)
```

This uses the `fit_decompilation_to_token_max` method from the LiteLLMAIAPI to truncate or optimize decompiled code to fit within token limits.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:151]()

### Batch Processing and Progress Updates

The integration supports progress tracking through callback functions and processes functions in batches to avoid overwhelming the BinSync repository with many small commits:

```python
update_amt_per_func = math.ceil(100 / len(valid_funcs))
callback_stub = self._progress_callback if self._progress_callback is not None else lambda x: x
for func_addr in tqdm(valid_funcs, desc=f"Decompiling {len(valid_funcs)} functions for analysis..."):
    # Function processing...
    callback_stub(update_amt_per_func)
```

The integration commits changes to the BinSync repository periodically during processing rather than waiting until all functions are processed.

Sources: [dailalib/binsync_plugin/ai_bs_user.py:127-183]()

---

# Page: BinSync Integration

# BinSync Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/binsync_plugin/__init__.py](dailalib/binsync_plugin/__init__.py)
- [dailalib/binsync_plugin/ai_bs_user.py](dailalib/binsync_plugin/ai_bs_user.py)
- [dailalib/binsync_plugin/ai_user_config_ui.py](dailalib/binsync_plugin/ai_user_config_ui.py)
- [dailalib/binsync_plugin/openai_bs_user.py](dailalib/binsync_plugin/openai_bs_user.py)
- [dailalib/binsync_plugin/varmodel_bs_user.py](dailalib/binsync_plugin/varmodel_bs_user.py)

</details>



## Purpose and Scope

This page documents how DAILA integrates with BinSync, a collaborative reverse engineering framework. This integration allows reverse engineers to add AI-powered analysis to their BinSync projects, enabling automated function renaming, variable renaming, code summarization, and other AI-assisted capabilities within a collaborative workflow. The integration creates special AI users in BinSync projects that analyze decompiled code and commit improvements back to the shared repository.

## Overview

BinSync integration in DAILA allows teams to leverage AI capabilities within their collaborative reverse engineering projects. The integration creates AI users that can analyze decompiled functions and propose improvements such as better names for functions and variables, code summarization, source code identification, and vulnerability detection.

```mermaid
graph TD
    subgraph "DAILA BinSync Integration"
        AI_User["AI User System"]
        Config["Configuration UI"]
    end

    subgraph "AI Backends"
        LLM["Large Language Models"]
        VarBERT["Variable Renaming Model"]
    end

    subgraph "BinSync Framework"
        BS_Repo["BinSync Repository"]
        BS_State["BinSync State"]
        BS_Controller["BSController"]
    end

    AI_User --> BS_Controller
    AI_User --> LLM
    AI_User --> VarBERT
    Config --> AI_User
    BS_Controller --> BS_Repo
    BS_Controller --> BS_State
    AI_User --> BS_State
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py](), [dailalib/binsync_plugin/openai_bs_user.py](), [dailalib/binsync_plugin/__init__.py]()

## Architecture

The BinSync integration in DAILA is built around the concept of AI users that participate in collaborative reverse engineering projects. These AI users analyze decompiled code and commit improvements back to the shared repository.

```mermaid
classDiagram
    class AIBSUser {
        +__init__(openai_api_key, binary_path, bs_proj_path, username, etc.)
        +add_ai_user_to_project()
        +_collect_decompiled_functions()
        +_query_and_commit_changes()
        +commit_ai_changes_to_state()
        +run_all_ai_commands_for_dec()
    }

    class OpenAIBSUser {
        +DEFAULT_USERNAME = "chatgpt_user"
        +__init__()
        +run_all_ai_commands_for_dec()
    }

    class VARModelBSUser {
        +DEFAULT_USERNAME = "varmodel_user"
        +__init__()
        +run_all_ai_commands_for_dec()
    }

    class AIUserConfigDialog {
        +__init__(controller)
        +_init_widgets()
        +threaded_add_ai_user_to_project()
    }

    AIBSUser <|-- OpenAIBSUser
    AIBSUser <|-- VARModelBSUser
    AIUserConfigDialog ..> AIBSUser : creates
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py](), [dailalib/binsync_plugin/openai_bs_user.py](), [dailalib/binsync_plugin/varmodel_bs_user.py](), [dailalib/binsync_plugin/ai_user_config_ui.py]()

### Core Components

1. **AIBSUser**: Base class for all AI users in BinSync integration
2. **OpenAIBSUser**: Implementation using Large Language Models (e.g., GPT-4, GPT-3.5)
3. **VARModelBSUser**: Implementation using VARModel for specialized variable renaming
4. **AIUserConfigDialog**: GUI dialog for configuring AI users

## Workflow

The following sequence diagram illustrates the workflow of adding an AI user to a BinSync project:

```mermaid
sequenceDiagram
    participant User
    participant ConfigDialog as "AIUserConfigDialog"
    participant AIUser as "AIBSUser/OpenAIBSUser/VARModelBSUser"
    participant BSController as "BSController"
    participant LLM as "LiteLLMAIAPI"

    User->>ConfigDialog: Open configuration dialog
    ConfigDialog->>User: Show configuration options
    User->>ConfigDialog: Set model, API key, username, etc.
    ConfigDialog->>AIUser: Create AI user instance
    AIUser->>BSController: Connect to BinSync project
    AIUser->>AIUser: add_ai_user_to_project()
    AIUser->>AIUser: _collect_decompiled_functions()
    loop For each function
        AIUser->>BSController: Decompile function
        BSController-->>AIUser: Return decompilation
    end
    AIUser->>AIUser: _query_and_commit_changes()
    loop For each function
        AIUser->>LLM: Query for improvements
        LLM-->>AIUser: Return suggestions
        AIUser->>BSController: Commit changes
    end
    BSController->>BSController: Push changes to repository
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py:82-106](), [dailalib/binsync_plugin/ai_user_config_ui.py:151-172]()

## AI User Types

DAILA supports multiple AI user types for BinSync integration, each specializing in different types of analysis:

### OpenAI-based User

The OpenAIBSUser leverages LLMs through the LiteLLMAIAPI to perform various analyses on decompiled code:

```mermaid
graph TD
    subgraph "OpenAIBSUser"
        OAIBS["OpenAIBSUser.run_all_ai_commands_for_dec()"]
    end

    subgraph "AI Commands"
        RF["RENAME_FUNCS_CMD"]
        RV["RENAME_VARS_CMD"]
        RT["RETYPE_VARS_CMD"]
        SUM["SUMMARIZE_CMD"]
        SRC["ID_SOURCE_CMD"]
        VUL["FIND_VULN_CMD"]
        ASK["ANSWER_QUESTION_CMD"]
    end

    OAIBS --> RF
    OAIBS --> RV
    OAIBS --> RT
    OAIBS --> SUM
    OAIBS --> SRC
    OAIBS --> VUL
    OAIBS --> ASK

    RF --> Functions["Function Names"]
    RV --> Variables["Variable Names"]
    RT --> Types["Variable Types"]
    SUM --> Summary["Function Summary"]
    SRC --> Source["Source Code Origin"]
    VUL --> Vulnerabilities["Vulnerability Detection"]
    ASK --> Answers["Question Answers"]
```

Sources: [dailalib/binsync_plugin/openai_bs_user.py:19-129]()

### VARModel-based User

The VARModelBSUser specializes in variable renaming using a dedicated neural model:

```mermaid
graph TD
    VARMBS["VARModelBSUser.run_all_ai_commands_for_dec()"]
    VARMBS --> VAPI["VariableRenamingAPI.predict_variable_names()"]
    VAPI --> UpdatedFunc["Updated Function with Better Variable Names"]
    UpdatedFunc --> BSState["BinSync State"]
```

Sources: [dailalib/binsync_plugin/varmodel_bs_user.py:27-40]()

## Configuration Options

The AI user configuration dialog provides the following options:

| Option | Description | Default Value |
| ------ | ----------- | ------------- |
| AI Model | Selection of AI model (GPT-4, GPT-3.5-turbo, VARModel) | "gpt-4" |
| API Key | OpenAI API key | Environment variable "OPENAI_API_KEY" |
| Username | Username for the AI user in BinSync | "{current_user}_{ai_user_type}" |
| Binary Path | Path to the binary being analyzed | Current binary path |
| Base On | User to base AI changes on | Empty (current decompiler state) |
| View Range | Range of functions to analyze (format: "start_addr-end_addr") | Empty (all functions) |

Sources: [dailalib/binsync_plugin/ai_user_config_ui.py:24-172]()

## Using BinSync Integration

### Adding an AI User via GUI

To add an AI user to a BinSync project through the GUI:

1. Open the AIUserConfigDialog
2. Select the AI model
3. Enter your API key (for OpenAI models)
4. Customize the username if desired
5. Verify or update the binary path
6. Optionally select a user to base changes on
7. Optionally set a view range to limit analysis
8. Click "OK" to start the AI user

### Adding an AI User Programmatically

To add an AI user programmatically, use the `add_ai_user_to_project` function:

```python
from dailalib.binsync_plugin import add_ai_user_to_project

add_ai_user_to_project(
    openai_api_key="your-api-key",
    binary_path="/path/to/binary",
    bs_proj_path="/path/to/binsync/project",
    username="my_ai_user",
    base_on="another_user",  # Optional
    model="gpt-4"  # Optional
)
```

Sources: [dailalib/binsync_plugin/__init__.py:11-34]()

## Implementation Details

### Function Collection

The AI user collects decompiled functions within size limits for analysis:

```mermaid
flowchart TD
    Start["_collect_decompiled_functions()"]
    GetFuncs["Get all functions from controller"]
    Filter["Filter functions by size"]
    Loop["For each valid function"]
    CheckRange["Check if in analysis range"]
    Decompile["Decompile the function"]
    AddToDict["Add to decompiled_functions dict"]
    End["Return decompiled_functions"]

    Start --> GetFuncs
    GetFuncs --> Filter
    Filter --> Loop
    Loop --> CheckRange
    CheckRange -- "In range" --> Decompile
    CheckRange -- "Not in range" --> Loop
    Decompile -- "Success" --> AddToDict
    Decompile -- "Failure" --> Loop
    AddToDict --> Loop
    Loop -- "All functions processed" --> End
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py:109-154]()

### Committing Changes

The AI user commits changes to the BinSync state in batches:

```mermaid
flowchart TD
    Start["commit_ai_changes_to_state()"]
    Loop["For each function"]
    RunAI["run_all_ai_commands_for_dec()"]
    UpdateCount["Update change count"]
    CheckCount["Check if update threshold reached"]
    Commit["Commit and push changes"]
    End["Return total changes"]

    Start --> Loop
    Loop --> RunAI
    RunAI --> UpdateCount
    UpdateCount --> CheckCount
    CheckCount -- "Threshold reached" --> Commit
    CheckCount -- "Below threshold" --> Loop
    Commit --> Loop
    Loop -- "All functions processed" --> End
```

Sources: [dailalib/binsync_plugin/ai_bs_user.py:167-185]()

## AIBSUser Class Structure

The `AIBSUser` class is the core of the BinSync integration:

| Method | Purpose |
| ------ | ------- |
| `__init__` | Initialize the AI user with configuration options |
| `add_ai_user_to_project` | Add the AI user to a BinSync project |
| `_collect_decompiled_functions` | Collect functions for AI analysis |
| `_query_and_commit_changes` | Query AI and commit changes to BinSync |
| `commit_ai_changes_to_state` | Commit AI changes to BinSync state |
| `run_all_ai_commands_for_dec` | Run AI commands on decompiled code (implemented by subclasses) |

Sources: [dailalib/binsync_plugin/ai_bs_user.py:26-188]()

## Headless Operation

The BinSync integration supports headless operation, allowing AI users to be added to projects without a GUI. This is useful for automated workflows:

```mermaid
flowchart TD
    Start["_headlessly_add_ai_user()"]
    CreateScript["Create subprocess command"]
    LaunchSubproc["Launch subprocess with Python script"]
    HeadlessMain["_headless_main() in subprocess"]
    Parse["Parse command line arguments"]
    AddUser["add_ai_user_to_project()"]
    End["AI user added to project"]

    Start --> CreateScript
    CreateScript --> LaunchSubproc
    LaunchSubproc --> HeadlessMain
    HeadlessMain --> Parse
    Parse --> AddUser
    AddUser --> End
```

Sources: [dailalib/binsync_plugin/__init__.py:37-89]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This guide provides information for developers who want to extend or modify DAILA (Decompiler Artificial Intelligence Language Assistant). It covers the core architecture, key extension points, and development workflows. For information about using DAILA's existing features, please refer to the [Overview](#1) and [Installation and Setup](#2) sections.

## Architecture Overview

DAILA follows a modular design with several key components and interfaces that allow for extensibility. Understanding this architecture is essential for effective development.

```mermaid
graph TD
    CreatePlugin["create_plugin()"] --> LiteLLMAPI["LiteLLMAIAPI"]
    CreatePlugin --> VarBERTAPI["VariableRenamingAPI"]
    CreatePlugin --> DecompInterface["DecompilerInterface"]
    
    LiteLLMAPI --> PromptSystem["Prompt System"]
    LiteLLMAPI --> ConfigSystem["Configuration System"]
    
    VarBERTAPI --> VarBERTModel["VarBERT Model"]
    
    DecompInterface --> IDA["IDA Plugin"]
    DecompInterface --> Ghidra["Ghidra Plugin"]
    DecompInterface --> BinNinja["Binary Ninja Plugin"]
    DecompInterface --> Angr["angr-management Plugin"]
    
    CreatePlugin --> ContextMenus["Context Menu Actions"]
```

The `create_plugin()` function in `dailalib/__init__.py` serves as the main entry point, initializing all components and creating the decompiler integration.

Sources: [dailalib/__init__.py:13-80]()

## Plugin Initialization Flow

Understanding how DAILA initializes helps with adding new components:

```mermaid
sequenceDiagram
    participant Decompiler
    participant CreatePlugin as "create_plugin()"
    participant LiteLLMAPI
    participant VarBERTAPI
    participant DecompInterface
    
    Decompiler->>CreatePlugin: Load plugin
    CreatePlugin->>LiteLLMAPI: Initialize (delay_init=True)
    CreatePlugin->>LiteLLMAPI: load_or_create_config()
    CreatePlugin->>CreatePlugin: Create LLM context menu actions
    
    CreatePlugin->>CreatePlugin: Check VarBERT availability
    alt VarBERT available
        CreatePlugin->>VarBERTAPI: Initialize (delay_init=True)
        CreatePlugin->>CreatePlugin: Create VarBERT context menu actions
    end
    
    CreatePlugin->>DecompInterface: discover()
    DecompInterface-->>CreatePlugin: Return decompiler interface
    
    CreatePlugin->>LiteLLMAPI: init_decompiler_interface()
    alt VarBERT available
        CreatePlugin->>VarBERTAPI: init_decompiler_interface()
    end
    
    CreatePlugin-->>Decompiler: Return GUI plugin
```

Sources: [dailalib/__init__.py:13-80]()

## Extension Points

### Adding New LLM-Based Features

The most common extension is adding new LLM-based functionality. This involves:

1. Creating a new prompt template
2. Defining a `Prompt` class instance
3. Registering it with the LiteLLMAIAPI
4. Adding a context menu action

The process looks like this:

```mermaid
graph TD
    TemplateFile["Prompt Template File"] --> Prompt["Prompt Class Instance"]
    Prompt --> API["LiteLLMAIAPI"]
    API --> Method["API Method"]
    Method --> ContextMenu["Context Menu Action"]
    ContextMenu --> UserFlow["User → API → LLM → Response → Callback"]
```

The `Prompt` class is central to this process:

```mermaid
classDiagram
    class Prompt {
        +name: str
        +template_name: str
        +desc: str
        +json_response: bool
        +response_key: str
        +gui_result_callback: function
        +query_model()
        +_load_template()
    }
    
    class StaticCallbacks {
        +rename_function()
        +rename_variables()
        +comment_function()
        +comment_vulnerability()
        +comment_man_page()
    }
    
    Prompt --> StaticCallbacks: uses
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-165](), [dailalib/__init__.py:26-28]()

Example of how context menu actions are created:

```python
gui_ctx_menu_actions = {
    f"DAILA/LLM/{prompt_name}": (prompt.desc, getattr(litellm_api, prompt_name))
    for prompt_name, prompt in litellm_api.prompts_by_name.items()
}
```

Sources: [dailalib/__init__.py:26-28]()

### Extending the Prompt System

The prompt system determines how DAILA formats queries to LLMs. To extend it:

1. Create a new prompt template file in the appropriate style directory
2. Create a `Prompt` instance with required parameters:
   - `name`: Internal identifier
   - `template_name`: Template filename
   - `desc`: User-facing description
   - `json_response`: Parse response as JSON?
   - `response_key`: Key to extract from response
   - `gui_result_callback`: Function to process result

3. Implement a result callback function to handle the AI response, similar to the existing ones:

```python
@staticmethod
def comment_function(result, function: Function, ai_api: "AIAPI", **kwargs):
    curr_cmt_obj = ai_api._dec_interface.comments.get(function.addr, None)
    curr_cmt = curr_cmt_obj.comment + "\n\n" if curr_cmt_obj is not None else ""

    ai_api._dec_interface.comments[function.addr] = Comment(
        addr=function.addr,
        comment=curr_cmt + result,
        func_addr=function.addr
    )
```

Sources: [dailalib/api/litellm/prompts/prompt.py:168-194]()

### Adding New AI Backends

DAILA supports expanding to new AI capabilities. The VarBERT integration provides a template:

```mermaid
graph TD
    CreatePlugin["create_plugin()"]
    CheckAvailable["Check if available"]
    CreateAPI["Create API instance"]
    AddMenus["Add context menu actions"]
    InitInterface["Initialize with decompiler"]
    
    CreatePlugin --> CheckAvailable
    CheckAvailable --> |"If available"| CreateAPI
    CreateAPI --> AddMenus
    AddMenus --> InitInterface
```

Example of VarBERT integration:

```python
VARBERT_AVAILABLE = True
try:
    import varbert
except ImportError:
    VARBERT_AVAILABLE = False

var_api = None
if VARBERT_AVAILABLE:
    from varbert.api import VariableRenamingAPI
    var_api = VariableRenamingAPI(delay_init=True)
    
    # add context menu actions...
    
    # later initialize with decompiler interface
    if var_api is not None:
        var_api.init_decompiler_interface(decompiler_interface=deci)
```

Sources: [dailalib/__init__.py:39-55](), [dailalib/__init__.py:77-78]()

### Supporting Additional Decompilers

DAILA uses the `DecompilerInterface` abstraction to support multiple decompilers:

```mermaid
graph TD
    DI["DecompilerInterface"]
    Discover["discover()"]
    Adapter["Decompiler-specific Adapter"]
    UI["UI Integration"]
    
    DI --> Discover
    Discover --> Adapter
    Adapter --> UI
    
    subgraph "Supported Decompilers"
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
        BinaryNinja["Binary Ninja"]
        AngrMgmt["angr-management"]
    end
    
    Adapter --> IDA
    Adapter --> Ghidra
    Adapter --> BinaryNinja
    Adapter --> AngrMgmt
```

To add support for a new decompiler:
1. Create a new adapter class in the libbs library that implements `DecompilerInterface`
2. Register it with the discovery system
3. Implement decompiler-specific UI integration

Sources: [dailalib/__init__.py:61-70]()

## Development Workflow

### Setting Up Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/mahaloz/DAILA.git
   cd DAILA
   ```

2. Install in development mode:
   ```bash
   pip install -e .
   # For full capabilities including VarBERT
   pip install -e .[full]
   ```

3. Configure API keys for the LLMs you'll be using

### Adding a New Feature: Step-by-Step

Here's how to add a new LLM-based feature:

1. Create a new prompt template file in the appropriate style directory

2. Define your new prompt in the API class:
   ```python
   my_new_prompt = Prompt(
       name="analyze_algorithm",
       template_name="analyze_algorithm",
       desc="Identify algorithm type",
       json_response=True,
       response_key="algorithm",
       gui_result_callback=Prompt.comment_function
   )
   ```

3. Register the prompt with the API

4. Add a context menu action:
   ```python
   gui_ctx_menu_actions["DAILA/LLM/analyze_algorithm"] = (
       "Identify algorithm type", 
       litellm_api.analyze_algorithm
   )
   ```

5. Test your feature in a supported decompiler

Sources: [dailalib/api/litellm/prompts/prompt.py:17-42](), [dailalib/__init__.py:26-28]()

### Testing Your Changes

Test your additions in each decompiler you want to support:

1. Load DAILA with your changes
2. Verify that your new feature appears in the context menu
3. Test with different inputs to ensure robust handling
4. Check the decompiler's console for errors or log messages

## Best Practices

1. **Follow consistent patterns**: Match the existing code organization and style
2. **Use type hints**: Improve code quality and IDE support
3. **Document your changes**: Add clear docstrings and comments
4. **Design focused prompts**: Create templates that give clear instructions to the LLM
5. **Handle errors gracefully**: Avoid crashing the decompiler plugin
6. **Test thoroughly**: Ensure compatibility with all supported decompilers

## Collaborative Development

When contributing to DAILA:

1. Fork the repository on GitHub
2. Create a feature branch for your changes
3. Submit a pull request with a clear description of your addition
4. Respond to code review feedback

For more detailed information about specific components, see:
- [LiteLLM API](#4.1) for details on the LLM integration
- [Prompt System](#4.2) for more about prompt templates
- [VarBERT Integration](#4.3) for ML-based variable renaming
- [Decompiler Integration](#5) for decompiler-specific details

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



This document provides guidance for developers on how to extend DAILA with new capabilities. It covers the process of adding new AI-powered features, integrating additional prompt types, and extending the system's functionality. For information about extending the prompt system specifically, see [Extending the Prompt System](#8.2), and for supporting additional decompilers, see [Supporting Additional Decompilers](#8.3).

## Feature Extension Architecture

DAILA employs a modular architecture that makes it easier to add new features. Before implementing new functionality, it's important to understand how the different components relate to each other.

```mermaid
flowchart TD
    User["User"]
    PromptType["Prompt Types"]
    AIBackend["AI Backends"]
    DecompilerAction["Decompiler Actions"]
    UIComponent["UI Components"]
    
    User --> UIComponent
    UIComponent --> PromptType
    PromptType --> AIBackend
    AIBackend --> DecompilerAction
    DecompilerAction --> UIComponent
    
    subgraph "Feature Extension Points"
        direction TB
        PromptType --> |"New task type"| NewPrompt["New Prompt"]
        AIBackend --> |"New model support"| NewModel["New AI Model"]
        DecompilerAction --> |"New action type"| NewAction["New Decompiler Action"]
        UIComponent --> |"New interface"| NewUI["New UI Component"]
    end
```

Sources: [dailalib/__init__.py:13-80]()

## Adding New AI-Powered Tasks

The most common way to extend DAILA is by adding new AI-powered tasks. These typically involve creating new prompts and handling the AI's response to update the decompiler state.

### Creating a New Prompt

To add a new prompt type, you need to:

1. Create a template file for your prompt
2. Register the prompt with the system
3. Implement a response handler

```mermaid
sequenceDiagram
    participant Developer
    participant PromptSystem as "Prompt System"
    participant AIAPI as "LiteLLM API"
    participant Decompiler as "Decompiler Interface"
    
    Developer->>PromptSystem: Create new prompt template
    Developer->>PromptSystem: Define Prompt class instance
    Developer->>AIAPI: Register prompt with api
    PromptSystem->>AIAPI: Query model with template
    AIAPI-->>PromptSystem: Return AI response
    Developer->>PromptSystem: Implement response handler
    PromptSystem->>Decompiler: Update decompiler state
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-166]()

### Step 1: Create a Prompt Template

Create a new template file in the `dailalib/api/litellm/templates/` directory for each prompt style you want to support. Each template is a Jinja2 template that describes the format for interacting with the LLM.

Ensure your template includes variables for:
- `decompilation`: The decompiled code
- `line_text`: For line-specific operations
- `few_shot`: Boolean for prompt style selection

Sources: [dailalib/api/litellm/prompts/prompt.py:50-56]()

### Step 2: Define a New Prompt Class

Create a new `Prompt` instance that references your template and defines how to handle the response:

```python
new_task_prompt = Prompt(
    name="new_task_name",         # Function name in the API
    template_name="new_template", # Template file name (without style suffix)
    desc="Description for menu",  # User-facing description
    json_response=True,           # Whether to parse response as JSON
    response_key="result",        # Key to extract from JSON response
    gui_result_callback=Prompt.your_custom_handler  # Response handler
)
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-42]()

### Step 3: Create a Response Handler

Implement a handler method to process the LLM's response and update the decompiler state:

```python
@staticmethod
def your_custom_handler(result, function, ai_api, **kwargs):
    # Process the result and update the decompiler state
    # For example, to add a comment:
    ai_api._dec_interface.comments[function.addr] = Comment(
        addr=function.addr,
        comment=process_result(result),
        func_addr=function.addr
    )
```

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255]()

### Step 4: Register the Prompt with the API

Add your prompt to the LiteLLMAIAPI's prompt registry:

```python
# In litellm_api.py initialization
self.prompts_by_name = {
    # Existing prompts...
    "new_task_name": new_task_prompt,
}
```

Once registered, your prompt will automatically appear in the context menu and be accessible through the API.

Sources: [dailalib/__init__.py:25-29]()

## Extending the AI Backend

DAILA supports multiple AI backends through its abstraction layer. You can extend this to support new models or modify existing integrations.

### Adding Support for a New LLM

To add support for a new LLM:

1. If using LiteLLM, the model may already be supported through their API
2. For custom models, extend the AIAPI class to implement the required interface

```mermaid
classDiagram
    class AIAPI {
        <<Abstract>>
        +query_model(query_text)
        +init_decompiler_interface(deci)
        +on_query(...)
    }
    
    class LiteLLMAIAPI {
        +model: str
        +prompt_style: PromptType
        +prompts_by_name: Dict
        +query_model(query_text) tuple
        +ask_model() void
        +ask_prompt_style() void
    }
    
    class CustomAIAPI {
        +model_specific_config
        +query_model(query_text) tuple
        +custom_model_methods()
    }
    
    AIAPI <|-- LiteLLMAIAPI
    AIAPI <|-- CustomAIAPI
```

Sources: [dailalib/__init__.py:8](), [dailalib/api/litellm/prompts/prompt.py:7-8]()

## Adding New UI Components

DAILA's UI is primarily based on context menu actions, but you can extend it with custom dialog boxes, panels, or other UI elements.

### Adding Context Menu Actions

The simplest way to extend the UI is by adding new context menu actions:

```python
# Define a handler function
def my_custom_action(*args, **kwargs):
    # Implement your action logic here
    
# Register in create_plugin
gui_ctx_menu_actions["DAILA/CustomMenu/action_name"] = ("Menu Item Text", my_custom_action)
```

Sources: [dailalib/__init__.py:26-35](), [dailalib/__init__.py:51-55]()

### Creating Custom Dialogs or UI Components

For more complex UI extensions, you'll need to:

1. Create your UI component using the decompiler's native UI toolkit
2. Register it with the decompiler interface
3. Handle user interactions

## Best Practices for Feature Development

When adding new features to DAILA, consider these best practices:

1. **Maintain Abstraction Layers**: Keep the separation between AI APIs, decompiler interfaces, and UI components
2. **Handle Errors Gracefully**: AI systems can fail or produce unexpected outputs
3. **Provide User Feedback**: Show progress and results clearly to the user
4. **Consider Performance**: Be mindful of token usage and response times
5. **Follow Existing Patterns**: Look at similar features for implementation guidance

### Feature Integration Workflow

```mermaid
graph TD
    Concept["1. Feature Concept"]
    Design["2. Technical Design"]
    Prompt["3. Prompt Engineering"]
    Handler["4. Response Handler"]
    UI["5. UI Integration"]
    Testing["6. Testing"]
    
    Concept --> Design
    Design --> Prompt
    Design --> Handler
    Prompt --> UI
    Handler --> UI
    UI --> Testing
```

Sources: [dailalib/__init__.py:13-80](), [dailalib/api/litellm/prompts/prompt.py:17-166]()

## Example: Adding an "Identify Algorithm" Feature

As a concrete example, let's walk through how you might add a feature to identify common algorithms in decompiled code:

1. Create an algorithm identification prompt template
2. Define a new `Prompt` instance for algorithm identification
3. Implement a handler to display identified algorithms as comments
4. Register the prompt with the LiteLLMAIAPI
5. Test with different decompiled functions

This new feature would appear in the context menu and allow users to quickly identify common algorithms like sorting routines, cryptographic functions, etc.

## Conclusion

DAILA's modular architecture makes it straightforward to add new features by creating new prompts, implementing response handlers, and registering them with the system. By following the patterns established in the existing codebase, you can extend DAILA with powerful new capabilities that leverage AI to assist in reverse engineering tasks.

For more specialized extension points, refer to [Extending the Prompt System](#8.2) and [Supporting Additional Decompilers](#8.3).

---

# Page: Extending the Prompt System

# Extending the Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dailalib/api/litellm/prompts/__init__.py](dailalib/api/litellm/prompts/__init__.py)
- [dailalib/api/litellm/prompts/cot_prompts.py](dailalib/api/litellm/prompts/cot_prompts.py)
- [dailalib/api/litellm/prompts/few_shot_prompts.py](dailalib/api/litellm/prompts/few_shot_prompts.py)
- [dailalib/api/litellm/prompts/prompt.py](dailalib/api/litellm/prompts/prompt.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers who want to extend DAILA's prompt system with new prompt types, styles, or response handlers. It covers the architecture of the prompt system, how to create custom prompts, and how to implement custom response handlers for different scenarios.

For information about using existing prompts, see [AI Capabilities](#6). For information about adding completely new AI features, see [Adding New Features](#8.1).

## Prompt System Architecture

The prompt system is a core component of DAILA that handles the creation, formatting, and processing of prompts sent to language models. It serves as the bridge between decompiler data and AI model responses.

```mermaid
graph TD
    subgraph "System Components"
        DAILA["DAILA Plugin"] --> LiteLLMAIAPI["LiteLLM API"]
        LiteLLMAIAPI --> PromptSystem["Prompt System"]
    end
    
    subgraph "Prompt System Components"
        PromptSystem --> PromptClass["Prompt Class"]
        PromptSystem --> PromptTypes["Prompt Types"]
        PromptSystem --> PromptTemplates["Prompt Templates"]
        PromptSystem --> ResponseHandlers["Response Handlers"]
    end
    
    subgraph "Prompt Types"
        PromptTypes --> FewShot["PromptType.FEW_SHOT"]
        PromptTypes --> ZeroShot["PromptType.ZERO_SHOT"]
        PromptTypes --> CoT["PromptType.COT"]
    end
    
    subgraph "Templates"
        PromptTemplates --> FewShotTemplates["Few-Shot Templates"]
        PromptTemplates --> CoTTemplates["Chain-of-Thought Templates"]
    end
    
    subgraph "Response Handlers"
        ResponseHandlers --> RenameFunc["rename_function"]
        ResponseHandlers --> RenameVars["rename_variables"]
        ResponseHandlers --> CommentFunc["comment_function"]
        ResponseHandlers --> ManPage["comment_man_page"]
        ResponseHandlers --> FindVuln["comment_vulnerability"]
    end
```

Sources: [dailalib/api/litellm/prompts/prompt.py:17-256](), [dailalib/api/litellm/prompts/__init__.py:1-84]()

### Key Components

1. **Prompt Class**: The `Prompt` class is the central entity that handles prompt creation, rendering, and response processing.
2. **Prompt Types**: The system supports multiple prompting techniques (Few-Shot, Zero-Shot, Chain-of-Thought).
3. **Prompt Templates**: Templates for different tasks (e.g., rename function, summarize function) in different styles.
4. **Response Handlers**: Functions that process AI responses and apply them to the decompiler's state.

## Prompt Lifecycle

The following diagram illustrates the lifecycle of a prompt, from creation to execution:

```mermaid
sequenceDiagram
    participant User
    participant DAILA as "DAILA Plugin"
    participant API as "LiteLLM API"
    participant Prompt
    participant Template
    participant LLM as "Language Model"
    participant Handler as "Response Handler"
    participant DI as "Decompiler Interface"
    
    User->>DAILA: Select prompt action
    DAILA->>API: Trigger prompt execution
    API->>Prompt: query_model()
    Prompt->>Template: _load_template()
    Note right of Template: Loads the appropriate template based on prompt style
    Template-->>Prompt: Return rendered template
    Prompt->>LLM: Query with formatted prompt
    LLM-->>Prompt: Return response
    Prompt->>Prompt: Process response (JSON parsing, etc.)
    Prompt->>Handler: Call gui_result_callback
    Handler->>DI: Update decompiler state
    DI-->>User: Updated UI view
```

Sources: [dailalib/api/litellm/prompts/prompt.py:58-165]()

## Creating New Prompts

To create a new prompt, you need to define the prompt name, template, and response handler.

### 1. Define Prompt Name Constant

First, add a new constant to the `PromptNames` class in `__init__.py`:

```mermaid
graph TD
    subgraph "Prompt Name Definition"
        AddConstant["Add new constant to PromptNames class"]
        CreateTemplate["Create template in template files"]
        RegisterTemplate["Add template to get_prompt_template"]
        CreatePrompt["Create Prompt instance"]
    end
    
    AddConstant --> CreateTemplate
    CreateTemplate --> RegisterTemplate
    RegisterTemplate --> CreatePrompt
```

Sources: [dailalib/api/litellm/prompts/__init__.py:5-11]()

For example, to add a new prompt for identifying cryptographic algorithms:

```
class PromptNames:
    RENAME_FUNC = "RENAME_FUNCTION"
    RENAME_VARS = "RENAME_VARIABLES"
    SUMMARIZE_FUNC = "SUMMARIZE_FUNCTION"
    ID_SRC = "IDENTIFY_SOURCE"
    FIND_VULN = "FIND_VULN"
    MAN_PAGE = "MAN_PAGE"
    ID_CRYPTO = "IDENTIFY_CRYPTO"  # New prompt name
```

### 2. Create the Prompt Template

Next, create the template for each prompt style in the corresponding template files:

- For Few-Shot and Zero-Shot: `few_shot_prompts.py`
- For Chain-of-Thought: `cot_prompts.py`

Sources: [dailalib/api/litellm/prompts/few_shot_prompts.py:1-381](), [dailalib/api/litellm/prompts/cot_prompts.py:1-541]()

The templates follow a similar pattern to existing templates, using Jinja2 templating syntax. Example structure:

```
IDENTIFY_CRYPTO = """
# Task
You are a decompiled C expert that identifies cryptographic algorithms. When given code, you identify 
any cryptographic algorithms present and specify the implementation details.

You eventually respond with a valid json. As an example:
## Answer 
{
    "algorithms": ["AES-256", "SHA-256"],
    "description": "This function implements AES-256 encryption with CBC mode."
}

{% if few_shot %}
# Example
Here is an example. Given the following code:
```
[Example code here]
```

You responded with:
## Answer
{
    "algorithms": ["MD5"],
    "description": "This function implements the MD5 hash algorithm."
}
{% endif %}

# Example
Given the following code:
```
{{ decompilation }}
```

You respond with:
"""
```

### 3. Register the Template

Update the `get_prompt_template` function in `__init__.py` to include your new template:

Sources: [dailalib/api/litellm/prompts/__init__.py:14-42]()

```
def get_prompt_template(prompt_name, prompt_style):
    if prompt_style in [PromptType.FEW_SHOT, PromptType.ZERO_SHOT]:
        from .few_shot_prompts import (
            RENAME_FUNCTION, RENAME_VARIABLES, SUMMARIZE_FUNCTION, 
            IDENTIFY_SOURCE, FIND_VULN, MAN_PAGE, IDENTIFY_CRYPTO
        )
        d = {
            PromptNames.RENAME_FUNC: RENAME_FUNCTION,
            PromptNames.RENAME_VARS: RENAME_VARIABLES,
            PromptNames.SUMMARIZE_FUNC: SUMMARIZE_FUNCTION,
            PromptNames.ID_SRC: IDENTIFY_SOURCE,
            PromptNames.FIND_VULN: FIND_VULN,
            PromptNames.MAN_PAGE: MAN_PAGE,
            PromptNames.ID_CRYPTO: IDENTIFY_CRYPTO,  # Add the new template
        }
    # Similar update for COT style
```

### 4. Create a Response Handler

If your prompt requires a custom way to handle the response, create a static method in the `Prompt` class:

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255]()

Example for a crypto algorithm identifier:

```
@staticmethod
def comment_crypto_algorithms(result, function, ai_api: "AIAPI", **kwargs):
    rendered = "Identified Cryptographic Algorithms:\n"
    
    if "algorithms" in result and "description" in result:
        rendered += "Algorithms:\n"
        for algo in result["algorithms"]:
            rendered += f"- {algo}\n"
            
        rendered += "\nDescription:\n"
        rendered += result["description"]
    else:
        rendered = str(result)
        
    # Use the existing comment_function handler to add the comment
    Prompt.comment_function(rendered, function, ai_api)
```

### 5. Register the New Prompt

Finally, add the prompt to the `PROMPTS` list in `__init__.py`:

Sources: [dailalib/api/litellm/prompts/__init__.py:45-84]()

```
PROMPTS = [
    # Existing prompts...
    Prompt(
        "identify_crypto",
        PromptNames.ID_CRYPTO,
        desc="Identify cryptographic algorithms",
        gui_result_callback=Prompt.comment_crypto_algorithms
    ),
]
```

## Creating Custom Response Handlers

Response handlers process the AI-generated results and apply them to the decompiler's state. Understanding the existing handlers provides a good foundation for creating new ones.

```mermaid
graph LR
    subgraph "Response Handler Pipeline"
        Response["AI Response"] --> Parser["Parse Response"]
        Parser --> Format["Format for Decompiler"]
        Format --> Apply["Apply to Decompiler State"]
    end
    
    subgraph "Handler Types"
        RenameHandler["Rename Handlers"]
        CommentHandler["Comment Handlers"]
        CustomHandler["Custom Handlers"]
    end
    
    Parser --> RenameHandler
    Parser --> CommentHandler
    Parser --> CustomHandler
    
    RenameHandler --> RenameFunc["rename_function()"]
    RenameHandler --> RenameVars["rename_variables()"]
    
    CommentHandler --> CommentFunc["comment_function()"]
    CommentHandler --> CommentVuln["comment_vulnerability()"]
    CommentHandler --> CommentMan["comment_man_page()"]
```

Sources: [dailalib/api/litellm/prompts/prompt.py:167-255]()

### Common Response Handler Patterns

1. **Rename Handlers**: Update names of functions or variables
   - `rename_function()`: Renames a function in the decompiler
   - `rename_variables()`: Renames local variables

2. **Comment Handlers**: Add comments to the decompiled code
   - `comment_function()`: Adds a comment to a function
   - `comment_vulnerability()`: Formats and adds vulnerability information
   - `comment_man_page()`: Formats and adds man page information

### Implementing a Custom Handler

Custom handlers should follow these steps:

1. Parse and validate the AI response
2. Format the response appropriately
3. Update the decompiler's state using the decompiler interface

Example handler implementation:

```
@staticmethod
def custom_handler(result, function, ai_api: "AIAPI", **kwargs):
    # 1. Parse and validate
    if not isinstance(result, dict) or "required_field" not in result:
        ai_api.warning("Invalid response format from AI")
        return
        
    # 2. Format the response
    formatted_result = format_result(result)
    
    # 3. Update decompiler state
    ai_api._dec_interface.update_state(function, formatted_result)
```

## Extending Prompt Styles

DAILA supports multiple prompt styles: Few-Shot, Zero-Shot, and Chain-of-Thought. You can extend the system with new prompt styles.

```mermaid
graph TD
    subgraph "Prompt Style System"
        Enum["PromptType Enum"]
        Templates["Templates Directory"]
        StyleSelector["Style Selection Logic"]
    end
    
    Enum --> FewShot["FEW_SHOT"]
    Enum --> ZeroShot["ZERO_SHOT"]
    Enum --> CoT["COT"]
    Enum --> NewStyle["NEW_STYLE (Added)"]
    
    FewShot --> FewShotDir["few_shot_prompts.py"]
    ZeroShot --> FewShotDir
    CoT --> CoTDir["cot_prompts.py"]
    NewStyle --> NewStyleDir["new_style_prompts.py"]
    
    Templates --> FewShotDir
    Templates --> CoTDir
    Templates --> NewStyleDir
    
    StyleSelector --> get_prompt["get_prompt_template()"]
    get_prompt --> FewShotDir
    get_prompt --> CoTDir
    get_prompt --> NewStyleDir
```

Sources: [dailalib/api/litellm/prompts/__init__.py:14-42]()

### Adding a New Prompt Style

To add a new prompt style:

1. **Update the `PromptType` enum**

2. **Create a new template file** (e.g., `new_style_prompts.py`) with templates for all prompt types

3. **Update the `get_prompt_template` function** to recognize the new style:

```
def get_prompt_template(prompt_name, prompt_style):
    if prompt_style in [PromptType.FEW_SHOT, PromptType.ZERO_SHOT]:
        # Existing code...
    elif prompt_style == PromptType.COT:
        # Existing code...
    elif prompt_style == PromptType.NEW_STYLE:
        from .new_style_prompts import (
            RENAME_FUNCTION, RENAME_VARIABLES, SUMMARIZE_FUNCTION,
            IDENTIFY_SOURCE, FIND_VULN, MAN_PAGE
        )
        d = {
            # Map prompt names to templates
        }
    else:
        raise ValueError("Invalid prompt style")
```

## Template Variables and Jinja2 Support

The prompt system uses Jinja2 templating to create dynamic prompts. Understanding available variables helps in creating effective templates.

Sources: [dailalib/api/litellm/prompts/prompt.py:93-102]()

### Available Template Variables

| Variable | Description | Example Usage |
|----------|-------------|---------------|
| `decompilation` | The decompiled function code | `{{ decompilation }}` |
| `line_text` | The text of the current line (for context-specific prompts) | `{{ line_text }}` |
| `few_shot` | Boolean flag for few-shot prompting | `{% if few_shot %}...{% endif %}` |

### Example of Template Expansion

```
# Input template with variables
```
# Task
You are a decompiled C expert that...

{% if few_shot %}
# Example
Here is an example...
{% endif %}

# Example
Given the following code:
```
{{ decompilation }}
```
```

```
# Rendered template with real data
```
# Task
You are a decompiled C expert that...

# Example
Here is an example...

# Example
Given the following code:
```
int sub_401000(int a1, int a2) {
    return a1 + a2;
}
```
```
```

## Conclusion

Extending the prompt system in DAILA allows for the creation of custom AI-powered analysis capabilities. By understanding the architecture and following the patterns established in the existing system, developers can add new prompts, styles, and response handlers to meet their specific reverse engineering needs.

For more advanced integration or for adding entirely new features beyond prompts, refer to [Adding New Features](#8.1).

---

# Page: Supporting Additional Decompilers

# Supporting Additional Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/am_daila.png](assets/am_daila.png)
- [dailalib/__init__.py](dailalib/__init__.py)
- [dailalib/daila_plugin.py](dailalib/daila_plugin.py)
- [dailalib/plugin.toml](dailalib/plugin.toml)

</details>



## Purpose and Scope

This guide explains how to extend DAILA to support additional decompilers beyond the currently integrated ones (IDA Pro, Ghidra, Binary Ninja, and angr-management). It covers the decompiler interface architecture, the steps required to implement a new decompiler adapter, and the integration process.

For information about using existing decompiler integrations, see the specific integration guides: [IDA Pro Integration](#5.1), [Ghidra Integration](#5.2), [Binary Ninja Integration](#5.3), and [angr-management Integration](#5.4).

## Decompiler Interface Architecture

DAILA uses an abstraction layer called `DecompilerInterface` to provide a unified way of interacting with different decompilers. This architecture allows DAILA to support multiple decompilers while maintaining a consistent API.

```mermaid
graph TD
    DAILA["DAILA Plugin"] --> |"Uses"| DecompilerInterface["DecompilerInterface"]
    
    DecompilerInterface --> |"Discovers/Creates"| IDA["IDAAdapter"]
    DecompilerInterface --> |"Discovers/Creates"| Ghidra["GhidraAdapter"]
    DecompilerInterface --> |"Discovers/Creates"| BinNinja["BinaryNinjaAdapter"]
    DecompilerInterface --> |"Discovers/Creates"| Angr["AngrManagementAdapter"]
    DecompilerInterface --> |"Discovers/Creates"| NewDecompiler["NewDecompilerAdapter"]
    
    IDA & Ghidra & BinNinja & Angr & NewDecompiler --> |"Implements"| Interfaces["Required Interfaces:
    - Function/Variable Access
    - UI Integration
    - Context Menu Support"]
```

**Diagram: Decompiler Interface Architecture**

Sources: [dailalib/__init__.py:61-70]()

## Decompiler Discovery Mechanism

When DAILA initializes, it uses a discovery mechanism to detect and integrate with the current decompiler environment. This process is central to supporting additional decompilers.

```mermaid
sequenceDiagram
    participant DAILA as "DAILA Plugin"
    participant DI as "DecompilerInterface"
    participant Adapters as "Decompiler Adapters"
    participant Decompiler as "Decompiler Environment"
    
    DAILA->>DI: discover(force_decompiler, plugin_name, ...)
    DI->>Adapters: Try each registered adapter
    loop For each adapter
        Adapters->>Decompiler: Check if environment matches
        Decompiler-->>Adapters: Environment status
        
        alt Environment matches
            Adapters->>DI: Return matching adapter
            DI->>DI: Initialize adapter
        end
    end
    DI-->>DAILA: Return initialized decompiler interface
    DAILA->>DAILA: Initialize APIs with decompiler interface
```

**Diagram: Decompiler Discovery Process**

Sources: [dailalib/__init__.py:61-70](), [dailalib/daila_plugin.py:42-56]()

## Requirements for Supporting a New Decompiler

To add support for a new decompiler, you need to implement a decompiler adapter that satisfies the following requirements:

1. **Environment Detection**: A way to detect if the code is running within the specific decompiler environment
2. **Core Functionality**: Access to decompiled functions, variables, and binary information
3. **UI Integration**: Methods to integrate with the decompiler's GUI, including context menus and dialogs
4. **Plugin Registration**: A mechanism to register DAILA as a plugin within the decompiler

The adapter must implement the required interfaces defined by the `DecompilerInterface` base class.

## Implementation Steps

### 1. Create a New Decompiler Adapter

First, you need to create an adapter class that extends the base `DecompilerInterface` class, implementing all required methods.

```mermaid
classDiagram
    class DecompilerInterface {
        +discover(force_decompiler, plugin_name, ...)
        +get_current_function()
        +get_function_by_name(name)
        +get_function_variables(func)
        +add_context_menu_action(path, description, callback)
        +rename_function(func, new_name)
        +rename_variable(var, new_name)
        +create_dialog(...)
        +info(message)
        +error(message)
    }
    
    class NewDecompilerAdapter {
        +__init__(plugin_name, ctx_menu_actions)
        +get_current_function()
        +get_function_by_name(name)
        +get_function_variables(func)
        +add_context_menu_action(path, description, callback)
        +rename_function(func, new_name)
        +rename_variable(var, new_name)
        +create_dialog(...)
        +info(message)
        +error(message)
    }
    
    DecompilerInterface <|-- NewDecompilerAdapter
```

**Diagram: Decompiler Adapter Class Structure**

Sources: [dailalib/__init__.py:14]()

### 2. Register the Adapter with the Discovery Mechanism

To register your new adapter with the discovery mechanism, you need to ensure it's available in the appropriate module and follows the detection pattern used in the `discover` method.

### 3. Implement Environment Detection

In `daila_plugin.py`, add detection code for your new decompiler:

```python
try:
    import your_decompiler_module
    has_your_decompiler = True
except ImportError:
    has_your_decompiler = False

if has_your_decompiler:
    # Specific code for your decompiler
```

### 4. Create Plugin Entry Point

Depending on the decompiler's plugin system, you may need to create a specific entry point. For example, IDA uses `PLUGIN_ENTRY` while angr-management uses a `BasePlugin` class.

### 5. Handle UI Integration

Implement context menu creation and dialog handling specific to your decompiler's UI system.

## Plugin Initialization Flow

The diagram below illustrates how DAILA initializes and integrates with a decompiler:

```mermaid
flowchart TD
    entry["Plugin Entry Point"] --> create["create_plugin()"]
    create --> llm_init["Initialize LiteLLMAIAPI"]
    llm_init --> config["Load Configuration"]
    config --> ctx_menus["Create Context Menus"]
    ctx_menus --> varbert_check["Check VarBERT Availability"]
    
    varbert_check -->|"Available"| varbert_init["Initialize VariableRenamingAPI"]
    varbert_check -->|"Not Available"| discover
    varbert_init --> discover["DecompilerInterface.discover()"]
    
    discover --> init_apis["Initialize APIs with Decompiler Interface"]
    init_apis --> return["Return Plugin Instance"]
```

**Diagram: Plugin Initialization Flow**

Sources: [dailalib/__init__.py:13-80]()

## Detailed Implementation Example

Let's look at a hypothetical example of adding support for a new decompiler called "NewDecompiler".

### Step 1: Create Adapter Class

Create a new file `libbs/adapters/new_decompiler.py` implementing the required interfaces.

### Step 2: Update Plugin Entry Point

Modify `daila_plugin.py` to detect and handle the new decompiler:

```python
try:
    import new_decompiler_module
    has_new_decompiler = True
except ImportError:
    has_new_decompiler = False

if has_new_decompiler:
    from new_decompiler_module.plugin import PluginBase
    class NewDecompilerPlugin(PluginBase):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.plugin = create_plugin()
```

### Step 3: Implement Context Menu Integration

The new adapter must handle context menu integration based on the actions provided by DAILA:

```mermaid
flowchart TD
    plugin["DAILA Plugin"] --> |"Creates"| actions["Context Menu Actions Dictionary"]
    actions --> |"Passed to"| adapter["New Decompiler Adapter"]
    adapter --> |"Translates to"| decompiler_menu["Decompiler-Specific Menu Items"]
    decompiler_menu --> |"Registers"| callbacks["Action Callbacks"]
    callbacks --> |"Execute"| DAILA_API["DAILA API Methods"]
```

**Diagram: Context Menu Integration**

Sources: [dailalib/__init__.py:26-34]()

## Testing Your Implementation

To verify your decompiler integration works correctly:

1. Ensure all required methods are implemented
2. Test basic functionality (function/variable access, renaming)
3. Verify context menu integration
4. Test LLM API and VarBERT integration if applicable
5. Check error handling and logging

## Common Challenges and Solutions

| Challenge | Solution |
|-----------|----------|
| Decompiler version compatibility | Implement version-specific code paths if necessary |
| Python environment differences | Handle Python 2/3 differences as seen in Ghidra integration |
| UI thread safety | Use appropriate mechanisms for UI updates from background threads |
| Plugin registration timing | Ensure proper initialization order |
| Context menu placement | Adapt to decompiler-specific menu hierarchy conventions |

Sources: [dailalib/daila_plugin.py:17-42]()

## Architecture Integration Checklist

When supporting a new decompiler, ensure your implementation addresses all these integration points:

1. **Core Integration**
   - Function access and metadata retrieval
   - Variable access and renaming
   - Binary/assembly information access

2. **UI Integration**
   - Context menu actions
   - Dialog creation and handling
   - Messaging (info, error)

3. **Plugin System Integration**
   - Registration with decompiler plugin system
   - Handling plugin lifecycle (initialization, teardown)

4. **DAILA API Integration**
   - Proper initialization of LiteLLM API
   - VarBERT integration if applicable

Sources: [dailalib/__init__.py:61-78]()

## Conclusion

By following this guide, you should be able to extend DAILA to support additional decompilers. The abstraction provided by the `DecompilerInterface` makes it possible to maintain consistent functionality across different decompiler environments while accommodating their unique characteristics and APIs.

Remember that each decompiler has its own architecture, API, and plugin system, so the implementation details will vary. However, the general approach outlined in this guide should provide a solid foundation for any new integration.