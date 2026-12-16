<!-- source: DeepWiki mcp.deepwiki.com · repo mahaloz/DAILA · page 2 Installation and Setup · fetched 2026-11-16 -->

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

