# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing and setting up ReverserAI, a system for automated reverse engineering assistance that uses local large language models (LLMs) on consumer hardware. For information about configuration options after installation, see [Configuration Options](#1.2).

## System Requirements

Before installing ReverserAI, ensure your system meets the following requirements:

### Hardware Requirements

ReverserAI is designed to run on consumer-grade hardware but benefits significantly from more powerful systems:

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB+ (5GB for Mistral model, 25GB for Mixtral) |
| CPU | 4 threads | 12+ threads |
| GPU | Optional | Recommended for faster inference (2-5s vs 20-30s per query) |
| Storage | 10GB free space | 30GB+ free space for multiple models |

### Software Requirements

| Requirement | Version |
|-------------|---------|
| Python | 3.10 or higher |
| Binary Ninja | Latest version recommended |
| Operating System | Cross-platform (Linux, macOS, Windows) |

Sources: [README.md:54-56](), [setup.py:21]()

## Installation Methods

ReverserAI can be installed using either Binary Ninja's built-in plugin manager or manually via command line.

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> Method{"Choose\nInstallation Method"}
    Method -->|"Option 1"| Plugin["Binary Ninja\nPlugin Manager"]
    Method -->|"Option 2"| Manual["Manual Command\nLine Installation"]
    
    Plugin --> SearchPlugin["Open Plugin Manager\nSearch for 'ReverserAI'"]
    SearchPlugin --> InstallPlugin["Install Plugin"]
    
    Manual --> GitClone["git clone\nhttps://github.com/mrphrazer/reverser_ai.git"]
    GitClone --> CD["cd reverser_ai"]
    CD --> InstallReq["pip3 install -r requirements.txt"]
    InstallReq --> InstallPkg["pip3 install ."]
    
    InstallPlugin --> FirstLaunch["First Launch"]
    InstallPkg --> FirstLaunch
    FirstLaunch --> ModelDownload["Automatic Model Download\n(~5GB for default model)"]
    ModelDownload --> Complete["Installation Complete"]
```

Sources: [README.md:36-49]()

### Method 1: Using Binary Ninja Plugin Manager

1. Open Binary Ninja
2. Navigate to `Settings > Manage Plugins`
3. Search for "ReverserAI"
4. Click "Install"

### Method 2: Manual Installation

Execute the following commands in your terminal:

```bash
# Navigate to Binary Ninja's plugins folder
cd <path_to_binary_ninja_plugins>

# Clone the repository
git clone https://github.com/mrphrazer/reverser_ai.git

# Enter the repository directory
cd reverser_ai

# Install dependencies
pip3 install -r requirements.txt

# Install the package
pip3 install .
```

Sources: [README.md:36-49]()

## Dependencies

ReverserAI requires the following Python packages:

| Package | Version | Purpose |
|---------|---------|---------|
| huggingface_hub | >=0.21.4 | For downloading models from Hugging Face |
| llama-cpp-python | >=0.2.56 | Python bindings for the llama.cpp library |
| networkx | >=3.2.1 | Graph operations for static analysis |
| toml | >=0.10.2 | Configuration file handling |
| typer | >=0.11 | Command-line interface creation |

Sources: [requirements.txt:1-5]()

## Model Setup

ReverserAI requires LLM models to function. The system supports two main models:

1. **Mistral 7B Instruct** (~5GB RAM required)
2. **Mixtral 8x7B Instruct** (~25GB RAM required)

### Automatic Model Download

When ReverserAI is launched for the first time, it automatically downloads the default model (mistral-7b-instruct-v0.2.Q4_K_M.gguf). This process:
- Requires an internet connection
- May take several minutes depending on your connection speed
- Downloads approximately 5GB of data

### Manual Model Download

To manually download models or to download a different model, use the `model_download.py` script:

```bash
python3 scripts/model_download.py
```

This is useful when:
- You want to download models before using ReverserAI
- You need to download the larger Mixtral model
- Your automatic download failed

```mermaid
flowchart TD
    Start["Model Setup"] --> Config{"Configuration Choice"}
    Config -->|"Default Setup"| Default["Use Default Model\n(mistral-7b-instruct)"]
    Config -->|"Advanced Setup"| Advanced["Use Advanced Model\n(mixtral-8x7b-instruct)"]
    
    Default --> DefaultRAM{"Sufficient RAM?\n(5GB+)"}
    Advanced --> AdvancedRAM{"Sufficient RAM?\n(25GB+)"}
    
    DefaultRAM -->|"Yes"| AutoDownload["Automatic Download\non First Launch"]
    DefaultRAM -->|"No"| RAMWarning["Insufficient RAM\nConsider Hardware Upgrade"]
    
    AdvancedRAM -->|"Yes"| ManualDownload["Manual Download\nUsing model_download.py"]
    AdvancedRAM -->|"No"| RAMWarning
    
    AutoDownload --> UseDefault["Update Configuration\nto Use Default Model"]
    ManualDownload --> UseAdvanced["Update Configuration\nto Use Advanced Model"]
    
    UseDefault --> Complete["Model Setup Complete"]
    UseAdvanced --> Complete
```

Sources: [README.md:50-52](), [README.md:80-86]()

## Verifying Installation

To verify that ReverserAI is correctly installed:

1. Start Binary Ninja
2. Open any binary file
3. Navigate to `Plugins > ReverserAI`
4. Select any command (e.g., "Rename All Functions")
5. Check the log window for function name suggestions

If the plugin menu appears and function names are suggested, the installation was successful.

## System Components Integration

```mermaid
flowchart LR
    User["User"] --> BN["Binary Ninja"]
    BN --> BNUI["Binary Ninja UI"]
    BNUI --> Plugin["ReverserAI Plugin"]
    
    subgraph "ReverserAI Components"
        Plugin --> BNIntegration["Binary Ninja Integration\n(binary_ninja folder)"]
        Plugin --> GPTModule["GPT Module\n(gpt folder)"]
        BNIntegration --> BGTasks["Background Tasks"]
        BNIntegration --> FunctionAnalysis["Function Analysis Utils"]
        GPTModule --> LLMAgent["LLM_Agent"]
        GPTModule --> FunctionNameGPT["FunctionNameGPT"]
    end
    
    subgraph "Models"
        LLMAgent --> Models["Local LLM Models"]
        Models --> Mistral["mistral-7b-instruct\n(5GB RAM)"]
        Models --> Mixtral["mixtral-8x7b-instruct\n(25GB RAM)"]
    end
```

Sources: [README.md:36-52](), [README.md:136-146]()

## Troubleshooting

### Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Model download fails | Internet connection issues | Use `model_download.py` script to manually download |
| "ImportError" when launching | Missing dependencies | Run `pip3 install -r requirements.txt` again |
| Module not found errors | Incomplete installation | Ensure you ran `pip3 install .` |
| Plugin not showing in Binary Ninja | Installation path issue | Make sure repository is in Binary Ninja's plugins folder |
| Out of memory errors | Insufficient RAM for model | Try the smaller mistral model or increase RAM |
| Slow inference times | Suboptimal configuration | Adjust CPU threads and GPU layers (see [Configuration Options](#1.2)) |

### Environment Setup for GPU Acceleration

For optimal performance, especially with the larger Mixtral model, consider enabling GPU acceleration:

1. Ensure appropriate GPU drivers are installed
2. Set `n_gpu_layers` configuration parameter (see [Configuration Options](#1.2))
3. For Apple Silicon Macs, the MPS backend is used automatically for acceleration

Sources: [README.md:54-56](), [README.md:78-97]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [example_config.toml](example_config.toml)

</details>



This page details all configuration parameters available in ReverserAI, explaining their meanings and how to set them through Binary Ninja settings or TOML configuration files. For information about installation, see [Installation and Setup](#1.1), and for usage instructions, see [Usage Guide](#1.3).

ReverserAI provides flexible configuration options to optimize performance based on your hardware capabilities and specific needs. Proper configuration can significantly impact processing speed and resource utilization.

## Configuration Methods

ReverserAI can be configured through two primary methods:

```mermaid
flowchart TD
    User["User"] --> Method{"Configuration Method"}
    Method -->|"Binary Ninja Settings"| BNSettings["Binary Ninja Settings Interface"]
    Method -->|"TOML File"| TOMLFile["Configuration File (.toml)"]
    
    BNSettings --> BNParams["Plugin Settings"]
    TOMLFile --> TOMLParams["File Parameters"]
    
    BNParams --> Parameters["Configuration Parameters"]
    TOMLParams --> Parameters
    
    Parameters --> AgentConfig["ReverserAI Configuration"]
```

Sources: [README.md:78-97](), [__init__.py:33-126]()

### Binary Ninja Settings

To configure ReverserAI within Binary Ninja:

1. Open Binary Ninja
2. Navigate to `Settings`
3. Search for `reverser_ai`
4. Adjust the parameters according to your preferences
5. Restart Binary Ninja for changes to take effect

All settings in the Binary Ninja interface include detailed descriptions explaining their purpose and impact.

Sources: [README.md:100-108](), [__init__.py:33-126]()

### TOML Configuration File

For command-line usage or fine-tuned configuration, you can create a TOML configuration file. Use the provided `example_config.toml` as a starting point:

```toml
model_identifier = "mistral-7b-instruct"
use_mmap = true
n_threads = 0
n_gpu_layers = 99
seed = 0
verbose = false
```

This method is particularly useful when using the command-line tools included with ReverserAI, such as the `gpt_function_namer.py` script.

Sources: [README.md:112-122](), [example_config.toml:1-24]()

## Configuration Parameters

ReverserAI provides six primary configuration parameters that control model selection, hardware utilization, and operational behavior:

```mermaid
classDiagram
    class "Configuration Parameters" {
        model_identifier
        use_mmap
        n_threads
        n_gpu_layers
        seed
        verbose
    }
    
    class "model_identifier" {
        Controls model selection
        Values: "mistral-7b-instruct" or "mixtral-8x7b-instruct"
        Default: "mistral-7b-instruct"
    }
    
    class "use_mmap" {
        Controls memory mapping
        Values: true or false
        Default: true
    }
    
    class "n_threads" {
        Controls CPU utilization
        Values: 0 to max CPU threads
        Default: 0
    }
    
    class "n_gpu_layers" {
        Controls GPU utilization
        Values: 0 to 99
        Default: 99
    }
    
    class "seed" {
        Controls determinism
        Values: Any integer
        Default: 0
    }
    
    class "verbose" {
        Controls logging detail
        Values: true or false
        Default: false
    }
    
    "Configuration Parameters" --> "model_identifier"
    "Configuration Parameters" --> "use_mmap"
    "Configuration Parameters" --> "n_threads"
    "Configuration Parameters" --> "n_gpu_layers"
    "Configuration Parameters" --> "seed"
    "Configuration Parameters" --> "verbose"
```

Sources: [README.md:80-96](), [__init__.py:42-126](), [example_config.toml:1-24]()

### Model Selection (`model_identifier`)

This parameter determines which language model ReverserAI will use for inference.

| Model | Description | RAM Requirement | Strengths | Limitations |
|-------|-------------|----------------|-----------|-------------|
| `mistral-7b-instruct` | Smaller, faster model | ~5GB | Fast processing, suitable for limited hardware | Reduced quality in outputs compared to larger models |
| `mixtral-8x7b-instruct` | Larger, more powerful model | ~25GB | Enhanced reasoning capabilities and accuracy | Higher resource consumption, may require disabling memory mapping on machines with limited RAM |

Default: `mistral-7b-instruct`

Sources: [README.md:83-86](), [__init__.py:107-126](), [example_config.toml:4-9]()

### Memory Mapping (`use_mmap`)

Controls whether the model file is memory-mapped during loading.

| Value | Behavior | Advantages | Disadvantages |
|-------|----------|------------|--------------|
| `true` | Loads parts of the model on-demand | Reduced memory usage, faster initial loading | Slightly slower inference in some cases |
| `false` | Loads the entire model into memory | Potentially faster inference | Higher memory requirements, slower initial loading |

Default: `true`

**Note**: When using the larger `mixtral-8x7b-instruct` model on systems with limited RAM, you may need to set this to `false` to avoid memory errors.

Sources: [README.md:87-88](), [__init__.py:42-53](), [example_config.toml:11-12]()

### CPU Thread Utilization (`n_threads`)

Specifies the number of CPU threads to use for model inference.

| Value | Behavior |
|-------|----------|
| `0` | Prioritizes GPU usage over CPU |
| `1-N` | Uses the specified number of CPU threads |

Default: `0`

**Recommendation**: For CPU-only systems, set this to the maximum number of available CPU threads. For systems with powerful GPUs, keep this at 0 to minimize CPU overhead.

Sources: [README.md:89-90](), [__init__.py:54-66](), [example_config.toml:14-15]()

### GPU Layer Utilization (`n_gpu_layers`)

Determines how many model layers are offloaded to the GPU.

| Value | Behavior |
|-------|----------|
| `0` | Disables GPU usage |
| `1-98` | Offloads the specified number of layers to GPU |
| `99` | Offloads all possible layers to GPU |

Default: `99`

**Recommendation**: For systems with powerful GPUs, use the default value of 99. For systems with limited GPU capabilities, experiment with lower values or set to 0 to use CPU only.

Sources: [README.md:91-92](), [__init__.py:67-79](), [example_config.toml:17-18]()

### Determinism Seed (`seed`)

Sets a fixed seed for the model's random number generator to ensure deterministic outputs.

| Value | Behavior |
|-------|----------|
| `0` | Uses the default seed |
| Any other integer | Uses the specified seed |

Default: `0`

**Use Case**: Setting a fixed seed ensures that identical inputs produce identical outputs, which can be useful for debugging or when consistent results are required.

Sources: [README.md:93-94](), [__init__.py:80-92](), [example_config.toml:20-21]()

### Verbose Logging (`verbose`)

Controls the level of detail in logs related to model configuration and operation.

| Value | Behavior |
|-------|----------|
| `false` | Standard logging |
| `true` | Detailed logging of model configurations and operations |

Default: `false`

**Use Case**: Enable verbose logging when troubleshooting issues or when you need detailed information about model operation.

Sources: [README.md:95-96](), [__init__.py:93-105](), [example_config.toml:23-24]()

## Hardware-Based Configuration Recommendations

The optimal configuration depends on your hardware capabilities. Here are recommendations for different hardware scenarios:

```mermaid
flowchart TD
    Start["Start Configuration"] --> GPUQuestion{"Powerful GPU Available?"}
    
    GPUQuestion -->|"Yes"| GPUConfig["GPU-Optimized Configuration"]
    GPUQuestion -->|"No"| RAMQuestion{"RAM Available?"}
    
    GPUConfig --> GPUParams["n_gpu_layers = 99
                            n_threads = 0
                            model = Based on RAM"]
    
    RAMQuestion -->|">25GB"| LargeRAMConfig["High-RAM Configuration"]
    RAMQuestion -->|"5-25GB"| MediumRAMConfig["Medium-RAM Configuration"]
    RAMQuestion -->|"<5GB"| LowRAMConfig["Low-RAM Configuration"]
    
    LargeRAMConfig --> LargeParams["model = mixtral-8x7b-instruct
                                   use_mmap = true
                                   n_threads = Max Available"]
    
    MediumRAMConfig --> MediumParams["model = mistral-7b-instruct
                                    use_mmap = true
                                    n_threads = Max Available"]
    
    LowRAMConfig --> SmallParams["model = mistral-7b-instruct
                                use_mmap = false
                                n_threads = Max Available-2"]
```

Sources: [README.md:54-57](), [README.md:80-96]()

### High-Performance System

For systems with powerful GPUs (e.g., NVIDIA RTX series or Apple M1/M2 Pro/Max):

```toml
model_identifier = "mixtral-8x7b-instruct"  # If sufficient RAM available
use_mmap = true
n_threads = 0
n_gpu_layers = 99
```

### CPU-Only System

For systems without dedicated GPUs but with multiple CPU cores:

```toml
model_identifier = "mistral-7b-instruct"
use_mmap = true
n_threads = 12  # Adjust based on available CPU threads
n_gpu_layers = 0
```

### Limited Resources System

For systems with limited RAM and processing power:

```toml
model_identifier = "mistral-7b-instruct"
use_mmap = true
n_threads = 4  # Reduce to available CPU threads
n_gpu_layers = 0
```

Sources: [README.md:80-96](), [example_config.toml:1-24]()

## Configuration Flow

This diagram illustrates how configuration parameters flow through the ReverserAI system:

```mermaid
flowchart TD
    User["User"] --> Config{"Configuration Source"}
    Config --> BNSettings["Binary Ninja Settings"]
    Config --> TOMLFile["TOML Configuration File"]
    
    BNSettings --> PluginSettings["Plugin Settings Interface"]
    TOMLFile --> Parser["TOML Parser"]
    
    PluginSettings --> Params["Configuration Parameters"]
    Parser --> Params
    
    Params --> ModelID["model_identifier"]
    Params --> UseMMAPParam["use_mmap"]
    Params --> NThreadsParam["n_threads"]
    Params --> NGPULayersParam["n_gpu_layers"]
    Params --> SeedParam["seed"]
    Params --> VerboseParam["verbose"]
    
    ModelID --> ModelSelection{"Model Selection"}
    ModelSelection -->|"mistral-7b-instruct"| Mistral["LLM_Agent(mistral-7b)"]
    ModelSelection -->|"mixtral-8x7b-instruct"| Mixtral["LLM_Agent(mixtral-8x7b)"]
    
    UseMMAPParam --> Mistral
    NThreadsParam --> Mistral
    NGPULayersParam --> Mistral
    SeedParam --> Mistral
    VerboseParam --> Mistral
    
    UseMMAPParam --> Mixtral
    NThreadsParam --> Mixtral
    NGPULayersParam --> Mixtral
    SeedParam --> Mixtral
    VerboseParam --> Mixtral
    
    Mistral --> FunctionNameGPT["FunctionNameGPT"]
    Mixtral --> FunctionNameGPT
    
    FunctionNameGPT --> BNWrapper["Binary Ninja Integration"]
```

Sources: [README.md:78-97](), [README.md:136-146]()

## Model Performance Comparison

| Aspect | `mistral-7b-instruct` | `mixtral-8x7b-instruct` |
|--------|------------------------|--------------------------|
| RAM Required | ~5GB | ~25GB |
| Processing Speed | Faster | Slower |
| Quality of Outputs | Good | Better |
| Ideal Use Case | Quick processing, limited hardware | Complex code analysis, powerful hardware |
| Compatible Hardware | Most modern computers | High-end workstations |

Sources: [README.md:83-86](), [__init__.py:107-126]()

## Impact of Configuration on Performance

The specific configuration you choose can significantly impact both the quality of results and the performance of ReverserAI:

```mermaid
graph LR
    subgraph "Configuration Parameters"
        ModelID["model_identifier"]
        MMAP["use_mmap"]
        Threads["n_threads"]
        GPULayers["n_gpu_layers"]
    end
    
    subgraph "Performance Metrics"
        LoadTime["Initial Load Time"]
        MemoryUsage["Memory Usage"]
        ProcessSpeed["Processing Speed"]
        ResultQuality["Result Quality"]
    end
    
    ModelID -->|"larger model"| MemoryUsage
    ModelID -->|"larger model"| LoadTime
    ModelID -->|"larger model"| ProcessSpeed
    ModelID -->|"larger model"| ResultQuality
    
    MMAP -->|"true"| LoadTime
    MMAP -->|"true"| MemoryUsage
    
    Threads -->|"higher"| ProcessSpeed
    
    GPULayers -->|"higher"| ProcessSpeed
```

Sources: [README.md:80-96]()

## References

For more detailed information on using these configuration parameters, refer to:

- [Installation and Setup](#1.1) - For initial setup guidance
- [Usage Guide](#1.3) - For practical usage instructions
- [LLM Agent](#4.3) - For details on how configuration affects the underlying LLM agent
- [Supported Models](#4.1) - For more information about the available models

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



This page explains how to use ReverserAI's function renaming capabilities through the Binary Ninja plugin interface and via command line. For installation instructions, see [Installation and Setup](#1.1), and for detailed configuration options, see [Configuration Options](#1.2).

## Binary Ninja Plugin Usage

ReverserAI integrates into Binary Ninja and provides three main functions for AI-assisted function renaming.

### Accessing the Plugin

The plugin can be accessed through Binary Ninja's menu system under "Plugins" → "ReverserAI".

```mermaid
flowchart TD
    BN["Binary Ninja Interface"] --> Plugins["Plugins Menu"]
    Plugins --> ReverserAI["ReverserAI Submenu"]
    ReverserAI --> Command1["Rename Current Function"]
    ReverserAI --> Command2["Rename All Functions"]
    ReverserAI --> Command3["Enhance Function Naming with Context"]
```

Sources: [README.md:63-69]()

### Available Commands

ReverserAI provides three main commands through the Binary Ninja interface:

1. **Rename Current Function**: Analyzes and renames only the currently selected function.
2. **Rename All Functions**: Processes all functions in the binary file and suggests new names.
3. **Enhance Function Naming with Context**: Uses context-aware analysis to improve naming accuracy.

```mermaid
graph TD
    subgraph "ReverserAI Plugin Commands"
        RenameCurrent["Rename Current Function"] -->|"Selected function only"| AINameGeneration
        RenameAll["Rename All Functions"] -->|"All functions in binary"| AINameGeneration
        EnhanceNaming["Enhance Function Naming with Context"] -->|"Context-aware analysis"| AINameGeneration
        
        AINameGeneration["AI Name Generation"]
        AINameGeneration --> Results["Function name suggestions"]
        Results --> BNUpdate["Update Binary Ninja display"]
    end
```

Sources: [__init__.py:13-30]()

### Command Execution Flow

When you execute any of the ReverserAI commands, the process follows this general flow:

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja UI"
    participant Plugin as "ReverserAI Plugin"
    participant BGTask as "Background Task Manager"
    participant GPT as "Function Name GPT"
    participant LLM as "Local LLM (Mistral/Mixtral)"
    
    User->>BN: Select ReverserAI command
    BN->>Plugin: Execute plugin wrapper
    Plugin->>BGTask: Create background task
    
    alt Rename Current Function
        BGTask->>GPT: Request name for selected function
    else Rename All Functions
        BGTask->>BGTask: Traverse functions bottom-up
        loop For each function
            BGTask->>GPT: Request name suggestion
        end
    else Context-Enriched Naming
        BGTask->>BGTask: Collect related functions
        BGTask->>BGTask: Traverse functions bottom-up
        loop For related functions
            BGTask->>GPT: Request name with context
        end
    end
    
    GPT->>GPT: Extract HLIL code
    GPT->>GPT: Build prompt
    GPT->>LLM: Submit prompt
    LLM-->>GPT: Return suggestion
    GPT->>GPT: Filter output
    GPT-->>BGTask: Return suggested name
    BGTask->>BN: Apply function name
    BN-->>User: Display updated function name
```

Sources: [__init__.py:4-8](), [README.md:60-76]()

## Command-Line Usage

ReverserAI can also be used from the command line, which is particularly useful for parameter tuning and testing.

### Function Namer Script

The [`gpt_function_namer.py`](scripts/gpt_function_namer.py) script allows you to test function naming outside of Binary Ninja.

```mermaid
flowchart LR
    ConfigFile["TOML Configuration File"] --> Script["gpt_function_namer.py"]
    Script --> LLM["Local LLM"]
    LLM --> Output["Suggested Function Name"]
```

Sources: [README.md:111-122]()

### Example Command-Line Usage

The script takes a configuration file in TOML format as input:

```bash
python3 scripts/gpt_function_namer.py example_config.toml
```

This will output a suggested function name based on the code provided in the configuration file.

Sources: [README.md:111-122]()

## Usage Patterns and Examples

### Basic Function Renaming

The simplest way to use ReverserAI is to select a function in Binary Ninja and use the "Rename Current Function" command:

```mermaid
graph TD
    subgraph "Basic Function Renaming"
        Select["Select function in Binary Ninja"] --> Command["Run 'Rename Current Function'"]
        Command --> Wait["Wait for background task"]
        Wait --> View["View suggested name in log"]
        View --> Accept["Function name updated in Binary Ninja"]
    end
```

Sources: [README.md:63-76]()

### Bulk Function Renaming

For larger binaries, you can rename all functions at once:

```mermaid
graph TD
    subgraph "Bulk Function Renaming Process"
        Start["Open binary in Binary Ninja"] --> Command["Run 'Rename All Functions'"]
        Command --> BGTask["Background task processes all functions"]
        BGTask --> Progress["Progress shown in task manager"]
        Progress --> Results["All function names updated"]
    end
```

Sources: [README.md:63-76]()

### Context-Enriched Function Naming

This advanced feature analyzes relationships between functions to provide more accurate naming:

```mermaid
graph TD
    subgraph "Context-Enriched Function Naming"
        Start["Open binary in Binary Ninja"]
        Start --> Command["Run 'Enhance Function Naming with Context'"]
        Command --> Analysis["Static analysis identifies related functions"]
        Analysis --> Collection["Collect string and symbol information"]
        Collection --> Traversal["Traverse functions bottom-up"]
        Traversal --> AIAnalysis["AI analysis with contextual information"]
        AIAnalysis --> Results["Enhanced function names applied"]
    end
```

Sources: [README.md:125-132]()

## Component Interaction During Usage

The following diagram illustrates how the different components interact when using ReverserAI:

```mermaid
graph TD
    subgraph "User Interface"
        BN["Binary Ninja"]
        BNMenu["Plugin Menu"]
        BNLog["Log Window"]
    end
    
    subgraph "Plugin Components"
        WrapperRenameFunc["plugin_wrapper_rename_function_bg"]
        WrapperRenameAll["plugin_wrapper_rename_all_functions_bg"]
        WrapperContextEnriched["plugin_wrapper_context_enriched_function_naming_bg"]
        BGTaskManager["Background Task Manager"]
    end
    
    subgraph "Core Components"
        FuncNameGPTManager["BinjaFunctionNameGPTManager"]
        FuncNameGPTWrapper["FunctionNameGPTWrapper"]
        FuncNameGPT["FunctionNameGPT"]
        LLMAgent["LLM_Agent"]
    end
    
    BN --> BNMenu
    BNMenu --> WrapperRenameFunc
    BNMenu --> WrapperRenameAll
    BNMenu --> WrapperContextEnriched
    
    WrapperRenameFunc --> BGTaskManager
    WrapperRenameAll --> BGTaskManager
    WrapperContextEnriched --> BGTaskManager
    
    BGTaskManager --> FuncNameGPTManager
    FuncNameGPTManager --> FuncNameGPTWrapper
    FuncNameGPTWrapper --> FuncNameGPT
    FuncNameGPT --> LLMAgent
    LLMAgent --> FuncNameGPT
    FuncNameGPT --> FuncNameGPTWrapper
    FuncNameGPTWrapper --> FuncNameGPTManager
    FuncNameGPTManager --> BGTaskManager
    BGTaskManager --> BNLog
    BNLog --> BN
```

Sources: [__init__.py:4-8](), [README.md:136-146]()

## Expected Output and Results

When using ReverserAI, results are displayed in Binary Ninja's log window. For example, a function that performs XOR operations might be renamed from a generic name like `sub_401000` to the more descriptive `xor_two_numbers`.

Results include:
- The original function name
- The suggested function name
- The applied new function name

For bulk operations, you'll see a progress indicator in Binary Ninja's task manager, and a summary of renamed functions in the log window when the process completes.

Sources: [README.md:71-76]()

## Performance Considerations

Function renaming performance depends on your hardware configuration and the selected model:

- **Single Function Renaming**: Takes approximately 2-5 seconds with GPU acceleration or 20-30 seconds with CPU only.
- **Bulk Function Renaming**: Processing time scales with the number of functions in the binary.
- **Context-Enriched Naming**: Requires additional analysis time but produces more accurate results.

For optimal performance, refer to the [Configuration Options](#1.2) page to tune settings to your hardware.

Sources: [README.md:54-58](), [README.md:78-80]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



This document provides a detailed explanation of ReverserAI's system architecture, focusing on the core components and their interactions. It explores how the system is structured to facilitate AI-assisted reverse engineering through local Large Language Models (LLMs) while maintaining modularity for potential extension to various reverse engineering platforms.

For specific details on installation, see [Installation and Setup](#1.1). For information about usage, refer to [Usage Guide](#1.3).

## Core Design Principles

ReverserAI's architecture is built on several key design principles:

1. **Separation of Concerns**: Clear division between AI functionality and reverse engineering tool integration
2. **Modularity**: Components designed to be reused and extended to other platforms
3. **Asynchronous Processing**: Background task execution to maintain UI responsiveness
4. **Resource Efficiency**: Singleton patterns and optimized configurations for managing LLM interactions
5. **Context Awareness**: Leveraging static analysis insights to enhance AI-generated results

## High-Level Architecture

```mermaid
graph TD
    User["User"] --> BN["Binary Ninja"]
    BN --> RA["ReverserAI Plugin"]
    
    subgraph "Core Components"
        RA --> BNI["Binary Ninja Integration"]
        RA --> GPTM["GPT Module"]
        
        BNI --> BT["Background Task System"]
        BNI --> FNM["Function Name Manager"]
        BNI --> UTIL["Static Analysis Utilities"]
        
        GPTM --> LLM["LLM_Agent"]
        GPTM --> FGPT["FunctionNameGPT"]
        GPTM --> FNW["FunctionNameGPTWrapper"]
    end
    
    CONFIG["Configuration"] --> RA
    
    BNI --> DECOMP["Decompiled Code"]
    DECOMP --> GPTM
    GPTM --> SUGG["Function Name Suggestions"]
    SUGG --> BNI
```

The architecture consists of two primary components:

1. **Binary Ninja Integration**: Handles all interactions with the Binary Ninja API, manages background tasks, and provides utilities for function analysis.

2. **GPT Module**: Manages LLM interactions, builds prompts, processes responses, and generates function name suggestions.

Configuration parameters control model selection, hardware utilization, and other operational settings.

Sources: [README.md:137-146]()

## Binary Ninja Integration Layer

```mermaid
classDiagram
    class BGTask {
        +bv: BinaryView
        +msg: string
        +f: function
        +__init__(bv, msg, f)
        +run()
    }
    
    class BGTaskFunction {
        +bv: BinaryView
        +msg: string
        +f: function
        +arg: any
        +__init__(bv, msg, f, arg)
        +run()
    }
    
    class BinjaFunctionNameGPTManager {
        -_binja_function_name_gpt: FunctionNameGPTWrapper
        +__init__()
        +get_instance()
    }
    
    BGTask --|> BackgroundTaskThread
    BGTaskFunction --|> BackgroundTaskThread
    BinjaFunctionNameGPTManager -- FunctionNameGPTWrapper
    
    note for BinjaFunctionNameGPTManager "Singleton pattern\nEnsures single FunctionNameGPTWrapper instance"
```

### Background Task System

The Binary Ninja Integration layer contains two key classes for asynchronous execution:

1. **BGTask**: Executes a function as a background task, preventing UI blocking during potentially lengthy operations.
   
2. **BGTaskFunction**: A specialized version for operations that need an additional argument, typically used with functions that operate on a specific Binary Ninja function object.

These background task classes are used by plugin wrapper functions to initiate asynchronous operations for:
- Renaming a single function (`plugin_wrapper_rename_function_bg`)
- Renaming all functions (`plugin_wrapper_rename_all_functions_bg`)
- Context-enriched function naming (`plugin_wrapper_context_enriched_function_naming_bg`)

Sources: [reverser_ai/binary_ninja/__init__.py:1-32](), [reverser_ai/binary_ninja/__init__.py:180-233]()

### Function Name Manager

The `BinjaFunctionNameGPTManager` implements the singleton design pattern to ensure that only one instance of `FunctionNameGPTWrapper` is created throughout the application's lifecycle. This approach:

1. Conserves resources by avoiding multiple initializations of the LLM
2. Provides a centralized access point for GPT-based function naming functionality
3. Maintains consistent state across different operations

```mermaid
sequenceDiagram
    participant Plugin as "Plugin Command"
    participant Manager as "BinjaFunctionNameGPTManager"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "LLM_Agent"
    
    Plugin->>Manager: get_instance()
    alt First call
        Manager->>Wrapper: new FunctionNameGPTWrapper()
        Wrapper->>GPT: initialize
        GPT->>LLM: initialize
    else Subsequent calls
        Manager-->>Plugin: return existing instance
    end
    Plugin->>Wrapper: apply_suggestion(function)
    Wrapper->>GPT: get_function_name_suggestion(code)
    GPT->>LLM: generate_response(prompt)
    LLM-->>GPT: return response
    GPT-->>Wrapper: return filtered name
    Wrapper->>Plugin: update function name
```

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

## GPT Module

```mermaid
classDiagram
    class FunctionNameGPT {
        +agent: LLM_Agent
        +__init__(config)
        +build_prompt(code)
        +query_gpt_for_function_name_suggestion(code)
        +get_function_name_suggestion(code)
        +filter_output(output)*
    }
    
    class LLM_Agent {
        +config
        +__init__(config)
        +build_prompt(prompt)
        +generate_response(prompt)
    }
    
    FunctionNameGPT --> LLM_Agent
```

The GPT Module is responsible for all interactions with Large Language Models. It consists of two main classes:

1. **FunctionNameGPT**: Specialized for generating function name suggestions based on decompiled code. It:
   - Builds prompts tailored for function name suggestions
   - Queries the LLM for responses
   - Filters and formats the outputs into suitable function names

2. **LLM_Agent**: Handles direct interactions with the local LLM, including:
   - Model initialization and configuration
   - Prompt formatting
   - Response generation

The module applies empirically determined parameters to balance suggestion quality and processing time, including:
- Context length limits (4000 tokens)
- Maximum token generation (5000 tokens)
- Temperature setting (0.8) for balanced creativity and precision
- Repeat penalty (1.0) to discourage repetitive outputs

Sources: [reverser_ai/gpt/function_name_gpt.py:1-123]()

## Data Flow

### Function Renaming Workflow

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja"
    participant Plugin as "ReverserAI Plugin"
    participant BGTask as "Background Task"
    participant Manager as "BinjaFunctionNameGPTManager"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "LLM_Agent"
    
    User->>BN: Select function
    User->>BN: Choose "Rename Function"
    BN->>Plugin: Trigger plugin_wrapper_rename_function_bg
    Plugin->>BGTask: Create BGTaskFunction
    BGTask->>Manager: get_instance()
    Manager->>Wrapper: Return singleton instance
    BGTask->>Wrapper: apply_suggestion(function)
    Wrapper->>BN: Get decompiled code (HLIL)
    BN-->>Wrapper: Return HLIL
    Wrapper->>GPT: get_function_name_suggestion(code)
    GPT->>GPT: build_prompt(code)
    GPT->>LLM: generate_response(prompt)
    LLM-->>GPT: Return suggestion
    GPT->>GPT: filter_output(suggestion)
    GPT-->>Wrapper: Return filtered name
    Wrapper->>BN: Update function name
    BN-->>User: Display renamed function
```

This sequence diagram illustrates the workflow when a user renames a single function. The process begins with the user selecting a function and invoking the rename command, which triggers the background task system to avoid blocking the UI. The singleton function name manager provides access to the GPT wrapper, which retrieves decompiled code, obtains a name suggestion from the GPT module, and applies the suggested name to the function.

Sources: [reverser_ai/binary_ninja/__init__.py:98-114](), [reverser_ai/binary_ninja/__init__.py:180-197]()

### Context-Enriched Function Naming

```mermaid
graph TD
    subgraph "Context Collection"
        Start["Start Context-Enriched Naming"] --> Strings["collect_string_related_functions()"]
        Start --> Symbols["collect_symbol_related_functions()"]
        Strings --> Union["Union of Collections"]
        Symbols --> Union
    end
    
    subgraph "Function Processing"
        Union --> Iterate["Iterate Through Functions"]
        Iterate --> CheckHLIL{"Has HLIL?"}
        CheckHLIL -->|"No"| NextFunction["Next Function"]
        CheckHLIL -->|"Yes"| CheckPreselected{"In Preselected Set?"}
        CheckPreselected -->|"No"| NextFunction
        CheckPreselected -->|"Yes"| CheckDerived{"Is Name Derived?"}
        CheckDerived -->|"Yes"| NextFunction
        CheckDerived -->|"No"| Rename["Apply GPT Suggestion"]
        Rename --> NextFunction
        NextFunction --> CheckMore{"More Functions?"}
        CheckMore -->|"Yes"| Iterate
        CheckMore -->|"No"| End["Naming Complete"]
    end
```

Context-enriched function naming focuses on functions that are likely to benefit most from AI-assisted naming. It:

1. Collects functions that interact with strings and symbols, which often provide meaningful context
2. Focuses renaming efforts on this subset of functions, improving efficiency
3. Applies the same GPT-based naming process to eligible functions
4. Skips functions with derived names or without HLIL output

This approach enhances the effectiveness of the AI by targeting functions with rich contextual information, which typically produces better naming suggestions.

Sources: [reverser_ai/binary_ninja/__init__.py:146-178](), [reverser_ai/binary_ninja/__init__.py:218-233]()

## Configuration System

```mermaid
flowchart TD
    User["User"] --> Config{"Configuration Sources"}
    Config --> BNSettings["Binary Ninja Settings"]
    Config --> TOMLFile["TOML Configuration File"]
    
    BNSettings --> Params["Configuration Parameters"]
    TOMLFile --> Params
    
    Params --> ModelID["model_identifier"]
    Params --> UseMMAPParam["use_mmap"]
    Params --> NThreadsParam["n_threads"]
    Params --> NGPULayersParam["n_gpu_layers"]
    Params --> SeedParam["seed"]
    Params --> VerboseParam["verbose"]
    
    ModelID --> ModelSelection{"Model Selection"}
    ModelSelection -->|"mistral-7b-instruct"| Small["5GB RAM Model"]
    ModelSelection -->|"mixtral-8x7b-instruct"| Large["25GB RAM Model"]
    
    UseMMAPParam --> MMAP{"Memory Mapping"}
    NThreadsParam --> CPU["CPU Thread Utilization"]
    NGPULayersParam --> GPU["GPU Layer Utilization"]
    
    Small --> Init["Model Initialization"]
    Large --> Init
    MMAP --> Init
    CPU --> Init
    GPU --> Init
    SeedParam --> Init
    VerboseParam --> Init
```

The configuration system provides extensive flexibility for tailoring ReverserAI to different hardware capabilities and analysis needs. Key configuration parameters include:

| Parameter | Purpose | Options |
|-----------|---------|---------|
| `model_identifier` | Selects the LLM model | `mistral-7b-instruct` (5GB RAM)<br>`mixtral-8x7b-instruct` (25GB RAM) |
| `use_mmap` | Controls memory mapping | `true`: Load model data on demand<br>`false`: Load entire model at once |
| `n_threads` | Sets CPU thread usage | `0`: Disable CPU<br>`1+`: Number of threads to use |
| `n_gpu_layers` | Controls GPU acceleration | `0`: Disable GPU<br>`1+`: Number of layers to offload to GPU |
| `seed` | Sets randomness seed | Fixed value for deterministic results |
| `verbose` | Controls logging detail | `true`/`false` |

These parameters can be set through Binary Ninja settings or a TOML configuration file, allowing users to optimize the system for their specific hardware and usage patterns.

Sources: [README.md:78-97]()

## Component Interactions and Dependencies

```mermaid
graph LR
    subgraph "Binary Ninja Integration"
        BNI["Binary Ninja Integration"]
        BGTask["Background Task System"]
        FNManager["BinjaFunctionNameGPTManager"]
        Utils["Static Analysis Utilities"]
        
        BNI --> BGTask
        BNI --> FNManager
        BNI --> Utils
    end
    
    subgraph "GPT Module"
        FNWrapper["FunctionNameGPTWrapper"]
        FGPT["FunctionNameGPT"]
        LLM["LLM_Agent"]
        
        FNWrapper --> FGPT
        FGPT --> LLM
    end
    
    FNManager --> FNWrapper
    
    subgraph "Binary Ninja"
        BINA["Binary Ninja API"]
        HLIL["HLIL Decompiler"]
        
        BINA --> HLIL
    end
    
    Utils --> BINA
    BNI --> BINA
    FNWrapper --> HLIL
```

The architecture features several key dependencies and interactions:

1. The Binary Ninja Integration component depends on:
   - Binary Ninja API for accessing binary analysis data
   - Background Task System for asynchronous operations
   - Function Name Manager for centralized access to GPT functionality
   - Static Analysis Utilities for context-enriched function analysis

2. The GPT Module depends on:
   - Binary Ninja's HLIL decompiler output for code analysis
   - LLM_Agent for interaction with local language models
   - Configuration parameters for model optimization

3. The Function Name Manager forms the bridge between these components, maintaining a singleton instance of the FunctionNameGPTWrapper to ensure efficient resource usage.

Sources: [README.md:137-146](), [reverser_ai/binary_ninja/__init__.py:1-95]()

This architecture ensures that ReverserAI can efficiently leverage local LLMs for function naming while maintaining modularity, responsiveness, and extensibility to other reverse engineering platforms.

---

# Page: Function Renaming Workflow

# Function Renaming Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [reverser_ai/binary_ninja/function_name_gpt_wrapper.py](reverser_ai/binary_ninja/function_name_gpt_wrapper.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



## Purpose and Scope

This document details the end-to-end workflow of ReverserAI's function renaming process, from user initiation to the application of suggested function names in Binary Ninja. It explains how decompiler output is processed, sent to a local Large Language Model (LLM), and how the resulting suggestions are filtered and applied. For information about configuration options and supported models, see [Configuration Options](#1.2) and [Supported Models](#4.1).

## Overview

ReverserAI's function renaming capability helps reverse engineers by automatically suggesting semantically meaningful function names based on decompiled code analysis. This workflow integrates Binary Ninja's decompilation capabilities with local LLMs to generate function names that reflect the purpose and behavior of the analyzed code.

```mermaid
flowchart TD
    User["User"] -->|"Initiates Rename"| BN["Binary Ninja"]
    BN -->|"Triggers Plugin"| Plugin["ReverserAI Plugin"]
    Plugin -->|"Creates"| BGTask["Background Task"]
    BGTask -->|"Processes Functions"| Wrapper["FunctionNameGPTWrapper"]
    Wrapper -->|"Extracts HLIL"| DecompilerOut["Decompiled Code"]
    Wrapper -->|"Sends to"| GPT["FunctionNameGPT"]
    GPT -->|"Builds Prompt"| Prompt["Custom LLM Prompt"]
    GPT -->|"Queries"| LLM["Local LLM"]
    LLM -->|"Returns"| RawOutput["Raw Suggestion"]
    GPT -->|"Filters"| CleanOutput["Clean Function Name"]
    Wrapper -->|"Applies Name"| BN
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py](), [reverser_ai/gpt/function_name_gpt.py]()

## Detailed Workflow

The function renaming workflow can be initiated in two primary ways: renaming a single function or renaming all functions in a binary. Both follow the same core process but differ in scale and traversal approach.

### Single Function Renaming Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant BN as "Binary Ninja"
    participant Plugin as "ReverserAI Plugin"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    participant LLM as "LLM_Agent"
    
    User->>BN: Right-click function & select "Rename Function"
    BN->>Plugin: Trigger rename command
    Plugin->>Wrapper: apply_suggestion(function)
    Wrapper->>Wrapper: get_hlil_output(function)
    Wrapper->>GPT: get_function_name_suggestion(hlil_code)
    GPT->>GPT: build_prompt(hlil_code)
    GPT->>LLM: generate_response(prompt)
    LLM-->>GPT: raw_output
    GPT->>GPT: filter_output(raw_output)
    GPT-->>Wrapper: suggested_name
    Wrapper->>BN: function.name = suggested_name
    BN-->>User: Display renamed function
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:78-95](), [reverser_ai/gpt/function_name_gpt.py:79-97]()

### Rename All Functions Workflow

When renaming all functions, ReverserAI processes functions in a bottom-up traversal order, which allows it to build context as it moves up the call graph.

```mermaid
sequenceDiagram
    participant User as "User"
    participant BN as "Binary Ninja"
    participant Plugin as "ReverserAI Plugin"
    participant BGTask as "Background Task Manager"
    participant Utils as "Binary Ninja Utils"
    participant Wrapper as "FunctionNameGPTWrapper"
    
    User->>BN: Select "Rename All Functions"
    BN->>Plugin: Trigger plugin command
    Plugin->>BGTask: Create background task
    BGTask->>Utils: Traverse functions bottom-up
    
    loop For each function
        Utils->>Utils: Check if function has HLIL
        Utils->>Utils: Check if name is derived
        Utils->>Wrapper: apply_suggestion(function)
        Note over Wrapper: Same sequence as in single function renaming
        Wrapper-->>BN: Update function name
    end
    
    BGTask-->>User: Complete renaming process
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py]()

## Component Breakdown

### Function Name GPT Wrapper

The `FunctionNameGPTWrapper` class serves as the bridge between Binary Ninja and the LLM component. It has the following key responsibilities:

1. **Configuration Management**: Reads configuration settings from Binary Ninja.
2. **HLIL Extraction**: Extracts High-Level Intermediate Language (HLIL) representation of functions.
3. **Name Suggestion Application**: Applies the suggested names to functions in Binary Ninja.

```mermaid
classDiagram
    class FunctionNameGPTWrapper {
        +name_gpt: FunctionNameGPT
        +read_config(): dict
        +get_hlil_output(function): str
        +get_function_name_suggestion(function): str
        +apply_suggestion(function): void
    }
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:7-95]()

### Function Name GPT

The `FunctionNameGPT` class handles the interaction with the LLM and processes the resulting suggestions:

1. **Prompt Construction**: Builds customized prompts containing the decompiled code.
2. **LLM Querying**: Sends prompts to the LLM and retrieves responses.
3. **Output Filtering**: Cleans and normalizes the raw LLM output into usable function names.

```mermaid
classDiagram
    class FunctionNameGPT {
        +agent: LLM_Agent
        +build_prompt(code): str
        +query_gpt_for_function_name_suggestion(code): str
        +get_function_name_suggestion(code): str
        +filter_output(output): str
    }
```

Sources: [reverser_ai/gpt/function_name_gpt.py:4-122]()

## Key Processes

### HLIL Extraction Process

The extraction of HLIL (High-Level Intermediate Language) is a critical step in the function renaming workflow. HLIL provides a higher-level representation of the binary code that is more readable and contains more semantic information than raw assembly.

```
function_get_hlil_output(function):
    1. Get the function object from Binary Ninja
    2. Access the HLIL representation via function.hlil.root.lines
    3. Format the output as a string with proper indentation
    4. Return the formatted HLIL string
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:50-63]()

### Prompt Construction

The LLM requires a carefully crafted prompt to generate useful function name suggestions. The prompt construction process:

```
function_build_prompt(code):
    1. Create a detailed instruction explaining the task
    2. Include an example of a good function name
    3. Add the decompiled code for analysis
    4. Format according to the LLM's expected input structure
    5. Return the complete prompt
```

The prompt is designed to instruct the LLM to analyze the operations, logic, and patterns in the code and suggest a suitable name up to 20 characters long, without additional explanation.

Sources: [reverser_ai/gpt/function_name_gpt.py:46-64]()

### Output Filtering

The raw output from the LLM may contain unnecessary elements or formatting that needs to be cleaned:

```
function_filter_output(output):
    1. Strip leading and trailing whitespace
    2. Split on newlines and take the first line
    3. Remove escape characters for underscores
    4. Remove backticks
    5. Return the cleaned function name
```

Sources: [reverser_ai/gpt/function_name_gpt.py:99-122]()

## Data Flow

The following diagram illustrates the data flow during the function renaming process:

```mermaid
flowchart TD
    function["Binary Ninja Function"] -->|"Input"| hlil_extraction["get_hlil_output()"]
    hlil_extraction -->|"HLIL String"| prompt_builder["build_prompt()"]
    prompt_builder -->|"Formatted Prompt"| llm_query["LLM_Agent.generate_response()"]
    llm_query -->|"Raw Output"| output_filter["filter_output()"]
    output_filter -->|"Clean Function Name"| rename["function.name = suggested_name"]
```

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py](), [reverser_ai/gpt/function_name_gpt.py]()

## Configuration Influence on Workflow

The function renaming workflow is influenced by several configuration parameters that control the behavior of the LLM and the processing of functions:

| Parameter | Description | Impact on Workflow |
|-----------|-------------|-------------------|
| `model_identifier` | Selected LLM model | Affects processing speed and quality of names |
| `use_mmap` | Memory mapping setting | Influences model loading and memory usage |
| `n_threads` | CPU thread utilization | Affects processing speed |
| `n_gpu_layers` | GPU layer utilization | Determines hardware acceleration level |
| `seed` | Randomness seed | Controls determinism of suggestions |

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:27-46](), [README.md:83-96]()

## Context-Enhanced Function Renaming

ReverserAI also provides a context-enhanced function renaming mode that uses static analysis information to improve naming suggestions:

```mermaid
flowchart TD
    Start["Start Context-Enhanced Naming"] --> Collect["Collect Related Functions"]
    Collect --> StringRelated["String-Related Functions"]
    Collect --> SymbolRelated["Symbol-Related Functions"]
    StringRelated --> PreselectedFuncs["Preselected Functions"]
    SymbolRelated --> PreselectedFuncs
    PreselectedFuncs --> Traverse["Traverse Bottom-Up"]
    
    Traverse --> CheckHLIL{"Has HLIL?"}
    CheckHLIL -->|"Yes"| CheckDerived{"Is Name Derived?"}
    CheckHLIL -->|"No"| NextFunc["Next Function"]
    CheckDerived -->|"Yes"| Rename["Request GPT Name Suggestion"]
    CheckDerived -->|"No"| NextFunc
    
    Rename --> Apply["Apply Suggested Name"]
    Apply --> NextFunc
    NextFunc --> CheckMore{"More Functions?"}
    CheckMore -->|"Yes"| Traverse
    CheckMore -->|"No"| Complete["Naming Complete"]
```

This mode enhances the regular workflow by:
1. Identifying functions related by strings and symbols
2. Traversing the call graph in a bottom-up order
3. Applying context from already-renamed functions to improve naming accuracy

Sources: [README.md:125-132]()

## Error Handling

The function renaming workflow includes error handling to manage scenarios where the LLM fails to provide a valid suggestion:

1. **Token Limit Exceeded**: If the decompiled code exceeds the LLM's token limit, the system raises a `ValueError` with an appropriate message.
2. **General Failures**: The `apply_suggestion` method catches exceptions and logs warnings without crashing the entire renaming process.

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:93-95](), [reverser_ai/gpt/function_name_gpt.py:94-97]()

## Summary

The function renaming workflow in ReverserAI represents a seamless integration between Binary Ninja's decompilation capabilities and local LLM inference to generate semantically meaningful function names. The process extracts HLIL representation, builds tailored prompts, queries the LLM, filters the output, and applies the suggested names. This workflow can be applied to individual functions or to all functions in a binary, with optional context enrichment for improved naming accuracy.

---

# Page: Binary Ninja Integration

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

# Page: Function Name Manager

# Function Name Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)
- [reverser_ai/binary_ninja/function_name_gpt_wrapper.py](reverser_ai/binary_ninja/function_name_gpt_wrapper.py)

</details>



## Overview

The Function Name Manager is a core component of the ReverserAI system that manages the integration between Binary Ninja and the GPT-based function naming capabilities. It implements the singleton design pattern to ensure efficient resource utilization when interacting with large language models (LLMs). This component serves as the central coordination point for all function renaming operations within the Binary Ninja environment.

For information about how function names are generated by the LLM, see [Function Name GPT](#4.2). For details on context-enriched naming strategies, see [Context-Enriched Function Naming](#3.2).

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

## Architecture

The Function Name Manager architecture centers around the `BinjaFunctionNameGPTManager` class, which maintains a single instance of `FunctionNameGPTWrapper`. This design prevents redundant initialization of resource-intensive LLM models and provides a consistent interface for all function renaming operations.

```mermaid
flowchart TD
    subgraph "Function Name Manager"
        FNManager["BinjaFunctionNameGPTManager"]
        FNManagerInstance["manager_function_name_gpt"]
    end

    subgraph "Bridge Component"
        FNWrapper["FunctionNameGPTWrapper"]
    end

    subgraph "GPT Component"
        FNameGPT["FunctionNameGPT"]
    end

    subgraph "Binary Ninja Operations"
        RenameFunction["plugin_wrapper_rename_function"]
        RenameAll["plugin_wrapper_rename_all_functions"]
        ContextEnriched["plugin_wrapper_context_enriched_function_naming"]
    end

    subgraph "Background Tasks"
        BGRenameFunction["plugin_wrapper_rename_function_bg"]
        BGRenameAll["plugin_wrapper_rename_all_functions_bg"]
        BGContextEnriched["plugin_wrapper_context_enriched_function_naming_bg"]
    end

    FNManager --> FNManagerInstance
    FNManagerInstance -- "get_instance()" --> FNWrapper
    FNWrapper -- "initializes" --> FNameGPT
    RenameFunction -- "uses" --> FNManagerInstance
    RenameAll -- "uses" --> FNManagerInstance
    ContextEnriched -- "uses" --> FNManagerInstance
    BGRenameFunction -- "starts task for" --> RenameFunction
    BGRenameAll -- "starts task for" --> RenameAll
    BGContextEnriched -- "starts task for" --> ContextEnriched
```

**Function Name Manager Component Relationships**

Sources: [reverser_ai/binary_ninja/__init__.py:61-95](), [reverser_ai/binary_ninja/__init__.py:98-178]()

## Core Components

### BinjaFunctionNameGPTManager

The `BinjaFunctionNameGPTManager` class implements the singleton pattern to manage a single instance of `FunctionNameGPTWrapper` across all plugin functions. This approach ensures that:

1. The resource-intensive LLM components are initialized only once
2. Multiple function renaming operations share the same wrapper instance
3. System resources are used efficiently

```mermaid
classDiagram
    class BinjaFunctionNameGPTManager {
        -_binja_function_name_gpt: FunctionNameGPTWrapper
        +__init__()
        +get_instance(): FunctionNameGPTWrapper
    }
    
    class FunctionNameGPTWrapper {
        -name_gpt: FunctionNameGPT
        +__init__()
        +read_config(): dict
        +get_hlil_output(f): str
        +get_function_name_suggestion(f): str
        +apply_suggestion(f): void
    }
    
    BinjaFunctionNameGPTManager --> FunctionNameGPTWrapper: manages
```

**BinjaFunctionNameGPTManager Class Structure**

Key methods:
- `__init__()`: Initializes the manager with a null wrapper instance
- `get_instance()`: Returns the singleton instance, creating it if needed

The manager is initialized as a global variable `manager_function_name_gpt` to be accessed by all plugin functions.

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

### FunctionNameGPTWrapper

The `FunctionNameGPTWrapper` serves as a bridge between Binary Ninja's decompiler output and the `FunctionNameGPT` functionality. It:

1. Extracts HLIL (High-Level Intermediate Language) code from Binary Ninja functions
2. Interfaces with the `FunctionNameGPT` component to generate name suggestions
3. Applies suggested names to functions within Binary Ninja

Key methods:
- `read_config()`: Reads configuration settings from Binary Ninja
- `get_hlil_output(f)`: Extracts formatted HLIL code from a function
- `get_function_name_suggestion(f)`: Obtains a name suggestion for a function
- `apply_suggestion(f)`: Applies a suggested name to a function

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:7-96]()

## Function Renaming Workflows

The Function Name Manager supports three primary workflows for renaming functions:

1. **Single Function Renaming**: Renames a specific function selected by the user
2. **Batch Function Renaming**: Renames all functions in the binary view
3. **Context-Enriched Function Naming**: Uses context from strings and symbols for more accurate naming

Each workflow has a direct implementation and a background task wrapper to prevent UI blocking.

```mermaid
sequenceDiagram
    participant UI as "Binary Ninja UI"
    participant BGTask as "Background Task"
    participant Manager as "BinjaFunctionNameGPTManager"
    participant Wrapper as "FunctionNameGPTWrapper"
    participant GPT as "FunctionNameGPT"
    
    UI->>BGTask: Invoke rename operation
    BGTask->>Manager: get_instance()
    Manager-->>BGTask: FunctionNameGPTWrapper instance
    
    alt Single Function Renaming
        BGTask->>Wrapper: apply_suggestion(function)
    else Batch Function Renaming
        BGTask->>BGTask: traverse_functions_bottom_up()
        loop For each function
            BGTask->>Wrapper: apply_suggestion(function)
        end
    else Context-Enriched Naming
        BGTask->>BGTask: collect string/symbol related functions
        loop For preselected functions
            BGTask->>Wrapper: apply_suggestion(function)
        end
    end
    
    Wrapper->>Wrapper: get_hlil_output(function)
    Wrapper->>GPT: get_function_name_suggestion(hlil)
    GPT-->>Wrapper: suggested_name
    Wrapper->>UI: Apply name to function
```

**Function Renaming Workflow**

Sources: [reverser_ai/binary_ninja/__init__.py:98-233](), [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:65-96]()

### Single Function Renaming

The single function renaming workflow is implemented by `plugin_wrapper_rename_function` and its background task version `plugin_wrapper_rename_function_bg`. This workflow:

1. Retrieves the singleton instance of the Function Name Manager
2. Applies a GPT-based name suggestion to the specified function

Sources: [reverser_ai/binary_ninja/__init__.py:98-114](), [reverser_ai/binary_ninja/__init__.py:180-197]()

### Batch Function Renaming

The batch function renaming workflow is implemented by `plugin_wrapper_rename_all_functions` and its background task version `plugin_wrapper_rename_all_functions_bg`. This workflow:

1. Retrieves the singleton instance of the Function Name Manager
2. Traverses functions in a bottom-up order (starting with leaf functions)
3. Checks if each function has HLIL output and if its name is not derived
4. Applies GPT-based name suggestions to eligible functions

This bottom-up approach enables more context-aware naming by propagating information from called functions to callers.

Sources: [reverser_ai/binary_ninja/__init__.py:116-144](), [reverser_ai/binary_ninja/__init__.py:200-215]()

### Context-Enriched Function Naming

The context-enriched function naming workflow is implemented by `plugin_wrapper_context_enriched_function_naming` and its background task version `plugin_wrapper_context_enriched_function_naming_bg`. This workflow:

1. Retrieves the singleton instance of the Function Name Manager
2. Collects functions that interact with strings and symbols
3. Applies GPT-based name suggestions to these preselected functions

By focusing on functions with string and symbol interactions, this workflow prioritizes renaming functions that are likely to have clear purposes or external interactions.

Sources: [reverser_ai/binary_ninja/__init__.py:146-178](), [reverser_ai/binary_ninja/__init__.py:218-233]()

## Configuration

The Function Name Manager reads configuration settings from Binary Ninja through the `read_config()` method in `FunctionNameGPTWrapper`. These settings control the behavior of the underlying GPT model.

| Setting | Binary Ninja Setting Key | Description |
|---------|-------------------------|------------|
| Model Identifier | `reverser_ai.model_identifier` | The identifier for the LLM model to use |
| Use Memory Mapping | `reverser_ai.use_mmap` | Whether to use memory mapping for loading the model |
| Thread Count | `reverser_ai.n_threads` | Number of CPU threads to use |
| GPU Layers | `reverser_ai.n_gpu_layers` | Number of model layers to offload to GPU |
| Seed | `reverser_ai.seed` | Random seed for deterministic results |
| Verbose | `reverser_ai.verbose` | Whether to enable verbose logging |

For more information about configuration options, see [Configuration Options](#1.2).

Sources: [reverser_ai/binary_ninja/function_name_gpt_wrapper.py:27-48]()

## Integration with Background Task System

To maintain UI responsiveness during potentially lengthy LLM operations, the Function Name Manager integrates with Binary Ninja's background task system through the `BGTask` and `BGTaskFunction` classes. This integration ensures that:

1. The UI remains responsive during function renaming operations
2. Users can continue working with Binary Ninja while renaming tasks execute
3. Progress is displayed through Binary Ninja's task manager

For more information about the background task system, see [Background Task System](#3.3).

Sources: [reverser_ai/binary_ninja/__init__.py:9-58](), [reverser_ai/binary_ninja/__init__.py:180-233]()

---

# Page: Context-Enriched Function Naming

# Context-Enriched Function Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)
- [reverser_ai/binary_ninja/utils.py](reverser_ai/binary_ninja/utils.py)

</details>



This page documents the Context-Enriched Function Naming system in ReverserAI, which enhances function renaming by leveraging contextual information from strings and symbols referenced by functions. Unlike the basic function renaming capability (covered in [Function Name Manager](#3.1)), context-enriched naming specifically targets functions that interact with meaningful program elements to provide more accurate and semantically rich function names.

## Purpose and Mechanism

Context-enriched function naming addresses a common challenge in reverse engineering: giving meaningful names to functions based on their behavior and context. The system identifies functions that interact with strings and symbols (such as API calls, imports, and data references), prioritizes them for analysis, and uses LLMs to generate appropriate names based on this context.

```mermaid
flowchart TD
    subgraph "Context-Enriched Function Naming Process"
        Start["Start Context-Enriched Naming"] --> CollectContext["Collect Contextual Information"]
        CollectContext --> IdentifyFunctions["Identify Functions With Rich Context"]
        IdentifyFunctions --> TraverseGraph["Traverse Call Graph Bottom-Up"]
        TraverseGraph --> ApplyGPT["Apply GPT Naming Suggestions"]
    end
```

Sources: [reverser_ai/binary_ninja/__init__.py:146-177]()

## Key Components and Data Flow

The context-enriched function naming system consists of several cooperating components that collect, analyze, and apply contextual information to function naming.

```mermaid
flowchart LR
    subgraph "Context Collection"
        StringRelated["collect_string_related_functions()"]
        SymbolRelated["collect_symbol_related_functions()"]
    end

    subgraph "Function Processing"
        Traversal["traverse_functions_bottom_up()"]
        DerivedCheck["is_derived_func_name()"]
    end

    subgraph "GPT Integration"
        GPTWrapper["FunctionNameGPTWrapper"]
        GPTManager["BinjaFunctionNameGPTManager"]
    end

    BinaryNinja["Binary Ninja View"] --> StringRelated
    BinaryNinja --> SymbolRelated
    
    StringRelated --> PreselectedFunctions["Preselected Functions Set"]
    SymbolRelated --> PreselectedFunctions
    
    PreselectedFunctions --> Traversal
    Traversal --> FunctionIteration["Function-by-Function Analysis"]
    FunctionIteration --> DerivedCheck
    
    DerivedCheck -->|"Not Derived"| GPTManager
    GPTManager --> GPTWrapper
    GPTWrapper --> ApplyName["Apply Suggested Name"]
```

Sources: [reverser_ai/binary_ninja/__init__.py:146-177](), [reverser_ai/binary_ninja/utils.py:60-134]()

## Context Collection Process

Context-enriched naming begins by identifying functions that interact with meaningful program elements through two primary collection mechanisms:

### 1. String-Related Functions

Functions that reference string constants often perform important operations like error handling, logging, or user interface interactions. The system identifies these functions by:

1. Iterating through all strings in the binary
2. Finding data variables at string locations
3. Collecting functions that reference these string-related data variables

```
collect_string_related_functions(bv):
  preselected_functions = set()
  for each string in binary:
    data_var = get_data_var_at(string.start)
    if data_var exists:
      add all functions referencing data_var to preselected_functions
  return preselected_functions
```

Sources: [reverser_ai/binary_ninja/utils.py:104-134]()

### 2. Symbol-Related Functions

Functions that interact with external libraries, APIs, and imported/exported data provide significant contextual clues. The system identifies these by:

1. Targeting specific symbol types:
   - Import address symbols
   - Library function symbols
   - External symbols
   - Imported data/function symbols
2. Finding data variables associated with these symbols
3. Collecting functions that reference these symbol-related data variables

```mermaid
flowchart TD
    subgraph "Symbol Types Targeted"
        ImportAddress["ImportAddressSymbol"]
        LibraryFunction["LibraryFunctionSymbol"]
        ExternalSymbol["ExternalSymbol"]
        ImportedData["ImportedDataSymbol"]
        ImportedFunction["ImportedFunctionSymbol"]
    end
    
    subgraph "Symbol Collection Process"
        DataVars["Binary Data Variables"] --> SymbolCheck{"Has Symbol?"}
        SymbolCheck -->|"Yes"| TypeCheck{"Is Target Type?"}
        TypeCheck -->|"Yes"| AddReferences["Add Referencing Functions"]
        AddReferences --> FunctionSet["Preselected Functions Set"]
    end
```

Sources: [reverser_ai/binary_ninja/utils.py:61-101]()

## Call Graph Traversal Strategy

After identifying context-rich functions, the system employs a bottom-up traversal strategy to propagate context through the call graph.

### Bottom-Up Function Traversal

The system uses a post-order depth-first search (DFS) traversal of the call graph to process functions from leaves to roots:

1. Constructs a directed graph representing function call relationships
2. Functions are nodes; calls between functions are edges
3. Traverses the graph in post-order, visiting leaf functions before their callers

This approach ensures that:
- Leaf functions are named first, providing context for their callers
- Context propagates upward through the call chain
- Higher-level functions benefit from the naming of their dependencies

```mermaid
graph TD
    subgraph "Call Graph Construction"
        Functions["Binary Functions"] --> Graph["DirectedGraph"]
        Graph --> AddNodes["Add Functions as Nodes"]
        AddNodes --> AddEdges["Add Call Relationships as Edges"]
        AddEdges --> Traversal["DFS Post-Order Traversal"]
    end
    
    subgraph "Example Call Graph"
        MainFunc["main()"] --> HelperA["helper_A()"]
        MainFunc --> HelperB["helper_B()"]
        HelperA --> LeafA["leaf_A()"]
        HelperB --> LeafB["leaf_B()"]
        LeafB --> LibFunc["library_func()"]
        
        TraversalOrder["Traversal Order: library_func → leaf_B → leaf_A → helper_B → helper_A → main"]
    end
```

Sources: [reverser_ai/binary_ninja/utils.py:29-58]()

## Function Selection and Naming Process

The context-enriched function naming process combines the collected context with a selection filter to determine which functions to rename:

1. Creates a set of preselected functions by combining string-related and symbol-related functions
2. For each function in the binary:
   - Checks if HLIL (High-Level Intermediate Language) output is available
   - Verifies if the function is in the preselected set
   - Confirms the function name is not already derived from meaningful sources
3. For qualifying functions, requests a name suggestion from the GPT wrapper
4. Applies the suggested name to the function

| Selection Criteria | Purpose |
|-------------------|---------|
| HLIL Availability | Ensures decompiled code is available for analysis |
| Preselected Function | Ensures the function has rich contextual information |
| Non-Derived Name | Avoids renaming functions that already have meaningful names |

Sources: [reverser_ai/binary_ninja/__init__.py:146-177]()

## Implementation Details

The context-enriched function naming feature is primarily implemented through the `plugin_wrapper_context_enriched_function_naming` function, with supporting utility functions for context collection and traversal.

```mermaid
sequenceDiagram
    participant User
    participant BGTask as "BGTask"
    participant PluginWrapper as "plugin_wrapper_context_enriched_function_naming"
    participant StringUtils as "collect_string_related_functions"
    participant SymbolUtils as "collect_symbol_related_functions"
    participant GPTManager as "BinjaFunctionNameGPTManager"
    participant GPTWrapper as "FunctionNameGPTWrapper"
    
    User->>BGTask: Start context enriched naming
    BGTask->>PluginWrapper: Execute in background
    
    PluginWrapper->>GPTManager: Get instance
    GPTManager->>GPTWrapper: Create or return wrapper
    
    PluginWrapper->>SymbolUtils: Collect symbol related functions
    SymbolUtils-->>PluginWrapper: Return symbol function set
    
    PluginWrapper->>StringUtils: Collect string related functions
    StringUtils-->>PluginWrapper: Return string function set
    
    PluginWrapper->>PluginWrapper: Union function sets
    
    loop For each function in binary
        PluginWrapper->>PluginWrapper: Check HLIL availability
        PluginWrapper->>PluginWrapper: Check if in preselected set
        PluginWrapper->>PluginWrapper: Check if name is derived
        
        alt Function qualifies for renaming
            PluginWrapper->>GPTWrapper: Apply suggestion
            GPTWrapper->>GPTWrapper: Extract HLIL
            GPTWrapper->>GPTWrapper: Generate prompt
            GPTWrapper->>GPTWrapper: Query LLM
            GPTWrapper->>GPTWrapper: Process response
            GPTWrapper-->>PluginWrapper: Apply new name
        end
    end
    
    BGTask-->>User: Complete task
```

Sources: [reverser_ai/binary_ninja/__init__.py:146-177](), [reverser_ai/binary_ninja/__init__.py:218-233]()

## Function Name Derivation Detection

A key component of the context-enriched naming process is identifying which functions already have meaningful names versus those with generic placeholder names (like "sub_ADDR"). The system uses pattern matching to detect derived names:

```python
def is_derived_func_name(function_name):
    # Pattern for matching the 'sub_address' naming scheme
    sub_address_pattern = r'^sub_[0-9a-f]+$'

    # Check if the function name matches the 'sub_address' pattern
    if re.fullmatch(sub_address_pattern, function_name):
        return False

    return True
```

This function somewhat counterintuitively returns:
- `False` for generic placeholder names (like "sub_1234abc")
- `True` for names that appear to be derived from meaningful sources

The system only renames functions where `is_derived_func_name()` returns `False`, preserving names that already carry semantic meaning.

Sources: [reverser_ai/binary_ninja/utils.py:7-26]()

## Usage and Integration

Context-enriched function naming can be triggered through the Binary Ninja plugin interface, and runs as a background task to avoid blocking the UI:

```mermaid
flowchart LR
    User["User"] -->|"Trigger Command"| BinaryNinja["Binary Ninja UI"]
    
    BinaryNinja -->|"Start"| BGTask["plugin_wrapper_context_enriched_function_naming_bg"]
    
    BGTask -->|"Create"| BackgroundTask["BGTask"]
    
    BackgroundTask -->|"Execute"| ContextEnriched["plugin_wrapper_context_enriched_function_naming"]
    
    ContextEnriched -->|"Collects context"| CollectFunctions["collect_*_related_functions"]
    
    ContextEnriched -->|"Processes functions"| ApplySuggestions["gpt.apply_suggestion()"]
    
    ApplySuggestions --> BinaryNinja
```

Sources: [reverser_ai/binary_ninja/__init__.py:218-233]()

## Benefits of Context-Enriched Naming

Context-enriched function naming provides several advantages over basic function renaming:

1. **Targeted Coverage**: Focuses on functions with rich contextual information, avoiding unnecessary analysis of utility or boilerplate functions

2. **Semantic Propagation**: Bottom-up traversal ensures that lower-level context influences the naming of higher-level functions

3. **API-Aware Naming**: By focusing on functions that interact with APIs and external symbols, produces more accurate names for interface functions

4. **String-Informed Naming**: Leverages string references to identify error handlers, logging functions, and user interface components

5. **Resource Efficiency**: By prioritizing functions with meaningful context, reduces the number of LLM queries needed for effective binary analysis

Sources: [reverser_ai/binary_ninja/__init__.py:146-161]()

## Comparison to Standard Function Renaming

| Feature | Context-Enriched Naming | Standard Renaming (see [Function Name Manager](#3.1)) |
|---------|-------------------------|------------------------------------------------------|
| Target Functions | Selectively targets functions with rich context | Attempts to rename all functions |
| Traversal Strategy | Bottom-up call graph traversal | Bottom-up call graph traversal |
| Selection Criteria | String and symbol references + HLIL availability | HLIL availability only |
| Context Utilization | Leverages API/library interactions and string references | Relies primarily on decompiled code |
| Use Case | Initial analysis focusing on key functions | Complete binary documentation |

Sources: [reverser_ai/binary_ninja/__init__.py:116-144](), [reverser_ai/binary_ninja/__init__.py:146-177]()

---

# Page: Background Task System

# Background Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/binary_ninja/__init__.py](reverser_ai/binary_ninja/__init__.py)

</details>



## Purpose and Overview

The Background Task System in ReverserAI enables the execution of potentially time-consuming LLM operations without blocking Binary Ninja's user interface. This system is critical when interacting with large language models, as inference can take significant time, especially with larger models like Mixtral (8x7B). The Background Task System ensures that users can continue working in Binary Ninja while the AI-assisted function naming processes run in the background.

For information about the specific function naming operations that utilize this system, see [Function Name Manager](#3.1) and [Context-Enriched Function Naming](#3.2).

Sources: [reverser_ai/binary_ninja/__init__.py:9-31](), [reverser_ai/binary_ninja/__init__.py:34-58]()

## Core Components

The Background Task System consists of two primary classes that extend Binary Ninja's `BackgroundTaskThread` functionality:

```mermaid
classDiagram
    class BackgroundTaskThread {
        <<Binary Ninja API>>
    }
    
    class BGTask {
        +BinaryView bv
        +str msg
        +function f
        +__init__(bv, msg, f)
        +run()
    }
    
    class BGTaskFunction {
        +BinaryView bv
        +str msg
        +function f
        +any arg
        +__init__(bv, msg, f, arg)
        +run()
    }
    
    BackgroundTaskThread <|-- BGTask
    BackgroundTaskThread <|-- BGTaskFunction
```

### 1. BGTask Class

The `BGTask` class is designed for executing functions that operate on a binary view as a whole. It supports operations like renaming all functions in a binary or performing context-enriched function naming.

**Key features:**
- Takes a binary view, a descriptive message, and a function to execute
- Executes the provided function with the binary view as an argument
- Runs in a separate thread to prevent UI blocking

Sources: [reverser_ai/binary_ninja/__init__.py:9-31]()

### 2. BGTaskFunction Class

The `BGTaskFunction` class extends the capability of `BGTask` by supporting operations on specific Binary Ninja objects, such as individual functions. This is particularly useful for operations triggered from context menus when right-clicking on a specific function.

**Key features:**
- Takes a binary view, a descriptive message, a function to execute, and an additional argument
- Executes the provided function with both the binary view and additional argument
- Designed for use with Binary Ninja's `PluginCommand.register_for_function`

Sources: [reverser_ai/binary_ninja/__init__.py:34-58]()

## Implementation and Workflow

The Background Task System follows a consistent pattern for executing operations asynchronously:

```mermaid
sequenceDiagram
    participant User as "User"
    participant BN as "Binary Ninja UI"
    participant Plugin as "ReverserAI Plugin"
    participant BGT as "Background Task"
    participant Worker as "Worker Thread"
    participant Function as "Target Function"
    
    User->>BN: Trigger action (e.g., rename function)
    BN->>Plugin: Execute plugin command
    Plugin->>BGT: Create appropriate background task
    Plugin->>BN: Return control to UI
    BGT->>Worker: Start worker thread
    Worker->>Function: Execute target function
    Function-->>Worker: Complete execution
    Worker-->>BN: Update UI with results
    BN-->>User: Display updated information
```

When a user triggers an action, the plugin:
1. Creates an appropriate background task instance (`BGTask` or `BGTaskFunction`)
2. Configures it with the necessary parameters (binary view, message, function, and potentially an additional argument)
3. Starts the background task, which executes the function in a separate thread

This approach allows the UI to remain responsive while computationally intensive operations are performed.

Sources: [reverser_ai/binary_ninja/__init__.py:180-233]()

## Background Task Wrappers

The ReverserAI plugin implements three main wrapper functions that utilize the Background Task System:

```mermaid
graph TD
    subgraph "Plugin Entry Points"
        A["plugin_wrapper_rename_function_bg"]
        B["plugin_wrapper_rename_all_functions_bg"]
        C["plugin_wrapper_context_enriched_function_naming_bg"]
    end
    
    subgraph "Background Task Classes"
        D["BGTaskFunction"]
        E["BGTask"]
    end
    
    subgraph "Target Functions"
        F["plugin_wrapper_rename_function"]
        G["plugin_wrapper_rename_all_functions"]
        H["plugin_wrapper_context_enriched_function_naming"]
    end
    
    A -->|"Creates"| D
    B -->|"Creates"| E
    C -->|"Creates"| E
    
    D -->|"Executes"| F
    E -->|"Executes"| G
    E -->|"Executes"| H
```

### 1. Single Function Renaming

The `plugin_wrapper_rename_function_bg` function creates a `BGTaskFunction` instance to rename a single function. This is typically triggered when a user right-clicks on a function and selects the rename option from the context menu.

```python
# Example flow:
# 1. User right-clicks on function and selects "Rename with ReverserAI"
# 2. This wrapper is called
# 3. Creates a BGTaskFunction that will call plugin_wrapper_rename_function
# 4. Starts the background task
```

Sources: [reverser_ai/binary_ninja/__init__.py:180-197]()

### 2. All Functions Renaming

The `plugin_wrapper_rename_all_functions_bg` function creates a `BGTask` instance to rename all functions in the binary. This is typically triggered when a user selects the "Rename All Functions" option from the plugin menu.

```python
# Example flow:
# 1. User selects "Rename All Functions with ReverserAI" from menu
# 2. This wrapper is called
# 3. Creates a BGTask that will call plugin_wrapper_rename_all_functions
# 4. Starts the background task
```

Sources: [reverser_ai/binary_ninja/__init__.py:200-215]()

### 3. Context-Enriched Function Naming

The `plugin_wrapper_context_enriched_function_naming_bg` function creates a `BGTask` instance to perform context-enriched function naming. This operation is more complex as it involves analyzing relationships between functions, strings, and symbols before applying AI-based naming.

```python
# Example flow:
# 1. User selects "Context-Enriched Function Naming" from menu
# 2. This wrapper is called
# 3. Creates a BGTask that will call plugin_wrapper_context_enriched_function_naming
# 4. Starts the background task
```

Sources: [reverser_ai/binary_ninja/__init__.py:218-233]()

## Integration with LLM Operations

The Background Task System is particularly important for LLM operations, which can be computationally intensive. Here's how the system integrates with the LLM components:

```mermaid
graph TD
    subgraph "User Interface Layer"
        A["Binary Ninja UI"]
        B["Plugin Menu/Commands"]
    end
    
    subgraph "Background Task System"
        C["BGTask"]
        D["BGTaskFunction"]
    end
    
    subgraph "Function Naming Operations"
        E["plugin_wrapper_rename_function"]
        F["plugin_wrapper_rename_all_functions"]
        G["plugin_wrapper_context_enriched_function_naming"]
    end
    
    subgraph "LLM Integration"
        H["BinjaFunctionNameGPTManager"]
        I["FunctionNameGPTWrapper"]
        J["FunctionNameGPT"]
        K["LLM_Agent"]
    end
    
    A --> B
    B -->|"Triggers"| C
    B -->|"Triggers"| D
    
    C -->|"Executes"| F
    C -->|"Executes"| G
    D -->|"Executes"| E
    
    E -->|"Uses"| H
    F -->|"Uses"| H
    G -->|"Uses"| H
    
    H -->|"Gets/Creates"| I
    I -->|"Uses"| J
    J -->|"Uses"| K
```

When a background task executes a function naming operation:

1. The operation retrieves a singleton instance of the `BinjaFunctionNameGPTManager`
2. The manager provides access to the `FunctionNameGPTWrapper`
3. The wrapper interfaces with the `FunctionNameGPT` component
4. The GPT component uses the `LLM_Agent` to generate name suggestions
5. The suggested name is applied to the function in the Binary Ninja database

By executing this chain of operations in a background thread, the system ensures that the UI remains responsive even when the LLM inference is time-consuming.

Sources: [reverser_ai/binary_ninja/__init__.py:97-177]()

## Performance Considerations

The Background Task System is designed to balance performance and resource utilization:

1. **Task Granularity**: Different tasks have different granularity - single function operations are light, while batch operations can be heavy.

2. **Progress Reporting**: Binary Ninja's `BackgroundTaskThread` provides progress reporting mechanisms, which the ReverserAI plugin leverages to keep users informed of long-running operations.

3. **Singleton Manager**: The `BinjaFunctionNameGPTManager` implements the singleton pattern to ensure that only one instance of `FunctionNameGPTWrapper` exists, preventing duplicate initialization of costly LLM resources.

```mermaid
flowchart TB
    subgraph "Performance Optimization"
        A["BackgroundTaskThread"]
        B["BGTask / BGTaskFunction"]
        C["BinjaFunctionNameGPTManager<br>(Singleton)"]
        D["FunctionNameGPTWrapper<br>(Single Instance)"]
        E["LLM Resources"]
    end
    
    A -->|"Extended by"| B
    B -->|"Uses"| C
    C -->|"Manages"| D
    D -->|"Efficiently uses"| E
```

This design ensures that:
- The UI remains responsive during LLM operations
- LLM resources are initialized only once
- Multiple concurrent operations can be handled efficiently

Sources: [reverser_ai/binary_ninja/__init__.py:61-95]()

## Summary

The Background Task System is a critical component of the ReverserAI plugin that enables asynchronous execution of LLM operations without blocking the Binary Ninja UI. By leveraging Binary Ninja's threading model and implementing specialized task classes, the system ensures a smooth user experience even when performing computationally intensive operations like AI-assisted function naming.

The system's integration with the LLM components through the singleton `BinjaFunctionNameGPTManager` demonstrates how the plugin efficiently manages resources while providing powerful AI-assisted reverse engineering capabilities.

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/gpt/agent.py](reverser_ai/gpt/agent.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



This page documents how ReverserAI integrates with Large Language Models (LLMs) to provide AI-assisted function naming for reverse engineering tasks. It covers the core components that facilitate communication with local LLM models, prompt generation, and response processing. For details on specific supported models, see [Supported Models](#4.1), and for information about how this functionality is exposed in Binary Ninja, see [Binary Ninja Integration](#3).

## Overview of LLM Integration

ReverserAI's LLM integration layer provides an abstraction over local LLM models, allowing the system to leverage AI capabilities for reverse engineering tasks without requiring network connectivity or sending potentially sensitive code to external services. It consists of two primary components:

1. **LLM Agent**: A generic interface for interacting with local LLM models
2. **Function Name GPT**: A specialized component that uses the LLM Agent to generate function name suggestions

```mermaid
graph TD
    subgraph "LLM Integration"
        LLM_Agent["LLM_Agent
        (Generic LLM Interface)"]
        FunctionNameGPT["FunctionNameGPT
        (Function Naming Specialist)"]
        FunctionNameGPT -->|uses| LLM_Agent
    end
    
    subgraph "External Components"
        BNIntegration["Binary Ninja Integration"]
        HuggingFace["Hugging Face Hub"]
        LlamaLibrary["llama-cpp Library"]
        LocalModels["Local LLM Model Files"]
    end
    
    BNIntegration -->|requests naming| FunctionNameGPT
    LLM_Agent -->|downloads models from| HuggingFace
    HuggingFace -->|provides| LocalModels
    LLM_Agent -->|loads models via| LlamaLibrary
    LlamaLibrary -->|reads| LocalModels
```

Sources: [reverser_ai/gpt/agent.py:7-16](), [reverser_ai/gpt/function_name_gpt.py:4-13]()

## LLM Agent

The `LLM_Agent` class provides a generic interface for interacting with local LLM models, abstracting away the complexities of model initialization, prompt generation, and response handling.

### Configuration and Initialization

The `LLM_Agent` is designed to be highly configurable, with options for model selection, hardware utilization, and inference parameters. It automatically downloads the specified model from the Hugging Face Hub if not already present.

```mermaid
flowchart TD
    Config["Configuration Dictionary"]
    AgentInit["LLM_Agent.__init__()"]
    ModelPath["get_model_path()"]
    HFHub["Hugging Face Hub"]
    ModelFile["Local Model File"]
    LlamaInit["Llama Model Initialization"]
    
    Config -->|provides parameters| AgentInit
    AgentInit -->|calls| ModelPath
    ModelPath -->|downloads from| HFHub
    HFHub -->|provides| ModelFile
    ModelPath -->|returns path to| ModelFile
    AgentInit -->|initializes model with| LlamaInit
    ModelFile -->|loaded by| LlamaInit
```

The agent is initialized with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| n_context | Number of tokens for the context window |
| use_mmap | Whether to use memory mapping for model loading |
| n_threads | Number of CPU threads to utilize |
| n_gpu_layers | Number of model layers to offload to GPU |
| model_identifier | Identifier for the model to use |
| seed | Seed for model initialization (for reproducibility) |
| verbose | Verbosity level for model operations |
| generation_kwargs | Parameters that control model generation behavior |

Sources: [reverser_ai/gpt/agent.py:18-56]()

### Prompt Generation and Response Handling

The `LLM_Agent` provides methods for building prompts and generating responses from the model:

```mermaid
sequenceDiagram
    participant Caller as "Calling Component"
    participant Agent as "LLM_Agent"
    participant LLM as "Llama Model"
    
    Caller->>Agent: generate_response(user_prompt)
    Agent->>Agent: build_prompt(user_prompt)
    Agent->>LLM: __call__(prompt, **generation_kwargs)
    LLM-->>Agent: response
    Agent-->>Caller: processed response
```

Sources: [reverser_ai/gpt/agent.py:72-97]()

## Function Name GPT

The `FunctionNameGPT` class specializes in using LLMs to suggest function names based on decompiled code. It configures the `LLM_Agent` with parameters optimized for the function naming task and provides methods for building prompts tailored to function name suggestion.

### Configuration and Prompt Building

When initialized, `FunctionNameGPT` configures the `LLM_Agent` with specific parameters optimized for generating function names:

```mermaid
graph TD
    subgraph "FunctionNameGPT Initialization"
        Config["Configuration Dictionary"]
        ModifyConfig["Modify Configuration for Function Naming"]
        CreateAgent["Create LLM_Agent Instance"]
    end
    
    subgraph "Function Name Generation"
        BuildPrompt["build_prompt(code)"]
        QueryGPT["query_gpt_for_function_name_suggestion(code)"]
        FilterOutput["filter_output(output)"]
        GetSuggestion["get_function_name_suggestion(code)"]
    end
    
    Config -->|provides base settings| ModifyConfig
    ModifyConfig -->|sets specialized parameters| CreateAgent
    BuildPrompt -->|formats decompiled code| QueryGPT
    QueryGPT -->|calls LLM_Agent| GetSuggestion
    GetSuggestion -->|processes result with| FilterOutput
```

The `FunctionNameGPT` modifies the configuration with these specialized parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| n_context | 4000 | Sets context length limit to handle large functions |
| max_tokens | 5000 | Limits model output to prevent verbose responses |
| stop | ["</s>"] | Specifies token indicating the end of output |
| min_p | 0.1 | Sets minimum probability threshold for token generation |
| temperature | 0.8 | Controls sampling temperature for response diversity |
| repeat_penalty | 1 | Penalizes repeated token generation |

Sources: [reverser_ai/gpt/function_name_gpt.py:15-44]()

### Function Name Generation Workflow

The complete workflow for generating a function name suggestion follows this process:

```mermaid
sequenceDiagram
    participant BN as "Binary Ninja Integration"
    participant FNGPT as "FunctionNameGPT"
    participant Agent as "LLM_Agent"
    participant LLM as "Llama Model"
    
    BN->>FNGPT: get_function_name_suggestion(decompiled_code)
    FNGPT->>FNGPT: build_prompt(decompiled_code)
    Note over FNGPT: Creates prompt with instructions to suggest a name
    FNGPT->>Agent: generate_response(prompt)
    Agent->>LLM: __call__(prompt, **generation_kwargs)
    LLM-->>Agent: raw_response
    Agent-->>FNGPT: raw_response
    FNGPT->>FNGPT: filter_output(raw_response)
    Note over FNGPT: Cleans and normalizes the suggested name
    FNGPT-->>BN: suggested_function_name
```

Sources: [reverser_ai/gpt/function_name_gpt.py:46-122]()

### Prompt Structure

The `FunctionNameGPT` uses a carefully structured prompt to instruct the LLM to generate appropriate function names:

1. It instructs the model to analyze the decompiled code and suggest a suitable function name
2. It specifies constraints (up to 20 characters, no explanations)
3. It provides an example ("add_two_values")
4. It includes the actual decompiled code to be analyzed

Sources: [reverser_ai/gpt/function_name_gpt.py:46-64]()

### Output Filtering

Once the LLM generates a response, `FunctionNameGPT` applies filtering to ensure the output is a clean, normalized function name:

1. Trims leading and trailing whitespace
2. Takes only the first line of output
3. Removes escape characters before underscores
4. Deletes backticks

This process ensures that the generated function name is suitable for use in a binary analyzer.

Sources: [reverser_ai/gpt/function_name_gpt.py:99-122]()

## End-to-End Integration Flow

The following diagram illustrates how the LLM Integration components fit into the overall ReverserAI workflow:

```mermaid
graph TD
    BN["Binary Ninja"]
    BNPlugin["ReverserAI Plugin"]
    FunctionAnalysis["Function Analysis Utils"]
    FunctionNameGPTWrapper["BinjaFunctionNameGPTWrapper"]
    FunctionNameGPT["FunctionNameGPT"]
    LLM_Agent["LLM_Agent"]
    LocalLLM["Local LLM Model"]
    
    BN --> BNPlugin
    BNPlugin --> FunctionAnalysis
    FunctionAnalysis -->|extracts HLIL| FunctionNameGPTWrapper
    FunctionNameGPTWrapper -->|formats decompiled code| FunctionNameGPT
    FunctionNameGPT -->|constructs prompt| LLM_Agent
    LLM_Agent -->|queries| LocalLLM
    LocalLLM -->|generates suggestion| LLM_Agent
    LLM_Agent -->|returns raw output| FunctionNameGPT
    FunctionNameGPT -->|filters output| FunctionNameGPTWrapper
    FunctionNameGPTWrapper -->|applies name| BNPlugin
    BNPlugin -->|updates UI| BN
```

This diagram shows the complete flow from Binary Ninja through the LLM integration layer and back, illustrating how decompiled code is processed to generate function name suggestions.

Sources: [reverser_ai/gpt/function_name_gpt.py:79-97](), [reverser_ai/gpt/agent.py:85-97]()

## Error Handling

The LLM integration provides error handling for common issues:

1. **Context Length Limits**: If the decompiled code exceeds the model's token limit, it raises a `ValueError` with an appropriate message
2. **Model Loading Issues**: The underlying `llama-cpp` library handles errors related to model loading, such as missing files or insufficient memory

Sources: [reverser_ai/gpt/function_name_gpt.py:90-97]()

## Summary

The LLM Integration layer of ReverserAI provides a robust and configurable system for leveraging the capabilities of local LLMs to assist in reverse engineering tasks. By abstracting away the complexities of LLM interaction through the `LLM_Agent` and providing specialized function naming capabilities through `FunctionNameGPT`, it enables AI-assisted function naming without requiring network connectivity or sending sensitive code to external services.

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_config.toml](example_config.toml)
- [reverser_ai/gpt/models.py](reverser_ai/gpt/models.py)

</details>



This page documents the language models supported by ReverserAI and their technical specifications. For information on configuring these models, see [Configuration Options](#1.2).

## Model Overview

ReverserAI supports multiple large language models (LLMs) for AI-assisted reverse engineering tasks. These models are used primarily to analyze decompiled code and suggest appropriate function names. Each model has different capabilities, resource requirements, and performance characteristics.

```mermaid
flowchart TD
    subgraph "MODEL_IDENTIFIERS"
        Models["MODEL_IDENTIFIERS Dictionary"]
        Models --> Mistral["mistral-7b-instruct
                          Small, Fast Model
                          ~5GB RAM"]
        Models --> Mixtral["mixtral-8x7b-instruct
                          Large, Powerful Model
                          ~25GB RAM"]
        Models --> MythoMax["mythomax_13b
                          Research Model"]
    end
    
    subgraph "Model Usage Path"
        Config["Configuration
              model_identifier setting"] --> ModelSelection{"Model Selection"}
        ModelSelection --> |"mistral-7b-instruct"| Mistral
        ModelSelection --> |"mixtral-8x7b-instruct"| Mixtral
        ModelSelection --> |"mythomax_13b"| MythoMax
        
        Mistral --> LLMAgent["LLM_Agent"]
        Mixtral --> LLMAgent
        MythoMax --> LLMAgent
        
        LLMAgent --> FunctionNameGPT["FunctionNameGPT"]
    end
```

Sources: [reverser_ai/gpt/models.py:9-48](), [example_config.toml:3-9]()

## Available Models

ReverserAI includes support for the following models:

| Model Identifier | Size | RAM Requirement | Strengths | Use Case |
|------------------|------|-----------------|-----------|----------|
| mistral-7b-instruct | Small | ~5GB | Fast processing, balanced accuracy | General purpose, limited hardware |
| mixtral-8x7b-instruct | Large | ~25GB | Enhanced reasoning, higher accuracy | Complex code analysis, when hardware allows |
| mythomax_13b | Medium | Not specified | Unrestricted outputs | Research purposes |

Sources: [reverser_ai/gpt/models.py:9-48](), [example_config.toml:3-9]()

### mistral-7b-instruct

The `mistral-7b-instruct` model is the default and recommended model for most users. It provides a good balance between performance and resource requirements.

**Technical Details:**
- Repository: TheBloke/Mistral-7B-Instruct-v0.2-GGUF
- Model file: mistral-7b-instruct-v0.2.Q4_K_M.gguf
- Memory requirement: ~5GB RAM
- Optimized for: Following instructions and code analysis tasks
- Quantization: Q4_K_M (4-bit quantization with medium precision)

**Best for:**
- Systems with limited RAM (minimum 8GB total system RAM recommended)
- Quick processing of function naming tasks
- General reverse engineering workflows

Sources: [reverser_ai/gpt/models.py:30-33](), [example_config.toml:4-5]()

### mixtral-8x7b-instruct

The `mixtral-8x7b-instruct` model is a significantly larger and more powerful variant designed for complex code analysis tasks.

**Technical Details:**
- Repository: TheBloke/Mixtral-8x7B-Instruct-v0.1-GGUF
- Model file: mixtral-8x7b-instruct-v0.1.Q4_K_M.gguf
- Memory requirement: ~25GB RAM
- Optimized for: Complex reasoning and detailed code analysis
- Quantization: Q4_K_M (4-bit quantization with medium precision)

**Best for:**
- Systems with substantial RAM (32GB+ recommended)
- Complex reverse engineering tasks requiring deeper understanding
- When higher accuracy is needed for intricate code structures

Sources: [reverser_ai/gpt/models.py:44-47](), [example_config.toml:5-8]()

### mythomax_13b

The `mythomax_13b` model appears to be included primarily for research purposes.

**Technical Details:**
- Repository: TheBloke/MythoMax-L2-Kimiko-v2-13B-GGUF
- Model file: mythomax-l2-kimiko-v2-13b.Q6_K.gguf
- Optimized for: Scenarios involving potentially uncensored content
- Quantization: Q6_K (6-bit quantization offering higher precision)

**Best for:**
- Research applications
- Situations where content filtering is handled separately

Sources: [reverser_ai/gpt/models.py:17-20]()

## Model Loading and Configuration

Models are loaded based on the configuration settings. The system supports several options to optimize model loading and performance.

```mermaid
flowchart TD
    Start["Model Initialization"] --> ConfigCheck["Check Configuration"]
    
    ConfigCheck --> ModelID["model_identifier
                          From config.toml or
                          Binary Ninja settings"]
    
    ModelID --> RepoLookup["Look up in MODEL_IDENTIFIERS
                         Repository and filename"]
    
    RepoLookup --> DownloadCheck{"Model
                               Downloaded?"}
    
    DownloadCheck -->|"No"| DownloadModel["Download from
                                      Hugging Face Hub"]
    DownloadCheck -->|"Yes"| LoadParams["Load with Parameters"]
    DownloadModel --> LoadParams
    
    LoadParams --> MMAPCheck{"use_mmap
                           enabled?"}
    MMAPCheck -->|"Yes"| OnDemand["Load model on-demand
                               Reduces memory usage"]
    MMAPCheck -->|"No"| FullLoad["Load entire model
                              Higher memory usage"]
    
    OnDemand --> ThreadConfig["Configure n_threads
                           CPU utilization"]
    FullLoad --> ThreadConfig
    
    ThreadConfig --> GPUConfig["Configure n_gpu_layers
                            GPU acceleration"]
    
    GPUConfig --> SeedConfig["Set seed value
                          For deterministic output"]
    
    SeedConfig --> ModelReady["Model Ready
                           for Inference"]
```

Sources: [example_config.toml:1-25](), [reverser_ai/gpt/models.py:9-48]()

## Hardware Requirements

### RAM Considerations

The models have different RAM requirements that should be considered when selecting a model:

- **mistral-7b-instruct**: Requires approximately 5GB of RAM when loaded with memory mapping enabled
- **mixtral-8x7b-instruct**: Requires approximately 25GB of RAM, making it suitable only for systems with substantial memory
- **mythomax_13b**: RAM requirements not explicitly specified, but likely between the other two models

### GPU Acceleration

All supported models can benefit from GPU acceleration. The `n_gpu_layers` configuration parameter controls how many layers are offloaded to the GPU:

- Setting `n_gpu_layers = 0` runs the model entirely on CPU
- Setting `n_gpu_layers = 99` (or any high number) attempts to offload as many layers as possible to the GPU
- Partial offloading can be achieved with intermediate values

### CPU Utilization

The `n_threads` parameter controls CPU thread utilization:

- Setting `n_threads = 0` automatically determines the number of threads
- Higher values allocate more CPU resources to model inference
- Lower values reduce CPU load but may slow inference

Sources: [example_config.toml:11-18]()

## Model Selection Guide

The choice of model depends on your hardware resources and requirements for accuracy and speed:

1. **Limited Hardware (8GB-16GB RAM)**
   - Use `mistral-7b-instruct` with memory mapping enabled
   - Consider reducing `n_threads` if you need to use the computer for other tasks

2. **Powerful Hardware (32GB+ RAM)**
   - Consider `mixtral-8x7b-instruct` for highest accuracy
   - May need to disable memory mapping (`use_mmap = false`) for optimal performance

3. **GPU Acceleration**
   - Set `n_gpu_layers = 99` to maximize GPU usage
   - Ensure your GPU has sufficient VRAM for the selected model

4. **Consistent Results**
   - Set `seed = 0` (or any fixed number) for deterministic outputs
   - Useful when developing or benchmarking

Sources: [example_config.toml:1-25]()

## Memory Management Strategies

The system offers several strategies to manage memory usage when working with large models:

```mermaid
flowchart TD
    subgraph "Memory Management Options"
        Start["Memory Management"] --> MMAP{"use_mmap
                                       Setting"}
        
        MMAP -->|"true"| MMAPEnabled["Memory Mapping Enabled
                                 - Parts loaded on-demand
                                 - Lower initial memory usage
                                 - Slower first inference"]
        
        MMAP -->|"false"| MMAPDisabled["Memory Mapping Disabled
                                   - Full model loaded in RAM
                                   - Higher memory usage
                                   - Faster inference"]
        
        MMAPEnabled --> ModelSize{"Model
                                Size"}
        MMAPDisabled --> ModelSize
        
        ModelSize -->|"Small"| SmallModel["mistral-7b-instruct
                                      ~5GB RAM"]
        ModelSize -->|"Large"| LargeModel["mixtral-8x7b-instruct
                                      ~25GB RAM"]
        
        SmallModel --> RAMCheck{"Sufficient
                              RAM?"}
        LargeModel --> RAMCheck
        
        RAMCheck -->|"Yes"| OptimalPerformance["Optimal Performance"]
        RAMCheck -->|"No"| MemoryIssues["Potential System Swapping
                                     Performance Degradation"]
    end
```

Sources: [example_config.toml:11-12]()

## Model Loading Workflow

When a function name suggestion is requested, the system follows this workflow:

1. Check if a model is already loaded
2. If not, initialize the model using configuration parameters
3. Send the decompiled code to the model for processing
4. Process the model's response to extract the suggested function name

The model is loaded once and reused for multiple function naming requests, optimizing performance for batch operations like "Rename All Functions."

## Additional Resources

- For information on configuring models, see [Configuration Options](#1.2)
- For details on how models are used to generate function names, see [Function Name GPT](#4.2)
- For information about the LLM Agent that manages model interactions, see [LLM Agent](#4.3)

---

# Page: Function Name GPT

# Function Name GPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



## Purpose and Scope

The Function Name GPT component is a core element of the ReverserAI system responsible for generating meaningful function names from decompiled code. It leverages local Large Language Models (LLMs) to analyze the structure, operations, and patterns within decompiled functions to suggest appropriate names. This document details the implementation, functionality, and usage of the `FunctionNameGPT` class.

For information about how this component is integrated with Binary Ninja, see [Binary Ninja Integration](#3). For details about the underlying LLM technology, see [LLM Agent](#4.3).

## Position in System Architecture

The Function Name GPT sits between the Binary Ninja integration layer and the LLM Agent, serving as a specialized interface for function naming tasks.

```mermaid
graph TD
    subgraph "ReverserAI System"
        BNI["Binary Ninja Integration"] --> FNGPTM["BinjaFunctionNameGPTManager"]
        FNGPTM --> FNGPTW["FunctionNameGPTWrapper"]
        
        subgraph "GPT Module"
            FNGPTW --> FNGPT["FunctionNameGPT"]
            FNGPT --> LLMA["LLM_Agent"]
            LLMA --> LLM["Local LLM Models"]
        end
        
        DC["Decompiled Code"] --> FNGPT
        FNGPT --> SN["Suggested Name"]
        SN --> FNGPTW
    end
```

Sources: [reverser_ai/gpt/function_name_gpt.py:4-13]()

## Class Structure

The `FunctionNameGPT` class is defined in `function_name_gpt.py` and provides a focused interface for generating function name suggestions.

```mermaid
classDiagram
    class FunctionNameGPT {
        +agent: LLM_Agent
        +__init__(config)
        +build_prompt(code): str
        +query_gpt_for_function_name_suggestion(code): str
        +get_function_name_suggestion(code): str
        +filter_output(output): str [static]
    }
    
    FunctionNameGPT --> LLM_Agent : uses
```

Sources: [reverser_ai/gpt/function_name_gpt.py:4-122]()

## Initialization and Configuration

When initialized, the `FunctionNameGPT` class configures an `LLM_Agent` instance with specific parameters optimized for function naming:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| n_context | 4000 | Maximum context window length for processing decompiled code |
| max_tokens | 5000 | Maximum output token limit |
| stop | ["</s>"] | Token indicating end of model output |
| min_p | 0.1 | Minimum probability threshold for token selection |
| temperature | 0.8 | Controls randomness/diversity in output |
| repeat_penalty | 1 | Penalty for repeated token generation |

These empirically determined parameters balance suggestion quality with processing time.

Sources: [reverser_ai/gpt/function_name_gpt.py:15-44]()

## Function Name Generation Workflow

The following diagram illustrates the process of generating function name suggestions:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FNGPT as "FunctionNameGPT"
    participant Prompt as "Prompt Builder"
    participant Agent as "LLM_Agent"
    participant Filter as "Output Filter"
    
    Client->>FNGPT: get_function_name_suggestion(code)
    
    FNGPT->>Prompt: build_prompt(code)
    Note over Prompt: Constructs prompt with instruction and decompiled code
    Prompt-->>FNGPT: formatted prompt
    
    FNGPT->>Agent: generate_response(prompt)
    Note over Agent: Queries local LLM with the prompt
    Agent-->>FNGPT: raw LLM response
    
    FNGPT->>Filter: filter_output(response)
    Note over Filter: Cleans and normalizes the output
    Filter-->>FNGPT: clean function name
    
    FNGPT-->>Client: suggested function name
```

Sources: [reverser_ai/gpt/function_name_gpt.py:79-97]()

## Key Methods

### 1. Prompt Construction

The `build_prompt` method creates a carefully crafted prompt instructing the LLM to analyze decompiled code and suggest an appropriate function name:

```mermaid
graph LR
    Code["Decompiled Code"] --> Prompt["build_prompt()"]
    Prompt --> Template["Format with instruction template"]
    Template --> Final["Final Prompt for LLM"]
```

The prompt contains:
- Clear instruction to analyze operations, logic, and patterns
- Constraint to output only the suggested name (up to 20 characters)
- The decompiled code to be analyzed

Sources: [reverser_ai/gpt/function_name_gpt.py:46-64]()

### 2. LLM Querying

The `query_gpt_for_function_name_suggestion` method passes the constructed prompt to the LLM_Agent for generating a response:

```
Decompiled Code → Build Prompt → Query LLM → Raw Response
```

Sources: [reverser_ai/gpt/function_name_gpt.py:66-77]()

### 3. Output Filtering

The `filter_output` static method processes the raw LLM output to extract a clean function name:

```mermaid
graph LR
    Raw["Raw LLM Output"] --> Step1["Strip whitespace"]
    Step1 --> Step2["Select first line"]
    Step2 --> Step3["Remove escape characters"]
    Step3 --> Step4["Remove backticks"]
    Step4 --> Clean["Clean function name"]
```

This method:
1. Trims leading and trailing whitespace
2. Extracts only the first line of output
3. Removes escape characters that may precede underscores
4. Deletes backticks often used in code formatting

Sources: [reverser_ai/gpt/function_name_gpt.py:99-122]()

## Error Handling

The `get_function_name_suggestion` method includes error handling for cases where:
- The decompiled code exceeds the token limit of the LLM
- Other issues occur during the LLM querying process

In these cases, the method raises a ValueError with an explanatory message.

Sources: [reverser_ai/gpt/function_name_gpt.py:79-97]()

## Example Usage

Below is a high-level representation of how the FunctionNameGPT is typically used:

```
1. Create FunctionNameGPT instance with appropriate configuration
2. Obtain decompiled code from Binary Ninja or another source
3. Call get_function_name_suggestion(code) to obtain a suggested name
4. Apply the suggested name to the function in the binary
```

This pattern is implemented in the Binary Ninja integration layer, which handles user interactions and applies suggestions to functions in the binary.

Sources: [reverser_ai/gpt/function_name_gpt.py:79-97]()

## Integration Notes

The FunctionNameGPT class is designed to be backend-agnostic, allowing it to work with decompiled code from various sources (Binary Ninja, Ghidra, IDA Pro). The component focuses solely on analyzing code and generating name suggestions, leaving integration specifics to wrapper classes in the Binary Ninja integration layer.

Sources: [reverser_ai/gpt/function_name_gpt.py:4-13]()

---

# Page: LLM Agent

# LLM Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverser_ai/gpt/agent.py](reverser_ai/gpt/agent.py)

</details>



## Purpose and Scope

This document details the `LLM_Agent` class, a core component of ReverserAI that handles interactions with local Large Language Models (LLMs). The LLM Agent abstracts away the complexity of model initialization, prompt generation, and response handling to provide a simplified interface for interacting with LLMs in the context of reverse engineering tasks. For information about specific function naming capabilities, see [Function Name GPT](#4.2).

Sources: [reverser_ai/gpt/agent.py:7-16]()

## Architectural Position

The LLM Agent serves as the bridge between the ReverserAI system and the local LLM models. It is primarily used by the Function Name GPT component to generate function name suggestions.

```mermaid
graph TD
    subgraph "ReverserAI System"
        BNIntegration["Binary Ninja Integration"]
        FNWrapper["FunctionNameGPTWrapper"]
        FNameGPT["FunctionNameGPT"]
        Agent["LLM_Agent"]
        LocalLLM["Local LLM Models"]
    end

    BNIntegration --> FNWrapper
    FNWrapper --> FNameGPT
    FNameGPT --> Agent
    Agent --> LocalLLM
    
    subgraph "Configuration"
        Config["Configuration Parameters"]
        ModelID["model_identifier"]
        UseMMAPParam["use_mmap"]
        NThreadsParam["n_threads"]
        NGPULayersParam["n_gpu_layers"]
        SeedParam["seed"]
        VerboseParam["verbose"]
        GenParams["generation_kwargs"]
    end
    
    Config --> ModelID
    Config --> UseMMAPParam
    Config --> NThreadsParam
    Config --> NGPULayersParam
    Config --> SeedParam
    Config --> VerboseParam
    Config --> GenParams
    
    Config --> Agent
```

Sources: [reverser_ai/gpt/agent.py:7-16]()

## Class Implementation

The `LLM_Agent` class is implemented in `reverser_ai/gpt/agent.py` and provides a comprehensive interface to interact with local LLM models.

```mermaid
classDiagram
    class LLM_Agent {
        +n_context: int
        +use_mmap: bool
        +n_threads: int
        +n_gpu_layers: int
        +model_identifier: tuple
        +seed: int
        +verbose: bool
        +generation_kwargs: dict
        +model_path: str
        +llm: Llama
        +__init__(config)
        +get_model_path(model_identifier) static
        +build_prompt(user_prompt) static
        +generate_response(user_prompt)
    }
```

Sources: [reverser_ai/gpt/agent.py:7-97]()

### Constructor

The constructor initializes the LLM Agent with a configuration dictionary that specifies all necessary parameters for model setup:

```mermaid
flowchart TD
    Start["__init__(config)"] --> ConfigParams["Extract Configuration Parameters"]
    ConfigParams --> GetModel["Get Model Path"]
    GetModel --> InstantiateLLM["Instantiate Llama Model"]
    InstantiateLLM --> End["Agent Ready"]
    
    subgraph "Configuration Parameters"
        P1["n_context: Context window size"]
        P2["use_mmap: Memory mapping flag"]
        P3["n_threads: CPU thread count"]
        P4["n_gpu_layers: GPU offloading"]
        P5["model_identifier: Model selection"]
        P6["seed: Reproducibility seed"]
        P7["verbose: Logging level"]
        P8["generation_kwargs: Inference options"]
    end
    
    ConfigParams --> P1
    ConfigParams --> P2
    ConfigParams --> P3
    ConfigParams --> P4
    ConfigParams --> P5
    ConfigParams --> P6
    ConfigParams --> P7
    ConfigParams --> P8
```

Sources: [reverser_ai/gpt/agent.py:18-56]()

### Methods

The LLM_Agent provides several methods to handle model initialization and response generation:

1. **get_model_path**: Static method that downloads the model from Hugging Face Hub and returns its local path.
2. **build_prompt**: Static method that constructs a formatted prompt from user input.
3. **generate_response**: Generates a response from the LLM based on the user's prompt.

Sources: [reverser_ai/gpt/agent.py:58-97]()

## Configuration Parameters

The LLM_Agent requires a comprehensive configuration dictionary to initialize properly. The following table details the key configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| n_context | int | Number of tokens for the context window |
| use_mmap | bool | Whether to use memory mapping for model loading |
| n_threads | int | Number of CPU threads to utilize |
| n_gpu_layers | int | Number of model layers to offload to GPU |
| model_identifier | str | Model identifier for downloading (mapped to MODEL_IDENTIFIERS) |
| seed | int | Seed for model initialization to ensure reproducibility |
| verbose | bool | Verbosity level for logging |
| generation_kwargs | dict | Dictionary of parameters for model inference |

Sources: [reverser_ai/gpt/agent.py:18-42]()

## Model Initialization Workflow

The LLM_Agent handles the model initialization process through the following workflow:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Agent as "LLM_Agent"
    participant HF as "Hugging Face Hub"
    participant Llama as "Llama CPP"
    
    Client->>Agent: __init__(config)
    Agent->>Agent: Extract configuration parameters
    Agent->>Agent: Lookup model_identifier in MODEL_IDENTIFIERS
    Agent->>HF: get_model_path(model_identifier)
    HF-->>Agent: Return local model path
    Agent->>Llama: Initialize Llama(model_path, params)
    Llama-->>Agent: Return initialized model
    Agent-->>Client: Initialization complete
```

Sources: [reverser_ai/gpt/agent.py:18-56](), [reverser_ai/gpt/agent.py:58-70]()

## Response Generation Workflow

When a client requests a response from the LLM_Agent, the following workflow is executed:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Agent as "LLM_Agent"
    participant LLM as "Llama Model"
    
    Client->>Agent: generate_response(user_prompt)
    Agent->>Agent: build_prompt(user_prompt)
    Agent->>LLM: llm(prompt, **generation_kwargs)
    LLM-->>Agent: Return raw model output
    Agent->>Agent: Extract response text
    Agent-->>Client: Return formatted response
```

Sources: [reverser_ai/gpt/agent.py:72-97]()

## Integration with FunctionNameGPT

The LLM_Agent is primarily used by the FunctionNameGPT component to generate function name suggestions based on decompiled code. When FunctionNameGPT needs to suggest a name, it constructs a prompt containing the decompiled code and sends it to the LLM_Agent for processing.

```mermaid
flowchart LR
    FunctionNameGPT["FunctionNameGPT"] --> BuildPrompt["Build Prompt with HLIL"]
    BuildPrompt --> LLMAgent["LLM_Agent.generate_response()"]
    LLMAgent --> FilterOutput["Filter Output"]
    FilterOutput --> ApplyName["Apply Suggested Name"]
```

Sources: [reverser_ai/gpt/agent.py:85-97]()

## Model Management

The LLM_Agent manages models by leveraging the Hugging Face Hub to download model files as needed. This approach ensures that users don't need to manually download model files before using ReverserAI.

```mermaid
flowchart TD
    Agent["LLM_Agent"] --> ModelIdentifier["Lookup MODEL_IDENTIFIERS"]
    ModelIdentifier --> HFDownload["hf_hub_download()"]
    HFDownload --> ModelPath["Return Local Path"]
    ModelPath --> InitializeLlama["Initialize Llama Model"]
```

Sources: [reverser_ai/gpt/agent.py:58-70]()

## Performance Considerations

The LLM_Agent is designed to be configurable to adapt to different hardware configurations:

1. **Memory Usage**: 
   - The `use_mmap` parameter controls whether the model is loaded entirely into memory or accessed from disk as needed.
   - Mistral models require approximately 5GB of RAM.
   - Mixtral models require approximately 25GB of RAM.

2. **Processing Performance**:
   - The `n_threads` parameter controls CPU thread utilization.
   - The `n_gpu_layers` parameter controls GPU offloading for accelerated inference.

3. **Reproducibility**:
   - The `seed` parameter ensures consistent results across multiple runs.

Sources: [reverser_ai/gpt/agent.py:18-56]()

## Summary

The LLM_Agent serves as a critical component in the ReverserAI system, bridging the gap between the function analysis capabilities and the AI-powered naming suggestions. By abstracting away the complexity of model management and inference, it provides a clean interface for other components to leverage LLM capabilities for reverse engineering tasks.

Sources: [reverser_ai/gpt/agent.py:7-97]()

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/gpt_function_namer.py](scripts/gpt_function_namer.py)
- [scripts/model_download.py](scripts/model_download.py)

</details>



This document provides an overview of the command-line utilities included in the ReverserAI repository. These tools complement the Binary Ninja plugin functionality by enabling users to leverage ReverserAI's capabilities in standalone scripts or prepare their environment for using the plugin.

For information about the Binary Ninja plugin integration, see [Binary Ninja Integration](#3).

## Available Command-line Tools

ReverserAI includes two main command-line utilities located in the `scripts` directory:

1. **Function Namer Script (`gpt_function_namer.py`)**: Suggests meaningful function names for decompiled code outside of Binary Ninja.
2. **Model Downloader Script (`model_download.py`)**: Pre-downloads LLM model files required by ReverserAI.

### Command-line Tools Architecture

The diagram below illustrates how the command-line tools integrate with the core ReverserAI components:

```mermaid
graph TD
    User["User"] --> ScriptsDir["scripts/ Directory"]
    
    ScriptsDir --> FunctionNamer["gpt_function_namer.py"]
    ScriptsDir --> ModelDownloader["model_download.py"]
    
    FunctionNamer --> LoadConfig["load_user_config()"]
    LoadConfig --> ConfigFile["TOML Configuration File"]
    
    FunctionNamer --> CreateGPT["FunctionNameGPT(config)"]
    ModelDownloader --> MinimalConfig["Minimal Download Config"]
    MinimalConfig --> CreateGPT
    
    CreateGPT --> GetSuggestion["get_function_name_suggestion()"]
    
    GetSuggestion --> LLM_Agent["LLM_Agent"]
    LLM_Agent --> ModelFiles["Model Files (.gguf)"]
    ModelFiles --> Mistral["mistral-7b-instruct-v0.2.Q4_K_M.gguf"]
    ModelFiles --> Mixtral["mixtral-8x7b-instruct-v0.2.Q4_K_M.gguf"]
    
    FunctionNamer --> OutputSuggestion["Print Suggested Name"]
```

Sources: [README.md:111-122](), [scripts/gpt_function_namer.py:1-58](), [scripts/model_download.py:1-39]()

## Function Namer Script

### Purpose

The Function Namer Script allows users to get AI-suggested function names for decompiled code without using the Binary Ninja interface. This is useful for:

- Batch processing multiple functions
- Integration into custom reverse engineering workflows
- Testing different LLM configuration parameters
- Using ReverserAI functionality in scripting contexts

### Usage

The script requires a configuration file in TOML format that specifies parameters for the GPT model:

```bash
python3 scripts/gpt_function_namer.py path/to/config.toml
```

For example:

```bash
time python3 scripts/gpt_function_namer.py example_config.toml
Suggested name: xor_two_numbers

real	0m1.550s
user	0m0.268s
sys	0m0.223s
```

Sources: [README.md:111-122](), [scripts/gpt_function_namer.py:25-35]()

### Configuration

The configuration file should specify parameters for the LLM model:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `model_identifier` | Model to use | `mistral-7b-instruct` or `mixtral-8x7b-instruct` |
| `use_mmap` | Enable memory mapping | `true` or `false` |
| `n_threads` | CPU threads to use | `0` to maximum available (e.g., `12`) |
| `n_gpu_layers` | GPU layers to use | `0` to `99` |
| `seed` | Random seed for determinism | Any integer (e.g., `42`) |
| `verbose` | Enable detailed logging | `true` or `false` |

An example configuration file (`example_config.toml`) is provided in the repository root.

Sources: [README.md:83-96]()

### Implementation

The Function Namer script implements the following workflow:

```mermaid
sequenceDiagram
    participant User
    participant FNScript as "gpt_function_namer.py"
    participant ConfigLoader as "load_user_config()"
    participant FNameGPT as "FunctionNameGPT"
    participant GenFunc as "generate_xor_c_function()"
    participant GetSuggestion as "get_function_name_suggestion()"
    participant LLMAgent as "LLM_Agent"
    
    User->>FNScript: "python3 scripts/gpt_function_namer.py config.toml"
    FNScript->>ConfigLoader: "config_path"
    ConfigLoader-->>FNScript: "config dictionary"
    FNScript->>FNameGPT: "FunctionNameGPT(config)"
    FNameGPT->>LLMAgent: "Initialize agent"
    LLMAgent-->>FNameGPT: "Agent ready"
    FNScript->>GenFunc: "Call"
    GenFunc-->>FNScript: "C function code"
    FNScript->>FNameGPT: "get_function_name_suggestion(c_function_code)"
    FNameGPT->>GetSuggestion: "Process code"
    GetSuggestion->>LLMAgent: "Generate prompt and query"
    LLMAgent-->>GetSuggestion: "Raw response"
    GetSuggestion-->>FNameGPT: "Filtered name suggestion"
    FNameGPT-->>FNScript: "Suggested name"
    FNScript-->>User: "Print 'Suggested name: {suggested_name}'"
```

The script performs these key operations:

1. Loads the user configuration from the specified file via `load_user_config()`
2. Initializes the `FunctionNameGPT` model with this configuration
3. Generates a sample C function through `generate_xor_c_function()`
4. Passes this code to the model using `get_function_name_suggestion()`
5. Outputs the suggested name to the console

The script includes a sample function in `generate_xor_c_function()` that resembles decompiled C code for an XOR operation:

```c
unsigned int example(unsigned int param_1, unsigned int param_2)
{
    unsigned int result;
    result = param_1 ^ param_2;
    return result;
}
```

This sample function can be modified or replaced to test different function types.

Sources: [scripts/gpt_function_namer.py:5-57]()

## Model Downloader

### Purpose

The Model Downloader script allows users to pre-download the LLM model files required by ReverserAI. This is useful for:

- Preparing environments before using ReverserAI
- Downloading models in environments with better internet connectivity
- Testing model compatibility with the system
- Downloading alternative models

### Usage

The script can be run without any arguments:

```bash
python3 scripts/model_download.py
```

This will download the default model (mistral-7b-instruct-v0.2.Q4_K_M.gguf) to the appropriate location. The script provides verbose output to track the download progress.

Sources: [README.md:51](), [scripts/model_download.py:37-38]()

### Implementation

The Model Downloader implements the following workflow:

```mermaid
sequenceDiagram
    participant User
    participant MDScript as "model_download.py"
    participant InitDownload as "initiate_download()"
    participant FNameGPT as "FunctionNameGPT"
    participant LLMAgent as "LLM_Agent"
    participant ModelManager as "Model File Manager"
    
    User->>MDScript: "python3 scripts/model_download.py"
    MDScript->>InitDownload: "Call"
    InitDownload->>InitDownload: "Define minimal config"
    InitDownload->>FNameGPT: "FunctionNameGPT(config)"
    FNameGPT->>LLMAgent: "Initialize"
    LLMAgent->>ModelManager: "Check for model file"
    alt "Model not found"
        ModelManager-->>LLMAgent: "Model missing"
        LLMAgent->>ModelManager: "Download request"
        ModelManager-->>LLMAgent: "Download progress (verbose=True)"
        ModelManager-->>LLMAgent: "Download complete"
    else "Model exists"
        ModelManager-->>LLMAgent: "Model found"
    end
    LLMAgent-->>FNameGPT: "Initialization complete"
    FNameGPT-->>InitDownload: "Instance created"
    InitDownload-->>MDScript: "Download triggered"
    MDScript-->>User: "Script complete"
```

The script:

1. Defines a minimal configuration focused on downloading the model through the `initiate_download()` function
2. Initializes the `FunctionNameGPT` class with this configuration
3. The initialization process automatically triggers the download if the model file is not present
4. Output is provided through the `verbose` setting

The script uses a hardcoded configuration with the following parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_identifier` | `"mistral-7b-instruct"` | Specifies which model to download |
| `use_mmap` | `False` | Disables memory mapping during download |
| `n_threads` | `0` | Disables CPU threads for download only |
| `n_gpu_layers` | `0` | Disables GPU usage for download only |
| `seed` | `0` | Default seed value |
| `verbose` | `True` | Enables detailed progress information |

These values are deliberately set to focus on downloading the model rather than executing it. This configuration can be modified in the script to download a different model, such as `mixtral-8x7b-instruct`.

Sources: [scripts/model_download.py:4-34]()

## Integration with Core Components

The command-line tools integrate with ReverserAI's core components as follows:

1. Both scripts utilize the `FunctionNameGPT` class from the `reverser_ai.gpt.function_name_gpt` module
2. The `FunctionNameGPT` class internally uses the `LLM_Agent` class to handle model initialization, prompt generation, and response processing
3. The `load_user_config()` function from `reverser_ai.config` module is used to parse TOML configuration files
4. Both tools access the same model files that are used by the Binary Ninja plugin

This architecture ensures consistency between the command-line tools and the plugin functionality while allowing for standalone usage.

Sources: [scripts/gpt_function_namer.py:1-2](), [scripts/model_download.py:1]()

---

# Page: Function Namer Script

# Function Namer Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gpt_function_namer.py](scripts/gpt_function_namer.py)

</details>



## Purpose and Scope

The Function Namer Script is a command-line utility that leverages ReverserAI's LLM capabilities to suggest appropriate names for C functions based on their implementation details. This tool operates independently of Binary Ninja, making it useful for quick function name suggestions without requiring the full reverse engineering environment. For integrated function naming within Binary Ninja, see [Binary Ninja Integration](#3).

Sources: [scripts/gpt_function_namer.py:1-57]()

## Script Overview

The Function Namer Script provides a streamlined way to demonstrate and utilize ReverserAI's function naming capabilities through a simple command-line interface. It loads a user-specified configuration, initializes the appropriate LLM model, and processes a C function to generate a semantically meaningful name suggestion.

### Workflow

```mermaid
flowchart TD
    Start["Script Execution"] --> CheckArgs{"Check Command\nLine Arguments"}
    CheckArgs -->|"Missing Config Path"| Error["Error: Display Usage\nand Exit"]
    CheckArgs -->|"Config Path Provided"| LoadConfig["Load User Configuration"]
    LoadConfig --> InitGPT["Initialize FunctionNameGPT"]
    InitGPT --> GenerateCode["Generate Example\nC Function Code"]
    GenerateCode --> GetSuggestion["Request Function\nName Suggestion"]
    GetSuggestion --> DisplayResult["Display Suggested\nFunction Name"]
    
    subgraph "Internal Processing"
        InitGPT
        GenerateCode
        GetSuggestion
    end
```

Sources: [scripts/gpt_function_namer.py:25-57]()

## Components

The script consists of three main components:

1. **Configuration Loading**: Reads and processes the user configuration file
2. **Example Code Generation**: Provides a sample C function for demonstration
3. **Name Generation**: Interfaces with the FunctionNameGPT model to generate function name suggestions

```mermaid
classDiagram
    class gpt_function_namer {
        +main()
        +generate_xor_c_function()
    }
    
    class FunctionNameGPT {
        +get_function_name_suggestion()
    }
    
    class load_user_config {
        +load_configuration_from_file()
    }
    
    gpt_function_namer --> FunctionNameGPT : uses
    gpt_function_namer --> load_user_config : uses
    FunctionNameGPT --> "LLM_Agent" : uses
```

Sources: [scripts/gpt_function_namer.py:1-2](), [scripts/gpt_function_namer.py:45-51]()

## Usage

The script requires a single command-line argument: the path to a configuration file. This file defines parameters for the LLM, such as which model to use and hardware utilization options.

```
python scripts/gpt_function_namer.py path/to/config.toml
```

If you run the script without providing a configuration file path, it will display an error message and exit.

Sources: [scripts/gpt_function_namer.py:33-42]()

### Configuration File

The configuration file should follow the format expected by ReverserAI's configuration system. For details on configuration options, see [Configuration Options](#1.2).

Sources: [scripts/gpt_function_namer.py:42]()

## Example Execution

When executed with a valid configuration file, the script:

1. Loads the specified configuration
2. Initializes the FunctionNameGPT model
3. Generates an example XOR function
4. Obtains a name suggestion from the model
5. Displays the suggested name

### Default Example Function

The script includes a built-in example function that performs an XOR operation:

```c
unsigned int example(unsigned int param_1, unsigned int param_2)
{
    unsigned int result;
    result = param_1 ^ param_2;
    return result;
}
```

This example function is designed to resemble decompiled code output from reverse engineering tools like Ghidra, providing a realistic test case for the function naming capabilities.

Sources: [scripts/gpt_function_namer.py:5-23]()

### Output

The script outputs the suggested function name:

```
Suggested name: xor_values
```

The exact suggested name may vary depending on the LLM model used and its configuration.

Sources: [scripts/gpt_function_namer.py:53-54]()

## Integration with System Architecture

The Function Namer Script demonstrates how ReverserAI's core components can be used outside of a reverse engineering environment. This can be useful for:

1. Testing the function naming capabilities
2. Batch processing of extracted function code
3. Integration with other tools and workflows

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        Script["gpt_function_namer.py"]
        Config["Configuration File"]
    end
    
    subgraph "ReverserAI Core Components"
        FNameGPT["FunctionNameGPT"]
        ConfigLoader["load_user_config"]
        LLMAgent["LLM_Agent"]
    end
    
    subgraph "Models"
        Models["Local LLM Models"]
        Models --> Mistral["mistral-7b-instruct"]
        Models --> Mixtral["mixtral-8x7b-instruct"]
    end
    
    Script --> ConfigLoader
    ConfigLoader --> Config
    Script --> FNameGPT
    FNameGPT --> LLMAgent
    LLMAgent --> Models
```

Sources: [scripts/gpt_function_namer.py:1-2](), [scripts/gpt_function_namer.py:42-51]()

## Technical Implementation

The script is implemented in Python and relies on the following key functions:

| Function | Purpose |
|----------|---------|
| `main()` | Entry point that orchestrates the script execution flow |
| `generate_xor_c_function()` | Creates a sample C function for demonstration |
| `load_user_config()` | Loads the user configuration from the specified file |
| `FunctionNameGPT.get_function_name_suggestion()` | Generates a function name based on the provided code |

Sources: [scripts/gpt_function_namer.py:5-57]()

## Customization Potential

While the current implementation uses a fixed example function, the script could be easily modified to:

1. Accept C function code from a file
2. Process multiple functions in batch
3. Output suggestions to a file for further processing

For more advanced function naming capabilities with contextual awareness, see [Context-Enriched Function Naming](#3.2).

Sources: [scripts/gpt_function_namer.py:25-57]()

---

# Page: Model Downloader

# Model Downloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/model_download.py](scripts/model_download.py)

</details>



The Model Downloader is a utility script in the ReverserAI project that enables pre-downloading of Large Language Models (LLMs) used for function name generation. It allows users to download model files in advance, which is useful for preparing deployment environments, ensuring models are available offline, or caching model files to reduce startup time in production environments.

For information about using these models for function naming, see [Function Name GPT](#4.2) and [Function Namer Script](#5.1).

## Purpose and Functionality

The Model Downloader (`model_download.py`) is a standalone script that initializes the `FunctionNameGPT` class with a minimal configuration designed specifically to trigger the download of model files without actually executing the model. This is achieved by disabling memory mapping, CPU threads, and GPU layers in the configuration.

```mermaid
graph TD
    subgraph "Model Downloader Flow"
        A["model_download.py"] --> |"Initializes"| B["FunctionNameGPT"]
        B --> |"Creates"| C["LLM_Agent"]
        C --> |"Checks & Downloads"| D["Model Files"]
    end
    
    D --> E["Local Model Storage"]
    E --> |"Used by"| F["ReverserAI System"]
```

Sources: [scripts/model_download.py:1-38]()

## Script Configuration

The Model Downloader uses a configuration dictionary that specifies various parameters for the download process:

| Parameter | Description | Default Value | Purpose During Download |
|-----------|-------------|--------------|-------------------------|
| `model_identifier` | Model name to download | `"mistral-7b-instruct"` | Selects which model to download |
| `use_mmap` | Memory mapping | `False` | Disabled for download-only operation |
| `n_threads` | CPU thread count | `0` | Set to 0 to disable CPU execution |
| `n_gpu_layers` | GPU layer count | `0` | Set to 0 to disable GPU execution |
| `seed` | Random seed | `0` | Not used during download process |
| `verbose` | Detailed output | `True` | Enabled to show download progress |

Sources: [scripts/model_download.py:18-30]()

## Supported Models

The Model Downloader supports downloading the following models:

```mermaid
graph LR
    subgraph "Supported Models"
        ModelID["model_identifier option"] --> Mistral["mistral-7b-instruct"]
        ModelID --> Mixtral["mixtral-8x7b-instruct"]
        
        Mistral --> MistralReq["Requirements: 5GB RAM"]
        Mixtral --> MixtralReq["Requirements: 25GB RAM"]
    end
```

Sources: [scripts/model_download.py:20]()

## Implementation Details

The script operates in the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Script as "model_download.py"
    participant FNGPT as "FunctionNameGPT"
    participant Agent as "LLM_Agent"
    participant FS as "File System"
    
    User->>Script: Execute script
    Script->>Script: Define configuration
    Note over Script: Disables execution capabilities<br>but enables download
    Script->>FNGPT: Initialize FunctionNameGPT(config)
    FNGPT->>Agent: Create and initialize LLM_Agent
    Agent->>FS: Check if model exists locally
    alt Model not found
        Agent->>FS: Download model files
        FS-->>Agent: Download complete
    else Model exists
        FS-->>Agent: Use existing model files
    end
    Agent-->>FNGPT: Agent initialized
    FNGPT-->>Script: FunctionNameGPT initialized
    Script-->>User: Download process complete
```

Sources: [scripts/model_download.py:4-34]()

## How to Use the Model Downloader

To use the Model Downloader, simply execute the script:

```bash
python scripts/model_download.py
```

By default, this will download the `mistral-7b-instruct` model. If you want to download a different model, you need to modify the configuration dictionary in the script:

```mermaid
graph TD
    subgraph "Using the Model Downloader"
        A["Execute script"] --> B["script/model_download.py"]
        B --> |"Contains"| C["initiate_download() function"]
        C --> |"Defines"| D["Configuration Dictionary"]
        D --> |"Sets"| E["model_identifier"]
        E --> |"Default"| F["mistral-7b-instruct"]
        E --> |"Alternative"| G["mixtral-8x7b-instruct"]
    end
```

Sources: [scripts/model_download.py:4-38]()

## Integration with ReverserAI System

The Model Downloader is part of the command-line tools provided by ReverserAI. The downloaded models are used by the `FunctionNameGPT` class for generating function name suggestions when analyzing binaries.

```mermaid
graph TD
    subgraph "ReverserAI System Integration"
        A["model_download.py"] --> |"Downloads"| B["LLM Model Files"]
        B --> |"Stored in"| C["Local Model Cache"]
        C --> |"Used by"| D["FunctionNameGPT"]
        D --> |"Used by"| E["Binary Ninja Plugin"]
        D --> |"Used by"| F["gpt_function_namer.py"]
    end
```

Sources: [scripts/model_download.py:1-38]()

## Technical Implementation

The `initiate_download()` function is the core component of the Model Downloader. It:

1. Defines a configuration dictionary with settings optimized for download-only operation
2. Initializes a `FunctionNameGPT` instance with this configuration
3. The initialization process triggers the download if the model is not already present

The download process is handled transparently by the underlying `LLM_Agent` class when the `FunctionNameGPT` class is initialized.

Sources: [scripts/model_download.py:4-34]()

## Advantages of Pre-Downloading Models

Pre-downloading models offers several advantages:

1. **Offline Capability**: Ensures models are available without internet access during analysis
2. **Deployment Preparation**: Allows preparing environments before actual use
3. **Download Control**: Provides a controlled environment for downloading large model files
4. **Separation of Concerns**: Separates the download process from the analysis workflow

## Best Practices

- Pre-download models in environments with stable, high-speed internet connections
- Ensure sufficient disk space is available (models range from several GB to tens of GB)
- For production environments, download models during setup/deployment rather than during first use
- When downloading the larger `mixtral-8x7b-instruct` model, ensure that enough disk space is available (25+ GB)

Sources: [scripts/model_download.py:5-16]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugin.json](plugin.json)
- [setup.py](setup.py)

</details>



This guide is designed for developers who want to extend or modify ReverserAI. It provides detailed information about the codebase structure, design principles, and guidelines for adding new features. For information about using ReverserAI as an end-user, see [Overview](#1) and [Installation and Setup](#1.1).

## Project Structure Overview

ReverserAI follows a modular architecture that separates core LLM functionality from tool-specific integration. This design enables extending the system to additional reverse engineering platforms beyond Binary Ninja.

```mermaid
graph TB
    subgraph "Project Structure"
        Root["ReverserAI Repository Root"]
        Root --> GPTFolder["gpt/"]
        Root --> BNFolder["binary_ninja/"]
        Root --> Scripts["scripts/"]
        Root --> Config["example_config.toml"]
        Root --> Setup["setup.py"]
        
        subgraph "GPT Module"
            GPTFolder --> Agent["agent.py<br>(LLM_Agent)"]
            GPTFolder --> FunctionNameGPT["function_name_gpt.py<br>(FunctionNameGPT)"]
        end
        
        subgraph "Binary Ninja Integration"
            BNFolder --> Plugin["plugin.py<br>(Plugin Registration)"]
            BNFolder --> Manager["binja_manager.py<br>(BinjaFunctionNameGPTManager)"]
            BNFolder --> Wrapper["function_name_gpt_wrapper.py<br>(FunctionNameGPTWrapper)"]
            BNFolder --> Tasks["bg_tasks.py<br>(Background Tasks)"]
            BNFolder --> Utils["utils.py<br>(BN Helper Functions)"]
        end
        
        subgraph "Scripts"
            Scripts --> Downloader["model_download.py"]
            Scripts --> Namer["gpt_function_namer.py"]
        end
    end
```

Sources: [README.md:136-146]()

### Core Modules

The codebase is organized into two main modules:

1. **GPT Module (`gpt/`)**: Contains generic LLM functionality, independent of any specific reverse engineering platform:
   - `agent.py`: Implements `LLM_Agent` for model initialization and inference
   - `function_name_gpt.py`: Implements `FunctionNameGPT` for generating function name suggestions

2. **Binary Ninja Integration (`binary_ninja/`)**: Contains Binary Ninja-specific integration:
   - `plugin.py`: Entry point for Binary Ninja plugin
   - `binja_manager.py`: Singleton manager for coordinating GPT operations
   - `function_name_gpt_wrapper.py`: Adapts GPT module to work with Binary Ninja
   - `bg_tasks.py`: Background task implementation for non-blocking UI operations
   - `utils.py`: Utility functions for Binary Ninja operations

3. **Scripts and Configuration**:
   - `scripts/model_download.py`: Tool for downloading model files
   - `scripts/gpt_function_namer.py`: Command-line interface for function naming
   - `example_config.toml`: Example configuration template

Sources: [README.md:136-146]()

## Key Components and Relationships

The following diagram illustrates the relationships between key classes in ReverserAI:

```mermaid
classDiagram
    class LLM_Agent {
        -model_identifier: str
        -model: llama_cpp.Llama
        +load_model()
        +query(prompt: str): str
    }
    
    class FunctionNameGPT {
        -llm_agent: LLM_Agent
        +suggest_name(hlil_str: str): str
        -build_prompt(hlil_str: str): str
        -filter_output(response: str): str
    }
    
    class BinjaFunctionNameGPTManager {
        -function_gpt: FunctionNameGPTWrapper
        -instance: BinjaFunctionNameGPTManager
        +get_instance(): BinjaFunctionNameGPTManager
        +get_function_name(func: Function): str
    }
    
    class FunctionNameGPTWrapper {
        -function_name_gpt: FunctionNameGPT
        +get_function_name(func: Function): str
        -extract_hlil(func: Function): str
    }
    
    class BackgroundTask {
        +run()
        +cancel()
    }
    
    class RenameFunctionTask {
        -func: Function
        -manager: BinjaFunctionNameGPTManager
        +run()
    }
    
    class RenameAllFunctionsTask {
        -manager: BinjaFunctionNameGPTManager
        -bv: BinaryView
        +run()
    }
    
    LLM_Agent <-- FunctionNameGPT
    FunctionNameGPT <-- FunctionNameGPTWrapper
    FunctionNameGPTWrapper <-- BinjaFunctionNameGPTManager
    BinjaFunctionNameGPTManager <-- RenameFunctionTask
    BinjaFunctionNameGPTManager <-- RenameAllFunctionsTask
    BackgroundTask <|-- RenameFunctionTask
    BackgroundTask <|-- RenameAllFunctionsTask
```

Sources: [README.md:136-146]()

## Development Environment Setup

To set up a development environment for ReverserAI:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/mrphrazer/reverser_ai.git
   cd reverser_ai
   ```

2. **Install dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```

3. **For development without installation**:
   - Add the repository to your Python path
   - Or install in development mode: `pip3 install -e .`

4. **Testing with Binary Ninja**:
   - Symlink the repository to your Binary Ninja plugins folder
   - Or develop directly in the plugins folder

Sources: [README.md:36-49](), [setup.py:1-22]()

## Extension Points

ReverserAI's modular design provides several extension points for developers who want to add new features or integrate with other platforms.

```mermaid
graph TB
    subgraph "Extension Points"
        EP["ReverserAI Extension Points"]
        
        EP --> Models["Add New LLM Models"]
        EP --> Platforms["Add Support for New Platforms"]
        EP --> Analysis["Add New Analysis Capabilities"]
        EP --> Interface["Extend User Interface"]
        
        Models --> ModelImpl["Implement in agent.py"]
        Platforms --> PlatformImpl["Create new platform/ folder"]
        Platforms --> WrapperImpl["Implement platform-specific wrapper"]
        Analysis --> AnalysisImpl["Add new GPT specialization"]
        Interface --> UIImpl["Extend platform UI integration"]
    end
```

Sources: [README.md:147-160]()

### Adding New LLM Models

To add support for a new LLM model:

1. Modify `agent.py` to add support for the new model
2. Update model download scripts to support fetching the new model
3. Add configuration options for the new model

### Supporting New Reverse Engineering Platforms

ReverserAI is designed to be extended to other platforms like IDA Pro and Ghidra:

1. Create a new platform-specific folder (e.g., `ida/` or `ghidra/`)
2. Implement platform-specific wrappers similar to `FunctionNameGPTWrapper`
3. Create appropriate platform integration code (plugins, scripts, etc.)

The diagram below illustrates the structure for extending to new platforms:

```mermaid
graph TB
    subgraph "Platform Extension Architecture"
        GPT["GPT Module<br>(Platform-Independent)"]
        
        GPT --> BN["Binary Ninja Integration"]
        GPT --> IDA["IDA Integration<br>(Future)"]
        GPT --> Ghidra["Ghidra Integration<br>(Future)"]
        
        subgraph "Common Components"
            GPT --> LLMAgent["LLM_Agent"]
            GPT --> FNameGPT["FunctionNameGPT"]
        end
        
        subgraph "Platform-Specific Components"
            BN --> BNWrapper["FunctionNameGPTWrapper"]
            BN --> BNManager["BinjaFunctionNameGPTManager"]
            
            IDA --> IDAWrapper["IDAFunctionNameGPTWrapper"]
            IDA --> IDAManager["IDAFunctionNameGPTManager"]
            
            Ghidra --> GhidraWrapper["GhidraFunctionNameGPTWrapper"]
            Ghidra --> GhidraManager["GhidraFunctionNameGPTManager"]
        end
    end
```

Sources: [README.md:8-9](), [README.md:27-33](), [README.md:157-158]()

## Adding New Features

When adding new features to ReverserAI, follow these general guidelines:

1. **Maintain modular design**: Keep platform-independent code separate from platform-specific code
2. **Use the existing patterns**: Follow the established patterns for components like background tasks and wrappers
3. **Consider performance**: Local LLM operations can be resource-intensive, so implement background processing

### Development Workflow

The typical workflow for implementing a new feature:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Core as Core GPT Module
    participant Platform as Platform Integration
    participant UI as User Interface
    
    Dev->>Core: 1. Implement core functionality
    Note over Core: Platform-independent logic
    Dev->>Platform: 2. Implement platform adapter
    Note over Platform: Connect core to platform API
    Dev->>Platform: 3. Add background task (if needed)
    Note over Platform: Prevent UI blocking
    Dev->>UI: 4. Add UI integration
    Note over UI: Register commands, menu items
    Dev->>Core: 5. Add configuration options
    Note over Dev, Core: Test across platforms
```

Sources: [README.md:136-146]()

### Adding New Analysis Capabilities

To add a new analysis capability (e.g., function description generation):

1. Create a new specialized GPT class in the `gpt/` folder (e.g., `function_description_gpt.py`)
2. Implement appropriate prompt engineering and output filtering
3. Create a platform-specific wrapper in the appropriate platform folder
4. Add configuration options and UI integration

### Example: Adding a New Background Task

Here's an example structure for adding a new background task in Binary Ninja:

```mermaid
graph TD
    subgraph "New Background Task Implementation"
        NewTask["New Background Task"]
        
        NewTask --> Inherit["1. Inherit from BackgroundTask"]
        Inherit --> Implement["2. Implement run() method"]
        Implement --> AddManager["3. Add to BinjaFunctionNameGPTManager"]
        AddManager --> Register["4. Register command in plugin.py"]
        Register --> Config["5. Add configuration if needed"]
    end
```

Sources: [README.md:136-146]()

## Contributing Guidelines

If you're interested in contributing to ReverserAI:

1. **Follow the existing code style**: Maintain consistency with the current codebase
2. **Document your changes**: Add appropriate comments and update documentation
3. **Test thoroughly**: Ensure your changes work across different environments
4. **Submit pull requests**: Follow standard GitHub workflow for contributions

### Coding Standards

- Use meaningful variable and function names
- Include docstrings for new functions and classes
- Avoid direct dependencies on specific platforms in core modules
- Implement proper error handling, especially for LLM operations

Sources: [README.md:147-160]()

## Future Development Areas

Based on the project's roadmap, these areas are prime candidates for future development:

1. **Enhanced LLM interaction**: Implementing more efficient interaction methods and parameters
2. **Network-based LLM hosting**: Adding support for remote LLM servers to overcome local hardware limitations
3. **Model fine-tuning**: Creating specialized models for reverse engineering tasks
4. **Extended functionality**: Adding code explanations, analysis, and bug detection capabilities
5. **Platform support**: Extending to IDA, Ghidra, and other reverse engineering tools

```mermaid
graph LR
    subgraph "Future Development Roadmap"
        Current["Current ReverserAI<br>Function Naming"]
        
        Current --> LLM["Enhanced LLM<br>Interaction"]
        Current --> Remote["Network-based<br>LLM Hosting"]
        Current --> Models["Fine-tuned<br>Models"]
        
        LLM --> NewFeatures["New Features"]
        Remote --> NewFeatures
        Models --> NewFeatures
        
        NewFeatures --> CodeExplain["Code<br>Explanation"]
        NewFeatures --> VulnDetect["Vulnerability<br>Detection"]
        NewFeatures --> TypeInference["Type<br>Inference"]
        
        Current --> Platforms["New Platform<br>Support"]
        Platforms --> IDA["IDA Pro"]
        Platforms --> Ghidra["Ghidra"]
    end
```

Sources: [README.md:147-160]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document describes the organization of the ReverserAI codebase and explains how different components interact with each other. ReverserAI employs a modular architecture that separates LLM functionality from platform-specific integration, facilitating potential extension to other reverse engineering tools beyond Binary Ninja.

For information about extending ReverserAI with new features, see [Adding New Features](#6.2).

## Repository Organization

The ReverserAI repository follows a logical organization that maintains clear separation between core LLM functionality and tool-specific integration.

```mermaid
graph TD
    Root["ReverserAI Repository"]
    Root --> GPT["gpt/"]
    Root --> BN["binary_ninja/"]
    Root --> Scripts["scripts/"]
    Root --> Config["Config Files"]
    Root --> Docs["Documentation"]
    
    GPT --> Agent["agent.py"]
    GPT --> FNameGPT["function_name_gpt.py"]
    
    BN --> Plugin["plugin.py"]
    BN --> BGTask["background_tasks.py"]
    BN --> Manager["manager.py"] 
    BN --> Utils["utils.py"]
    
    Scripts --> FNamer["gpt_function_namer.py"]
    Scripts --> MDownload["model_download.py"]
    
    Config --> ExampleConfig["example_config.toml"]
```

Sources: [README.md:135-146]()

### Key Directories and Files

The repository is structured into the following main components:

| Directory/File | Description |
|----------------|-------------|
| `gpt/` | Contains all LLM-related functionality independent of reverse engineering platforms |
| `binary_ninja/` | Houses Binary Ninja-specific integration code |
| `scripts/` | Command-line utilities for standalone usage |
| `example_config.toml` | Sample configuration file for customizing LLM behavior |

## Core Components

ReverserAI's architecture consists of two primary subsystems with clear separation of concerns:

```mermaid
graph TB
    subgraph "GPT Module"
        LLM_Agent["LLM_Agent
        (agent.py)"]
        FunctionNameGPT["FunctionNameGPT
        (function_name_gpt.py)"]
        LLM_Agent --- FunctionNameGPT
    end
    
    subgraph "Binary Ninja Integration"
        BNPlugin["Plugin
        (plugin.py)"]
        Manager["BinjaFunctionNameGPTManager
        (manager.py)"]
        BGTasks["Background Tasks
        (background_tasks.py)"]
        FunctionUtils["Function Analysis Utilities
        (utils.py)"]
        
        BNPlugin --- Manager
        BNPlugin --- BGTasks
        BGTasks --- Manager
        BGTasks --- FunctionUtils
    end
    
    FunctionNameGPT -..-> Manager
    Manager -..-> FunctionNameGPT
    
    Config["Configuration
    (plugin.py/example_config.toml)"] --> LLM_Agent
    Config --> Manager
```

Sources: [README.md:135-146]()

### GPT Module

The GPT module provides all LLM functionality and is designed to be platform-agnostic:

- **LLM_Agent** (`gpt/agent.py`): Initializes and manages communication with local LLM models. Handles loading model files, processing prompts, and returning responses.

- **FunctionNameGPT** (`gpt/function_name_gpt.py`): Specializes in generating function name suggestions. Creates appropriate prompts from decompiled code and processes model outputs.

### Binary Ninja Integration

The Binary Ninja integration connects the GPT module to Binary Ninja's API:

- **Plugin** (`binary_ninja/plugin.py`): Registers commands and integrates with Binary Ninja's UI.

- **BinjaFunctionNameGPTManager** (`binary_ninja/manager.py`): Manages the lifecycle of GPT instances and coordinates function renaming operations.

- **Background Tasks** (`binary_ninja/background_tasks.py`): Implements non-blocking task processing to maintain UI responsiveness during LLM operations.

- **Function Analysis Utilities** (`binary_ninja/utils.py`): Provides utilities for analyzing functions based on strings, symbols, and call patterns.

## Component Interaction Flow

The following diagram illustrates how components interact during a function renaming operation:

```mermaid
sequenceDiagram
    participant User
    participant BN as "Binary Ninja UI"
    participant Plugin as "Plugin (plugin.py)"
    participant BGTask as "Background Task (background_tasks.py)"
    participant Manager as "BinjaFunctionNameGPTManager (manager.py)"
    participant FNameGPT as "FunctionNameGPT (function_name_gpt.py)"
    participant Agent as "LLM_Agent (agent.py)"
    
    User->>BN: Select function renaming option
    BN->>Plugin: Trigger command
    Plugin->>BGTask: Create background task
    BGTask->>Manager: Get GPT instance
    
    Manager->>FNameGPT: Get name suggestion
    FNameGPT->>FNameGPT: Process decompiled code
    FNameGPT->>FNameGPT: Build prompt
    FNameGPT->>Agent: Send prompt
    
    Agent->>Agent: Communicate with LLM
    Agent-->>FNameGPT: Return model response
    
    FNameGPT->>FNameGPT: Extract function name
    FNameGPT-->>Manager: Return suggested name
    
    Manager-->>BGTask: Return suggestion
    BGTask->>BN: Apply function name
    BN-->>User: Display renamed function
```

Sources: [README.md:60-76]()

## Configuration System

ReverserAI provides a flexible configuration system that supports both Binary Ninja UI settings and configuration files:

```mermaid
graph TD
    User["User"] --> ConfigSource{"Configuration Source"}
    
    ConfigSource -->|"Binary Ninja UI"| BNSettings["Binary Ninja Settings"]
    ConfigSource -->|"Command-line"| TOMLFile["TOML Config File"]
    
    BNSettings --> ConfigParams["Configuration Parameters"]
    TOMLFile --> ConfigParams
    
    ConfigParams --> ModelID["model_identifier"]
    ConfigParams --> UseMMAPParam["use_mmap"]
    ConfigParams --> NThreadsParam["n_threads"]
    ConfigParams --> NGPULayersParam["n_gpu_layers"]
    ConfigParams --> SeedParam["seed"]
    ConfigParams --> VerboseParam["verbose"]
    
    ModelID --> LLM_Agent["LLM_Agent (agent.py)"]
    UseMMAPParam --> LLM_Agent
    NThreadsParam --> LLM_Agent
    NGPULayersParam --> LLM_Agent
    SeedParam --> LLM_Agent
    VerboseParam --> LLM_Agent
    
    LLM_Agent --> FunctionNameGPT["FunctionNameGPT (function_name_gpt.py)"]
    FunctionNameGPT --> Manager["BinjaFunctionNameGPTManager (manager.py)"]
```

Sources: [README.md:78-109]()

## Command-line Tools

ReverserAI includes command-line utilities for standalone operation outside of Binary Ninja:

```mermaid
graph TD
    Scripts["scripts/"]
    
    Scripts --> FNamer["gpt_function_namer.py"]
    Scripts --> MDownload["model_download.py"]
    
    FNamer --> ConfigFile["example_config.toml"]
    FNamer --> FunctionNameGPT["FunctionNameGPT"]
    FunctionNameGPT --> LLM_Agent["LLM_Agent"]
    
    MDownload --> ModelFiles["LLM Model Files"]
    ModelFiles --> LLM_Agent
```

Sources: [README.md:110-122]()

### Command-line Function Namer

The `gpt_function_namer.py` script provides a way to test and use the function naming capabilities without Binary Ninja:

- Loads configuration from a TOML file
- Accepts decompiled code input
- Returns suggested function names
- Useful for parameter tuning and testing

### Model Downloader

The `model_download.py` script manages the downloading of LLM model files:

- Automatically downloads the default model on first launch
- Can be used to manually download models
- Supports different model types based on configuration

## Extension Points

ReverserAI is designed to be extended in several ways:

1. **New AI Capabilities**: Expand the GPT module with additional AI-assisted reverse engineering features

2. **New Platform Support**: Create integration modules for other reverse engineering platforms like IDA or Ghidra

3. **Alternative LLM Models**: Add support for different LLM models by extending the `LLM_Agent` class

```mermaid
graph TD
    subgraph "Current Implementation"
        GPTModule["GPT Module"]
        BNIntegration["Binary Ninja Integration"]
    end
    
    subgraph "Potential Extensions"
        NewAI["New AI Capabilities"]
        NewPlatform["New Platform Integration"]
        NewModels["Alternative LLM Models"]
    end
    
    GPTModule --> NewAI
    GPTModule --> NewModels
    BNIntegration -.- NewPlatform
    
    NewPlatform --> IDA["IDA Integration"]
    NewPlatform --> Ghidra["Ghidra Integration"]
    
    NewAI --> CodeExplain["Code Explanation"]
    NewAI --> VulnDetect["Vulnerability Detection"]
    
    NewModels --> Model1["Additional LLM Models"]
```

Sources: [README.md:147-162]()

The modular design of ReverserAI facilitates these extensions without requiring significant changes to the core architecture.

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [reverser_ai/gpt/function_name_gpt.py](reverser_ai/gpt/function_name_gpt.py)

</details>



This document provides guidance for developers who want to extend ReverserAI with new functionality. It outlines key extension points in the system architecture and provides practical guidance for implementing different types of extensions while maintaining compatibility with the existing codebase.

For information about the existing codebase organization, see [Project Structure](#6.1).

## System Architecture and Extension Points

ReverserAI follows a modular design that separates generic LLM functionality from platform-specific integration. This architecture creates clear extension points for developers.

### ReverserAI Extension Architecture

```mermaid
flowchart TD
    subgraph "Extension Points"
        direction TB
        EP1["New Binary Ninja Commands"]
        EP2["New GPT Analysis Types"]
        EP3["New RE Platform Support"]
        EP4["Custom Model Configurations"]
    end

    subgraph "Core Components"
        direction TB
        BC["Binary Ninja Integration"]
        GPT["GPT Module"]
        LLM["LLM Agent"]
        BG["Background Tasks"]
    end

    subgraph "Existing Features"
        direction TB
        F1["Function Renaming"]
        F2["Context-Enriched Naming"]
    end

    EP1 --> BC
    EP2 --> GPT
    EP3 --> |"Platform-specific wrappers"| GPT
    EP4 --> LLM
    
    BC --> BG
    BG --> F1
    BG --> F2
    F1 --> GPT
    F2 --> GPT
    GPT --> LLM
```

Sources: [README.md:136-146](), [__init__.py:1-31]()

### Key Extension Points

1. **New Binary Ninja Commands**: Add new functionality accessible through Binary Ninja's UI.
2. **New GPT Analysis Types**: Create new AI-assisted analyses beyond function naming.
3. **New RE Platform Support**: Extend support to other reverse engineering tools like IDA or Ghidra.
4. **Custom Model Configurations**: Optimize model performance for specific analysis tasks.

## Adding New Binary Ninja Commands

To add a new command to the Binary Ninja interface, you need to create a wrapper function and register it with Binary Ninja's plugin system.

### Command Registration Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Wrapper as "Plugin Wrapper"
    participant BG as "Background Task"
    participant Func as "Function Analysis"
    participant GPT as "GPT Module"
    participant BN as "Binary Ninja UI"
    
    Dev->>Wrapper: Create new wrapper function
    Dev->>BN: Register with PluginCommand
    BN-->>Wrapper: User invokes command
    Wrapper->>BG: Create background task
    BG->>Func: Analyze function(s)
    Func->>GPT: Request GPT analysis
    GPT-->>Func: Return analysis result
    Func-->>BG: Process result
    BG-->>BN: Update UI
```

Sources: [__init__.py:10-30]()

### Implementation Steps

1. **Create a wrapper function**: Create a new function in the `binary_ninja` module that will handle command execution. For background tasks, follow the pattern of existing wrappers like `plugin_wrapper_rename_function_bg`.

2. **Register the command**: Add a new registration in `__init__.py` using either `PluginCommand.register` (for global commands) or `PluginCommand.register_for_function` (for function-specific commands).

   Example:
   ```python
   PluginCommand.register(
       "ReverserAI\\Your New Command",
       "Description of your command's functionality.",
       your_wrapper_function
   )
   ```

3. **Implement the actual functionality**: Develop the core logic that implements your feature, utilizing existing modules like function analysis utilities and the GPT module.

Sources: [__init__.py:13-30]()

## Creating New GPT Analysis Types

To extend ReverserAI with new types of AI-assisted analysis, you can create new classes following the pattern of `FunctionNameGPT`.

### GPT Analysis Component Interaction

```mermaid
flowchart TD
    subgraph "New Analysis Component"
        NewGPT["YourAnalysisGPT"]
        NewPrompt["build_prompt()"]
        NewQuery["query_gpt()"]
        NewFilter["filter_output()"]
    end
    
    subgraph "Existing Components"
        LLM_Agent["LLM_Agent"]
        FNameGPT["FunctionNameGPT"]
        ExPrompt["build_prompt()"]
        ExQuery["query_gpt_for_function_name_suggestion()"]
        ExFilter["filter_output()"]
    end
    
    Input["Input Data"] --> NewGPT
    NewGPT --> NewPrompt
    NewPrompt --> NewQuery
    NewQuery --> LLM_Agent
    LLM_Agent --> NewQuery
    NewQuery --> NewFilter
    NewFilter --> Output["Analysis Result"]
    
    FNameGPT --> ExPrompt
    ExPrompt --> ExQuery
    ExQuery --> LLM_Agent
    ExQuery --> ExFilter
```

Sources: [reverser_ai/gpt/function_name_gpt.py:4-122]()

### Implementation Steps

1. **Create a new GPT class**: Design a class similar to `FunctionNameGPT` that specializes in your specific analysis task.

   ```python
   class YourAnalysisGPT:
       def __init__(self, config):
           # Configure the LLM for your specific needs
           # Adjust context length, tokens, temperature, etc.
           config['n_context'] = 4000
           config['generation_kwargs'] = {
               # Your specific generation parameters
           }
           self.agent = LLM_Agent(config)
   ```

2. **Implement prompt building**: Create a method to build effective prompts for your analysis task.

   ```python
   def build_prompt(self, input_data):
       # Design a prompt that guides the LLM for your analysis
       user_prompt = f"<s>[INST]Your task-specific instructions[/INST] example_output</s> [INST]Input: {input_data}[/INST]"
       return self.agent.build_prompt(user_prompt)
   ```

3. **Implement query method**: Create a method to query the LLM.

   ```python
   def query_gpt(self, input_data):
       return self.agent.generate_response(self.build_prompt(input_data))
   ```

4. **Add output filtering**: Develop a method to filter and process the LLM's response.

   ```python
   def filter_output(self, output):
       # Process the raw LLM output into your desired format
       # Extract relevant information, clean up text, etc.
       return processed_output
   ```

5. **Create a user-facing method**: Provide a main method that orchestrates the analysis process.

   ```python
   def get_analysis_result(self, input_data):
       try:
           raw_result = self.query_gpt(input_data)
           return self.filter_output(raw_result)
       except Exception as e:
           # Handle errors
           raise
   ```

Sources: [reverser_ai/gpt/function_name_gpt.py:15-122]()

## Supporting New Reverse Engineering Platforms

ReverserAI is designed to be extensible to other reverse engineering platforms beyond Binary Ninja. The separation between the GPT module and platform-specific integration facilitates this.

### Platform Integration Architecture

```mermaid
flowchart TD
    subgraph "Platform-Agnostic Components"
        LLMA["LLM_Agent"]
        FGPT["FunctionNameGPT"]
        YGPT["YourAnalysisGPT"]
    end
    
    subgraph "Platform-Specific Wrappers"
        BNW["Binary Ninja Wrapper"]
        IDAW["IDA Pro Wrapper"]
        GhidraW["Ghidra Wrapper"]
    end
    
    subgraph "Reverse Engineering Platforms"
        BN["Binary Ninja"]
        IDA["IDA Pro"]
        Ghidra["Ghidra"]
    end
    
    BN <--> BNW
    IDA <--> IDAW
    Ghidra <--> GhidraW
    
    BNW --> FGPT
    IDAW --> FGPT
    GhidraW --> FGPT
    
    BNW --> YGPT
    IDAW --> YGPT
    GhidraW --> YGPT
    
    FGPT --> LLMA
    YGPT --> LLMA
```

Sources: [README.md:136-146]()

### Implementation Steps

1. **Study the platform's API**: Understand how to extract decompiler output and apply analysis results in your target platform.

2. **Create platform-specific wrappers**: Develop wrapper classes that extract information from the platform and communicate with the GPT module.

   ```python
   class YourPlatformWrapper:
       def __init__(self, config):
           self.gpt = FunctionNameGPT(config)
           # Platform-specific initialization
           
       def get_decompiler_output(self, function):
           # Use platform API to get decompiled code
           return decompiled_code
           
       def suggest_function_name(self, function):
           code = self.get_decompiler_output(function)
           return self.gpt.get_function_name_suggestion(code)
           
       def apply_name(self, function, name):
           # Use platform API to rename the function
           pass
   ```

3. **Implement platform-specific UI integration**: Create the appropriate UI hooks and command registration for your target platform.

4. **Create distribution package**: Package your integration for easy installation in the target platform.

Sources: [README.md:147-162]()

## Customizing Model Configurations

Customizing the LLM configuration can significantly impact analysis quality and performance. ReverserAI provides several configuration options through Binary Ninja settings or TOML files.

### Configuration Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|---------------|
| `model_identifier` | Selects which model to use | `"mistral-7b-instruct"`, `"mixtral-8x7b-instruct"` |
| `use_mmap` | Enables memory mapping for efficient loading | `true`, `false` |
| `n_threads` | Sets number of CPU threads | `0` (disable), `4`, `8` |
| `n_gpu_layers` | Sets number of GPU layers | `0` (disable), `99` (maximum) |
| `seed` | Sets random seed for deterministic output | Any integer |
| `verbose` | Enables detailed logging | `true`, `false` |

Sources: [__init__.py:36-126]()

### Extending Configuration Options

To add new configuration parameters:

1. **Register new settings**: Add new settings in `__init__.py` using the `Settings().register_setting` method.

   ```python
   Settings().register_setting(
       "reverser_ai.your_parameter",
       '''
       {
           "description" : "Description of your parameter", 
           "title" : "Your Parameter", 
           "default" : default_value, 
           "type" : "type",
           "requiresRestart": true
       }
       '''
   )
   ```

2. **Access settings in code**: Retrieve settings using Binary Ninja's Settings API.

3. **Add to configuration system**: Ensure your parameters are passed to the LLM_Agent when initializing.

Sources: [__init__.py:42-126]()

## Best Practices for Extension

When extending ReverserAI, consider these best practices:

1. **Maintain separation of concerns**: Keep platform-specific code separate from general AI functionality.

2. **Use background tasks**: For Binary Ninja extensions, use background tasks to prevent UI blocking during lengthy operations.

3. **Design effective prompts**: The quality of AI-generated content largely depends on prompt design. Test and refine prompts for your specific analysis tasks.

4. **Test with various inputs**: Verify your extensions work with different types of decompiler outputs and edge cases.

5. **Control resource usage**: Be mindful of memory and CPU usage, especially when working with larger models.

6. **Document your extensions**: Provide clear documentation for how to use your extensions and the value they add.

Sources: [README.md:10-18](), [reverser_ai/gpt/function_name_gpt.py:10-13]()

## Conclusion

Extending ReverserAI allows you to customize and enhance the AI-assisted reverse engineering experience. By leveraging the modular architecture, you can add new commands, create new types of analysis, support additional platforms, and optimize model performance for specific tasks.

When developing extensions, follow the patterns established in the existing codebase to ensure compatibility and maintainability. By maintaining the separation between platform-specific and AI functionality, your extensions will remain flexible and potentially applicable across multiple reverse engineering tools.

Sources: [README.md:136-146](), [__init__.py:10-30]()