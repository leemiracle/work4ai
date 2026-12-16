<!-- source: DeepWiki mcp.deepwiki.com · repo lmstudio-ai/lms · page 4 Model Management · fetched 2026-11-26 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/subcommands/get.ts](src/subcommands/get.ts)
- [src/subcommands/list.ts](src/subcommands/list.ts)
- [src/subcommands/load.ts](src/subcommands/load.ts)
- [src/subcommands/unload.ts](src/subcommands/unload.ts)

</details>



## Purpose and Scope

This document provides an overview of the model management system within the `lms` CLI. Model management encompasses the complete lifecycle of AI models: discovering and downloading models from remote registries, storing them on local disk, loading them into memory for inference, and unloading them when no longer needed.

The model management system consists of four primary commands: `load`, `ls`/`ps`, `unload`, and `get`. Each command is responsible for specific state transitions and operations within the model lifecycle.

**Sources:** [src/subcommands/load.ts:116-118](), [src/subcommands/list.ts:229-232](), [src/subcommands/unload.ts:20-22](), [src/subcommands/get.ts:73-75]()

## Model States and Lifecycle

Models in the LM Studio ecosystem exist in three distinct states, each representing different stages of availability and resource commitment:

| State | Location | Description | Commands |
|-------|----------|-------------|----------|
| **Remote** | LM Studio Hub, Hugging Face | Models available for download but not yet on local disk | `lms get` |
| **Disk** | Local Storage | Models downloaded to local storage but not loaded into memory | `lms ls`, `lms load` |
| **Memory** | Inference Engine | Models actively loaded and ready for inference operations | `lms ps`, `lms unload` |

The state transitions are unidirectional in the download direction (Remote → Disk → Memory) but can move backward through unloading (Memory → Disk). Models must be downloaded to disk before being loaded into memory.

**Sources:** [src/subcommands/get.ts:76-84](), [src/subcommands/load.ts:119-124](), [src/subcommands/list.ts:49-53]()

## Model Types

The system supports multiple types of models, managed through distinct SDK namespaces:

### LLM Models
Language models used for text generation. These support features like GPU offload ratios [src/subcommands/load.ts:125-134](), context length configuration [src/subcommands/load.ts:135-143](), and speculative decoding [src/subcommands/load.ts:164-184]().

### Embedding Models
Models that generate vector embeddings from text. These are listed alongside LLMs in memory using `client.embedding.listLoaded()` [src/subcommands/list.ts:52](). Speculative decoding is explicitly unsupported for embedding models [src/subcommands/load.ts:83-95]().

**Sources:** [src/subcommands/load.ts:67-96](), [src/subcommands/list.ts:49-64](), [src/subcommands/unload.ts:55-57]()

## Command Overview

The following table summarizes the model management commands:

| Command | Purpose | Details |
|---------|---------|---------|
| `lms load` | Load a model from disk into memory | See [Loading Models](#4.1) |
| `lms ls` | List models available on disk | See [Listing Models](#4.2) |
| `lms ps` | List models currently loaded in memory | See [Listing Models](#4.2) |
| `lms unload` | Remove a model from memory | See [Unloading Models](#4.3) |
| `lms get` | Search and download models | See [Downloading Models](#4.4) |

**Sources:** [src/subcommands/load.ts:116-118](), [src/subcommands/list.ts:229-232](), [src/subcommands/unload.ts:20-22](), [src/subcommands/get.ts:73-75]()

## Model State Transition Flow

```mermaid
stateDiagram-v2
    [*] --> Remote: "Model on Hub/HF"
    
    Remote --> Disk: "lms get [name]"
    note right of Remote: "ArtifactDownloadPlanner"
    
    Disk --> Memory: "lms load [model-key]"
    note right of Disk: "client.llm.load()" / "client.embedding.load()"
    
    Memory --> Disk: "lms unload [identifier]"
    note right of Memory: "model.unload()" or "TTL" expiration
    
    state Remote {
        [*] --> Search: "lms get"
        Search --> Selection: "ArtifactDownloadPlan"
        Selection --> Download: "handleDownloadWithProgressBar"
    }
    
    state Disk {
        [*] --> ListDownloaded: "lms ls"
        ListDownloaded --> Filter: "ModelInfo"
    }
    
    state Memory {
        [*] --> ListLoaded: "lms ps"
        ListLoaded --> AutoUnload: "ttl" check
    }
```

**Diagram: Model State Transitions and SDK Mapping**

This diagram illustrates how models transition between states and the specific SDK actions involved. `ArtifactDownloadPlanner` handles remote discovery and resolution [src/subcommands/get.ts:14-18](), while `client.llm` and `client.embedding` manage memory lifecycle [src/subcommands/list.ts:51-52]().

**Sources:** [src/subcommands/get.ts:64-71](), [src/subcommands/load.ts:154-161](), [src/subcommands/unload.ts:154-168]()

## Model Management Architecture

```mermaid
graph TB
    subgraph "CLI Command Layer"
        LoadCmd["load.ts"]
        ListCmd["list.ts"]
        UnloadCmd["unload.ts"]
        GetCmd["get.ts"]
    end
    
    subgraph "SDK API Layer"
        LLMAPI["client.llm"]
        EmbeddingAPI["client.embedding"]
        RepoAPI["client.repository"]
        Planner["ArtifactDownloadPlanner"]
    end
    
    subgraph "Data Entities"
        ModelInfo["ModelInfo"]
        LoadConfig["LLMLoadModelConfig"]
        DownloadPlan["ArtifactDownloadPlan"]
    end
    
    GetCmd --> Planner
    GetCmd --> DownloadPlan
    
    LoadCmd --> LLMAPI
    LoadCmd --> LoadConfig
    
    ListCmd --> LLMAPI
    ListCmd --> EmbeddingAPI
    ListCmd --> ModelInfo
    
    UnloadCmd --> LLMAPI
    UnloadCmd --> EmbeddingAPI
    
    LLMAPI --> ModelInfo
    EmbeddingAPI --> ModelInfo
```

**Diagram: Model Management Command Architecture**

This diagram maps the CLI implementation files to the SDK namespaces they utilize. `load.ts` uses `LLMLoadModelConfig` to define parameters like GPU offload [src/subcommands/load.ts:12-15](). `get.ts` uses `ArtifactDownloadPlanner` to handle complex downloads and quantization selection [src/subcommands/get.ts:14-18]().

**Sources:** [src/subcommands/load.ts:10-15](), [src/subcommands/list.ts:3-15](), [src/subcommands/get.ts:5-18](), [src/subcommands/unload.ts:1-12]()

## Core Capabilities

### Loading Models
The `load` command transitions models from disk to memory. It supports configuring the GPU offload ratio (`--gpu`), context length (`--context-length`), parallel prediction counts (`--parallel`), and automatic unloading via TTL (`--ttl`). It also supports speculative decoding configuration [src/subcommands/load.ts:164-184](). For details, see [Loading Models](#4.1).

**Sources:** [src/subcommands/load.ts:125-161]()

### Listing Models
The `ls` command lists models available on local disk, including their architecture, parameter count, and size [src/subcommands/list.ts:100-131](). The `ps` command lists models currently occupying system memory. Both support JSON output for automation. For details, see [Listing Models](#4.2).

**Sources:** [src/subcommands/list.ts:77-131](), [src/subcommands/list.ts:229-284]()

### Unloading Models
The `unload` command removes models from memory to free up resources. It supports unloading specific models by identifier or unloading all models at once with the `--all` flag [src/subcommands/unload.ts:31](). For details, see [Unloading Models](#4.3).

**Sources:** [src/subcommands/unload.ts:23-31]()

### Downloading Models
The `get` command facilitates searching and downloading models from the LM Studio Hub or Hugging Face [src/subcommands/get.ts:76-84](). It allows restricting formats to MLX or GGUF [src/subcommands/get.ts:86-99]() and provides an interactive variant selection [src/subcommands/get.ts:110-115](). For details, see [Downloading Models](#4.4).

**Sources:** [src/subcommands/get.ts:73-115]()

---

