<!-- source: DeepWiki mcp.deepwiki.com · repo mrphrazer/reverser_ai · page 5 Command-line Tools · fetched 2026-11-16 -->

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

