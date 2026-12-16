# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.fr.md](README.fr.md)
- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/admin-api.md](docs/admin-api.md)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/server.py](omlx/server.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)

</details>



## Purpose and Scope

oMLX is an LLM inference server optimized for Apple Silicon [README.md:10]() that exposes OpenAI and Anthropic-compatible APIs for running large language models locally [omlx/server.py:5-13](). This page introduces the project's core architecture, key features (such as tiered KV caching and continuous batching), and design philosophy.

oMLX bridges the gap between convenience and control by providing features like model memory pinning, automatic context limit management, and KV cache persistence across server restarts, managed via a native macOS experience or a CLI [README.md:45-54]().

Sources: [omlx/server.py:1-40](), [README.md:49-84]()

---

## What is oMLX

oMLX enables production-grade local LLM inference on Apple Silicon through continuous batching, tiered KV caching, and multi-model serving [omlx/server.py:8-11](). It supports text LLMs, vision-language models (VLMs), OCR models, text embeddings, and document rerankers through a unified server architecture [README.md:148-151]().

The server exposes its capabilities via several core API surfaces and management modules implemented in `omlx/server.py`:
- **OpenAI-compatible endpoints**: `POST /v1/chat/completions`, `POST /v1/completions`, `POST /v1/embeddings`, and `POST /v1/rerank` [omlx/server.py:30-38]()
- **Anthropic Messages API**: `POST /v1/messages` for Claude compatibility [omlx/server.py:32]()
- **OpenAI Responses API**: `POST /v1/responses` for Codex compatibility [omlx/server.py:33]()
- **Model Context Protocol (MCP)**: Tool discovery and execution via `/v1/mcp/tools` and `/v1/mcp/execute` [omlx/server.py:36-38]()
- **Admin Dashboard**: A web UI hosted at `/admin` for real-time monitoring, model management, and benchmarking [README.md:152-154]()

Sources: [omlx/server.py:5-39](), [README.md:124-134]()

---

## Key Features

### Tiered KV Cache System (Hot + Cold)

oMLX implements a block-based KV cache management system inspired by vLLM, featuring prefix sharing and Copy-on-Write semantics [README.md:147-149](). The cache operates across distinct tiers managed by `omlx/engine/` subsystems:

| Tier | Storage Layer | Purpose |
|------|---------------|---------|
| **GPU Blocks** | MLX Device Memory | Active generation context for the current batch |
| **Hot Cache** | System RAM | Frequently accessed blocks kept in memory for fast lookup [README.md:151]() |
| **Cold Cache** | SSD (`safetensors`) | Offloaded blocks persisting across server restarts, restored on prefix match [README.md:152]() |

This architecture ensures that even when context changes mid-conversation, past context remains cached and reusable, making local LLMs practical for long-context tasks with tools like Claude Code [README.md:47]()

Sources: [README.md:147-156]()

### Continuous Batching

The server handles concurrent requests through `mlx-lm`'s `BatchGenerator` [README.md:158-160](). It utilizes a `Scheduler` component to manage request queuing and batch formation, maintaining high throughput under heavy concurrent load [README.md:160]().

Sources: [README.md:158-161]()

### Multi-Model Serving and Memory Management

The `EnginePool` manages the lifecycle of LLMs, VLMs, embedding models, and rerankers within a single process [omlx/server.py:182](). It employs several memory management strategies for Apple Silicon's unified memory:

- **LRU Eviction**: Least-recently-used models are evicted automatically when memory limits are exceeded [README.md:170]()
- **Model Pinning**: Frequently used models can be pinned to prevent eviction [README.md:172]()
- **Per-Model TTL**: Models can be configured to auto-unload after a specific idle duration [README.md:173]()
- **Process Memory Enforcement**: Prevents system-wide OOM by monitoring total memory usage via `ProcessMemoryEnforcer` [omlx/server.py:226]()

Sources: [omlx/server.py:182-226](), [README.md:166-175]()

### Advanced Inference Optimizations

oMLX includes specialized optimizations for Apple Silicon:
- **TurboQuant KV Cache**: 3-bit and 4-bit vector quantization for KV cache, reducing memory usage by 60–75% for long contexts.
- **Native Custom Kernels**: Highly optimized Metal kernels for GLM-5.2 (30x faster prefill), MiniMax M3, and Qwen3.5 [README.md:85-89]()
- **Multi-Token Prediction (MTP)**: Support for Qwen3.5 and DeepSeek-V4 MTP for accelerated generation speed.
- **Speculative Prefill**: Attention-based sparse prefill using a draft model to speed up long-context processing.

Sources: [README.md:85-109]()

---

## Architectural Philosophy

### Pre-emptive Memory Management

The system prioritizes stability by checking memory availability before attempting to load a model. The `EnginePool` coordinates with the `ProcessMemoryEnforcer` to ensure the system stays within defined limits, evicting LRU models if necessary [README.md:170-174]().

Diagram: EnginePool Loading and Memory Enforcement Flow
```mermaid
graph TB
    subgraph "omlx/engine/pool.py"
        Request["EnginePool.get_engine(model_id)"]
        Check["EnginePool.is_loaded(model_id)"]
        Evict["EnginePool.evict_lru_model()"]
        Enforce["ProcessMemoryEnforcer.check_limit()"]
        Load["EnginePool._load_engine_instance()"]
    end

    Request --> Check
    Check -- "False" --> Evict
    Evict --> Enforce
    Enforce --> Load
    Check -- "True" --> Return["Return_Engine_Instance"]
    Load --> Return
```
Sources: [omlx/server.py:220-226](), [README.md:170-175]()

### Specialized Engine Architecture

oMLX uses specialized engine implementations to handle different model modalities, enabling model-specific optimizations:

| Engine Type | Code Entity | Purpose |
|-------------|-------------|---------|
| **Batched LLM** | `BaseEngine` / `BatchedEngine` | Continuous batching for text LLMs [omlx/server.py:217]() |
| **VLM** | `VLMBatchedEngine` | Vision-Language and OCR model serving [omlx/server.py:217]() |
| **Embedding** | `EmbeddingEngine` | Text embedding generation [omlx/server.py:220]() |
| **Reranker** | `RerankerEngine` | Document reranking and scoring [tests/integration/test_server_endpoints.py:23]() |

Sources: [omlx/server.py:217-220](), [tests/integration/test_server_endpoints.py:20-23]()

---

## System Architecture

The following diagram maps the high-level request flow to specific classes and modules within the oMLX codebase.

Diagram: oMLX System Component Architecture
```mermaid
graph TD
    subgraph "omlx/server.py"
        Server["FastAPIApp"]
        OpenAI["/v1/chat/completions"]
        Anthropic["/v1/messages"]
        Responses["/v1/responses"]
    end

    subgraph "omlx/engine/"
        Pool["EnginePool"]
        BE["BatchedEngine"]
        VLM["VLMBatchedEngine"]
        EE["EmbeddingEngine"]
        RE["RerankerEngine"]
    end

    subgraph "omlx/cache/"
        Sched["Scheduler"]
        Cache["PagedCacheManager"]
        SSD["PagedSSDCacheManager"]
    end

    Client(("Client")) --> Server
    Server --> OpenAI & Anthropic & Responses
    Server --> Pool
    Pool --> BE & VLM & EE & RE
    BE & VLM --> Sched
    Sched --> Cache
    Cache <--> SSD
```
Sources: [omlx/server.py:30-38](), [omlx/server.py:178-226](), [README.md:147-160]()

---

## Configuration and Deployment

### Configuration Hierarchy
oMLX employs a tiered configuration hierarchy:
1.  **CLI Arguments**: Overrides all other settings (e.g., `--model-dir`) [omlx/server.py:21-27]()
2.  **Environment Variables**: `OMLX_MODEL_DIR`, `OMLX_PORT`, etc. [README.md:142]()
3.  **`settings.json`**: Persisted server-wide settings [README.md:142]()
4.  **`ModelSettings`**: Per-model overrides (TTL, pinning, sampling) managed via the Admin Dashboard [README.md:176-182]()

### Deployment Modes
- **macOS App**: A native application with a menu bar interface and auto-update support [README.md:51-54]()
- **Homebrew Service**: Runs as a background daemon using `brew services` [README.md:65-71]()
- **CLI**: Standard terminal execution via `omlx serve` [README.md:122]()

Sources: [README.md:51-142](), [omlx/server.py:21-27]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_integrations.py](tests/test_integrations.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This guide covers the initial setup and basic usage of oMLX, providing a high-level overview of system requirements, installation options, and first-run configuration. For detailed installation procedures, see [Installation](#2.1). For comprehensive CLI command documentation and parameters, see [CLI Reference](#2.2).

## Purpose and Scope

This page provides:
- System requirements for running oMLX on Apple Silicon.
- High-level overview of installation methods (Homebrew, macOS App, and source).
- First-run setup and directory structure initialization.
- Lifecycle management and service control.

For architectural details, see [Architecture](#3). For API usage, see [API Server](#4).

Sources: [Formula/omlx.rb:1-18](), [omlx/cli.py:173-205]()

## System Requirements

oMLX is optimized specifically for Apple Silicon hardware running modern macOS environments [Formula/omlx.rb:14-16]():

| Requirement | Specification |
|------------|---------------|
| **Hardware** | Apple Silicon (M1, M2, M3, M4, M5) |
| **Operating System** | macOS 15.0+ (Sequoia) |
| **Python** | 3.11 – 3.13 [pyproject.toml:22]() |
| **Architecture** | `arm64` only [Formula/omlx.rb:15]() |
| **Memory** | 16GB+ recommended (8GB minimum supported) |

Sources: [Formula/omlx.rb:14-17](), [pyproject.toml:22]()

## Installation Method Overview

oMLX supports multiple installation methods depending on your deployment requirements. For deep-dive instructions, system configuration, and dependency isolation details, see [Installation](#2.1).

Title: Installation Architecture and Component Mapping
```mermaid
graph TB
    User["User"]
    
    subgraph "NaturalLanguageSpace"
        Homebrew["Homebrew Package Manager"]
        MacApp["macOS Desktop App"]
        SourceRepo["Source Code Repository"]
    end
    
    subgraph "CodeEntitySpace"
        BrewService[""Formula/omlx.rb (service)""]
        AppBundle[""apps/omlx-mac (Swift bundle)""]
        CliMain[""omlx.cli:serve_command (cli.py)""]
        InitSettings[""omlx.settings:init_settings (settings.py)""]
    end
    
    User -->|"brew install omlx"| Homebrew
    User -->|"Download DMG"| MacApp
    User -->|"pip install -e ."| SourceRepo
    
    Homebrew --> BrewService
    MacApp --> AppBundle
    SourceRepo --> CliMain
    
    BrewService -.->|"initializes"| InitSettings
    AppBundle -.->|"initializes"| InitSettings
    CliMain -.->|"initializes"| InitSettings
```
Sources: [Formula/omlx.rb:42-53](), [omlx/cli.py:202-204]()

| Method | Use Case | Auto-Update | Background Service |
|--------|----------|-------------|-------------------|
| **Homebrew** | CLI users, server deployments | `brew upgrade` | `brew services` [Formula/omlx.rb:42-53]() |
| **macOS App** | Desktop users, GUI preference | In-app (Sparkle) | Menu bar control |
| **Source** | Development, custom builds | Manual `git pull` | Manual execution |

Sources: [Formula/omlx.rb:42-53](), [packaging/build.py:1-12]()

## CLI and Service Execution

The oMLX command-line interface (`omlx`) manages background server lifecycles, configuration migrations, and external tool launching. For a complete inventory of commands, flags, and options, see [CLI Reference](#2.2).

Title: CLI and Service Execution Architecture
```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "omlx.cli:main (cli.py)"
    participant ServeCmd as "omlx.cli:serve_command (cli.py)"
    participant Settings as "omlx.settings:init_settings (settings.py)"
    participant Uvicorn as "uvicorn.run (server.py)"

    User->>CLI: "omlx serve --model-dir /path/to/models"
    CLI->>ServeCmd: "Dispatch serve subcommand"
    ServeCmd->>Settings: "init_settings(base_path, cli_args)"
    Settings-->>ServeCmd: "GlobalSettings instance"
    ServeCmd->>Uvicorn: "Start FastAPI server on host:port"
    Uvicorn-->>User: "OpenAI-compatible inference endpoints"
```
Sources: [omlx/cli.py:173-205](), [omlx/settings.py:1-50]()

Common lifecycle commands include:
```bash
omlx start    # Starts the background supervisor process (Homebrew or App)
omlx stop     # Gracefully shuts down the running server instance
omlx restart  # Restarts the server instance
```

Sources: [omlx/cli.py:100-150](), [tests/test_cli.py:100-150]()

## First-Run Configuration

When the server starts for the first time, `init_settings` sets up default paths and directory structures [omlx/cli.py:203]():
- **Settings File**: Persisted at `~/.omlx/settings.json`.
- **Default Models**: Scanned from `~/.omlx/models` unless overridden via `--model-dir`.
- **Logs**: Written to application logs under `~/.omlx/logs/`.

Settings are applied following a strict precedence hierarchy [omlx/cli.py:53-85]():
1. **CLI Arguments**: Explicit flags passed to `omlx serve`.
2. **Environment Variables**: Overrides such as `OMLX_HOST` or proxy configurations [omlx/cli.py:87-96]().
3. **Settings File**: Saved state in `settings.json` [omlx/cli.py:97]().
4. **Defaults**: Hardcoded system baselines.

Sources: [omlx/cli.py:53-97](), [omlx/cli.py:203]()

## Next Steps

- **Installation Details**: Read [Installation](#2.1) for Homebrew options, script steps, and configuration specifics.
- **CLI Reference**: Read [CLI Reference](#2.2) for comprehensive details on `serve`, `launch`, and other CLI commands.
- **Integrations**: See [Integrations](#10) for connecting external clients and agentic tools.

Sources: [Formula/omlx.rb:1-53](), [omlx/cli.py:173-205]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [apps/omlx-mac/Resources/Info.plist](apps/omlx-mac/Resources/Info.plist)
- [apps/omlx-mac/Scripts/build.sh](apps/omlx-mac/Scripts/build.sh)
- [apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py](apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py)
- [apps/omlx-mac/Sources/App/AppDelegate.swift](apps/omlx-mac/Sources/App/AppDelegate.swift)
- [apps/omlx-mac/Sources/App/oMLXApp.swift](apps/omlx-mac/Sources/App/oMLXApp.swift)
- [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift](apps/omlx-mac/Sources/Config/ShellEnvWriter.swift)
- [apps/omlx-mac/Sources/Server/PythonRuntime.swift](apps/omlx-mac/Sources/Server/PythonRuntime.swift)
- [apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift](apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/utils/__init__.py](omlx/utils/__init__.py)
- [omlx/utils/install.py](omlx/utils/install.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_install_detection.py](tests/test_install_detection.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



## Purpose and Scope

This page explains the installation and initial configuration procedures for oMLX, an LLM inference server optimized for Apple Silicon [Formula/omlx.rb:2](). It covers system prerequisites, Homebrew installation with optional custom kernels and grammar support [Formula/omlx.rb:10-12](), macOS app packaging via `venvstacks` [packaging/README.md:1-3](), the lightweight `torch` stub architecture used in packaged bundles [omlx/_torch_stub.py:1-18](), and runtime installation environment detection [omlx/utils/install.py:1-87]().

Sources: [Formula/omlx.rb:2-12](), [packaging/README.md:1-3](), [omlx/_torch_stub.py:1-18](), [omlx/utils/install.py:1-87]()

---

## System Requirements

oMLX requires Apple Silicon hardware running modern macOS versions to leverage MLX framework capabilities. The system constraints are enforced via build scripts and Homebrew formulas.

| Component | Requirement | Code Reference |
|-----------|-------------|----------------|
| **Operating System** | macOS 15.0+ (Sequoia) or later | `Formula/omlx.rb:16` [Formula/omlx.rb:16-16]() |
| **Architecture** | Apple Silicon (`arm64`, M1 through M5) | `Formula/omlx.rb:15` [Formula/omlx.rb:15-15]() |
| **Python Runtime** | Python 3.11 to 3.13 | `pyproject.toml:22` [pyproject.toml:22-22]() |
| **Build Tools** | Rust toolchain, Xcode Metal compiler | `Formula/omlx.rb:14` [Formula/omlx.rb:14-14](), `packaging/README.md:9` [packaging/README.md:9-9]() |

Sources: [Formula/omlx.rb:14-18](), [pyproject.toml:22-22](), [packaging/README.md:7-10]()

---

## Installation Methods Overview

The following diagram bridges natural language installation requests to their underlying code entity spaces and execution entry points.

Title: Installation Methods and Environment Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Homebrew["Homebrew 'brew install omlx'"]
        DMG["macOS App DMG Bundle"]
        Source["Source 'pip install -e .'"]
    end
    
    subgraph "Code Entity Space"
        BrewVenv["Formula/omlx.rb libexec venv"]
        AppBundle["packaging/build.py _export"]
        DevEnv["pyproject.toml environment"]
    end
    
    subgraph "Execution Entry Points"
        CLI["omlx.cli:main"]
        SwiftApp["apps/omlx-mac/Sources/App/oMLXApp.swift"]
        Shim["apps/omlx-mac/Sources/Config/ShellEnvWriter.swift"]
    end
    
    Homebrew --> BrewVenv
    DMG --> AppBundle
    Source --> DevEnv
    
    BrewVenv --> CLI
    AppBundle --> SwiftApp
    DevEnv --> CLI
    
    SwiftApp -.spawns.-> CLI
    SwiftApp -.installs.-> Shim
    Shim -.execs.-> CLI
```

Sources: [Formula/omlx.rb:53-55](), [apps/omlx-mac/Sources/Server/PythonRuntime.swift:5-26](), [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift:42-60](), [packaging/build.py:10-25]()

---

## Homebrew Installation and Service Management

Homebrew builds and installs oMLX into an isolated Python 3.11 virtual environment under `libexec` [Formula/omlx.rb:55-57](). 

### Installation Commands

```bash
# Tap the oMLX repository
brew tap jundot/omlx https://github.com/jundot/omlx

# Standard installation
brew install omlx

# Installation with optional grammar-constrained decoding support (~2GB torch dependency)
brew install omlx --with-grammar

# Installation with native Apple Silicon custom acceleration kernels
brew install omlx --with-custom-kernel
```

### Formula Implementation Details

The formula `Formula/omlx.rb` handles several platform-specific compilation parameters:
1. **Linker Padding**: Appends `-Wl,-headerpad_max_install_names` to `LDFLAGS` and `RUSTFLAGS` to enable Homebrew to rewrite Mach-O install names [Formula/omlx.rb:59-64]().
2. **macOS 27+ Dyld Alignments**: Disables Cargo release stripping and enforces source builds for `tokenizers` when encountering newer OS betas with strict string pool alignment requirements [Formula/omlx.rb:68-81](), [tests/test_homebrew_formula.py:71-96]().
3. **Custom Kernels**: Verifies the Metal compiler via `/usr/bin/xcrun metal --version` before building native extensions (`attention`, `lowbit`, `quant_matmul`, `sparse_index`) [Formula/omlx.rb:88-116](), [tests/test_homebrew_formula.py:116-140]().

Title: Homebrew Formula Execution and Service Lifecycle
```mermaid
graph TB
    subgraph "Natural Language Space"
        BrewInstall["'brew install omlx --with-custom-kernel'"]
        BrewService["'brew services start omlx'"]
    end
    
    subgraph "Code Entity Space"
        FormulaRb["Formula/omlx.rb install"]
        ServiceDef["Formula/omlx.rb service"]
        Launchd["launchd supervisor"]
        ServeCmd["omlx.cli:serve"]
    end
    
    BrewInstall --> FormulaRb
    FormulaRb --> ServiceDef
    BrewService --> Launchd
    ServiceDef --> Launchd
    Launchd --> ServeCmd
```

The Homebrew service block defines a supervised daemon via `launchd` configured to keep the server alive and log output to `var/log/omlx.log` [Formula/omlx.rb:42-53]().

Sources: [Formula/omlx.rb:1-150](), [tests/test_homebrew_formula.py:1-140]()

---

## macOS Application Packaging and Python Environment

The native macOS application (`oMLX.app`) packages a self-contained Python runtime and dependency layers generated by `packaging/build.py` and orchestrated by `apps/omlx-mac/Scripts/build.sh` [packaging/README.md:1-10](), [apps/omlx-mac/Scripts/build.sh:1-20]().

### Runtime Environment Variables

When the Swift app spawns the embedded Python server, it configures environment variables in `PythonRuntime.swift`:

| Variable | Target Path / Value | Purpose |
|----------|---------------------|---------|
| `PYTHONHOME` | `Contents/Resources/Python/cpython-3.11` | Sets base interpreter path [apps/omlx-mac/Sources/Server/PythonRuntime.swift:12-14]() |
| `PYTHONPATH` | `Resources : site-packages` | Appends server modules and framework wheels [apps/omlx-mac/Sources/Server/PythonRuntime.swift:15-19]() |
| `PYTHONDONTWRITEBYTECODE` | `1` | Disables `.pyc` generation in read-only bundles [apps/omlx-mac/Sources/Server/PythonRuntime.swift:20-22]() |
| `OMLX_SUPERVISED` | `menubar` | Notifies the admin API of supervisor presence [apps/omlx-mac/Sources/Server/PythonRuntime.swift:23-25]() |
| `MallocSpaceEfficient` | `1` | Minimizes memory fragmentation during model weight swaps [apps/omlx-mac/Sources/Server/PythonRuntime.swift:107-110]() |

### Shell Shim Installation

The application writes a CLI shell shim to `~/.omlx/bin/omlx` [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift:42-45]() that forwards command-line invocations directly to the bundle's internal executable.

Sources: [packaging/README.md:1-45](), [apps/omlx-mac/Scripts/build.sh:1-50](), [apps/omlx-mac/Sources/Server/PythonRuntime.swift:5-115](), [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift:40-145]()

---

## Torch Stub Architecture for DMG Bundles

To keep distribution DMG sizes small, oMLX includes a lightweight `torch` stub (`omlx/_torch_stub.py`) [omlx/_torch_stub.py:1-18](). 

- **Import-Time Satisfiability**: Third-party libraries such as `xgrammar` (`==0.2.8`) [pyproject.toml:128-128]() and `apache-tvm-ffi` (`==0.1.11`) [pyproject.toml:129-129]() import `torch` and probe tensor dtypes or attributes at module load time [omlx/_torch_stub.py:7-10]().
- **Stub Implementation**: The stub populates `sys.modules["torch"]` and submodules (`torch.cuda`, `torch.backends.mps`, etc.) with mock dtypes and tensor factories [omlx/_torch_stub.py:60-112](). 
- **Safety**: Invocations of actual torch compute paths raise a descriptive `RuntimeError`, instructing users to install real `torch` via pip or Homebrew if executing torch-dependent features [omlx/_torch_stub.py:77-83]().

Sources: [pyproject.toml:121-130](), [omlx/_torch_stub.py:1-135](), [tests/test_torch_stub.py:1-192]()

---

## Initial Configuration and Installation Detection

### Version Verification

Verify the correct installation and inspect the version string defined in `omlx/_version.py`:

```bash
omlx --version
```

This returns version `0.7.3.dev2` [omlx/_version.py:1-1]().

### Runtime Installation Detection

The utility module `omlx/utils/install.py` determines the execution environment at startup:
- **`dmg`**: Detected when running inside the macOS `.app` resource bundle [omlx/utils/install.py:69-70]().
- **`homebrew`**: Detected when the execution path traverses Homebrew Cellar directories [omlx/utils/install.py:61-64]().
- **`pip`**: Used as the default development and virtual environment fallback [omlx/utils/install.py:73-73]().

Sources: [omlx/_version.py:1](), [omlx/utils/install.py:1-87](), [tests/test_install_detection.py:1-146]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_integrations.py](tests/test_integrations.py)

</details>



This document provides a complete technical reference for the `omlx` command-line interface (`omlx/cli.py`). It documents all available commands, options, environment variables, configuration interactions, and integration launchers.

For API endpoint documentation, see [4.1. OpenAI-Compatible API]() and [4.2. Anthropic Messages API](). For global configuration settings, see [7.1. Global Settings]().

---

## Command Structure

The `omlx` CLI defines entry points for running the inference server (`omlx serve`), launching external coding assistant integrations (`omlx launch`), and managing background service lifecycles (`start`, `stop`, `restart`).

| Command | Purpose | Code Entity / Entry Point |
|---------|---------|---------------------------|
| `omlx serve` | Start the multi-model inference server | `omlx.cli:serve_command` |
| `omlx launch` | Launch external tools with oMLX config | `omlx.integrations` |
| `omlx start` | Start server as background service | `omlx.cli:lifecycle_command` |
| `omlx stop` | Stop background server service | `omlx.cli:lifecycle_command` |
| `omlx restart` | Restart background server service | `omlx.cli:lifecycle_command` |

Title: CLI Command Architecture
```mermaid
graph LR
    CLI["omlx CLI<br/>(omlx/cli.py)"]
    Serve["serve_command()<br/>(omlx/cli.py)"]
    Launch["launch_command()<br/>(omlx/integrations)"]
    Lifecycle["lifecycle_command()<br/>(omlx/cli.py)"]
    Server["FastAPI Server<br/>(omlx.server:app)"]
    Integration["Integration Classes<br/>(omlx.integrations.base:Integration)"]
    Service["Background Service<br/>(Brew or macOS App)"]
    
    CLI --> Serve
    CLI --> Launch
    CLI --> Lifecycle
    Serve --> Server
    Launch --> Integration
    Lifecycle --> Service
```

Sources: [omlx/cli.py:6-15](), [tests/test_cli.py:21-36](), [tests/test_cli.py:82-95]()

---

## Configuration Priority Hierarchy

CLI arguments override all other configuration sources. When explicit CLI options are supplied, `_has_cli_overrides` detects them and persists them to `settings.json` so that settings survive subsequent server restarts.

Title: Configuration Priority
```mermaid
graph TD
    CLI["CLI Arguments<br/>(omlx/cli.py)"]
    Env["Environment Variables<br/>(e.g. OMLX_HOST, HF_ENDPOINT)"]
    File["settings.json<br/>(omlx/settings.py)"]
    Defaults["Hardcoded Defaults<br/>(GlobalSettings)"]
    
    CLI -->|"Highest Priority"| Result["Effective Value"]
    Env -->|"High Priority"| Result
    File -->|"Medium Priority"| Result
    Defaults -->|"Lowest Priority"| Result
```

Sources: [omlx/cli.py:47-85](), [tests/test_cli.py:20-22]()

---

## `omlx serve` Command

The `omlx serve` command initializes global settings, sets up logging [omlx/cli.py:183-184](), validates network bindings [omlx/cli.py:87-114](), and starts the FastAPI server via Uvicorn.

### Basic Usage

```bash
# Start with default settings
omlx serve

# Specify model directory and pin models in memory
omlx serve --model-dir /path/to/models --pin llama-3b,qwen-7b

# Bind to custom host and port
omlx serve --host 0.0.0.0 --port 9000

# Enable debug logging
omlx serve --log-level debug
```

### Command Flow

Title: Server Startup Sequence
```mermaid
sequenceDiagram
    participant User
    participant CLI as serve_command()
    participant Settings as init_settings()
    participant Uvicorn
    participant Server as omlx.server:app
    
    User->>CLI: omlx serve [args]
    CLI->>Settings: Parse and merge CLI/env/file config
    Settings-->>CLI: GlobalSettings instance
    CLI->>CLI: Configure file logging & fault handler
    CLI->>CLI: Validate network authorization & host
    CLI->>Uvicorn: uvicorn.run(app, host, port, ...)
    Uvicorn->>Server: Initialize ASGI Lifespan
    Server-->>User: Server running banner & endpoints active
```

Sources: [omlx/cli.py:173-206](), [tests/test_cli.py:69-84]()

---

### Model and Directory Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--model-dir` | str | `~/.omlx/models` | Primary directory containing model subdirectories |
| `--base-path` | str | `~/.omlx` | Base directory for settings, logs, and caches |
| `--pin` | str | `None` | Comma-separated list of model IDs to keep loaded in memory |

Sources: [omlx/cli.py:53-54](), [omlx/cli.py:203-204]()

---

### Memory and Cache Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--memory-guard` | bool | `True` | Prevent server startup if system free memory is critically low |
| `--memory-guard-gb` | float| `2.0` | Minimum free RAM (GB) required to pass memory guard |
| `--paged-ssd-cache-dir` | str | `~/.omlx/cache` | Directory for persistent SSD KV cache blocks |
| `--no-cache` | flag | `False` | Disable the tiered KV cache system entirely |

Sources: [omlx/cli.py:64-70](), [omlx/cli.py:83-84]()

---

### Server and Network Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host` | str | `127.0.0.1` | Host address to bind the FastAPI server |
| `--port` | int | `8000` | TCP port to bind the FastAPI server |
| `--log-level` | str | `info` | Log verbosity: `trace`, `debug`, `info`, `warning`, `error` |
| `--mcp-config` | str | `None` | Path to Model Context Protocol (MCP) configuration file |
| `--sse-keepalive-mode`| str | `chunk` | Keep-alive streaming mode: `chunk`, `comment`, `off` |

Sources: [omlx/cli.py:55-58](), [omlx/cli.py:71-71]()

---

## `omlx launch` Command

The `omlx launch` command configures and spawns external coding tools and agents [omlx/integrations/base.py:91-93](), passing environment variables and updating tool configuration files automatically [omlx/integrations/base.py:87-89]().

### Supported Integrations

| Integration Name | Tool / Agent | CLI Command | Implementation Class |
|------------------|-------------|-------------|----------------------|
| `claude` | Claude Code | `omlx launch claude` | `ClaudeCodeIntegration` [omlx/integrations/claude.py:59-60]() |
| `codex` | OpenAI Codex CLI | `omlx launch codex` | `CodexIntegration` [omlx/integrations/codex.py:119-120]() |
| `opencode` | OpenCode | `omlx launch opencode` | `OpenCodeIntegration` [omlx/integrations/opencode.py:12-13]() |
| `hermes` | Hermes Agent | `omlx launch hermes` | `HermesIntegration` [omlx/integrations/hermes.py:30-31]() |
| `pi` | Pi Coding Agent | `omlx launch pi` | `PiIntegration` [omlx/integrations/pi.py:21-22]() |
| `openclaw` | OpenClaw | `omlx launch openclaw` | `OpenClawIntegration` [omlx/integrations/openclaw.py:19-20]() |
| `copilot` | GitHub Copilot CLI | `omlx launch copilot` | `CopilotIntegration` [omlx/integrations/copilot.py:11-12]() |

Title: Integration Launch Data Flow
```mermaid
graph TD
    Launch["omlx launch [tool]<br/>(omlx/cli.py)"]
    Registry["omlx.integrations:get_integration()"]
    Ctx["IntegrationContext<br/>(omlx.integrations.base:IntegrationContext)"]
    Tool["Integration Subclass<br/>(omlx.integrations.base:Integration)"]
    Config["Config File or Env Injection<br/>(configure / launch)"]
    Exec["os.execvpe()<br/>(Spawn Target Process)"]
    
    Launch --> Registry
    Registry --> Tool
    Tool --> Ctx
    Ctx --> Config
    Config --> Exec
```

Sources: [omlx/integrations/__init__.py:16-28](), [omlx/integrations/base.py:26-94](), [tests/test_integrations.py:59-90]()

---

## Lifecycle Commands

Background lifecycle commands (`start`, `stop`, `restart`) manage the oMLX server process depending on the host packaging platform [tests/test_cli.py:101-152]():

- **Homebrew:** Delegates process supervision to `brew services` [tests/test_cli.py:139-150]().
- **macOS App Bundle:** Communicates with the native menu bar wrapper via Unix domain socket control messages (`_send_app_control`) [tests/test_cli.py:109-121]().

Title: Lifecycle Management Logic
```mermaid
graph TD
    Command["omlx start / stop / restart"]
    IsBrew{"is_homebrew()?"}
    IsApp{"is_app_bundle()?"}
    BrewCmd["_run_brew_services()<br/>(Homebrew Service)"]
    AppCmd["_send_app_control()<br/>(macOS App Domain Socket)"]
    Error["Run in Foreground / Unsupported"]
    
    Command --> IsBrew
    IsBrew -->|"Yes"| BrewCmd
    IsBrew -->|"No"| IsApp
    IsApp -->|"Yes"| AppCmd
    IsApp -->|"No"| Error
```

Sources: [tests/test_cli.py:100-152](), [omlx/cli.py:92-98]()

---

## Environment Variables

The CLI and FastAPI server recognize several environment variables that configure endpoints, proxies, and caching layers:

| Environment Variable | Purpose | CLI Option Equivalent |
|----------------------|---------|-----------------------|
| `HF_ENDPOINT` | Custom Hugging Face Hub mirror/endpoint | `--hf-endpoint` [omlx/cli.py:72-72]() |
| `MODELSCOPE_DOMAIN` | Custom ModelScope Hub domain | `--ms-endpoint` [omlx/cli.py:74-74]() |
| `HTTP_PROXY` / `HTTPS_PROXY` | Proxy configuration for model downloads and MCP | `--http-proxy` / `--https-proxy` [omlx/cli.py:75-76]() |
| `REQUESTS_CA_BUNDLE` | Custom SSL certificate bundle path | `--ca-bundle` [omlx/cli.py:78-78]() |
| `OMLX_API_KEY` | Authentication API key for server endpoints | Configured via Admin settings / config |

Sources: [omlx/cli.py:72-78](), [omlx/settings.py:313-329]()

---

## Logging and Diagnostics

The `serve_command` initializes robust logging and diagnostic hooks:

- **File Logging:** Structured logs are written to `{base_path}/logs/server.log` with unique request identifiers [omlx/cli.py:183-184]().
- **Admin Access Filtering:** Access logs originating from `/api/admin/stats` polling are filtered via `AdminStatsAccessFilter` to prevent log bloat [omlx/cli.py:183-184]().
- **Crash Diagnostics:** Python's `faulthandler` is enabled on startup, dumping thread tracebacks to `{base_path}/logs/crash.log` on low-level native segmentation faults (e.g., in Metal or MLX C++ runtimes) [omlx/cli.py:19-22]().

Sources: [omlx/cli.py:19-22](), [omlx/cli.py:183-184]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-api.md](docs/admin-api.md)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/server.py](omlx/server.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page provides a high-level overview of oMLX's system architecture, detailing how major components—including the API layer, `EnginePool`, `Scheduler`, cache system, and admin interface—interact to deliver high-throughput, low-latency LLM inference optimized for Apple Silicon.

## Component Summary

| Component | Class / Symbol | File | Responsibility |
|-----------|----------------|------|----------------|
| API Server | `FastAPI` app | [omlx/server.py:60-65]() | HTTP routing, authentication, SSE streaming, and server lifecycle |
| Engine Pool | `EnginePool` | [omlx/engine_pool.py:17-54]() | Multi-model lifecycle management, LRU eviction, TTL unloading, and model pinning |
| Engine Entry | `EngineEntry` | [omlx/engine_pool.py:16-24]() | Per-model state tracking including path, type, size, and resident engine instance |
| LLM Engine | `BatchedEngine` | [omlx/engine/batched.py:62-68]() | Continuous batching wrapper for text-only language models |
| VLM Engine | `VLMBatchedEngine` | [omlx/engine/vlm.py:3-24]() | Image-conditioned and OCR-supported multi-modal inference |
| Scheduler | `Scheduler` | [omlx/scheduler.py:3-12]() | Request scheduling, waiting/running queues, and continuous batching integration |
| Cache Manager | `PagedCacheManager` | [omlx/scheduler.py:56-56]() | Block-based memory management with copy-on-write semantics |
| Admin Routes | `APIRouter` | [omlx/admin/routes.py:31-31]() | Management endpoints for stats, settings modification, and model downloading |

**Sources:** [omlx/server.py:60-65](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/engine/vlm.py:3-24](), [omlx/scheduler.py:3-12](), [omlx/admin/routes.py:31-31]()

---

## System Architecture

oMLX is structured into distinct architectural layers that bridge high-level API requests down to Metal-accelerated execution on Apple Silicon Unified Memory. The architecture integrates model distribution, serving endpoints, concurrent engine management, and tiered caching.

**Diagram: oMLX Component Hierarchy and Code Entities**

```mermaid
graph TB
    subgraph Distribution ["Distribution Layer"]
        Homebrew["Homebrew Formula (omlx.rb)"]
        MacApp["macOS Menu Bar App (PyObjC)"]
    end

    subgraph APILayer ["API Server Layer"]
        FastAPIApp["FastAPI app (omlx/server.py:60)"]
        AdminRouter["Admin Routes (omlx/admin/routes.py:31)"]
    end

    subgraph CoreEngine ["Inference & Scheduling Layer"]
        EnginePool["EnginePool (omlx/engine_pool.py:17)"]
        BatchedEngine["BatchedEngine (omlx/engine/batched.py:62)"]
        VLMEngine["VLMBatchedEngine (omlx/engine/vlm.py:3)"]
        Scheduler["Scheduler (omlx/scheduler.py:3)"]
    end

    subgraph StorageLayer ["Cache & Memory Layer"]
        PagedCache["PagedCacheManager (omlx/scheduler.py:56)"]
        PrefixCache["BlockAwarePrefixCache (omlx/scheduler.py:58)"]
    end

    Homebrew --> FastAPIApp
    MacApp --> FastAPIApp
    FastAPIApp --> EnginePool
    AdminRouter --> EnginePool
    EnginePool --> BatchedEngine
    EnginePool --> VLMEngine
    BatchedEngine --> Scheduler
    VLMEngine --> Scheduler
    Scheduler --> PagedCache
    Scheduler --> PrefixCache
```

**Sources:** [omlx/server.py:60-65](), [omlx/admin/routes.py:31-31](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/engine/vlm.py:3-24](), [omlx/scheduler.py:3-12]()

---

## Request Processing Pipeline

When an inference request arrives, it passes through authentication, model resolution via the engine pool, and entry into the continuous batching scheduler.

**Diagram: Request Lifecycle and Execution Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Server as "FastAPI (omlx/server.py)"
    participant Pool as "EnginePool (omlx/engine_pool.py)"
    participant Engine as "BatchedEngine (omlx/engine/batched.py)"
    participant Sched as "Scheduler (omlx/scheduler.py)"

    Client->>Server: "POST /v1/chat/completions"
    Server->>Pool: "get_engine(model_id)"
    
    alt "Model Not Loaded"
        Pool->>Pool: "_evict_for_model(model_id)"
        Pool->>Engine: "load_model()"
    end
    
    Pool-->>Server: "Return Active Engine"
    Server->>Engine: "generate(ChatCompletionRequest)"
    Engine->>Sched: "add_request(Request)"
    
    loop "Continuous Batching Loop"
        Sched->>Sched: "step() / BatchGenerator"
        Sched-->>Engine: "Yield RequestOutput"
        Engine-->>Server: "Stream Token Chunk"
        Server-->>Client: "SSE Event"
    end
```

**Sources:** [omlx/server.py:60-65](), [omlx/engine_pool.py:17-54](), [omlx/engine/batched.py:62-68](), [omlx/scheduler.py:3-12]()

---

## Engine Pool and Memory Management

The `EnginePool` [omlx/engine_pool.py:17-54]() coordinates model loading, memory limits, and LRU eviction across concurrent models. 

### Lifecycle and Eviction
- **Pre-load Validation**: Before loading a checkpoint, `EnginePool` checks available memory against device limits.
- **LRU Eviction**: Unpinned models that are least recently used are unloaded when memory headroom is exhausted [omlx/engine_pool.py:9-10]().
- **Model Pinning**: Critical models can be pinned to prevent eviction [omlx/engine_pool.py:10-10]().

**Sources:** [omlx/engine_pool.py:17-54]()

---

## Scheduler and Continuous Batching

The `Scheduler` [omlx/scheduler.py:3-12]() manages waiting and active execution queues to maximize token throughput.

### Key Responsibilities
- **Continuous Batching**: Dynamically merges new prefill prompts with ongoing decode iterations using underlying `BatchGenerator` mechanics [omlx/scheduler.py:11-11]().
- **Prefix Caching**: Integrates with `BlockAwarePrefixCache` [omlx/scheduler.py:58-58]() to reuse KV cache blocks across shared prompt prefixes.
- **Paged Cache Management**: Uses `PagedCacheManager` [omlx/scheduler.py:56-56]() for block-granular memory allocation.

**Sources:** [omlx/scheduler.py:3-12](), [omlx/scheduler.py:56-58]()

---

## Configuration Hierarchy

Configuration settings flow through a strict precedence hierarchy:

1. **Request-level Parameters**: Overrides passed directly in API payloads [omlx/api/openai_models.py:128-128]().
2. **Model-Specific Settings**: Stored per model via `ModelSettingsManager` [omlx/admin/routes.py:65-77]().
3. **Global Settings**: Loaded via `GlobalSettings` from environment variables or `settings.json` [omlx/settings.py:13-20]().
4. **System Defaults**: Hardcoded fallback parameters in `SchedulerConfig` [omlx/scheduler.py:116-134]() and `ServerSettings` [omlx/settings.py:44-61]().

**Sources:** [omlx/admin/routes.py:65-77](), [omlx/settings.py:13-61](), [omlx/scheduler.py:116-134]()

---

# Page: API Server

# API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-api.md](docs/admin-api.md)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/anthropic_models.py](omlx/api/anthropic_models.py)
- [omlx/api/anthropic_utils.py](omlx/api/anthropic_utils.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/api/utils.py](omlx/api/utils.py)
- [omlx/server.py](omlx/server.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_responses_tool_merge.py](tests/integration/test_responses_tool_merge.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_anthropic_adapter.py](tests/test_anthropic_adapter.py)
- [tests/test_anthropic_models.py](tests/test_anthropic_models.py)
- [tests/test_api_utils.py](tests/test_api_utils.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)

</details>



This page documents the FastAPI-based server defined in [omlx/server.py](), which exposes OpenAI and Anthropic compatible inference endpoints, the Responses API for Codex compatibility, and Model Context Protocol (MCP) integration. It covers the server-level infrastructure, lifecycle management, authentication, middleware, and request routing shared across all endpoints.

As a parent page, this document provides a high-level overview of the server architecture. For detailed request/response schemas, parameter specs, and implementation logic, refer to the child pages linked in each section below:
- [OpenAI-Compatible API](#4.1) — `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/rerank`, and `/v1/responses`
- [Anthropic Messages API](#4.2) — `/v1/messages` and streaming behavior
- [Tool Calling and Structured Output](#4.3) — Function calling parsers and JSON schema enforcement
- [MCP Integration](#4.4) — Model Context Protocol configuration, discovery, and execution

---

## Application Composition and Architecture

The core server is a FastAPI application initialized in [omlx/server.py:374-379](). It mounts the MCP router [omlx/server.py:392-392]() and Admin router [omlx/server.py:395-395](), while registering inference endpoints directly as decorated route handlers.

Diagram: Application Component Mapping
```mermaid
graph TD
  app["FastAPIInstance [omlx/server.py:374-379]"]
  lifespan["LifespanManager [omlx/server.py:296-371]"]
  mcpRouter["mcp_router [/v1/mcp/*] [omlx/server.py:392-392]"]
  adminRouter["admin_router [/admin/*] [omlx/server.py:395-395]"]
  inferenceRoutes["InferenceEndpoints [/v1/*, /health]"]
  corsMiddleware["CORSMiddleware [omlx/server.py:898-905]"]
  debugMiddleware["debug_request_logging [omlx/server.py:452-464]"]
  
  app --> lifespan
  app --> mcpRouter
  app --> adminRouter
  app --> inferenceRoutes
  app --> corsMiddleware
  app --> debugMiddleware
```
Sources: [omlx/server.py:296-396](), [omlx/server.py:452-464](), [omlx/server.py:898-905]()

---

## Server Lifecycle and State Management

Global server state is managed through the `ServerState` dataclass [omlx/server.py:220-244](), accessed globally via `get_server_state()` [omlx/server.py:248-250]() and `get_engine_pool()` [omlx/server.py:253-259](). The lifespan context manager [omlx/server.py:296-371]() orchestrates startup (preloading pinned models, initializing memory enforcers and MCP managers) and shutdown (persisting all-time metrics, stopping background tasks and engine pools).

Sources: [omlx/server.py:220-371]()

---

Abu-authentication and Middleware

When an `api_key` is configured [omlx/server.py:233-233](), all `/v1/*` endpoints enforce bearer token authentication using `verify_api_key` [omlx/server.py:277-293](), which employs constant-time comparison via `secrets.compare_digest`. CORS middleware is dynamically injected during server initialization [omlx/server.py:898-905](), and custom exception handlers [omlx/server.py:398-449]() ensure consistent JSON error responses.

Sources: [omlx/server.py:277-293](), [omlx/server.py:398-449](), [omlx/server.py:898-905]()

---

## Engine Resolution and Routing

Incoming inference requests are routed to specific engine instances through centralized resolution functions defined in [omlx/server.py:472-573](). These functions interact with the underlying `EnginePool` to lease models, validate engine types (`EngineType` [omlx/server.py:212-218]()), and map pool exceptions to standard HTTP error codes.

Diagram: Request Routing to Engines
```mermaid
flowchart TD
  incomingReq["IncomingAPIRequest"]
  getEngine["get_engine() [omlx/server.py:472-537]"]
  enginePool["EnginePool.get_engine()"]
  llmEngine["BaseEngine [omlx/engine/base.py]"]
  embedEngine["EmbeddingEngine [omlx/engine/embedding.py]"]
  rerankEngine["RerankerEngine [omlx/engine/reranker.py]"]
  httpErr["HTTPExceptionMapping (404/507/409/500)"]

  incomingReq --> getEngine
  getEngine --> enginePool
  enginePool -- success --> llmEngine & embedEngine & rerankEngine
  enginePool -- error --> httpErr
```
Sources: [omlx/server.py:212-218](), [omlx/server.py:472-573]()

---

## OpenAI-Compatible API

The server implements standard OpenAI endpoints including `/v1/chat/completions`, `/v1/completions`, `/v1/embeddings`, `/v1/rerank`, and `/v1/responses`. The Responses API maintains compatibility with Codex workflows and maintains state via `ResponseStore`.

For full request/response schemas, tokenization details, and response state management, see [OpenAI-Compatible API](#4.1).

Sources: [omlx/server.py:30-38]()

---

## Anthropic Messages API

Compatibility with the Claude API is exposed via `/v1/messages`. Anthropic request blocks, system prompts, tool uses, and streaming events are translated into internal oMLX representations.

For details on request normalization, context scaling, and streaming server-sent events (SSE), see [Anthropic Messages API](#4.2).

Sources: [omlx/server.py:32](), [omlx/api/anthropic_utils.py:1]()

---

## Tool Calling and Structured Output

oMLX supports tool and function calling across multiple model architectures (such as Qwen, Llama, MiniMax, and Gemma) using specialized parsers. It also enforces JSON schemas for structured output generation.

For information on tool parsing formats and schema validation, see [Tool Calling and Structured Output](#4.3).

Sources: [omlx/server.py:16-17](), [omlx/api/tool_calling.py:1]()

---

## MCP Integration

Model Context Protocol (MCP) support allows external tool servers to be integrated into inference sessions. Tools can be discovered via `/v1/mcp/tools`, inspected via `/v1/mcp/servers`, and executed via `/v1/mcp/execute`.

For server configuration, tool discovery, and execution mechanics, see [MCP Integration](#4.4).

Sources: [omlx/server.py:36-38](), [omlx/mcp/types.py:1]()

---

# Page: OpenAI-Compatible API

# OpenAI-Compatible API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/api/markitdown.py](omlx/api/markitdown.py)
- [omlx/api/openai_models.py](omlx/api/openai_models.py)
- [omlx/api/responses_models.py](omlx/api/responses_models.py)
- [omlx/api/responses_utils.py](omlx/api/responses_utils.py)
- [omlx/api/shared_models.py](omlx/api/shared_models.py)
- [tests/test_audio_api.py](tests/test_audio_api.py)
- [tests/test_embeddings_non_finite.py](tests/test_embeddings_non_finite.py)
- [tests/test_markitdown_integration.py](tests/test_markitdown_integration.py)
- [tests/test_openai_models.py](tests/test_openai_models.py)
- [tests/test_responses.py](tests/test_responses.py)
- [tests/test_shared_models.py](tests/test_shared_models.py)
- [tests/test_sse_keepalive.py](tests/test_sse_keepalive.py)

</details>



This page details the OpenAI-compatible HTTP API exposed by oMLX, covering request and response schemas, endpoint behavior, streaming server-sent events (SSE), error handling, and the OpenAI Responses API (`/v1/responses`) implemented for Codex and advanced agent CLI compatibility.

---

## Endpoint Summary & Engine Routing

The FastAPI server exposes standard OpenAI endpoints under the `/v1` prefix, routing client payloads through the `EnginePool` to specialized inference engines [omlx/server.py:29-39](), [omlx/engine_pool.py:182-203]().

Title: Endpoint Routing and Engine Dispatch
```mermaid
flowchart TD
    Client["Client Request"]
    ChatEP["POST /v1/chat/completions"]
    CompEP["POST /v1/completions"]
    EmbedEP["POST /v1/embeddings"]
    RerankEP["POST /v1/rerank"]
    RespEP["POST /v1/responses"]
    
    subgraph "Server_Logic [omlx/server.py]"
        getEngine["get_engine()"]
        getEmbedEngine["get_embedding_engine()"]
        getRerankEngine["get_reranker_engine()"]
    end
    
    subgraph "Engine_Pool [omlx/engine_pool.py]"
        EnginePool["EnginePool.get_engine()"]
    end

    subgraph "Inference_Engines"
        BatchedEngine["BatchedEngine [omlx/engine/batched.py]"]
        VLMBatchedEngine["VLMBatchedEngine [omlx/engine/vlm.py]"]
        EmbeddingEngine["EmbeddingEngine [omlx/engine/embedding.py]"]
        RerankerEngine["RerankerEngine [omlx/engine/reranker.py]"]
    end
    
    Client --> ChatEP
    Client --> CompEP
    Client --> EmbedEP
    Client --> RerankEP
    Client --> RespEP
    
    ChatEP --> getEngine
    CompEP --> getEngine
    RespEP --> getEngine
    EmbedEP --> getEmbedEngine
    RerankEP --> getRerankEngine
    
    getEngine --> EnginePool
    getEmbedEngine --> EnginePool
    getRerankEngine --> EnginePool
    
    EnginePool --> BatchedEngine
    EnginePool --> VLMBatchedEngine
    EnginePool --> EmbeddingEngine
    EnginePool --> RerankerEngine
```

| Endpoint | Method | Engine Type | Source File |
|---|---|---|---|
| `/v1/chat/completions` | `POST` | `BatchedEngine` / `VLMBatchedEngine` | [omlx/server.py:212-218]() |
| `/v1/completions` | `POST` | `BatchedEngine` | [omlx/server.py:240-250]() |
| `/v1/embeddings` | `POST` | `EmbeddingEngine` | [omlx/server.py:330-345]() |
| `/v1/rerank` | `POST` | `RerankerEngine` | [omlx/server.py:350-365]() |
| `/v1/responses` | `POST` | `BatchedEngine` / `VLMBatchedEngine` | [omlx/server.py:270-295]() |

Sources: [omlx/server.py:29-39](), [omlx/engine_pool.py:182-203]()

---

## `/v1/chat/completions` and `/v1/completions`

The `/v1/chat/completions` endpoint accepts a `ChatCompletionRequest` body and maps conversation turns into underlying model prompt formats [omlx/api/openai_models.py:293-333]().

### `ChatCompletionRequest` Schema

| Field | Type | Description |
|---|---|---|
| `model` | `str` | Model identifier string (required) |
| `messages` | `List[Message]` | Array of conversation messages |
| `temperature` | `float \| None` | Sampling temperature (default `1.0`) |
| `top_p` | `float \| None` | Nucleus sampling probability threshold |
| `max_tokens` | `int \| None` | Maximum number of tokens to generate |
| `stream` | `bool` | Enable Server-Sent Events (SSE) stream response |
| `tools` | `List[dict] \| None` | Tool definitions for function calling |
| `response_format` | `ResponseFormat \| None` | Structured output enforcement schema |

Sources: [omlx/api/openai_models.py:293-333]()

### Message and Content Part Schemas

Messages support text strings, multi-modal content lists, and tool invocations [omlx/api/openai_models.py:81-104]().

Title: Message Structure and Content Processing
```mermaid
classDiagram
    class Message {
        +str role
        +Union[str, List[ContentPart], List[dict]] content
        +str reasoning_content
        +List[dict] tool_calls
        +str tool_call_id
        +bool partial
    }
    class ContentPart {
        +str type
        +str text
        +ImageURL image_url
        +InputAudio input_audio
        +FileContent file
    }
    class ImageURL {
        +str url
        +str detail
    }
    class FileContent {
        +str filename
        +str mime_type
        +str file_data
    }
    
    Message --> ContentPart : "contains"
    ContentPart --> ImageURL : "image_url"
    ContentPart --> FileContent : "file"
```

Sources: [omlx/api/openai_models.py:58-104](), [omlx/api/openai_models.py:293-333]()

---

## `/v1/embeddings` and `/v1/rerank`

### `/v1/embeddings`
The embeddings endpoint validates input text arrays and queries the `EmbeddingEngine` [omlx/server.py:330-345](). It checks vector outputs for non-finite values (NaN, Inf) and raises a 500 server error with item indices if bad values are detected [tests/test_embeddings_non_finite.py:18-28]().

### `/v1/rerank`
The rerank endpoint takes a `query` string and a list of `documents`, returning scored relevance indices via the `RerankerEngine` [omlx/server.py:350-365]().

Sources: [omlx/server.py:330-365](), [tests/test_embeddings_non_finite.py:18-28]()

---

## `/v1/responses` — OpenAI Responses API

The Responses API (`/v1/responses`) provides an interface optimized for agentic runtimes and Codex CLI tools [omlx/api/responses_models.py:94-131](). It tracks state via `previous_response_id` and processes structured input items [omlx/api/responses_utils.py:176-193]().

Title: Responses API Conversion Pipeline
```mermaid
flowchart LR
    Req["POST /v1/responses [omlx/api/responses_models.py]"] --> Parse["ResponsesRequest"]
    Parse --> InputList["InputItem List"]
    Parse --> PrevID["previous_response_id"]
    
    subgraph "omlx/api/responses_utils.py"
        StoreLookup["ResponseStore.get()"] --> Conv["convert_responses_input_to_messages()"]
        InputList --> Conv
        Conv --> Consolidate["_consolidate_system_messages()"]
    end
    
    Consolidate --> Engine["Internal Batched Engine"]
```

### `ResponsesRequest` Schema

| Field | Type | Description |
|---|---|---|
| `model` | `str` | Model identifier |
| `input` | `str \| List[InputItem]` | Input prompt or structured event items |
| `instructions` | `str \| None` | System prompt instructions |
| `previous_response_id` | `str \| None` | Chain identifier for conversation history |
| `store` | `bool \| None` | Persist response state in `ResponseStore` |
| `tools` | `List[ResponsesTool] \| None` | Available tool specifications |

Sources: [omlx/api/responses_models.py:94-131](), [omlx/api/responses_utils.py:176-193]()

---

## Streaming and Keep-Alive Middleware

Streaming responses utilize server-sent events wrapped by keep-alive handlers [tests/test_sse_keepalive.py:18-24](). If an inner generator encounters an exception during token generation, the keep-alive wrapper yields an SSE error event and terminates cleanly [tests/test_sse_keepalive.py:54-77]().

Sources: [tests/test_sse_keepalive.py:18-77](), [omlx/server.py:180-210]()

---

# Page: Anthropic Messages API

# Anthropic Messages API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/api/anthropic_models.py](omlx/api/anthropic_models.py)
- [omlx/api/anthropic_utils.py](omlx/api/anthropic_utils.py)
- [omlx/api/utils.py](omlx/api/utils.py)
- [tests/integration/test_responses_tool_merge.py](tests/integration/test_responses_tool_merge.py)
- [tests/test_anthropic_adapter.py](tests/test_anthropic_adapter.py)
- [tests/test_anthropic_models.py](tests/test_anthropic_models.py)
- [tests/test_api_utils.py](tests/test_api_utils.py)

</details>



This page documents the Anthropic-compatible API layer in oMLX: the `POST /v1/messages` and `POST /v1/messages/count_tokens` endpoints, all Pydantic models involved, the streaming event protocol, and the conversion utilities that bridge Anthropic format to oMLX's internal message format.

For the OpenAI-compatible `/v1/chat/completions` endpoint, see [OpenAI-Compatible API](). For how messages are normalized and tool calls parsed inside the engine layer, see [Tool Calling and Structured Output]().

---

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/v1/messages` | Generate a response in Anthropic Messages API format |
| `POST` | `/v1/messages/count_tokens` | Count prompt tokens without generating a response |

Both endpoints are defined in `omlx/server.py` and require API key authentication via the `security` bearer dependency when a key is configured [omlx/server.py:204-204](), [omlx/server.py:32-32](), [omlx/server.py:65-71]().

Sources: [omlx/server.py:204-204](), [omlx/server.py:32-32](), [omlx/server.py:65-71]()

---

## Request Flow

**Diagram: POST /v1/messages Request Flow**

```mermaid
flowchart TD
    A["POST /v1/messages"] --> B["security (HTTPBearer)"]
    B --> C["MessagesRequest\n(omlx/api/anthropic_models.py)"]
    C --> D{"is Harmony\nmodel?"}
    D -- "yes" --> E["convert_anthropic_to_internal_harmony()\n(omlx/api/anthropic_utils.py)"]
    D -- "no" --> F["convert_anthropic_to_internal()\n(omlx/api/anthropic_utils.py)"]
    E --> G["convert_anthropic_tools_to_internal()\n(omlx/api/anthropic_utils.py)"]
    F --> G
    G --> H["EnginePool.get_engine()\n(omlx/engine/pool.py)"]
    H --> I["engine.chat() or\nengine.stream_chat()\n(omlx/engine/base.py)"]
    I --> J{"stream?"}
    J -- "no" --> K["convert_internal_to_anthropic_response()\n(omlx/api/anthropic_utils.py)"]
    J -- "yes" --> L["SSE event generators\n(omlx/api/anthropic_utils.py)"]
    K --> M["MessagesResponse JSON\n(omlx/api/anthropic_models.py)"]
    L --> N["StreamingResponse\n(text/event-stream)"]
```

Sources: [omlx/server.py:65-88](), [omlx/api/anthropic_utils.py:186-213](), [omlx/api/anthropic_utils.py:72-83](), [omlx/server.py:178-182]()

---

## Request Models

All Pydantic models live in `omlx/api/anthropic_models.py`.

### `MessagesRequest`

[omlx/api/anthropic_models.py:185-203]()

| Field | Type | Default | Notes |
|-------|------|---------|-------|
| `model` | `str` | required | Model ID to use |
| `max_tokens` | `int` | required | Maximum tokens to generate |
| `messages` | `list[AnthropicMessage]` | required | Conversation history |
| `system` | `str \| list[SystemContent] \| None` | `None` | System prompt (separate from messages) |
| `stop_sequences` | `list[str] \| None` | `None` | Stop strings |
| `stream` | `bool` | `False` | Enable SSE streaming |
| `temperature` | `float \| None` | `None` | Sampling temperature |
| `top_p` | `float \| None` | `None` | Nucleus sampling |
| `top_k` | `int \| None` | `None` | Top-k sampling |
| `metadata` | `dict \| None` | `None` | Caller metadata (ignored by engine) |
| `tools` | `list[AnthropicTool] \| None` | `None` | Available tools |
| `tool_choice` | `ToolChoice \| dict \| None` | `None` | Tool selection policy |
| `thinking` | `ThinkingConfig \| None` | `None` | Reasoning/thinking configuration |
| `chat_template_kwargs` | `dict \| None` | `None` | oMLX extension: extra template args |

### `AnthropicMessage`

[omlx/api/anthropic_models.py:154-159]()

```python
role: Literal["user", "assistant", "system"]
content: str | list[ContentBlock]
```

Note: While Anthropic typically uses `system` as a top-level field, oMLX supports `role: "system"` inside the `messages` list for compatibility with specific clients, lifting these into the canonical system position during internal conversion [omlx/api/anthropic_utils.py:186-213]().

Sources: [omlx/api/anthropic_models.py:154-159](), [omlx/api/anthropic_utils.py:186-213]()

---

## Content Block Types

**Diagram: ContentBlock Union Type Hierarchy**

```mermaid
classDiagram
    class ContentBlock {
        <<union type>>
    }
    class ContentBlockText {
        +type: Literal["text"]
        +text: str
    }
    class ContentBlockImage {
        +type: Literal["image"]
        +source: dict
    }
    class ContentBlockToolUse {
        +type: Literal["tool_use"]
        +id: str
        +name: str
        +input: dict
    }
    class ContentBlockToolResult {
        +type: Literal["tool_result"]
        +tool_use_id: str
        +content: str|list|dict|Any
        +is_error: bool|None
    }
    class ContentBlockThinking {
        +type: Literal["thinking"]
        +thinking: str
        +signature: str|None
    }
    class ContentBlockDocument {
        +type: Literal["document"]
        +source: dict
        +title: str|None
    }
    class ContentBlockInputAudio {
        +type: Literal["input_audio"]
        +input_audio: dict
    }
    ContentBlock <|-- ContentBlockText
    ContentBlock <|-- ContentBlockImage
    ContentBlock <|-- ContentBlockToolUse
    ContentBlock <|-- ContentBlockToolResult
    ContentBlock <|-- ContentBlockThinking
    ContentBlock <|-- ContentBlockDocument
    ContentBlock <|-- ContentBlockInputAudio
```

Sources: [omlx/api/anthropic_models.py:22-85]()

| Block Type | Appears in Role | How Handled |
|-----------|----------------|-------------|
| `text` | user, assistant | Extracted as plain text or part of content array [omlx/api/utils.py:148-170]() |
| `image` | user | Converted to OpenAI `image_url` format for VLM processing [omlx/api/anthropic_utils.py:100-125]() |
| `tool_use` | assistant | Model requesting a tool call; converted to internal `ToolCall` [omlx/api/anthropic_models.py:37-44]() |
| `tool_result` | user | User returning tool output; converted to internal tool messages [omlx/api/anthropic_models.py:46-53]() |
| `thinking` | assistant | Reasoning content for models like Claude or DeepSeek [omlx/api/anthropic_models.py:56-62]() |
| `document` | user | Decoded from base64 (plain text) or placeholder (PDF) [omlx/api/anthropic_utils.py:64-88]() |
| `input_audio` | user | Passed through for engine-side VLM processing [omlx/api/anthropic_utils.py:127-139]() |

Sources: [omlx/api/utils.py:148-170](), [omlx/api/anthropic_utils.py:100-125](), [omlx/api/anthropic_models.py:37-44](), [omlx/api/anthropic_models.py:46-53](), [omlx/api/anthropic_models.py:56-62](), [omlx/api/anthropic_utils.py:64-88](), [omlx/api/anthropic_utils.py:127-139]()

---

## Response Models

### `MessagesResponse`

[omlx/api/anthropic_models.py:230-245]()

| Field | Type | Notes |
|-------|------|-------|
| `id` | `str` | Auto-generated with `msg_` prefix [omlx/api/shared_models.py:21-21]() |
| `type` | `"message"` | Fixed literal |
| `role` | `"assistant"` | Fixed literal |
| `model` | `str` | Echoes the request model |
| `content` | `list` | Ordered content blocks (Thinking -> Text -> ToolUse) |
| `stop_reason` | `str \| None` | Maps from internal `finish_reason` [omlx/api/anthropic_utils.py:86-88]() |
| `usage` | `AnthropicUsage` | Token counts including cache metadata [omlx/api/anthropic_models.py:215-225]() |

Sources: [omlx/api/anthropic_models.py:230-245](), [omlx/api/shared_models.py:21-21](), [omlx/api/anthropic_utils.py:86-88](), [omlx/api/anthropic_models.py:215-225]()

---

## Streaming

When `stream: true`, the response is `text/event-stream`. oMLX implements the full Anthropic event lifecycle.

**Diagram: Streaming Event Sequence**

```mermaid
sequenceDiagram
    participant C as "Client"
    participant S as "server.py"
    participant U as "anthropic_utils.py"
    participant E as "Engine"
    C->>S: "POST /v1/messages (stream=true)"
    S->>U: "create_message_start_event()"
    U-->>C: "event: message_start"
    S->>U: "create_content_block_start_event(index=0, 'thinking')"
    U-->>C: "event: content_block_start (thinking)"
    loop "thinking tokens"
        E-->>S: "thinking chunk"
        S->>U: "create_text_delta_event()"
        U-->>C: "event: content_block_delta"
    end
    S->>U: "create_content_block_stop_event(0)"
    U-->>C: "event: content_block_stop"
    S->>U: "create_content_block_start_event(index=1, 'text')"
    U-->>C: "event: content_block_start (text)"
    loop "text tokens"
        E-->>S: "text chunk"
        S->>U: "create_text_delta_event()"
        U-->>C: "event: content_block_delta"
    end
    S->>U: "create_content_block_stop_event(1)"
    U-->>C: "event: content_block_stop"
    S->>U: "create_message_delta_event()"
    U-->>C: "event: message_delta"
    S->>U: "create_message_stop_event()"
    U-->>C: "event: message_stop"
```

Sources: [omlx/api/anthropic_utils.py:28-40](), [omlx/server.py:65-88]()

### Streaming Event Types

The event protocol utilizes specific utility functions for each event type to ensure strict compatibility with Anthropic SDKs.

| Event Type | Purpose | Source |
|-----------|-------------|---------|
| `message_start` | Initial message metadata and input tokens | [omlx/api/anthropic_utils.py:33-33]() |
| `content_block_start` | Starts a new text, thinking, or tool block | [omlx/api/anthropic_utils.py:28-28]() |
| `content_block_delta` | Incremental updates (text, thinking, or JSON) | [omlx/api/anthropic_utils.py:31-36]() |
| `content_block_stop` | Finishes the current block | [omlx/api/anthropic_utils.py:29-29]() |
| `message_delta` | Final stop reason and output usage | [omlx/api/anthropic_utils.py:32-32]() |
| `message_stop` | End of stream | [omlx/api/anthropic_utils.py:34-34]() |

Sources: [omlx/api/anthropic_utils.py:28-36]()

---

## Conversion Utilities

Conversion logic is centralized in `omlx/api/anthropic_utils.py`.

**Diagram: Data Space Mapping**

```mermaid
flowchart LR
    subgraph "Anthropic_Space"
        AR["MessagesRequest\n(omlx/api/anthropic_models.py)"]
        AB["ContentBlockImage\n(omlx/api/anthropic_models.py)"]
        AT["AnthropicTool\n(omlx/api/anthropic_models.py)"]
        AD["ContentBlockDocument\n(omlx/api/anthropic_models.py)"]
    end
    subgraph "Internal_Engine_Space"
        IM["Internal_Messages\n(list[dict])"]
        IT["Internal_Tools\n(list[dict])"]
    end
    AR -- "convert_anthropic_to_internal()" --> IM
    AB -- "_append_anthropic_image_part()" --> IM
    AT -- "convert_anthropic_tools_to_internal()" --> IT
    AD -- "_decode_document_block()" --> IM
```

Sources: [omlx/api/anthropic_utils.py:186-213](), [omlx/api/anthropic_utils.py:100-125](), [omlx/api/anthropic_utils.py:64-88]()

### Native Tool Calling
For models supporting native tool calling, `convert_anthropic_to_internal` handles the conversion of Anthropic tool definitions and calls into the internal format expected by the `EnginePool`. oMLX supports user-defined tools via `input_schema` and handles Anthropic server-side tool types for compatibility [omlx/api/anthropic_models.py:166-196](), [omlx/api/anthropic_utils.py:186-213]().

Sources: [omlx/api/anthropic_models.py:166-196](), [omlx/api/anthropic_utils.py:186-213]()

### Image Processing
Anthropic base64 images are converted to OpenAI-compatible `image_url` data URIs for the `VLMBatchedEngine` via `_append_anthropic_image_part` [omlx/api/anthropic_utils.py:100-125]().

Sources: [omlx/api/anthropic_utils.py:100-125]()

### Cache Control
The `request_has_cache_control` function checks if any system, tool, or message block carries the `cache_control` attribute. Anthropic's input usage fields (input, cache_creation, cache_read) are reported only when the client explicitly marks a region with `cache_control` [omlx/api/anthropic_utils.py:32-61]().

Sources: [omlx/api/anthropic_utils.py:32-61]()

---

## Token Counting

The `/v1/messages/count_tokens` endpoint calculates input token usage without performing inference.

- **Request**: `TokenCountRequest` [omlx/api/anthropic_models.py:210-218]()
- **Response**: `TokenCountResponse` [omlx/api/anthropic_models.py:221-225]()

Implementation logic converts the Anthropic request to internal format and utilizes the model engine's `count_chat_tokens` method to determine the precise token count [omlx/server.py:65-71]().

Sources: [omlx/api/anthropic_models.py:210-225](), [omlx/server.py:65-71]()

---

# Page: Tool Calling and Structured Output

# Tool Calling and Structured Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-api.md](docs/admin-api.md)
- [omlx/adapter/gemma4.py](omlx/adapter/gemma4.py)
- [omlx/adapter/harmony.py](omlx/adapter/harmony.py)
- [omlx/adapter/output_parser.py](omlx/adapter/output_parser.py)
- [omlx/api/adapters/base.py](omlx/api/adapters/base.py)
- [omlx/api/adapters/openai.py](omlx/api/adapters/openai.py)
- [omlx/api/grammar.py](omlx/api/grammar.py)
- [omlx/api/thinking.py](omlx/api/thinking.py)
- [omlx/api/tool_calling.py](omlx/api/tool_calling.py)
- [omlx/server.py](omlx/server.py)
- [omlx/utils/tokenizer.py](omlx/utils/tokenizer.py)
- [tests/integration/test_e2e_streaming.py](tests/integration/test_e2e_streaming.py)
- [tests/integration/test_server_endpoints.py](tests/integration/test_server_endpoints.py)
- [tests/test_chat_stream_thinking_static.py](tests/test_chat_stream_thinking_static.py)
- [tests/test_gemma4_messages.py](tests/test_gemma4_messages.py)
- [tests/test_grammar.py](tests/test_grammar.py)
- [tests/test_harmony.py](tests/test_harmony.py)
- [tests/test_harmony_parser.py](tests/test_harmony_parser.py)
- [tests/test_output_parser.py](tests/test_output_parser.py)
- [tests/test_scheduler_logits_processors.py](tests/test_scheduler_logits_processors.py)
- [tests/test_thinking.py](tests/test_thinking.py)
- [tests/test_tool_calling.py](tests/test_tool_calling.py)
- [tests/test_utils_tokenizer.py](tests/test_utils_tokenizer.py)

</details>



This page documents oMLX's tool calling and structured output capabilities. Tool calling allows models to request external function execution by generating structured tool call objects in their output. Structured output enforces JSON schema validation on model responses. Both features are implemented in the API layer and work across OpenAI and Anthropic API endpoints.

For information about the API endpoints that expose these features, see [4.1 OpenAI-Compatible API]() and [4.2 Anthropic Messages API]().

## Overview

oMLX supports two main capabilities:

1.  **Tool Calling**: Parsing and validating function calls from model output across multiple formats (XML, JSON, bracket notation) using modular parser registries.
2.  **Structured Output**: Extracting and validating JSON responses against JSON Schema specifications, enforced via grammar-constrained decoding (`xgrammar`) and robust fallback extraction.

Both features operate on model-generated text and integrate with the chat template system. Tool calling requires models whose chat templates support the `tools` parameter. Structured output works with any model by adding system prompts that encourage JSON formatting or by applying grammar-constrained bitmasks via `omlx.api.grammar.GrammarConstraintProcessor`.

Sources: [omlx/api/tool_calling.py:1-17](), [omlx/api/grammar.py:1-40]()

## Tool Calling Architecture

### Component Overview

The following diagram bridges the natural language space (user tool definitions and model text outputs) to code entity space within oMLX.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserTools["UserToolDefinitions<br/>OpenAI/Anthropic tool dicts"]
        ModelText["ModelTextOutput<br/>Raw generated tokens/text"]
    end

    subgraph "CodeEntitySpace_API_Layer"
        ChatReq["ChatCompletionRequest<br/>omlx.api.openai_models.ChatCompletionRequest"]
        ConvertTools["convert_tools_for_template()<br/>omlx.api.tool_calling.convert_tools_for_template"]
        ApplyTemplate["tokenizer.apply_chat_template()<br/>Injected into prompt"]
    end
    
    subgraph "CodeEntitySpace_Execution_Layer"
        ModelGen["BaseEngine.generate()<br/>Produces text with markup"]
        StreamFilter["ToolCallStreamFilter<br/>omlx.api.tool_calling.ToolCallStreamFilter"]
    end
    
    subgraph "CodeEntitySpace_Parsing_Layer"
        ParseToolCalls["parse_tool_calls()<br/>omlx.api.tool_calling"]
        NativeParser["TokenizerWrapper.tool_parser<br/>mlx-lm modular parser"]
        XMLParser["_parse_xml_tool_calls()<br/>omlx.api.tool_calling"]
        NSParser["_parse_namespaced_tool_calls()<br/>omlx.api.tool_calling"]
        BracketParser["_parse_bracket_tool_calls()<br/>omlx.api.tool_calling"]
    end
    
    subgraph "CodeEntitySpace_Output_Layer"
        ToolCallResp["ToolCall<br/>omlx.api.openai_models.ToolCall"]
        FunctionCall["FunctionCall<br/>omlx.api.openai_models.FunctionCall"]
    end
    
    UserTools --> ChatReq
    ChatReq --> ConvertTools
    ConvertTools --> ApplyTemplate
    ApplyTemplate --> ModelGen
    
    ModelText --> ModelGen
    ModelGen --> StreamFilter
    StreamFilter --> ParseToolCalls
    
    ParseToolCalls --> NativeParser
    ParseToolCalls --> XMLParser
    ParseToolCalls --> NSParser
    ParseToolCalls --> BracketParser
    
    NativeParser --> ToolCallResp
    XMLParser --> ToolCallResp
    NSParser --> ToolCallResp
    BracketParser --> ToolCallResp
    
    ToolCallResp --> FunctionCall
```

**Tool Calling Data Flow**

The tool calling pipeline converts OpenAI-format tools into template-compatible format via `omlx.api.tool_calling.convert_tools_for_template()`, injects them into the prompt, generates model output, parses tool calls from the output using format-specific parsers, and serializes arguments using `omlx.api.tool_calling._serialize_tool_call_arguments()`.

Sources: [omlx/api/tool_calling.py:99-147](), [omlx/api/tool_calling.py:697-748](), [omlx/api/openai_models.py:25-31](), [omlx/server.py:65-71]()

### Tool Definition Conversion

The `convert_tools_for_template()` function transforms OpenAI-style tool definitions into the format expected by `tokenizer.apply_chat_template()`. It uses `_copy_schema_with_template_defaults()` to sanitize nested schema descriptions for strict chat templates.

| Source Field                     | Target Field             | Notes                      |
| -------------------------------- | ------------------------ | -------------------------- |
| `tools[].type`                   | `type`                   | Always `"function"`        |
| `tools[].function.name`          | `function.name`          | Function identifier        |
| `tools[].function.description`   | `function.description`   | Human-readable description |
| `tools[].function.parameters`    | `function.parameters`    | JSON Schema object         |

Sources: [omlx/api/tool_calling.py:47-97](), [omlx/api/tool_calling.py:697-748]()

## Supported Tool Call Formats

oMLX supports several distinct tool call formats through a multi-stage parsing pipeline, leveraging `mlx-lm`'s modular tool parser system and custom fallback extractors.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawOutput["RawModelTextOutput<br/>Generated text containing tool markup"]
    end

    subgraph "CodeEntitySpace_Format_Detection"
        Native["1. Native mlx-lm Parser<br/>tokenizer.tool_parser"]
        XML["2. Generic XML Parser<br/>omlx.api.tool_calling._parse_xml_tool_calls"]
        Namespace["3. Namespaced XML Parser<br/>omlx.api.tool_calling._parse_namespaced_tool_calls"]
        Bracket["4. Bracket Parser<br/>omlx.api.tool_calling._parse_bracket_tool_calls"]
    end
    
    subgraph "CodeEntitySpace_Native_Parser_Types"
        JSON["JSON Tools<br/>json_tools module"]
        MiniMax["MiniMax M2<br/>minimax_m2 module"]
        Gemma["Function Gemma<br/>function_gemma module"]
        GLM["GLM-4.7<br/>glm47 module"]
        Qwen3["Qwen3 Coder<br/>qwen3_coder module"]
    end
    
    RawOutput --> Native
    Native -.Fallback.-> XML
    XML -.Fallback.-> Namespace
    Namespace -.Fallback.-> Bracket
    
    Native --> JSON
    Native --> MiniMax
    Native --> Gemma
    Native --> GLM
    Native --> Qwen3
```

**Format Detection Cascade**

The parser attempts native `mlx-lm` parsing first (supporting formats like `minimax_m2`, `function_gemma`, `glm47`, and `qwen3_coder`), then falls back through generic XML, namespaced XML, and bracket formats until a match is found. Argument serialization is guarded by `_serialize_tool_call_arguments()` to prevent passing non-JSON values to downstream chat templates.

Sources: [omlx/api/tool_calling.py:5-12](), [omlx/api/tool_calling.py:99-147](), [omlx/api/tool_calling.py:239-324]()

### Format Examples

#### Generic XML Format

```xml
<tool_call>{"name": "get_weather", "arguments": {"location": "Tokyo"}}</tool_call>
```

Parsed by `_parse_xml_tool_calls()` which also handles:
*   GLM format: `func_name<arg_key>k</arg_key><arg_value>v</arg_value>` [omlx/api/tool_calling.py:137-154]()
*   Qwen/Llama format: `<function=name><parameter=key>value</parameter></function>` [omlx/api/tool_calling.py:110-134]()

Sources: [omlx/api/tool_calling.py:72-170]()

#### Namespaced XML Format

```xml
<minimax:tool_call>
  <invoke name="get_weather">
    <parameter name="location">Tokyo</parameter>
  </invoke>
</minimax:tool_call>
```

Parsed by `_parse_namespaced_tool_calls()` which handles the `<invoke>` and `<parameter>` structure used by MiniMax and similar models.

Sources: [omlx/api/tool_calling.py:173-192]()

#### Bracket Format

```
[Calling tool: get_weather({"location": "Tokyo"})]
[Tool call: configure]
```

Parsed by `_parse_bracket_tool_calls()` which handles both with-arguments and no-arguments forms.

Sources: [omlx/api/tool_calling.py:195-236]()

## Reasoning and Thinking Extraction

Many modern models (DeepSeek R1, Qwen 3.5, MiniMax) wrap internal reasoning in `<think>` tags. oMLX separates this reasoning content from the final answer or tool calls.

*   **Extraction**: `extract_thinking()` separates reasoning text from content in complete responses. It handles various tag variants like `<mm:think>` (MiniMax) and `<think:opensource>` (HY3). [omlx/api/thinking.py:156-185]()
*   **Streaming**: `ThinkingParser` provides a stateful parser for streaming tokens, emitting content as soon as reasoning blocks close. [omlx/api/thinking.py:5-10]()
*   **Integration**: `extract_tool_calls_with_thinking()` coordinates tool parsing with thinking extraction, ensuring tool calls found inside reasoning blocks are either suppressed or surfaced correctly based on model behavior. [omlx/api/tool_calling.py:327-377]()

Sources: [omlx/api/thinking.py:1-185](), [omlx/api/tool_calling.py:327-377]()

## Structured Output and Grammar Constraints

oMLX uses `xgrammar` via `omlx.api.grammar.GrammarConstraintProcessor` to enforce structured output through grammar-constrained decoding. This ensures that the model only generates tokens that adhere to a specific JSON schema or regex.

### Grammar Processing Pipeline

```mermaid
graph TB
    subgraph "Request Setup"
        SO["StructuredOutputOptions<br/>omlx.api.openai_models.StructuredOutputOptions"]
        BFE["_build_format_element()<br/>omlx.server._build_format_element"]
    end

    subgraph "Compilation"
        GCC["create_grammar_compiler()<br/>omlx.api.grammar.create_grammar_compiler"]
        CGR["_compile_grammar_for_request()<br/>omlx.server._compile_grammar_for_request"]
    end

    subgraph "Inference Execution"
        GCP["GrammarConstraintProcessor<br/>omlx.api.grammar.GrammarConstraintProcessor"]
        Logits["Model Logits"]
        Mask["xgrammar Bitmask"]
        Apply["apply_token_bitmask_mlx"]
    end

    SO --> BFE
    BFE --> CGR
    GCC --> CGR
    CGR --> GCP
    Logits --> GCP
    GCP --> Mask
    Mask --> Apply
    Apply --> FinalLogits["Constrained Logits"]
```

**Grammar-Constrained Decoding Flow**

The server compiles a user-provided schema into a grammar via `omlx.api.grammar`. During inference, the `GrammarConstraintProcessor` uses this grammar to generate a bitmask applied to the model's logits. oMLX handles vocab sizing correctly (especially for composite VLM configs via `omlx.utils.tokenizer.resolve_vocab_size`) to align the bitmask with token logits.

Sources: [omlx/api/grammar.py:1-40](), [omlx/utils/tokenizer.py:83-120](), [tests/test_grammar.py:1-40]()

### Phase-Aware Grammars (Thinking Models)

For reasoning models, the grammar is compiled as a sequence supporting thinking tags followed by strict JSON schema constraint. This allows the model to "think" freely before being forced into a structured format. The `_patch_output_format` utility handles injecting the user's grammar into structural tags.

Sources: [omlx/api/grammar.py:8-15](), [tests/test_grammar.py:148-183]()

## Extraction and Validation Utilities

For models not using grammar constraints, oMLX provides fallback utilities:

*   **JSON Extraction**: `extract_json_from_text()` identifies JSON objects or arrays within text, including those inside markdown code blocks. [tests/test_tool_calling.py:179-238]()
*   **JSON Schema Validation**: `validate_json_schema()` uses the `jsonschema` library (`Draft202012Validator`) to verify extracted data against a provided schema. [omlx/api/tool_calling.py:29-30]()
*   **Argument Serialization**: `_serialize_tool_call_arguments()` ensures that tool call arguments are always returned as a valid JSON-object string, coercing malformed parsers while raising on deep-nest stack overflows to prevent silent data loss. [omlx/api/tool_calling.py:99-147]()

Sources: [omlx/api/tool_calling.py:29-147](), [tests/test_tool_calling.py:59-178]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/mcp/client.py](omlx/mcp/client.py)
- [omlx/mcp/types.py](omlx/mcp/types.py)
- [omlx/models/base_model.py](omlx/models/base_model.py)
- [omlx/models/xlm_roberta.py](omlx/models/xlm_roberta.py)
- [tests/test_mbpp_extract_code.py](tests/test_mbpp_extract_code.py)
- [tests/test_mcp_client.py](tests/test_mcp_client.py)
- [tests/test_mcp_config.py](tests/test_mcp_config.py)
- [tests/test_mcp_routes.py](tests/test_mcp_routes.py)
- [tests/test_mcp_types.py](tests/test_mcp_types.py)
- [tests/test_models_base.py](tests/test_models_base.py)
- [tests/test_optimizations.py](tests/test_optimizations.py)

</details>



The Model Context Protocol (MCP) integration in oMLX allows the inference server to connect to external tool providers. This enables LLMs to perform actions such as searching the web, interacting with local filesystems, or querying databases by executing tools hosted on MCP servers.

Sources: [omlx/mcp/client.py:41-63](), [omlx/mcp/types.py:12-18]()

---

## Overview

oMLX implements an MCP client that manages connections to multiple MCP servers simultaneously. These servers can be local processes (via `stdio` transport), remote services (via `sse` transport), or `streamable-http` endpoints. The integration handles tool discovery, schema conversion to OpenAI format, and secure execution.

### Key Components

*   **`MCPClient`**: Manages a single connection to an MCP server, handling the underlying transport (`stdio`, `sse`, or `streamable-http`) and session initialization [omlx/mcp/client.py:41-63]().
*   **`MCPServerConfig`**: Data class defining the connection parameters, environment variables, working directory (`cwd`), and transport type for a specific server [omlx/mcp/types.py:28-54]().
*   **`MCPTool`**: Represents a normalized tool discovered from a server, capable of converting its schema to OpenAI-compatible function definitions via `to_openai_format()` [omlx/mcp/types.py:95-118]().
*   **`MCPConfig`**: Root configuration object that aggregates multiple `MCPServerConfig` entries and global MCP limits [omlx/mcp/types.py:72-91]().

Sources: [omlx/mcp/client.py:41-63](), [omlx/mcp/types.py:28-54](), [omlx/mcp/types.py:72-91](), [omlx/mcp/types.py:95-118]()

---

## Configuration and Discovery

MCP integration is governed by global settings and specific server configurations.

### Configuration Discovery
The MCP configuration loader attempts to find a configuration file in the following priority:
1.  Explicit path provided via the `--mcp-config` CLI argument.
2.  `OMLX_MCP_CONFIG` environment variable.
3.  Local files: `./mcp.json` or user config `~/.config/omlx/mcp.json`.

The configuration parser supports both the native oMLX `servers` key and the Claude Desktop `mcpServers` format for drop-in compatibility [tests/test_mcp_config.py:152-161]().

### Supported Transports
oMLX supports three transport mechanisms defined in `MCPTransport` [omlx/mcp/types.py:12-16]():
*   **`stdio`**: Launches a local process and communicates via standard input/output using `StdioServerParameters`, supporting optional `cwd` parameters [omlx/mcp/client.py:145-173](), [omlx/mcp/types.py:49-53]().
*   **`sse`**: Connects to a remote server using Server-Sent Events [omlx/mcp/client.py:174-195]().
*   **`streamable-http`**: Connects via a streamable HTTP interface using `httpx.AsyncClient` [omlx/mcp/client.py:196-208]().

Sources: [omlx/mcp/types.py:12-16](), [omlx/mcp/types.py:49-53](), [omlx/mcp/client.py:145-208](), [tests/test_mcp_config.py:152-161]()

---

## Tool Discovery and Execution

The server exposes programmatic access to tools via HTTP endpoints backed by the MCP client manager.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/v1/mcp/tools` | `GET` | Lists all available tools in OpenAI format [tests/test_mcp_routes.py:78-122](). |
| `/v1/mcp/servers` | `GET` | Returns the status and connection state of configured servers [tests/test_mcp_routes.py:124-165](). |
| `/v1/mcp/execute` | `POST` | Executes a specific tool via `execute_tool` on the manager [tests/test_mcp_routes.py:167-196](). |

### Data Flow: Discovery to Execution

The following diagram illustrates how the `MCPClient` interacts with the underlying MCP SDK and external servers during lifecycle management and tool invocation.

Title: "MCP Tool Interaction Flow"
```mermaid
sequenceDiagram
    participant Manager as "InferenceServer"
    participant MClient as "MCPClient"
    participant Session as "ClientSession"
    participant Srv as "ExternalMCPServer"

    Note over Manager, Srv: "Connection & Discovery"
    Manager->>MClient: "connect()"
    MClient->>Srv: "EstablishTransport"
    MClient->>Session: "__aenter__()"
    MClient->>Session: "list_tools()"
    Session-->>MClient: "List[Tool]"
    MClient-->>Manager: "Success"

    Note over Manager, Srv: "Tool Execution"
    Manager->>MClient: "execute_tool(name, arguments)"
    MClient->>Session: "call_tool(name, arguments)"
    Session->>Srv: "JSON-RPC Request"
    Srv-->>Session: "JSON-RPC Response"
    Session-->>MClient: "CallToolResult"
    MClient-->>Manager: "MCPToolResult"
```
Sources: [omlx/mcp/client.py:96-136](), [omlx/mcp/types.py:95-144](), [tests/test_mcp_routes.py:78-196]()

---

## Inference Integration and Code Entity Mapping

During chat completions, MCP tools are surfaced to models using standard tool-calling formats.

1.  **Tool Namespacing**: Tools are namespaced as `server_name__tool_name` to ensure uniqueness across multiple servers [omlx/mcp/types.py:103-107]().
2.  **Schema Conversion**: `MCPTool.to_openai_format()` generates the JSON schema for model prompts, including `name`, `description`, and `parameters` [omlx/mcp/types.py:108-118]().
3.  **Result Formatting**: `MCPToolResult.to_message(tool_call_id)` formats the output back into the conversation history, handling both text and JSON payloads [omlx/mcp/types.py:121-144]().

### Code Entity Bridge

The following diagram bridges natural language API endpoints to the concrete classes and external SDK components.

Title: "MCP Code Entity Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        API_Tools["GET /v1/mcp/tools"]
        API_Exec["POST /v1/mcp/execute"]
        API_Srv["GET /v1/mcp/servers"]
    end

    subgraph "CodeEntitySpace"
        MClient["MCPClient (omlx/mcp/client.py)"]
        TConfig["MCPServerConfig (omlx/mcp/types.py)"]
        TTool["MCPTool (omlx/mcp/types.py)"]
        TResult["MCPToolResult (omlx/mcp/types.py)"]
        RootConfig["MCPConfig (omlx/mcp/types.py)"]
    end

    subgraph "ExternalSDKSpace"
        StdioProc["StdioServerParameters (mcp SDK)"]
        SSEConn["sse_client (mcp SDK)"]
        HTTPConn["httpx.AsyncClient"]
    end

    API_Tools --> MClient
    API_Exec --> MClient
    API_Srv --> MClient
    MClient --> TConfig
    MClient --> TTool
    MClient --> TResult
    RootConfig --> TConfig
    MClient --> StdioProc
    MClient --> SSEConn
    MClient --> HTTPConn
```
Sources: [omlx/mcp/client.py:41-63](), [omlx/mcp/types.py:28-144](), [tests/test_mcp_routes.py:78-196]()

---

# Page: Inference Engine

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page describes the inference engine layer of oMLX — the subsystem responsible for loading models, batching concurrent requests, managing memory, and producing token outputs across text, vision, embedding, reranking, and audio modalities. As a parent overview, this page introduces the core inference components and delegates deep technical mechanics to dedicated child pages.

For details on concurrent model management, LRU eviction, and memory enforcement, see [Engine Pool and Memory Management](#5.1). For text-only language model execution, see [Batched LLM Engine](#5.2). For vision-language models and OCR support, see [Vision-Language Model Engine](#5.3). For specialized embedding and document reranking, see [Embedding and Reranker Engines](#5.4). For continuous batching scheduling mechanics, see [Request Scheduler](#5.5). For audio modalities (TTS, STT, STS), see [Audio Engines (TTS, STT, STS)](#5.6). For external process engines like Splash and GGUF preparation, see [External Engines (Splash and GGUF)](#5.7).

---

## Architecture Overview

The inference layer is organized around an engine pool that coordinates model discovery and lifetime, routing requests to modality-specific engines backed by a shared asynchronous execution core and request scheduler.

**Diagram: Inference Engine Subsystem Architecture**

```mermaid
classDiagram
    class EnginePool {
        +[omlx/engine_pool.py:176-213]() get_entry()
        +[omlx/engine_pool.py:390-450]() _ensure_memory_available()
        +[omlx/engine_pool.py:530-650]() _load_engine()
    }
    class BaseEngine {
        <<abstract>>
        +[omlx/engine/base.py:1-50]() start()
        +[omlx/engine/base.py:51-100]() stop()
    }
    class BatchedEngine {
        +[omlx/engine/batched.py:62-125]() _preflight_or_raise_with_eviction()
    }
    class VLMBatchedEngine {
        +[omlx/engine/vlm.py:64-120]() OCR_MODEL_TYPES
    }
    class EmbeddingEngine {
        +[omlx/engine/embedding.py:24-149]() embed()
    }
    class RerankerEngine {
        +[omlx/engine/reranker.py:25-165]() rerank()
    }
    class Scheduler {
        +[omlx/scheduler.py:1120-1200]() step()
    }

    EnginePool --> BaseEngine : "manages"
    BaseEngine <|-- BatchedEngine
    BaseEngine <|-- VLMBatchedEngine
    BaseEngine <|-- EmbeddingEngine
    BaseEngine <|-- RerankerEngine
    BatchedEngine --> Scheduler : "drives via AsyncEngineCore"
```
Sources: [omlx/engine_pool.py:176-213](), [omlx/engine/batched.py:62-125](), [omlx/engine/vlm.py:64-120](), [omlx/scheduler.py:1120-1200]()

---

## 5.1 Engine Pool and Memory Management

`EnginePool` (`[omlx/engine_pool.py:176-213]()`) tracks discovered model checkpoints as `EngineEntry` dataclasses and coordinates dynamic loading and LRU eviction under memory constraints. Before any model is loaded, the pool consults memory enforcers to guarantee the process footprint stays within limits.

For details on LRU eviction, TTL-based unloading, model pinning, and `ProcessMemoryEnforcer`, see [Engine Pool and Memory Management](#5.1).

Sources: [omlx/engine_pool.py:176-213](), [omlx/engine_pool.py:390-450]()

---

## 5.2 Batched LLM Engine

`BatchedEngine` (`[omlx/engine/batched.py:62-125]()`) wraps `AsyncEngineCore` to provide continuous batching for text-only language models. It handles streaming token generation, streaming detokenization, and lazy initialization of grammar compilers for structured outputs.

For details on continuous batching, request streaming, and output parsers, see [Batched LLM Engine](#5.2).

Sources: [omlx/engine/batched.py:62-125](), [omlx/engine_core.py:150-200]()

---

## 5.3 Vision-Language Model Engine

`VLMBatchedEngine` (`[omlx/engine/vlm.py:64-120]`) extends text-based execution to handle multi-modal inputs. It extracts images from chat messages, performs image preprocessing, manages multi-image contexts, and applies specialized OCR prompt adjustments and stop sequences for models like DeepSeek-OCR and GLM-OCR.

For details on image preprocessing, multi-image contexts, and OCR model support, see [Vision-Language Model Engine](#5.3).

Sources: [omlx/engine/vlm.py:64-120]()

---

## 5.4 Embedding and Reranker Engines

`EmbeddingEngine` (`[omlx/engine/embedding.py:24-149]()`) and `RerankerEngine` (`[omlx/engine/reranker.py:25-165]()`) provide specialized vector generation and cross-encoder document scoring. They optimize model loading and compilation specifically for single-pass vector and scoring workloads.

For details on model loading, compilation optimization, and output formatting, see [Embedding and Reranker Engines](#5.4).

Sources: [omlx/engine/embedding.py:24-149](), [omlx/engine/reranker.py:25-165]()

---

## 5.5 Request Scheduler

The `Scheduler` (`[omlx/scheduler.py:1120-1200]()`) governs continuous batch execution by maintaining waiting queues and active running sets. It implements prefill chunking, FCFS or priority scheduling policies, and handles robust abort signaling.

For details on prefill chunking, abort handling, and policy configurations, see [Request Scheduler](#5.5).

Sources: [omlx/scheduler.py:1120-1200]()

---

## 5.6 Audio Engines (TTS, STT, STS)

oMLX integrates `mlx-audio`-based engines (`TTSEngine`, `STTEngine`, `STSEngine`) directly into the engine architecture (`[omlx/engine_pool.py:36-54]()`). These engines support text-to-speech, speech-to-text, and speech-to-speech inference, exposing `/v1/audio` endpoints and seamlessly participating in the `EnginePool` lifecycle.

For details on audio endpoints, supported formats, and engine pool integration, see [Audio Engines (TTS, STT, STS)](#5.6).

Sources: [omlx/engine_pool.py:36-54]()

---

## 5.7 External Engines (Splash and GGUF)

External runtimes such as `SplashEngine` (`[omlx/admin/routes.py:47-53]()`) handle separate process execution models and staging into private HuggingFace hub caches. Additionally, GGUF checkpoint discovery and format preparation allow alternative quantization distributions to run on Apple Silicon.

For details on external process staging and GGUF preparation, see [External Engines (Splash and GGUF)](#5.7).

Sources: [omlx/admin/routes.py:47-53]()

---

## Inference Execution Flow

**Diagram: Natural Language Space to Code Entity Space Request Flow**

```mermaid
flowchart TD
    NL["User API Request"] --> API["FastAPI Endpoint"]
    API --> Pool["EnginePool.get_engine(model_id)"]
    Pool --> Engine["BatchedEngine.stream_generate()"]
    Engine --> Core["AsyncEngineCore.add_request()"]
    Core --> Sched["Scheduler.step()"]
    Sched --> Gen["BatchGenerator.generate()"]
    Gen --> MLX["mx.eval() on _global_mlx_executor"]
    MLX --> Sched
    Sched --> Core
    Core --> Engine
    Engine --> NLStreaming["AsyncIterator[GenerationOutput]"]
```
Sources: [omlx/engine_pool.py:390-450](), [omlx/engine/batched.py:62-125](), [omlx/engine_core.py:150-200](), [omlx/scheduler.py:1120-1200]()

---

# Page: Engine Pool and Memory Management

# Engine Pool and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/exceptions.py](omlx/exceptions.py)
- [omlx/memory_monitor.py](omlx/memory_monitor.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/prefill_transient_tracker.py](omlx/prefill_transient_tracker.py)
- [omlx/process_memory_enforcer.py](omlx/process_memory_enforcer.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_engine_preflight.py](tests/test_engine_preflight.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_memory_monitor.py](tests/test_memory_monitor.py)
- [tests/test_prefill_oom_graceful.py](tests/test_prefill_oom_graceful.py)
- [tests/test_prefill_transient_tracker.py](tests/test_prefill_transient_tracker.py)
- [tests/test_process_memory_enforcer.py](tests/test_process_memory_enforcer.py)
- [tests/test_scheduler_prefill_memory_guard.py](tests/test_scheduler_prefill_memory_guard.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



This page explains how oMLX discovers available models on disk, tracks their lifecycle inside the process via `EnginePool` [omlx/engine_pool.py:1-12](), and enforces memory limits at multiple levels using `ProcessMemoryEnforcer` [omlx/process_memory_enforcer.py:1-26]() and predictive prefill throttling [tests/test_prefill_oom_graceful.py:1-15]().

The engine pool is the central registry consulted by the API server for every inference request. For the internal implementation of individual engines, see [Batched LLM Engine](5.2), [Vision-Language Model Engine](5.3), and [Request Scheduler](5.5). Per-model configurations such as sampling parameters, TTL, and pinning are covered in [Per-Model Settings](7.2).

---

## Key Components

| Component | File | Role |
|---|---|---|
| `EnginePool` | [omlx/engine_pool.py:16-55]() | Central registry; loads, unloads, evicts, and routes requests to model engines. |
| `EngineEntry` | [omlx/engine_pool.py:176-210]() | Per-model state record including size, type, lease count (`in_use`), and TTL trackers. |
| `ProcessMemoryEnforcer` | [omlx/process_memory_enforcer.py:40-57]() | Background task enforcing Metal and process memory limits based on user-selected tiers (`safe`/`balanced`/`aggressive`/`custom`). |
| `MemoryMonitor` | [omlx/memory_monitor.py:16-30]() | Provides memory estimation utilities for block management and transient attention buffers. |
| `PrefillTransientTracker` | [omlx/prefill_transient_tracker.py:1-35]() | Tracks exponentially weighted moving averages (EWMA) of memory spikes during prefill to predict future peaks. |

Sources: [omlx/engine_pool.py:16-55](), [omlx/process_memory_enforcer.py:40-57](), [omlx/memory_monitor.py:16-30]()

---

## Model Discovery and Type Classification

`EnginePool.discover_models()` scans target directories and delegates classification to model discovery routines [omlx/engine_pool.py:66-72]().

### Two-Level Directory Scan

`discover_models` executes a two-level directory check. Any directory containing a `config.json` at level one is classified directly as a model. Directories lacking a top-level `config.json` are treated as organization containers, and their immediate subdirectories are scanned [omlx/engine_pool.py:116-123]().

### Model Type Detection

The system evaluates model configurations against specific architectural signatures to instantiate the correct engine subclass (`BatchedEngine`, `VLMBatchedEngine`, `EmbeddingEngine`, `RerankerEngine`, or audio engines).

**Diagram: Model Type Detection & Code Entities**

```mermaid
flowchart TD
    A["disk_scan_entry"] --> B["detect_model_type(config)"]
    B --> C{"is_realtime_stt_model()"}
    C -- "yes" --> D["STTEngine"]
    C -- "no" --> E{"model_type contains 'tts'"}
    E -- "yes" --> F["TTSEngine"]
    E -- "no" --> G{"architectures contains SequenceClassification"}
    G -- "yes" --> H["RerankerEngine"]
    G -- "no" --> I{"model_type in EMBEDDING_TYPES"}
    I -- "yes" --> J["EmbeddingEngine"]
    I -- "no" --> K{"vision_config present"}
    K -- "yes" --> L["VLMBatchedEngine"]
    K -- "no" --> M["BatchedEngine"]
```

Sources: [omlx/engine_pool.py:36-54](), [omlx/model_discovery.py:66-72]()

---

## EnginePool Lifecycle and Memory Management

`EnginePool` manages concurrent model residency, executing LRU eviction and TTL-based unloading when memory constraints are triggered [omlx/engine_pool.py:5-12]().

### Pre-Load Admission
Before loading any model, the pool evaluates the estimated memory footprint against `_get_final_ceiling()` (supplied by `ProcessMemoryEnforcer`) [tests/test_engine_pool.py:38-51](). If insufficient headroom exists, the pool evicts least recently used models whose lease count (`in_use`) is `0` and which are not marked `is_pinned` [omlx/engine_pool.py:9-10]().

### EngineEntry State Machine

Each model registered in the pool maintains an `EngineEntry` tracking its residency status, lease count, and load flags [tests/test_engine_pool.py:123-136]().

| Field | Type | Meaning |
|---|---|---|
| `engine` | `BaseEngine \| None` | The active engine instance if loaded. |
| `in_use` | `int` | Active lease counter; prevents eviction while greater than zero. |
| `is_pinned` | `bool` | Prevents automatic LRU eviction when true. |
| `abort_loading` | `bool` | Flag set by enforcer to cancel an in-progress load operation. |

**Diagram: EngineEntry Lifecycle & Code Entities**

```mermaid
stateDiagram-v2
    [*] --> Unloaded: "EnginePool.discover_models()"
    Unloaded --> Loading: "EnginePool.get_engine() -> _load_engine()"
    Loading --> Loaded: "engine successfully started"
    Loading --> Unloaded: "abort_loading=True or exception"
    Loaded --> Unloaded: "_unload_engine()"
    Loaded --> Pinned: "is_pinned=True"
    Pinned --> Loaded: "is_pinned=False"
```

Sources: [omlx/engine_pool.py:5-12](), [tests/test_engine_pool.py:123-136]()

---

## ProcessMemoryEnforcer

`ProcessMemoryEnforcer` monitors host memory telemetry and computes a dynamic hard ceiling based on the configured `memory_guard_tier` (`safe`, `balanced`, `aggressive`, or `custom`) [omlx/process_memory_enforcer.py:5-14]().

### Dynamic Ceiling Calculation
The operational ceiling is determined by `min(static_ceiling, dynamic_ceiling, metal_cap_effective)` [omlx/process_memory_enforcer.py:15-20]():
- **Dynamic Ceiling**: Combines macOS `vm_statistics64` metrics (`omlx_phys + free + inactive + active_file_cache + reclaim_ratio * other_apps_active - tier_reserve`) [omlx/process_memory_enforcer.py:17-19]().
- **Tiers**: Reserves vary from 20% of total RAM (`safe`) down to 2% (`aggressive`) [omlx/process_memory_enforcer.py:61-65]().

### Enforcement Actions
When memory utilization crosses threshold watermarks:
1.  **Soft Watermark**: Triggers LRU eviction of idle models in `EnginePool` [omlx/process_memory_enforcer.py:88-96]().
2.  **Hard Watermark**: Suspends prefill admission and invokes emergency abortion paths for active requests if pressure persists [omlx/process_memory_enforcer.py:125-130]().

Sources: [omlx/process_memory_enforcer.py:5-26](), [omlx/process_memory_enforcer.py:60-105]()

---

## Predictive Prefill Throttling

To prevent Out-Of-Memory (OOM) faults during large-context prompt ingestion, the `Scheduler` coordinates with `MemoryMonitor` and `PrefillTransientTracker` [tests/test_prefill_oom_graceful.py:2-15]().

### Transient Memory Estimation
`MemoryMonitor.estimate_chunk_transient_bytes()` calculates transient scratchpad allocations required for Scaled Dot-Product Attention (SDPA) operations, scaling dynamically with prompt and context length [omlx/memory_monitor.py:41-46]().

### Adaptive Chunk Sizing
`Scheduler._adaptive_chunk_size` utilizes historical EWMA data from `PrefillTransientTracker` to forecast memory peaks before executing a prefill chunk [tests/test_prefill_oom_graceful.py:123-180](). If the predicted requirement violates safety margins:
1.  The scheduler reclaims available memory caches [tests/test_prefill_oom_graceful.py:109-136]().
2.  Chunk sizes are throttled downwards toward `_prefill_min_chunk_tokens` [tests/test_prefill_oom_graceful.py:131-158]().
3.  Requests are requeued if minimum chunk requirements exceed remaining headroom [tests/test_prefill_oom_graceful.py:10]().

Sources: [omlx/memory_monitor.py:41-46](), [tests/test_prefill_oom_graceful.py:1-35]()

---

## Component Relationships

**Diagram: Memory Management Entity Map**

```mermaid
graph TD
    subgraph "omlx/engine_pool.py"
        EP["EnginePool\n._entries: dict[str, EngineEntry]\n.get_engine()"]
        EE["EngineEntry\n.engine: BaseEngine\n.in_use: int"]
    end

    subgraph "omlx/process_memory_enforcer.py"
        PME["ProcessMemoryEnforcer\n._enforcement_loop()\n._get_hard_limit_bytes()"]
    end

    subgraph "omlx/scheduler.py"
        SCH["Scheduler\n._adaptive_chunk_size()\n._guard_prefill_chunk()"]
    end

    subgraph "omlx/memory_monitor.py"
        MM["MemoryMonitor\n.estimate_chunk_transient_bytes()"]
    end

    PME -- "provides ceiling to" --> EP
    EP -- "manages" --> EE
    SCH -- "checks ceiling via" --> PME
    SCH -- "estimates spikes via" --> MM
    EP -- "initializes" --> SCH
```

Sources: [omlx/engine_pool.py:16-55](), [omlx/process_memory_enforcer.py:40-57](), [omlx/memory_monitor.py:16-30]()

---

# Page: Batched LLM Engine

# Batched LLM Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/utils/sampling.py](omlx/utils/sampling.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_sampling.py](tests/test_sampling.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page documents the `BatchedEngine` and `EngineCore` components responsible for text-only language model inference with continuous batching. These components coordinate model loading, request scheduling, and asynchronous token streaming on Apple Silicon using the MLX framework.

- For how `BatchedEngine` is managed within the server lifecycle, see [Engine Pool and Memory Management]().
- For the vision-capable variant, see [Vision-Language Model Engine]().
- For the underlying scheduling logic, see [Request Scheduler]().

---

## Class Hierarchy

The inference system follows a layered architecture where `BatchedEngine` provides the high-level API (chat templates, message preprocessing), while `EngineCore` manages the low-level generation loop and Metal synchronization.

**Diagram: Inference Engine Class Space**

```mermaid
classDiagram
    class BaseEngine {
        <<abstract>>
        "omlx.engine.base.BaseEngine"
        +start()
        +stop()
        +generate()
        +stream_chat()
    }

    class BatchedEngine {
        "omlx.engine.batched.BatchedEngine"
        -_engine: "AsyncEngineCore"
        -_model: "nn.Module"
        -_tokenizer: "Tokenizer"
        +_apply_chat_template()
        +_preprocess_messages()
    }

    class AsyncEngineCore {
        "omlx.engine_core.AsyncEngineCore"
        +engine: "EngineCore"
        +add_request()
        +stream_outputs()
    }

    class EngineCore {
        "omlx.engine_core.EngineCore"
        +scheduler: "Scheduler"
        -_mlx_executor: "ThreadPoolExecutor"
        -_output_collectors: "Dict"
        -_engine_loop()
    }

    class EngineConfig {
        "omlx.engine_core.EngineConfig"
        +step_interval: "float"
        +stream_interval: "int"
    }

    BaseEngine <|-- BatchedEngine
    BatchedEngine --> AsyncEngineCore
    AsyncEngineCore --> EngineCore
    EngineCore --> EngineConfig
```
Sources: [omlx/engine/base.py:32-241](), [omlx/engine/batched.py:39-134](), [omlx/engine_core.py:150-186](), [omlx/engine_core.py:214-327]()

---

## BatchedEngine Implementation

`BatchedEngine` serves as the primary interface for text generation. It handles model-specific adaptations such as the Harmony adapter for `gpt_oss` models and manages the transition from natural language messages to tokenized prompts.

### Initialization and Loading
The engine is initialized with a `model_name` and optional `model_settings` [omlx/engine/batched.py:70-98](). 

- **Tokenizer Configuration**: The engine uses model-specific configuration utilities during loading [omlx/engine/batched.py:26-26]().
- **Grammar Support**: It lazily initializes a grammar compiler to support structured JSON output [omlx/engine/batched.py:104-105]().
- **Tool Calling**: It supports tool calling by converting tool schemas for chat templates via `convert_tools_for_template` [omlx/engine/batched.py:16-16]().

### Message Preprocessing
Before generation, messages are passed through preprocessing hooks. If the model requires specific formatting, upstream adapters or preprocessing functions reformats the conversation history to match the expected internal structure [omlx/engine/batched.py:41-46]().

### Chat Templates
The `apply_chat_template_with_reasoning_effort_fallback` function is used to convert structured messages into a raw string prompt. It dynamically handles `enable_thinking` for reasoning models and handles `partial` messages for continuation tasks [omlx/engine/batched.py:24-25]().

Sources: [omlx/engine/batched.py:70-134](), [omlx/utils/tokenizer.py:1-100]()

---

## EngineCore and Continuous Batching

`EngineCore` coordinates the `Scheduler` and manages the asynchronous delivery of generated tokens to multiple concurrent clients.

### Global MLX Executor
To prevent Metal command buffer races and segfaults on Apple Silicon, MLX GPU operations across active engines are serialized onto a single-threaded execution context [omlx/engine_core.py:40-40](). This ensures that `scheduler.step()` calls do not overlap on the GPU.

- **Synchronization**: The engine uses synchronization utilities to drain the Metal command buffer before clearing memory [omlx/engine_core.py:58-58]().

### The Engine Loop
The engine loop is an asynchronous task that continuously executes scheduling and token generation steps [omlx/engine_core.py:410-487]().

1. **Scheduling**: If the scheduler has active requests, it runs `scheduler.step()` within the execution wrapper [omlx/engine_core.py:446-452]().
2. **Output Collection**: Results are distributed to `RequestOutputCollector` instances keyed by `request_id` [omlx/engine_core.py:456-466]().

**Diagram: Token Flow from Scheduler to API**

```mermaid
sequenceDiagram
    participant S as "omlx.scheduler.Scheduler"
    participant EC as "omlx.engine_core.EngineCore"
    participant ROC as "omlx.output_collector.RequestOutputCollector"
    participant BE as "omlx.engine.batched.BatchedEngine"

    loop Generation Loop
        EC->>S: "step() on executor"
        S-->>EC: "SchedulerOutput"
        EC->>ROC: "put(RequestOutput)"
        ROC-->>BE: "stream_outputs() yields"
        BE-->>BE: "clean_special_tokens()"
        BE->>BE: "yield GenerationOutput"
    end
```
Sources: [omlx/engine_core.py:410-487](), [omlx/engine/batched.py:334-384]()

---

## Request Lifecycle

Requests transition through several states within the engine, managed by the `RequestStatus` enum:

| Status | Code Entity | Description |
| :--- | :--- | :--- |
| **Waiting** | `RequestStatus.WAITING` | Queued in the scheduler, awaiting initial prefill [omlx/request.py:23](). |
| **Running** | `RequestStatus.RUNNING` | Actively generating tokens in the current batch [omlx/request.py:25](). |
| **Preempted** | `RequestStatus.PREEMPTED` | Temporarily paused due to resource constraints [omlx/request.py:27](). |
| **Finished** | `RequestStatus.FINISHED_STOPPED` | Hit an EOS token or user-defined stop sequence [omlx/request.py:29](). |
| **Length Capped** | `RequestStatus.FINISHED_LENGTH_CAPPED` | Reached the `max_tokens` limit [omlx/request.py:31](). |
| **Aborted** | `RequestStatus.FINISHED_ABORTED` | Client disconnected; resources reclaimed [omlx/request.py:33](). |

### Abort Handling
When a client disconnects during a streaming response, `BatchedEngine` handles generator exit events and invokes `abort_request` [omlx/engine/batched.py:9-35](). This triggers the scheduler to remove the request from the active batch and free its KV cache blocks.

### Memory Guard and Rejection
Before a request is admitted, preflight checks verify memory bounds. If the estimated KV cache and transient memory exceed limits, it raises memory-related exceptions [omlx/engine_base.py:1-10](), [omlx/exceptions.py:61-65]().

Sources: [omlx/request.py:19-50](), [omlx/engine/batched.py:9-35](), [omlx/exceptions.py:61-65]()

---

# Page: Vision-Language Model Engine

# Vision-Language Model Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/models/vlm.py](omlx/models/vlm.py)
- [omlx/utils/image.py](omlx/utils/image.py)
- [tests/integration/test_boundary_cache_consistency.py](tests/integration/test_boundary_cache_consistency.py)
- [tests/integration/test_full_integration.py](tests/integration/test_full_integration.py)
- [tests/integration/test_vlm_mrope_integration.py](tests/integration/test_vlm_mrope_integration.py)
- [tests/test_image_utils.py](tests/test_image_utils.py)
- [tests/test_memory_monitor_vlm_config.py](tests/test_memory_monitor_vlm_config.py)
- [tests/test_qwen4_cached_text_positions.py](tests/test_qwen4_cached_text_positions.py)
- [tests/test_scheduler_chunked_prefill.py](tests/test_scheduler_chunked_prefill.py)
- [tests/test_vlm_model_adapter.py](tests/test_vlm_model_adapter.py)

</details>



This page covers the VLM inference engine (`VLMBatchedEngine`): how images are loaded, preprocessed, and cached, how vision embeddings and mRoPE/Qwen4 position proofs are injected into the batched generation loop via `VLMModelAdapter`, and how OCR model families and specialized vision features are supported. For the underlying continuous batching loop, see the [Batched LLM Engine](5.2). For the Scheduler and KV cache system, see the [Request Scheduler](5.5) and [KV Cache System](6).

---

## Overview

`VLMBatchedEngine` [omlx/engine/vlm.py:161-1144]() extends `BaseEngine` to provide vision-language model inference on top of `AsyncEngineCore`. Images extracted from OpenAI or Responses API chat messages are decoded, validated, hashed for prefix caching, and passed through the VLM vision encoder. The resulting multi-modal embeddings are injected into prefill batches via `VLMModelAdapter` [omlx/models/vlm.py:89-174]().

---

## Component Map

*The primary code entities and their associations between the natural language space and the code entity space.*

**Vision Processing Data Flow**
```mermaid
graph TD
  VLMBatchedEngine["VLMBatchedEngine\n(omlx/engine/vlm.py)"]
  VLMModelAdapter["VLMModelAdapter\n(omlx/models/vlm.py)"]
  AsyncEngineCore["AsyncEngineCore\n(omlx/engine_core.py)"]
  ImageUtils["omlx/utils/image.py\nload_image\nextract_images_from_messages\ncompute_image_hash"]
  mlx_vlm["mlx_vlm\nvlm_load / prepare_inputs\napply_chat_template"]
  mlx_lm["mlx_lm\n_infer_tool_parser\ntool_parsers.*"]
  ToolCalling["omlx/api/tool_calling.py\nconvert_tools_for_template"]

  VLMBatchedEngine --> VLMModelAdapter
  VLMBatchedEngine --> AsyncEngineCore
  VLMBatchedEngine --> ImageUtils
  VLMBatchedEngine --> mlx_vlm
  VLMBatchedEngine --> mlx_lm
  VLMBatchedEngine --> ToolCalling
  VLMModelAdapter --> mlx_vlm
  AsyncEngineCore --> VLMModelAdapter
```

Sources: [omlx/engine/vlm.py:1-44](), [omlx/models/vlm.py:1-30]()

---

## Startup and Model Loading

`VLMBatchedEngine.start()` [omlx/engine/vlm.py:246-302]() initializes the VLM model weights, processor, and language model adapter.

**Engine Initialization Sequence**
```mermaid
sequenceDiagram
  participant Caller
  participant VLMBatchedEngine
  participant mlx_vlm
  participant VLMModelAdapter
  participant AsyncEngineCore

  Caller->>VLMBatchedEngine: "await start()"
  VLMBatchedEngine->>mlx_vlm: "vlm_load(model_name) [thread]"
  mlx_vlm-->>VLMBatchedEngine: "(vlm_model, processor)"
  VLMBatchedEngine->>VLMBatchedEngine: "_patch_video_processor_bug()"
  VLMBatchedEngine->>VLMModelAdapter: "VLMModelAdapter(vlm_model)"
  VLMBatchedEngine->>AsyncEngineCore: "AsyncEngineCore(model=adapter, tokenizer, config)"
  VLMBatchedEngine->>VLMBatchedEngine: "_inject_tool_calling(tokenizer)"
  VLMBatchedEngine-->>Caller: "_loaded = True"
```

**Key initialization steps:**

| Step | Code | Purpose |
|------|------|---------|
| Load model | `vlm_load(self._model_name)` | Loads weights and processor via `mlx_vlm.utils.load` [omlx/engine/vlm.py:265-268]() |
| Video patch | `_patch_video_processor_bug()` | Strips `video_processor` from auto-processor mapping to avoid `torchvision` dependency errors [omlx/engine/vlm.py:103-129]() |
| Extract tokenizer | `self._processor.tokenizer` | Extracts underlying tokenizer from VLM processor [omlx/engine/vlm.py:270]() |
| Create adapter | `VLMModelAdapter(self._vlm_model)` | Wraps language model for `BatchGenerator` compatibility [omlx/models/vlm.py:89-116]() |
| Create engine | `AsyncEngineCore(model=adapter, ...)` | Wires adapter into continuous batching architecture [omlx/engine/vlm.py:293-297]() |
| Tool injection | `_inject_tool_calling(tokenizer)` | Attaches tool-calling parsers to tokenizer [omlx/engine/vlm.py:300]() |

Sources: [omlx/engine/vlm.py:103-129](), [omlx/engine/vlm.py:246-302](), [omlx/models/vlm.py:89-116]()

---

## Image Utilities and Decode Caching

All image I/O, parsing, and caching logic resides in `omlx/utils/image.py`.

### `load_image`

`load_image()` [omlx/utils/image.py:21-61]() decodes base64 data URIs or fetches remote image URLs into RGB-converted PIL `Image` instances.

| Input format | Handling Strategy |
|---|---|
| `data:image/*;base64,...` | Strips prefix, decodes via `base64.b64decode`, and loads with `PIL.Image` [omlx/utils/image.py:76-121]() |
| Decode Caching | Repeated historical base64 URIs hit `_image_decode_cache` (bounded by 512 MiB pixel bytes) to eliminate redundant PNG/JPEG CPU decode overhead in multi-turn loops [omlx/utils/image.py:170-189]() |

Images are automatically converted to RGB (`img.convert("RGB")`) to prevent palette or RGBA channel mismatch errors during vision feature extraction [omlx/utils/image.py:20-21]().

### `extract_images_from_messages`

`extract_images_from_messages()` [omlx/utils/image.py:126-210]() parses OpenAI and Responses API chat messages, separating text payloads from inline image references.

Supported content part types include `image_url` (OpenAI chat format) and `input_image` (Responses API format) [omlx/utils/image.py:124-127]().

### `compute_image_hash`

`compute_image_hash()` computes a SHA-256 hash over an ordered list of PIL images by combining their dimensions (`"{width}x{height}"`) and raw RGB pixel bytes (`img.tobytes()`), yielding a stable prefix cache key [omlx/utils/image.py:148-172]().

Sources: [omlx/utils/image.py:21-189](), [omlx/utils/image.py:126-210]()

---

## Message Processing Pipeline

`_process_chat_messages()` [omlx/engine/vlm.py:1085-1122]() routes incoming requests between the VLM preprocessing pipeline and the text-only path.

**VLM Processing Flow**
```mermaid
flowchart TD
  A["_process_chat_messages(messages, tools, kwargs)"]
  B["extract_images_from_messages(messages)"]
  C{"images present?"}
  D["_apply_ocr_prompt(messages)"]
  E["convert_tools_for_template(tools)"]
  F["_prepare_vision_inputs(ocr_messages, images, tools, ct_kwargs)"]
  G["_apply_chat_template(text_messages, tools, ct_kwargs)"]
  H["return (token_ids, vlm_embeds, vlm_kwargs, image_hash)"]
  I["return (prompt_str, None, None, None)"]

  A --> B
  B --> C
  C -- "yes" --> D
  C -- "no" --> E
  D --> E
  E --> F
  E --> G
  F --> H
  G --> I
```

When images are present, the pipeline returns pre-tokenized IDs alongside pre-computed vision embeddings (`vlm_embeds`) and position kwargs [omlx/engine/vlm.py:1085-1122]().

Sources: [omlx/engine/vlm.py:1085-1122]()

---

## Vision Input Preparation

`_prepare_vision_inputs()` [omlx/engine/vlm.py:566-700]() coordinates template formatting, tensor preparation, and embedding extraction.

```mermaid
sequenceDiagram
  participant Engine as "VLMBatchedEngine"
  participant Fmt as "_format_messages_for_vlm_template"
  participant Proc as "processor.apply_chat_template"
  participant mlxvlm as "mlx_vlm.utils.prepare_inputs"
  participant VLMModel as "vlm_model.get_input_embeddings"
  participant Hash as "compute_image_hash"

  Engine->>Fmt: "messages, num_images"
  Fmt-->>Engine: "formatted_messages (with image placeholders)"
  Engine->>Proc: "formatted_messages, tokenize=False, add_generation_prompt=True, [tools], [enable_thinking]"
  Proc-->>Engine: "prompt (str)"
  Engine->>mlxvlm: "processor, images, [prompt]"
  mlxvlm-->>Engine: "{input_ids, pixel_values, attention_mask, ...}"
  Engine->>VLMModel: "input_ids, pixel_values, mask=attention_mask, **extra"
  VLMModel-->>Engine: "InputEmbeddingsFeatures (inputs_embeds, ...)"
  Engine->>Hash: "images"
  Hash-->>Engine: "image_hash (str)"
  Engine-->>Engine: "return (token_ids, inputs_embeds, extra_kwargs, image_hash)"
```

**Key Execution Stages:**
1. **Placeholder Insertion**: `_format_messages_for_vlm_template()` inserts image placeholders into user turns [omlx/engine/vlm.py:506-564]().
2. **Template Application**: Processor chat templates compile prompts without tokenizing (`tokenize=False`) [omlx/engine/vlm.py:603]().
3. **Tensor Prep**: `mlx_vlm.utils.prepare_inputs()` generates input IDs and pixel tensors [omlx/engine/vlm.py:643-646]().
4. **Embedding Extraction**: `vlm_model.get_input_embeddings()` executes the vision tower and merges visual tokens with text [omlx/engine/vlm.py:667-673]().

Models belonging to single-image restriction sets (e.g., `llava_next`, `paligemma`, `mllama`) enforce strict multi-image count checks, raising an error if multiple images are provided [omlx/engine/vlm.py:583-588]().

Sources: [omlx/engine/vlm.py:125-132](), [omlx/engine/vlm.py:506-700]()

---

## VLMModelAdapter and Position Management

`VLMModelAdapter` [omlx/models/vlm.py:89-174]() wraps the underlying VLM language model so it conforms to `BatchGenerator` invocation patterns.

### Key Attributes and Methods

| Attribute / Property | Purpose |
|---|---|
| `_pending_embeds` | Holds pre-computed multimodal embeddings waiting for prefill injection [omlx/models/vlm.py:118]() |
| `_uid_rope_deltas` | Maps request batch UIDs to mRoPE delta offsets [omlx/models/vlm.py:123-127]() |
| `_uid_text_positions` | Tracks requests proven to be text-only or fully cached, allowing them to utilize efficient rank-two position tensors [omlx/models/vlm.py:135-137]() |
| `release_resources()` | Cleans up MLX array references and ANE prefill state prior to engine teardown [omlx/models/vlm.py:143-156]() |

### mRoPE and Qwen4 Position Proofs
Multi-dimensional RoPE (mRoPE) architectures require 3D position IDs. `VLMModelAdapter` manages `rope_deltas` per request [omlx/models/vlm.py:123-127](). For cached text requests or pure text tokens where prefill is skipped, requests added to `_uid_text_positions` preserve gathered decode eligibility and rank-two position shapes [tests/test_qwen4_cached_text_positions.py:21-69]().

Sources: [omlx/models/vlm.py:89-174](), [tests/test_qwen4_cached_text_positions.py:21-69]()

---

## OCR Model Handling

Specialized OCR model families (e.g., `deepseekocr`, `dots_ocr`, `glm_ocr`) receive automatic prompt overrides and generation parameter constraints [omlx/engine/vlm.py:55-64]().

- **Prompt Overrides**: `_apply_ocr_prompt()` substitutes the text of image-bearing user turns with model-specific markdown conversion instructions [omlx/engine/vlm.py:1031-1083]().
- **Parameter Defaults**: `OCR_MODEL_GENERATION_DEFAULTS` forces `temperature=0.0`, and stop token IDs are adjusted via `_resolve_ocr_stop_token_ids()` to prevent degeneration [omlx/engine/vlm.py:70-98]().

Sources: [omlx/engine/vlm.py:55-98](), [omlx/engine/vlm.py:1031-1083]()

---

## Token Counting

`count_chat_tokens()` [omlx/engine/vlm.py:1124-1144]() isolates text content by stripping image parts via `extract_images_from_messages()` and applying the tokenizer chat template, ensuring accurate text-only token accounting without invoking the vision tower.

Sources: [omlx/engine/vlm.py:1124-1144]()

---

# Page: Embedding and Reranker Engines

# Embedding and Reranker Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/api/embedding_models.py](omlx/api/embedding_models.py)
- [omlx/api/embedding_utils.py](omlx/api/embedding_utils.py)
- [omlx/api/rerank_models.py](omlx/api/rerank_models.py)
- [omlx/engine/base.py](omlx/engine/base.py)
- [omlx/engine/embedding.py](omlx/engine/embedding.py)
- [omlx/engine/reranker.py](omlx/engine/reranker.py)
- [omlx/models/embedding.py](omlx/models/embedding.py)
- [omlx/models/reranker.py](omlx/models/reranker.py)
- [tests/test_embedding.py](tests/test_embedding.py)
- [tests/test_rerank_models.py](tests/test_rerank_models.py)
- [tests/test_reranker_causal_lm.py](tests/test_reranker_causal_lm.py)
- [tests/test_reranker_vl.py](tests/test_reranker_vl.py)

</details>



This page documents the specialized inference engines for text embeddings and document reranking in oMLX. These engines provide efficient vector representation and relevance scoring capabilities using Apple's MLX framework.

For text-only and vision-language models, see [5.2 Batched LLM Engine]() and [5.3 Vision-Language Model Engine](). For engine lifecycle and memory management, see [5.1 Engine Pool and Memory Management]().

---

## Overview

oMLX provides two specialized engine types beyond standard language model inference:

- **EmbeddingEngine**: Generates dense vector representations of text, images, and audio for semantic search, clustering, and similarity tasks [omlx/engine/embedding.py:35-44]().
- **RerankerEngine**: Scores query-document relevance for reranking search results using sequence classification, decoder-based causal language models, or multimodal architectures [omlx/engine/reranker.py:25-35]().

Both engines leverage the MLX framework's compilation capabilities for optimal performance on Apple Silicon and integrate with the standard engine pool infrastructure for memory management and model loading [omlx/models/embedding.py:128-147](), [omlx/engine/reranker.py:65-80]().

---

## Architecture

### Engine Hierarchy and Code Entity Mapping

The following diagram bridges the natural language concepts of "Engines" to the specific Python classes and external libraries used in the codebase.

**Code Entity Relationship Map**
```mermaid
graph TB
    subgraph "EnginePoolLayer"
        EnginePool["EnginePool"]
        get_engine["get_engine(model_id, engine_type)"]
    end
    
    subgraph "EngineLayer"
        EmbeddingEngine["EmbeddingEngine"]
        RerankerEngine["RerankerEngine"]
    end
    
    subgraph "ModelWrapperLayer"
        MLXEmbeddingModel["MLXEmbeddingModel"]
        MLXRerankerModel["MLXRerankerModel"]
    end
    
    subgraph "ExternalLibraries"
        mlx_embeddings["mlx-embeddings"]
        mlx_vlm["mlx-vlm"]
        transformers["transformers"]
    end
    
    EnginePool -->|"creates"| get_engine
    get_engine -->|"engine_type=embedding"| EmbeddingEngine
    get_engine -->|"engine_type=reranker"| RerankerEngine
    
    EmbeddingEngine -->|"wraps"| MLXEmbeddingModel
    RerankerEngine -->|"wraps"| MLXRerankerModel
    
    MLXEmbeddingModel -->|"External"| mlx_embeddings
    MLXEmbeddingModel -->|"Multimodal"| mlx_vlm
    
    MLXRerankerModel -->|"SequenceClassification"| mlx_embeddings
    MLXRerankerModel -->|"Multimodal"| mlx_embeddings
    
    mlx_embeddings -->|"loads tokenizers"| transformers
```

**Engine Types vs Model Types:**

| Model Type | Engine Type | Engine Class | Model Wrapper | Primary Use |
|------------|-------------|--------------|---------------|-------------|
| `embedding` | `embedding` | `EmbeddingEngine` | `MLXEmbeddingModel` | Dense vector generation |
| `reranker` | `reranker` | `RerankerEngine` | `MLXRerankerModel` | Relevance scoring |

Sources: [omlx/engine/embedding.py:35-44](), [omlx/engine/reranker.py:25-35](), [omlx/models/embedding.py:128-147](), [omlx/models/reranker.py:69-88](), [omlx/model_discovery.py:23-29]()

---

## EmbeddingEngine

### Architecture and Loading

The `EmbeddingEngine` wraps `MLXEmbeddingModel` to provide async embedding generation. It handles text, image, and audio embedding inputs (via `mlx-vlm` for models like EmbeddingGemma 2) and native fallbacks for XLMRoBERTa, BERT, and Qwen2-decoder embedding models [omlx/models/embedding.py:128-147]().

**Loading and Compilation Flow**
```mermaid
graph LR
    subgraph "EmbeddingEngineLifecycle"
        start["start()"]
        load["MLXEmbeddingModel.load()"]
        native["_load_native()"]
        fallback["mlx_embeddings.load()"]
        compile["_try_compile()"]
        ready["Ready"]
        embed["embed(texts)"]
    end
    
    start --> load
    load --> native
    native -->|"Fail"| fallback
    native -->|"Success"| compile
    fallback --> compile
    compile --> ready
    ready --> embed
```

**Model Loading Process:**
1. **Native Loading**: The engine checks configuration for architectures like XLMRoBERTa, BERT, or Qwen2-decoder embedding models, using native implementations when possible [omlx/models/embedding.py:135-141]().
2. **External Fallback**: Utilizes `mlx_embeddings` or `mlx_vlm` for architectures without native wrappers [omlx/models/embedding.py:140-141]().
3. **Compilation**: Compiles the embedding function using `mx.compile()` via `_try_compile()` to optimize Metal performance on Apple Silicon [omlx/models/embedding.py:178-179]().

Sources: [omlx/models/embedding.py:128-185](), [omlx/engine/embedding.py:107-136]()

### Batching and Length Optimization

The `EmbeddingEngine` implements an optimization to group inputs of similar lengths to minimize compute wasted on padding [omlx/engine/embedding.py:183-186]().

1. **Length Estimation**: Approximates token cost using string or dict content length via `_input_length()` [omlx/engine/embedding.py:26-32]().
2. **Sorting**: Sorts input items by length before batched execution [omlx/engine/embedding.py:186]().
3. **Restoration**: Restores the original order before returning the `EmbeddingOutput` [omlx/engine/embedding.py:186-198]().

Sources: [omlx/engine/embedding.py:26-32](), [omlx/engine/embedding.py:141-198]()

---

## RerankerEngine

### Architecture and Scoring Paradigms

The `RerankerEngine` supports three distinct reranking paradigms: **SequenceClassification** (Encoder-based), **CausalLM** (Decoder-based), and **Multimodal** (VLM-based) [omlx/models/reranker.py:69-88]().

**Reranker Data Flow**
```mermaid
graph TB
    subgraph "InputProcessing"
        rerank["rerank(query, documents)"]
        dispatch{"ScoringPath"}
    end
    
    subgraph "CausalLMPath"
        clm_prompt["Build Instruction Prompt"]
        clm_forward["model.forward() per Doc"]
        clm_logits["Extract yes/no logits"]
        clm_score["Softmax(yes, no)"]
    end
    
    subgraph "SequenceClassificationPath"
        seq_batch["Batch Tokenize (Query, Doc)"]
        seq_forward["_compiled_seq_logits()"]
        seq_score["Extract logit at index"]
    end

    subgraph "MultimodalPath"
        vl_item["_build_vl_item (text+image)"]
        vl_proc["model.process() via mlx"]
    end
    
    rerank --> dispatch
    dispatch -->|"_is_causal_lm"| clm_prompt
    dispatch -->|"_is_vl_reranker"| vl_item
    dispatch -->|"SequenceClassification"| seq_batch
    
    clm_prompt --> clm_forward
    clm_forward --> clm_logits
    clm_logits --> clm_score
    
    seq_batch --> seq_forward
    seq_forward --> seq_score

    vl_item --> vl_proc
```

**CausalLM Rerankers (e.g., Qwen3-Reranker):**
- Uses a system prompt requiring a "yes" or "no" answer [omlx/models/reranker.py:90-95]().
- Detects relevance by comparing the logits of the "yes" and "no" tokens at the final sequence position [omlx/models/reranker.py:79-81]().

**Multimodal Rerankers:**
- Supports inputs containing both text and images via `MULTIMODAL_RERANKER_ARCHITECTURES` [omlx/models/reranker.py:26]().
- Uses `mlx-embeddings` compatibility patches for torch-free image loading [omlx/models/embedding.py:34-37]().

**SequenceClassification Rerankers:**
- Uses native `XLMRoberta` or `mlx-embeddings` for architectures like `ModernBert` [omlx/models/reranker.py:75-77]().
- Extracts scores from the classification head [omlx/models/reranker.py:103-110]().

Sources: [omlx/models/reranker.py:69-129](), [omlx/engine/reranker.py:101-165]()

---

## Performance and Output Formats

### Compilation and Precision
Both engines attempt to use `mx.compile()` to fuse operations and optimize for the Apple Silicon GPU:
- **Embedding**: Compiles the embedding forward pass [omlx/models/embedding.py:178-179]().
- **Reranker**: Compiles the classification logits function [omlx/models/reranker.py:127-128]().

### Output Structures
Engines return specialized dataclasses to the API layer:

**EmbeddingOutput:**
- `embeddings`: `List[List[float]]`
- `total_tokens`: `int`
- `dimensions`: `int`
[omlx/models/embedding.py:60-71]()

**RerankOutput:**
- `scores`: `list[float]` (Relevance 0 to 1)
- `indices`: `list[int]` (Sorted descending by score)
- `total_tokens`: `int`
[omlx/models/reranker.py:55-67]()

### Truncation and Normalization
The embedding API utilities provide post-processing for vector outputs:
- **Base64 Encoding**: Encodes embedding vectors as little-endian single-precision floats (`float32`) for OpenAI compatibility [omlx/api/embedding_utils.py:20-33]().
- **Truncation**: Supports Matryoshka embeddings by truncating and renormalizing vectors to target dimensions [omlx/api/embedding_utils.py:61-87]().

Sources: [omlx/models/embedding.py:60-71](), [omlx/models/reranker.py:55-67](), [omlx/engine/embedding.py:141-180](), [omlx/engine/reranker.py:101-165](), [omlx/api/embedding_utils.py:20-87]()

---

# Page: Request Scheduler

# Request Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/prefill_progress.py](omlx/prefill_progress.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_mtp_depth_controller.py](tests/test_mtp_depth_controller.py)
- [tests/test_prefill_progress.py](tests/test_prefill_progress.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_scheduler_boundary_completion.py](tests/test_scheduler_boundary_completion.py)
- [tests/test_scheduler_prompt_boundary_store.py](tests/test_scheduler_prompt_boundary_store.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page documents the `Scheduler` class in `omlx/scheduler.py`, which manages the full lifecycle of inference requests: queuing, batching, generation, prefix-cache integration, and cleanup. It is the core component of oMLX's continuous batching implementation and is used directly by `BatchedEngine` and `VLMBatchedEngine`. For information on the KV cache systems that the scheduler reads from and writes to, see [omlx/cache/paged_cache.py]() and [omlx/cache/prefix_cache.py]().

---

## Core Types

### `SchedulingPolicy`

[omlx/scheduler.py:906-911]()

```python
class SchedulingPolicy(Enum):
    FCFS = "fcfs"       # First-Come-First-Served (default)
    PRIORITY = "priority"
```

Under `FCFS`, requests are ordered by arrival time. Under `PRIORITY`, the `Request.priority` field (lower = higher priority) is used; ties break on arrival time [omlx/scheduler.py:1260-1264]().

Sources: [omlx/scheduler.py:906-911](), [omlx/scheduler.py:1260-1264]()

---

### `SchedulerConfig`

[omlx/scheduler.py:913-946]()

All tunable parameters are collected in this dataclass. They map to configuration settings in global server settings.

| Field | Default | Description |
|---|---|---|
| `max_num_seqs` | `256` | Maximum concurrent requests in the running batch |
| `max_num_batched_tokens` | `8192` | Maximum tokens processed per `step()` call |
| `policy` | `FCFS` | `FCFS` or `PRIORITY` |
| `completion_batch_size` | `32` | Decode batch size passed to `BatchGenerator` |
| `prefill_step_size` | `2048` | Tokens per prefill chunk (also limits boundary alignment) |
| `paged_cache_block_size` | `256` | Tokens per paged-cache block |
| `max_cache_blocks` | `None` | Auto-calculated from available memory when `None` |
| `initial_cache_blocks` | `256` | Starting pool size; grows dynamically |
| `paged_ssd_cache_dir` | `None` | Path for SSD-backed KV cache; `None` disables tiered caching |
| `model_name` | `""` | Model identifier used to isolate caches across models |
| `gc_cleanup_interval` | `0` | Steps between `gc.collect()` calls (`0` = disabled) |
| `mlx_cache_cleanup_interval` | `512` | Steps between `mx.clear_cache()` calls |

Sources: [omlx/scheduler.py:913-946](), [tests/test_scheduler.py:113-168]()

---

### `SchedulerOutput`

[omlx/scheduler.py:948-966]()

Returned by every call to `Scheduler.step()`.

| Field | Type | Description |
|---|---|---|
| `scheduled_request_ids` | `List[str]` | IDs scheduled in this step |
| `num_scheduled_tokens` | `int` | Total tokens submitted to the batch |
| `finished_request_ids` | `Set[str]` | IDs that completed in this step |
| `outputs` | `List[RequestOutput]` | Per-request token outputs |
| `has_work` | `bool` | Whether any generation was performed |

Sources: [omlx/scheduler.py:948-966]()

---

### `Request`, `RequestStatus`, `SamplingParams`, `RequestOutput`

[omlx/request.py:19-229]()

These types are defined in `omlx/request.py` and shared across the engine layer.

**`RequestStatus`** is an `IntEnum`:

| Value | Meaning |
|---|---|
| `WAITING` | In the waiting queue, not yet scheduled |
| `RUNNING` | Active in the `BatchGenerator` |
| `PREEMPTED` | Suspended (reserved for future use) |
| `FINISHED_STOPPED` | Hit an EOS or stop string |
| `FINISHED_LENGTH_CAPPED` | Reached `max_tokens` |
| `FINISHED_ABORTED` | Cancelled by caller |

**`Request`** holds all per-request state including `prompt_token_ids`, `output_token_ids`, `prompt_cache`, `remaining_tokens`, `cached_tokens`, and VLM-specific fields [omlx/request.py:111-176]().

Sources: [omlx/request.py:19-176](), [omlx/scheduler.py:906-966]()

---

## Scheduler Internal State

Diagram: Scheduler Component Architecture

```mermaid
classDiagram
    class Scheduler {
        +model Any
        +tokenizer Any
        +config SchedulerConfig
        +waiting deque
        +prefilling deque
        +running dict
        +requests dict
        +step() SchedulerOutput
        +add_request(request)
        +abort_request(request_id)
        +has_requests() bool
        +get_stats() dict
    }

    class _BoundarySnapshotBatchGenerator {
        +_boundary_block_size int
        +_prefill_boundary_callback Callable
        +_abort_check_callback Callable
        +_process_prompts(prompts)
        +_step(input_tokens, ...)
    }

    class BlockAwarePrefixCache {
        +fetch_cache(request_id, token_ids)
        +store_cache(request_id, token_ids, cache_states)
        +reconstruct_cache(block_table)
    }

    class PagedCacheManager {
        +delete_block_table(request_id)
    }

    Scheduler --> _BoundarySnapshotBatchGenerator : "batch_generator"
    Scheduler --> BlockAwarePrefixCache : "block_aware_cache"
    Scheduler --> PagedCacheManager : "paged_cache_manager"
```

Sources: [omlx/scheduler.py:1011-1059](), [omlx/scheduler.py:120-144]()

The `waiting` deque is the pending queue, while `running` is a `dict` keyed by `request_id` for $O(1)$ lookup [omlx/scheduler.py:1018-1020](). The `batch_generator` is initialized upon receiving the first batch of requests [omlx/scheduler.py:1026]().

---

## Request Lifecycle

Diagram: Request State Transition Flow

```mermaid
stateDiagram-v2
    [*] --> WAITING : "add_request()"
    WAITING --> RUNNING : "_schedule_waiting()"
    WAITING --> PREFILLING : "chunked_prefill"
    PREFILLING --> RUNNING : "prefill complete"
    WAITING --> FINISHED_ABORTED : "_process_pending_aborts()"
    RUNNING --> FINISHED_STOPPED : "EOS or stop string"
    RUNNING --> FINISHED_LENGTH_CAPPED : "max_tokens reached"
    RUNNING --> FINISHED_ABORTED : "_process_pending_aborts()"
    FINISHED_STOPPED --> [*] : "_cleanup_finished()"
    FINISHED_LENGTH_CAPPED --> [*] : "_cleanup_finished()"
    FINISHED_ABORTED --> [*] : "_cleanup_finished()"
```

### `add_request()`

When `add_request(request)` is called [omlx/scheduler.py:1137-1229]():
1. Checks for duplicate `request_id` values [omlx/scheduler.py:1140-1144]().
2. Tokenizes the prompt if `prompt_token_ids` is absent [omlx/scheduler.py:1146-1153]().
3. Queries `block_aware_cache.fetch_cache()` for prefix hits [omlx/scheduler.py:1162-1172]().
4. Appends the request to `self.waiting` and registers it in `self.requests` [omlx/scheduler.py:1225-1229]().

Sources: [omlx/scheduler.py:1137-1229](), [tests/test_scheduler.py:8-13]()

---

## The `step()` Method and Continuous Batching

Each iteration of the execution loop invokes `Scheduler.step()`.

Diagram: Scheduler Step Execution Flow

```mermaid
flowchart TD
    A["Scheduler.step()"] --> B["_process_pending_aborts()"]
    B --> C{"waiting or running non-empty?"}
    C -- "no" --> Z["return SchedulerOutput(has_work=False)"]
    C -- "yes" --> D["_schedule_waiting()"]
    D --> E["batch_generator.next()"]
    E --> F["collect RequestOutput per running request"]
    F --> G["_cleanup_finished()"]
    G --> H["return SchedulerOutput"]
```

Sources: [omlx/scheduler.py:1272-1407]()

### `_schedule_waiting()`
Pulls requests from `waiting` into `running` constrained by `max_num_seqs` and `max_num_batched_tokens` [omlx/scheduler.py:1231-1270]().

Sources: [omlx/scheduler.py:1231-1270]()

---

## Abort Handling

Abort is implemented as a deferred two-phase pattern:
1. **Phase 1 (Enqueue)**: `abort_request(request_id)` registers the ID in `_pending_abort_ids` [omlx/scheduler.py:1249-1254]().
2. **Phase 2 (Apply)**: At the beginning of `step()`, `_process_pending_aborts()` processes queued cancellations [omlx/scheduler.py:1274-1275]().

Sources: [omlx/scheduler.py:1249-1275]()

---

## KV Cache Integration and Boundary Snapshots

The scheduler interfaces with `PagedCacheManager` and `BlockAwarePrefixCache` to manage KV state. Non-sliceable cache structures (such as `ArraysCache` or `RotatingKVCache`) utilize snapshot capture points at block boundaries during prefill [omlx/scheduler.py:148-169]().

Sources: [omlx/scheduler.py:148-169](), [omlx/scheduler.py:968-1008]()

---

## Prefill Progress Tracking

oMLX uses `PrefillProgressTracker` to record token throughput and calculate ETA for active prefills without incurring GPU overhead [omlx/prefill_progress.py:17-91]().

```python
class PrefillProgressTracker:
    def update(self, request_id: str, processed: int, total: int, model_id: str, ...) -> None:
        ...
```

Sources: [omlx/prefill_progress.py:17-91]()

---

## Query and Statistics API

| Method | Returns | Description |
|---|---|---|
| `has_requests()` | `bool` | Returns `True` if active queues contain items |
| `get_num_waiting()` | `int` | Number of waiting requests |
| `get_num_running()` | `int` | Number of running requests |
| `get_request(request_id)` | `Optional[Request]` | Lookup request object |
| `reset()` | `None` | Clears all queues and resets the `BatchGenerator` |
| `get_stats()` | `dict` | Returns queue lengths and processing metrics |

Sources: [omlx/scheduler.py:1011-1059](), [tests/test_scheduler.py:11-13]()

---

# Page: Audio Engines (TTS, STT, STS)

# Audio Engines (TTS, STT, STS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/api/audio_models.py](omlx/api/audio_models.py)
- [omlx/api/audio_routes.py](omlx/api/audio_routes.py)
- [omlx/engine/sts.py](omlx/engine/sts.py)
- [omlx/engine/stt.py](omlx/engine/stt.py)
- [omlx/engine/tts.py](omlx/engine/tts.py)
- [tests/test_audio_discovery.py](tests/test_audio_discovery.py)
- [tests/test_audio_realtime.py](tests/test_audio_realtime.py)
- [tests/test_audio_sts.py](tests/test_audio_sts.py)
- [tests/test_audio_stt.py](tests/test_audio_stt.py)
- [tests/test_audio_tts.py](tests/test_audio_tts.py)

</details>



The oMLX audio system provides high-performance inference for speech-related tasks using the `mlx-audio` library [omlx/api/audio_routes.py:3-9](). It supports three primary modalities: Text-to-Speech (TTS), Speech-to-Text (STT), and Speech-to-Speech (STS) or audio processing [omlx/api/audio_routes.py:5-8](). These engines integrate directly into the global `EnginePool`, allowing for automatic model loading, LRU-based eviction, and memory management alongside LLM and VLM engines [omlx/api/audio_routes.py:85-98]().

## Overview and EnginePool Integration

Audio engines in oMLX are categorized as non-streaming engines because they typically process audio in a single forward pass or a series of discrete segments rather than token-by-token transformer generation [omlx/engine/tts.py:78-87](), [omlx/engine/stt.py:5-11](), [omlx/engine/sts.py:5-10](). They inherit from `BaseNonStreamingEngine` [omlx/engine/tts.py:24](), [omlx/engine/stt.py:25](), [omlx/engine/sts.py:31]().

### Natural Language to Code Entity Space: Audio Architecture

The following diagram maps natural language capabilities to their concrete code entities within the oMLX codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["Text-to-Speech / Speech-to-Text / Speech-to-Speech"]"
        NL_TTS["Text-to-Speech Generation"]
        NL_STT["Speech Transcription"]
        NL_STS["Audio Enhancement & Separation"]
    end

    subgraph "CodeEntitySpace [omlx/engine/]"
        CE_TTS["TTSEngine [omlx/engine/tts.py:78]"]
        CE_STT["STTEngine [omlx/engine/stt.py:12]"]
        CE_STS["STSEngine [omlx/engine/sts.py:3]"]
        CE_POOL["_get_engine_pool() [omlx/api/audio_routes.py:86]"]
    end

    NL_TTS --> CE_POOL
    NL_STT --> CE_POOL
    NL_STS --> CE_POOL
    CE_POOL --> CE_TTS
    CE_POOL --> CE_STT
    CE_POOL --> CE_STS
```
Sources: [omlx/api/audio_routes.py:86-98](), [omlx/engine/tts.py:78-88](), [omlx/engine/stt.py:3-12](), [omlx/engine/sts.py:3-10]()

---

## Text-to-Speech (TTS) Engine

The `TTSEngine` handles speech synthesis, wrapping `mlx-audio` TTS models and exposing an asynchronous `synthesize` method [omlx/engine/tts.py:78-88]().

### Key Features and Implementation
- **Model Loading and Fallbacks**: Models are loaded via `mlx_audio.tts.utils.load_model` on the global MLX executor [omlx/engine/tts.py:139-168](). If strict weight loading fails due to `mlx-audio` quantization shape sanitization bugs, the engine retries with `strict=False` [omlx/engine/tts.py:148-165]().
- **Kokoro Language Inference**: The helper function `_infer_kokoro_lang_code` automatically infers the G2P `lang_code` for Kokoro models based on the voice naming convention (e.g., `zf_xiaoxiao` maps to `z` for Chinese) [omlx/engine/tts.py:35-48]().
- **Preset Voice Filtering**: `_accepts_preset_voice` checks whether a model (such as Qwen3-TTS Base checkpoints) has an empty preset speaker table, preventing invalid voice parameter forwarding [omlx/engine/tts.py:50-58]().
- **Native Streaming**: The engine inspects model generate signatures for `stream` and `streaming_interval` to determine support for native audio chunk streaming [omlx/engine/tts.py:113-124]().
- **PCM Conversion**: Standard outputs are converted to PCM bytes, clipped to `[-1.0, 1.0]`, and scaled to `int16` [omlx/engine/tts.py:103-106]().

Sources: [omlx/engine/tts.py:28-187](), [omlx/api/audio_routes.py:207-220]()

---

## Speech-to-Text (STT) Engine

The `STTEngine` provides audio transcription capabilities for models like Whisper, Qwen3-ASR, and Parakeet [omlx/engine/stt.py:3-11]().

### Language Normalization and Prompt Biasing
STT backends differ in language requirements. `_normalize_stt_generate_language` maps ISO language codes (`zh`, `en`) to full lowercase names (`chinese`, `english`) for models like Qwen3-ASR [omlx/engine/stt.py:34-79](). Additionally, `_map_stt_prompt_kwargs` maps OpenAI-compatible `prompt` fields onto backend-specific biasing hooks such as `system_prompt` or `initial_prompt` [omlx/engine/stt.py:121-150]().

### Audio Preprocessing and Segmentation
- **Upload Restrictions**: Multipart uploads via `/v1/audio/transcriptions` enforce size caps via `_max_audio_upload_bytes()` [omlx/api/audio_routes.py:138-153]() and `_read_upload()` [omlx/api/audio_routes.py:155-174]().
- **Container Remapping**: Video container extensions (e.g., `.mp4`, `.mkv`, `.mov`) are automatically remapped to `.m4a` to ensure `ffmpeg` compatibility within `mlx-audio` [omlx/api/audio_routes.py:74-79]().
- **Audio Segmenting**: `_split_audio_segments` splits long audio samples into windows (default 30 seconds) anchored at low-energy frames to prevent mid-word cuts [omlx/engine/stt.py:184-214]().
- **Processor Validation**: `_validate_stt_processor` fails fast with actionable error hints if Whisper-family checkpoints lack a valid `preprocessor_config.json` [omlx/engine/stt.py:88-175]().

Sources: [omlx/api/audio_routes.py:51-79](), [omlx/engine/stt.py:34-175](), [omlx/engine/stt.py:184-214]()

---

## Speech-to-Speech & Processing (STS) Engine

The `STSEngine` handles complex audio tasks, including speech enhancement, noise removal, and text-guided sound separation [omlx/engine/sts.py:3-16]().

### Supported Model Families
Model detection is governed by `_detect_sts_family`, which checks `config.json` metadata (`model_type` and `architectures`) prior to falling back on string heuristics [omlx/engine/sts.py:54-100]().

| Family | Task | Implementation Class / Loader |
| :--- | :--- | :--- |
| `deepfilternet` | Noise Removal / Speech Enhancement | `DeepFilterNetModel` [omlx/engine/sts.py:107-112]() |
| `mossformer2` | Speech Enhancement | `MossFormer2SEModel` [omlx/engine/sts.py:115-119]() |
| `sam_audio` | Text-guided Sound Separation | `SAMAudio` [omlx/engine/sts.py:122-126]() |
| `lfm2` | Multimodal Speech-to-Speech Generation | `LFM2AudioModel` & `LFM2AudioProcessor` [omlx/engine/sts.py:129-135]() |

Sources: [omlx/engine/sts.py:38-143]()

---

## API Endpoints and Request Schemas

The audio API layer (`omlx/api/audio_routes.py`) exposes OpenAI-compatible REST endpoints [omlx/api/audio_routes.py:5-9]() backed by Pydantic schemas defined in `omlx/api/audio_models.py` [omlx/api/audio_models.py:3-8]().

### Natural Language to Code Entity Space: API Request Routing

The following diagram maps user-facing audio endpoint requests to their respective Pydantic validation models and internal execution functions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["API REST Endpoints"]"
        REQ_TTS["Text-to-Speech Request [/v1/audio/speech]"]
        REQ_STT["Transcription Request [/v1/audio/transcriptions]"]
        REQ_STS["Audio Processing Request [/v1/audio/process]"]
    end

    subgraph "CodeEntitySpace [omlx/api/]"
        MOD_TTS["AudioSpeechRequest [omlx/api/audio_models.py:32]"]
        MOD_STT["AudioTranscriptionRequest [omlx/api/audio_models.py:15]"]
        MOD_STS["AudioProcessRequest [omlx/api/audio_models.py:53]"]
        ROUTE_HANDLER["audio_routes.router [omlx/api/audio_routes.py:41]"]
    end

    REQ_TTS --> MOD_TTS --> ROUTE_HANDLER
    REQ_STT --> MOD_STT --> ROUTE_HANDLER
    REQ_STS --> MOD_STS --> ROUTE_HANDLER
```
Sources: [omlx/api/audio_routes.py:41](), [omlx/api/audio_models.py:15-58]()

- **`POST /v1/audio/speech`**: Accepts `AudioSpeechRequest` [omlx/api/audio_models.py:32-51]() and returns synthesized audio streams or files conforming to `_SPEECH_RESPONSE_FORMATS` (`wav`, `mp3`, `opus`, `flac`, `pcm`) [omlx/api/audio_routes.py:66-72]().
- **`POST /v1/audio/transcriptions`**: Accepts `AudioTranscriptionRequest` [omlx/api/audio_models.py:15-23]() via multipart form upload, yielding `AudioTranscriptionResponse` payloads [omlx/api/audio_models.py:25-30]().
- **`POST /v1/audio/process`**: Accepts `AudioProcessRequest` [omlx/api/audio_models.py:53-60]() alongside uploaded files for STS and speech enhancement tasks [omlx/api/audio_routes.py:8]().
- **Realtime WebSocket Endpoint**: Handled by `realtime_router` for in-band authenticated websocket streams [omlx/api/audio_routes.py:43-48]().

Sources: [omlx/api/audio_routes.py:5-48](), [omlx/api/audio_models.py:15-60]()

---

# Page: External Engines (Splash and GGUF)

# External Engines (Splash and GGUF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/Net/DTO/HFTaskDTO.swift](apps/omlx-mac/Sources/Net/DTO/HFTaskDTO.swift)
- [docs/Splash.md](docs/Splash.md)
- [omlx/_hf_download_worker.py](omlx/_hf_download_worker.py)
- [omlx/admin/hf_downloader.py](omlx/admin/hf_downloader.py)
- [omlx/admin/ms_downloader.py](omlx/admin/ms_downloader.py)
- [omlx/engine/splash.py](omlx/engine/splash.py)
- [omlx/gguf.py](omlx/gguf.py)
- [tests/test_hf_downloader.py](tests/test_hf_downloader.py)
- [tests/test_ms_downloader.py](tests/test_ms_downloader.py)
- [tests/test_splash_engine.py](tests/test_splash_engine.py)

</details>



## Purpose and Scope
This document covers the implementation of external inference engines within oMLX, focusing specifically on `SplashEngine` (`omlx/engine/splash.py`) and GGUF checkpoint discovery and preparation (`omlx/gguf.py`). External engines allow oMLX to delegate model inference to separate, optimized binaries (such as `splash` and `splash-m1`) running in isolated processes, while maintaining full integration with oMLX's API server, scheduling, and model lifecycle management.

---

## 1. Splash Engine Architecture & Process Lifecycle

The `SplashEngine` class manages the lifecycle of an external Splash server process [omlx/engine/splash.py](). Instead of loading weights in-process via MLX, oMLX spawns the `splash serve` executable on a loopback port with a secure randomly generated API key passed via environment variables [docs/Splash.md]().

`SplashBinary` discovers and validates installed binaries, adapting to different Apple Silicon architectures [omlx/engine/splash.py:160-187] (`splash` for M3+ and `splash-m1` for M1/M2 chips).

```mermaid
graph TD
    subgraph "Natural Language Space: oMLX Server Process"
        A["Model Load Request"] --> B["SplashEngine.start()"]
        B --> C["stage_model() Private HF Cache"]
        C --> D["subprocess.Popen(splash serve)"]
    end
    subgraph "Code Entity Space"
        B -->|"Calls"| E["SplashEngine omlx/engine/splash.py"]
        C -->|"Executes"| F["stage_model omlx/engine/splash.py"]
        D -->|"Spawns Process"| G["Watchdog Shell & splash serve"]
    end
```

Sources: [omlx/engine/splash.py:160-187](), [docs/Splash.md]()

The engine runs within a process group monitored by a lightweight watchdog shell [docs/Splash.md](). If the parent oMLX server terminates unexpectedly (e.g., via `kill -9`), the watchdog automatically reaps and shuts down the Splash process within two seconds [docs/Splash.md]().

Sources: [docs/Splash.md]()

---

## 2. Model Staging and Private HF Hub Cache

Splash expects models to be organized within a Hugging Face hub cache layout using repository IDs [docs/Splash.md](). The `stage_model` function creates a private staging directory under `<base path>/splash/hub` [omlx/engine/splash.py:54](), constructing a snapshot composed of symbolic links pointing back to the core model files in oMLX's model storage [docs/Splash.md]().

```mermaid
graph TD
    subgraph "Natural Language Space: Staging Pipeline"
        H1["Source Model Directory"] --> H2["stage_model()"]
        H2 --> H3["Private HF Hub Cache"]
        H3 --> H4["splash serve --offline"]
    end
    subgraph "Code Entity Space"
        H2 -->|"Defined in"| H5["stage_model omlx/engine/splash.py"]
        H3 -->|"Builds Symlinks"| H6["SplashTarget omlx/engine/splash.py"]
        H4 -->|"Passes Path"| H7["SplashEngine.start() omlx/engine/splash.py"]
    end
```

Sources: [omlx/engine/splash.py:54](), [docs/Splash.md]()

When serving GGUF models, the staging directory includes the target `.gguf` binary, associated vision projectors (`mmproj-*.gguf`), and tokenizer configurations derived directly from the file headers [docs/Splash.md](). Splash is launched with `--offline`, ensuring it operates entirely on the staged local symlinks without network access [docs/Splash.md](). DFlash2 speculative decoding draft models are passed simultaneously using the `--draft-model` flag [docs/Splash.md]().

Sources: [docs/Splash.md]()

---

## 3. GGUF Checkpoint Discovery and Preparation

oMLX processes GGUF files exclusively through external engines [omlx/gguf.py:4-7](). The `omlx/gguf.py` module scans model directories for monolithic `.gguf` files as well as split variants structured within variant-named folders (e.g., `VARIANT/model-00001-of-00002.gguf`) [omlx/gguf.py:41-186]().

```mermaid
graph TD
    subgraph "Natural Language Space: GGUF Discovery"
        G1["Model Folder Scan"] --> G2["find_models()"]
        G2 --> G3["Header Parsing & config.json"]
        G3 --> G4["Virtual Model Registration"]
    end
    subgraph "Code Entity Space"
        G2 -->|"Defined in"| G5["find_models omlx/gguf.py"]
        G3 -->|"Parses Header"| G6["GgufModel omlx/gguf.py"]
        G4 -->|"Exposes Model"| G7["EnginePool omlx/engine_pool.py"]
    end
```

Sources: [omlx/gguf.py:41-227](), [omlx/engine_pool.py]()

For each discovered GGUF file or split set, oMLX provisions a generated configuration directory under `<base path>/gguf` [omlx/gguf.py:4-7](). This directory contains:
* A `config.json` synthesized from the GGUF binary header metadata [omlx/gguf.py:4-7]().
* Symlinks pointing to the primary GGUF files and matched vision projectors (`mmproj`) [omlx/gguf.py:4-7]().
* Extracted tokenizer specifications (such as BPE parameters for Qwen profiles) [omlx/gguf.py:9-11]().

Sources: [omlx/gguf.py:4-12](), [docs/Splash.md]()

---

## 4. Configuration and Parameter Mapping

`SplashEngine` translates oMLX model configurations and global integration settings into appropriate command-line arguments and request-level parameters for the Splash process [docs/Splash.md]().

| oMLX Setting / Parameter | Splash CLI Flag / Field | Description |
| :--- | :--- | :--- |
| Model's maximum context window | `--max-context` | Caps context size at 256K tokens; refuses start if memory limits are exceeded [docs/Splash.md]() |
| Integrations memory limit | `--max-memory` | Restricts VRAM allocation footprint [docs/Splash.md]() |
| KV cache precision | `--kv-format` | Configures quantization format for key-value states [docs/Splash.md]() |
| SSD Cache size | `--max-cache-disk` | Offloads inactive blocks to disk under `<SSD cache dir>/splash/` [docs/Splash.md]() |
| ANE Prefill toggle | `--disable-ane` | Controls Apple Neural Engine prefill acceleration [docs/Splash.md]() |
| Reasoning Effort / Thinking | `reasoning_effort` | Maps thinking budgets and reasoning tags (`none`, `low`, `medium`, `high`, etc.) [omlx/engine/splash.py:93-96](), [docs/Splash.md]() |

Sources: [omlx/engine/splash.py:93-96](), [docs/Splash.md]()

---

# Page: Tiered KV Cache System

# Tiered KV Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/boundary_snapshot_store.py](omlx/cache/boundary_snapshot_store.py)
- [omlx/cache/paged_cache.py](omlx/cache/paged_cache.py)
- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [omlx/cache/vision_feature_cache.py](omlx/cache/vision_feature_cache.py)
- [omlx/integrations/dsh.py](omlx/integrations/dsh.py)
- [tests/test_boundary_snapshot_store.py](tests/test_boundary_snapshot_store.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_paged_cache.py](tests/test_paged_cache.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)
- [tests/test_vision_feature_cache.py](tests/test_vision_feature_cache.py)

</details>



This page describes the three-tier KV cache architecture in oMLX. This system enables high-performance inference on Apple Silicon by managing attention states across GPU memory, host RAM, and SSD storage. It supports block-level prefix reuse and persistent context that survives server restarts.

For detailed technical specifications of the components, see the following child pages:
- [Paged Cache Manager](#6.1) — Block-based memory management with copy-on-write semantics and rotating window support, including the `TieredCacheManager` and `HybridCache` configurations.
- [SSD Cache Persistence](#6.2) — Offloading cache blocks to disk in `safetensors` format with background I/O and hash-based subdirectory structures.
- [Block-Aware Prefix Cache](#6.3) — Prefix matching logic, hit detection, and integration with tiered storage layers.
- [Cache Corruption Recovery](#6.4) — Error detection and automatic retry mechanisms for handling cache corruption during generation, plus cache observability counters.

---

## Overview

oMLX implements a tiered caching strategy optimized for the unified memory architecture of macOS. Unlike standard inference engines that discard KV states after a request, oMLX treats the KV cache as a persistent, content-addressed database of model states.

**Key Architecture Tiers:**

| Tier | Location | Entity | Role |
|---|---|---|---|
| **L1: GPU/RAM** | Unified Memory | `PagedCacheManager` | Manages block metadata and active request tables. In "paged SSD-only" mode, it stores metadata while cache data resides on SSD. |
| **L2: Hot RAM** | Host RAM | `PagedSSDCacheManager` | An in-memory LRU tier (look-aside buffer) that prevents redundant SSD reads for recently accessed blocks. |
| **L3: Cold SSD** | Disk | `PagedSSDCacheManager` | Permanent storage using `.safetensors` files, enabling context persistence across restarts. |

Sources: [omlx/cache/paged_cache.py:15-26](), [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/cache/prefix_cache.py:157-188]()

---

## High-Level Architecture

The following diagram illustrates how the different cache entities interact with the inference engine and the physical storage layers, bridging the natural language concepts to their underlying code entities.

**Figure: Tiered Cache Composition and Code Entities**

```mermaid
graph TD
    subgraph "Inference Engine Layer"
        SCHED["Scheduler\n(omlx/scheduler.py)"]
        BGEN["BatchGenerator\n(omlx/batch_generator.py)"]
    end

    subgraph "Prefix & Logic Layer"
        BAPC["BlockAwarePrefixCache\n(omlx/cache/prefix_cache.py)"]
    end

    subgraph "Storage & Metadata Layer"
        PCM["PagedCacheManager\n(omlx/cache/paged_cache.py)"]
        PSCM["PagedSSDCacheManager\n(omlx/cache/paged_ssd_cache.py)"]
        BSS["BoundarySnapshotSSDStore\n(omlx/cache/boundary_snapshot_store.py)"]
        HOT["Hot Cache\n(OrderedDict)"]
        SSD["SSD Files\n(.safetensors)"]
    end

    SCHED -->|Coordinates| BAPC
    BGEN -->|Loads Blocks| BAPC
    BAPC -->|Metadata Queries| PCM
    BAPC -->|Data I/O| PSCM
    BAPC -->|Non-sliceable Snapshots| BSS
    PSCM -->|LRU Tiering| HOT
    PSCM -->|Background Writes| SSD
    BSS -->|Temporary Storage| SSD
```

Sources: [omlx/cache/prefix_cache.py:190-205](), [omlx/cache/paged_ssd_cache.py:203-215](), [omlx/cache/boundary_snapshot_store.py:116-130](), [omlx/cache/prefix_cache.py:157-188]()

---

## Sub-Topics and Child Pages

### 6.1 Paged Cache Manager

The `PagedCacheManager` handles block-based memory management inspired by vLLM's block pool architecture, adapted for MLX on Apple Silicon. It manages physical blocks, reference counts, and copy-on-write (COW) semantics to enable efficient prefix sharing across concurrent requests. For models combining standard attention with recurrent or state-space layers, the `TieredCacheManager` and `HybridCache` configurations coordinate mixed cache types.

For full implementation details, see [Paged Cache Manager](#6.1).

Sources: [omlx/cache/paged_cache.py:1-26](), [omlx/cache/paged_cache.py:133-154]()

---

### 6.2 SSD Cache Persistence

To support massive context windows and long-term session recovery, the `PagedSSDCacheManager` offloads inactive cache blocks to disk. Blocks are serialized into `.safetensors` format using hash-based subdirectories for filesystem scalability. A background writer thread handles asynchronous I/O with bounded memory queues, ensuring that disk serialization does not block the main inference loop.

For full implementation details, see [SSD Cache Persistence](#6.2).

Sources: [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/cache/paged_ssd_cache.py:61-75]()

---

### 6.3 Block-Aware Prefix Cache

The `BlockAwarePrefixCache` connects request prompts to cached prefix blocks via content-based chain hashing (`compute_block_hash`). It inspects prompt token sequences, detects cache hits across the hot RAM and cold SSD layers, and reconstructs valid cache structures for the inference engine.

For full implementation details, see [Block-Aware Prefix Cache](#6.3).

Sources: [omlx/cache/prefix_cache.py:3-7](), [omlx/cache/paged_cache.py:84-126]()

---

### 6.4 Cache Corruption Recovery

During long-running generation or under storage constraints, cache files or tensor buffers may experience corruption. oMLX implements robust error detection (such as checksum validation and Metal command buffer verification) paired with automatic retry mechanisms and fallback paths to maintain serving stability. Detailed observability counters track hit/miss ratios, write drops, and recovery events.

For full implementation details, see [Cache Corruption Recovery](#6.4).

Sources: [omlx/utils/fatal.py:18-20](), [omlx/cache/stats.py:197-225]()

---

# Page: Paged Cache Manager

# Paged Cache Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/boundary_snapshot_store.py](omlx/cache/boundary_snapshot_store.py)
- [omlx/cache/paged_cache.py](omlx/cache/paged_cache.py)
- [omlx/cache/pooling_delta.py](omlx/cache/pooling_delta.py)
- [omlx/cache/type_handlers.py](omlx/cache/type_handlers.py)
- [omlx/cache/vision_feature_cache.py](omlx/cache/vision_feature_cache.py)
- [omlx/integrations/dsh.py](omlx/integrations/dsh.py)
- [omlx/patches/deepseek_v4/cache_handlers.py](omlx/patches/deepseek_v4/cache_handlers.py)
- [tests/test_boundary_snapshot_store.py](tests/test_boundary_snapshot_store.py)
- [tests/test_cache_ntuple_state.py](tests/test_cache_ntuple_state.py)
- [tests/test_cache_type_handlers.py](tests/test_cache_type_handlers.py)
- [tests/test_hybrid_cache.py](tests/test_hybrid_cache.py)
- [tests/test_paged_cache.py](tests/test_paged_cache.py)
- [tests/test_pooling_cache_delta.py](tests/test_pooling_cache_delta.py)
- [tests/test_qwen4_qsa_position_reconstruction.py](tests/test_qwen4_qsa_position_reconstruction.py)
- [tests/test_v4_multi_session.py](tests/test_v4_multi_session.py)
- [tests/test_vision_feature_cache.py](tests/test_vision_feature_cache.py)

</details>



The `PagedCacheManager` provides block-based memory management for the GPU-resident KV cache in oMLX, implementing vLLM-style paged attention adapted for Apple Silicon [omlx/cache/paged_cache.py:4-14](). It manages fixed-size block allocations, reference counting for prefix sharing, Copy-on-Write (COW) semantics, and rotating window support via `ModelCacheConfig` and hybrid cache handlers [omlx/cache/paged_cache.py:15-21](), [omlx/cache/hybrid_cache.py:26-33]().

Sources: [omlx/cache/paged_cache.py:4-23](), [omlx/cache/hybrid_cache.py:26-33]()

---

## Core Data Structures and Allocation Architecture

The memory layout managed by `PagedCacheManager` relies on physical block definitions and O(1) tracking structures.

### `CacheBlock` and `FreeKVCacheBlockQueue`
Each block of tokens is modeled by `CacheBlock`, which stores physical tracking data such as its index (`block_id`), reference count (`ref_count`), content hash (`block_hash`), and access timestamps [omlx/cache/paged_cache.py:133-169](). Free blocks are organized in `FreeKVCacheBlockQueue`, a doubly linked list maintaining an LRU eviction order with O(1) allocation and deallocation operations [omlx/cache/paged_cache.py:6-14]().

**Diagram: Block Pool and Mapping Relationships**
```mermaid
graph TD
    subgraph "omlx/cache/paged_cache.py"
        PCM["PagedCacheManager"] --> FBQ["FreeKVCacheBlockQueue"]
        PCM --> BTM["BlockHashToBlockMap"]
        FBQ --> CB1["CacheBlock id=0"]
        FBQ --> CB2["CacheBlock id=1"]
        BTM -->|"BlockHash"| CB1
        PCM --> BT["BlockTable req_id"]
        BT --> CB1
    end
```
Sources: [omlx/cache/paged_cache.py:133-230](), [omlx/cache/paged_cache.py:344-443]()

---

## Copy-on-Write (COW) Semantics

To support branching workloads, beam search, and prompt sharing across parallel request streams, `PagedCacheManager` uses reference-counted block tables with Copy-on-Write (COW) semantics.

When a request is forked via `fork_block_table`, existing blocks shared by the prefix have their `ref_count` incremented rather than duplicated in memory [omlx/cache/paged_cache.py:657-674](). When an inference step modifies tokens within a shared block, `allocate_block` detects that `ref_count > 1`, decrements the old block's reference, and allocates a new unshared physical block for the mutating sequence [omlx/cache/paged_cache.py:488-510]().

Sources: [omlx/cache/paged_cache.py:488-510](), [omlx/cache/paged_cache.py:657-674]()

---

## Hybrid Cache and Rotating Window Configuration

For models with mixed cache types (such as models combining standard attention with sliding windows or recurrent state paths like Qwen3 or DeepSeek V4), oMLX relies on `ModelCacheConfig` and a registry of `CacheTypeHandler` instances [omlx/cache/hybrid_cache.py:26-33](), [omlx/cache/type_handlers.py:29-41]().

### Rotating Windows and Padding
`RotatingKVCacheHandler` manages fixed-size circular buffer caches that do not support arbitrary token-level block slicing [tests/test_cache_ntuple_state.py:48-59](). When restoring prefixes for hybrid models containing `RotatingKVCache` layers, `BlockAwarePrefixCache` uses `_apply_window_padding` to adjust matched block counts based on the maximum sliding window size [omlx/cache/hybrid_cache.py:56-143]().

**Diagram: Hybrid Cache Dispatch and Configuration**
```mermaid
graph TD
    subgraph "omlx/cache"
        MCC["ModelCacheConfig"] -->|"from_cache_list"| CTH["CacheTypeHandler"]
        CTH --> RKH["RotatingKVCacheHandler"]
        CTH --> KVH["KVCacheHandler"]
        MCC -->|"_apply_window_padding"| BAPC["BlockAwarePrefixCache"]
    end
```
Sources: [omlx/cache/hybrid_cache.py:26-143](), [omlx/cache/type_handlers.py:29-80](), [tests/test_cache_ntuple_state.py:48-59]()

---

## Chain Hashing and Prefix Caching

Prefix deduplication relies on `compute_block_hash`, which builds a SHA-256 chain hash incorporating the model name, the parent block's hash, local token IDs, and optional extra keys [omlx/cache/paged_cache.py:84-125]().

For Vision-Language Models, `resolve_block_extra_keys` assigns multimodal cache keys (salts) to specific token boundaries, ensuring prompt prefixes with different image inputs are correctly isolated in the `BlockHashToBlockMap` [omlx/cache/paged_cache.py:45-76](), [tests/test_paged_cache.py:88-128]().

Sources: [omlx/cache/paged_cache.py:45-125](), [tests/test_paged_cache.py:88-128]()

---

# Page: SSD Cache Persistence

# SSD Cache Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)

</details>



## Purpose and Scope

This page documents `PagedSSDCacheManager` and its supporting types defined in `[omlx/cache/paged_ssd_cache.py]()`, which implement the **cold (SSD) tier** of oMLX's tiered KV cache. Blocks evicted from GPU memory are serialized as safetensors files on local storage, allowing effective cache sizes far larger than available GPU RAM and enabling context survival across server restarts.

For the GPU-resident block allocator (hot tier) that calls into this module, see [Paged Cache Manager](). For the prefix-sharing layer built on top of both tiers, see [Block-Aware Prefix Cache]().

Sources: `[omlx/cache/paged_ssd_cache.py:3-15]()`, `[omlx/cache/prefix_cache.py:3-6]()`

---

## Architecture Overview

The SSD cache operates as a block-addressed, content-hashed file store managed by `[omlx/cache/paged_ssd_cache.py:PagedSSDCacheManager]()`. Each block is identified by a SHA-256 hash derived from its token content and stored as an individual safetensors file. An in-memory index (`[omlx/cache/paged_ssd_cache.py:PagedSSDCacheIndex]()`) provides $O(1)$ lookups and LRU eviction. An optional in-process raw-bytes buffer (`_hot_cache`) acts as a write-back sub-tier, deferring disk I/O until memory pressure forces eviction or `close()` is called.

**Component diagram: PagedSSDCacheManager System Mapping**

```mermaid
classDiagram
    class CacheManager {
        <<ABC>>
        +fetch(key) Tuple
        +evict(key) bool
        +size int
        +max_size int
    }
    class PagedSSDCacheManager {
        -_cache_dir: Path
        -_max_size: int
        -_index: PagedSSDCacheIndex
        -_hot_cache: OrderedDict
        -_hot_cache_enabled: bool
        -_hot_cache_max_bytes: int
        -_write_queue: Queue
        -_writer_thread: Thread
        -_stats: PagedSSDCacheStats
        +save_block(block_hash, cache_data, token_count, ...) bool
        +load_block(block_hash) List
        +load_block_with_metadata(block_hash) Tuple
        +has_block(block_hash) bool
        +delete_block(block_hash) bool
        +enforce_size_limit() int
        +get_stats() PagedSSDCacheStats
        +close() None
        -_writer_loop() None
    }
    class PagedSSDCacheIndex {
        -_index: Dict
        -_lru: OrderedDict
        -_total_size: int
        -_max_size: int
        -_lock: RLock
        +add(metadata) None
        +get(block_hash) PagedSSDBlockMetadata
        +remove(block_hash) PagedSSDBlockMetadata
        +touch(block_hash) None
        +evict_until_size(target_size) List
    }
    class PagedSSDBlockMetadata {
        +block_hash: bytes
        +file_path: Path
        +file_size: int
        +token_count: int
        +created_at: float
        +last_access: float
        +num_layers: int
        +model_name: str
        +touch() None
        +to_dict() Dict
        +from_dict(data) PagedSSDBlockMetadata
    }
    CacheManager <|-- PagedSSDCacheManager
    PagedSSDCacheManager --> PagedSSDCacheIndex : "_index"
    PagedSSDCacheIndex --> PagedSSDBlockMetadata : "stores"
```

Sources: `[omlx/cache/paged_ssd_cache.py:504-585]()`, `[omlx/cache/paged_ssd_cache.py:342-501]`, `[omlx/cache/paged_ssd_cache.py:268-339]()`

---

## Directory Layout and Persistence

On initialization, `[omlx/cache/paged_ssd_cache.py:PagedSSDCacheManager._init_directories]()` creates 16 single-character subdirectories (`0`–`9`, `a`–`f`) under `cache_dir`. Each block file is placed in the subdirectory matching the first hex character of its block hash, distributing files evenly and avoiding performance degradation in large flat directories.

`_get_file_path(block_hash)` computes the path as:
`{cache_dir}/{hash_hex[0]}/{hash_hex}.safetensors`

**File layout diagram: DirectoryStructureMapping**

```mermaid
graph TD
    root["cache_dir"]
    root --> d0["0/"]
    root --> d1["1/"]
    root --> da["a/"]
    root --> db["b/"]
    root --> dotdot["..."]
    root --> df["f/"]
    da --> file1["abc123...def.safetensors"]
    da --> file2["a01234...cde.safetensors"]
    d0 --> file3["012345...abc.safetensors"]
```

At startup, `_scan_existing_files()` walks all subdirectories and reads file metadata on every `.safetensors` file, re-populating `_index` from disk so the cache survives process restarts.

Sources: `[omlx/cache/paged_ssd_cache.py:715-768]`, `[omlx/cache/paged_ssd_cache.py:770-824]()`

---

## Safetensors Serialization

Safetensors files are written **without any `mx`/Metal API calls** in the background writer thread, enabling safe cross-thread I/O. The pipeline splits work between the inference thread and the background thread:

| Step | Thread | Function |
|---|---|---|
| Materialize lazy arrays | Inference thread | `mx.eval(*arrays.values())` |
| Extract raw bytes from evaluated arrays | Inference thread | `[omlx/cache/paged_ssd_cache.py:_extract_tensor_bytes]()` |
| Write safetensors file | Background thread | `[omlx/cache/paged_ssd_cache.py:_write_safetensors_no_mx]()` |

`_extract_tensor_bytes()` returns `(raw_bytes, dtype_str, shape)`. For `bfloat16` arrays, it uses a `uint16` view since Python's buffer protocol does not support `bfloat16` directly. The dtype is recorded accordingly in the safetensors header metadata.

`_write_safetensors_no_mx()` directly constructs the safetensors binary format, including an 8-byte length header and a JSON metadata header.

Sources: `[omlx/cache/paged_ssd_cache.py:206-252]`, `[omlx/cache/paged_ssd_cache.py:255-306]`, `[omlx/cache/paged_ssd_cache.py:169-203]()`

---

## Write Path (Non-Blocking Saves)

`[omlx/cache/paged_ssd_cache.py:PagedSSDCacheManager.save_block]()` returns almost immediately, deferring disk I/O to the background thread. Tensor bytes are extracted on the calling (inference) thread before enqueuing.

**`save_block` flow diagram: SavePathExecution**

```mermaid
flowchart TD
    A["save_block"] --> B{"AlreadyInIndexOrHotCache"}
    B -- "Yes" --> C["touchAndReturnTrue"]
    B -- "No" --> D{"hot_cache_enabled"}
    D -- "No" --> E{"writeQueueFull"}
    E -- "Yes" --> F["returnFalseDrop"]
    E -- "No" --> G["enforceSizeLimitForNewBlock"]
    G --> H["mxEvalOnInferenceThread"]
    H --> I["_extract_tensor_bytes"]
    I --> J["EstimateFileSize"]
    J --> K["CreatePagedSSDBlockMetadata"]
    K --> L["StoreInHotCacheTemp"]
    L --> M["AddToIndex"]
    M --> N["_write_queue.put_nowait"]
    N --> O["returnTrue"]
    D -- "Yes" --> H2["mxEvalOnInferenceThread"]
    H2 --> I2["_extract_tensor_bytes"]
    I2 --> K2["CreatePagedSSDBlockMetadata"]
    K2 --> P["_hot_cache_put"]
    P --> Q{"HotCacheOverCapacity"}
    Q -- "Yes" --> R["EvictLRUEntryAndEnqueue"]
    R --> S["returnTrue"]
    Q -- "No" --> S
```

The `_MAX_PENDING_WRITES` queue depth is computed at import time based on system RAM via `[omlx/cache/paged_ssd_cache.py:_compute_max_pending_writes]()`.

Sources: `[omlx/cache/paged_ssd_cache.py:901-1070]`, `[omlx/cache/paged_ssd_cache.py:97-146]()`

---

## Background Writer (`_writer_loop`)

A single daemon thread (`ssd-cache-writer`) runs `_writer_loop()` continuously. It drains `_write_queue` one item at a time:

1. Write tensor data to a temporary file `{stem}_tmp.safetensors` using `[omlx/cache/paged_ssd_cache.py:_write_safetensors_no_mx]()`.
2. Atomically rename the temp file to the final path with `os.rename()`.
3. Update the in-memory index with the actual file size.
4. If hot cache is disabled, remove the block from the temporary `_hot_cache` buffer.

**Background writer thread diagram: BackgroundWriterExecution**

```mermaid
sequenceDiagram
    participant IT as "Inference Thread"
    participant WQ as "_write_queue (Queue)"
    participant WT as "_writer_loop (Thread)"
    participant FS as "Filesystem"
    participant IX as "_index (PagedSSDCacheIndex)"

    IT->>IX: "add(block_metadata) [optimistic]"
    IT->>WQ: "put_nowait((hash, tensors_raw, metadata, path))"
    IT-->>IT: "return True immediately"
    WT->>WQ: "get(timeout=1.0)"
    WT->>FS: "_write_safetensors_no_mx(tmp_path, tensors_raw, metadata)"
    WT->>FS: "os.rename(tmp_path, final_path)"
    WT->>IX: "update_file_size(hash, actual_size)"
    WT->>WT: "_hot_cache_remove(hash) [if hot_cache disabled]"
```

Sources: `[omlx/cache/paged_ssd_cache.py:826-899]()`

---

## Read Path (`load_block`)

`[omlx/cache/paged_ssd_cache.py:PagedSSDCacheManager.load_block]()` checks storage tiers in order of latency:

1. **Hot Cache**: Checks the in-memory `_hot_cache` (either the write-back tier or the pending-write buffer).
2. **SSD Storage**: Falls back to `mx.load(file_path)` if the block is indexed but not in RAM.

Successful loads update the block's LRU position via `_index.touch(block_hash)`.

Sources: `[omlx/cache/paged_ssd_cache.py:594-713]`, `[omlx/cache/paged_ssd_cache.py:413-424]()`

---

## Statistics Tracking

Cache performance is monitored via `[omlx/cache/stats.py:PagedSSDCacheStats]()`. Key metrics include:
- **SSD Metrics**: `saves`, `loads`, `errors`, and `total_size_bytes`.
- **Hot Cache Metrics**: `hot_cache_entries`, `hot_cache_hits`, and `hot_cache_evictions`.
- **Calculated Rates**: `save_rate` and `hit_rate` (inherited from `BaseCacheStats`).

Sources: `[omlx/cache/stats.py:193-244]`, `[omlx/cache/paged_ssd_cache.py:39-39]()`

---

## Public Interface Summary

| Method | Thread-safe | Description |
|---|---|---|
| `save_block(...)` | Yes | Enqueue block for background SSD write |
| `load_block(hash)` | Yes | Return decoded per-layer data or `None` |
| `has_block(hash)` | Yes | Check index without loading data |
| `delete_block(hash)` | Yes | Remove from index and delete file |
| `enforce_size_limit()` | Yes | Evict LRU blocks until within `max_size_bytes` |
| `close()` | Yes | Flush hot cache, drain write queue, stop writer thread |

Sources: `[omlx/cache/paged_ssd_cache.py:504-592]`, `[omlx/cache/paged_ssd_cache.py:1072-1110]()`

---

# Page: Block-Aware Prefix Cache

# Block-Aware Prefix Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [omlx/patches/arrays_cache_extract.py](omlx/patches/arrays_cache_extract.py)
- [omlx/patches/arrays_cache_metadata.py](omlx/patches/arrays_cache_metadata.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_cachelist_mixed.py](tests/test_prefix_cache_cachelist_mixed.py)
- [tests/test_prefix_cache_cachelist_per_member.py](tests/test_prefix_cache_cachelist_per_member.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)

</details>



The `BlockAwarePrefixCache` is the high-level management layer of the oMLX tiered KV cache system. It implements block-level prefix sharing by sitting on top of the `PagedCacheManager` (metadata and allocation) and the `PagedSSDCacheManager` (persistent storage). It manages the request lifecycle, handles prefix matching via chain-hashing, and coordinates the storage of different cache types (sliceable vs. non-sliceable).

## Component Relationships and Code Entities

The `BlockAwarePrefixCache` acts as an orchestrator between the model's architectural requirements and the physical storage layers. It utilizes `CacheTypeHandler` implementations to handle the specific requirements of different KV cache formats (e.g., standard `KVCache` vs. `RotatingKVCache`).

The following diagram bridges the natural language concepts of the caching subsystem to the precise code entities and file paths implemented in the codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Cache["Prefix Cache Manager"]
        NS_Metadata["Block Metadata Allocator"]
        NS_Storage["SSD Persistence Tier"]
        NS_Registry["Cache Type Registry"]
    end

    subgraph "CodeEntitySpace [omlx/cache/]"
        BPC["BlockAwarePrefixCache\n(prefix_cache.py)"]
        PCM["PagedCacheManager\n(paged_cache.py)"]
        SSD["PagedSSDCacheManager\n(paged_ssd_cache.py)"]
        CTR["CacheTypeRegistry\n(type_registry.py)"]
        HYB["ModelCacheConfig\n(hybrid_cache.py)"]
        BSS["BoundarySnapshotSSDStore\n(boundary_snapshot_store.py)"]
    end

    NS_Cache --> BPC
    NS_Metadata --> PCM
    NS_Storage --> SSD
    NS_Registry --> CTR

    BPC -- "allocates blocks / ref-counts" --> PCM
    BPC -- "save_block / load_block" --> SSD
    BPC -- "per-layer slicing logic" --> CTR
    BPC -- "layer type config" --> HYB
    BPC -- "fetches prefill snapshots" --> BSS
```
Sources: [omlx/cache/prefix_cache.py:157-196](), [omlx/cache/prefix_cache.py:25-37](), [omlx/cache/paged_ssd_cache.py:1-15](), [omlx/cache/boundary_snapshot_store.py:116-148]()

---

## Key Data Structures

### `BlockAwarePrefixCache` Class
The main class responsible for prefix matching and lifecycle management. It is initialized with a model instance and managers for both RAM (metadata) and SSD (data) tiers. oMLX primarily operates in a paged SSD-only mode where the `PagedCacheManager` stores block metadata while the actual KV data resides on disk or in the SSD manager's memory-mapped hot tier.

[omlx/cache/prefix_cache.py:157-228]()

| Field | Type | Role |
|---|---|---|
| `model` | `Any` | The MLX model; used for layer-count detection via `make_cache()` or architectural attributes. |
| `paged_cache` | `PagedCacheManager` | Manages block IDs, reference counts, and the LRU free list. |
| `paged_ssd_cache` | `PagedSSDCacheManager` | Handles actual tensor serialization to SSD in `safetensors` format. |
| `block_size` | `int` | Number of tokens per block (default 256). |
| `_prefix_index` | `Dict[bytes, Tuple]` | Maps chain-hashes to block ID sequences for rapid lookup. |
| `_request_tables` | `Dict[str, BlockCacheEntry]` | Tracks active `BlockTable` instances per `request_id`. |

### `BlockCacheEntry`
A simple container for a request's block table and its last access time.

[omlx/cache/prefix_cache.py:150-154]()

```python
@dataclass
class BlockCacheEntry:
    block_table: BlockTable
    last_access: float
```

Sources: [omlx/cache/prefix_cache.py:150-154](), [omlx/cache/prefix_cache.py:190-228](), [omlx/cache/prefix_cache.py:157-188]()

---

## Prefix Matching and Chain-Hashing

oMLX uses **chain-hashing** via `compute_block_hash` to ensure that a block's identity depends on its entire preceding context. This prevents hash collisions where the same token sequence appears in different parts of a conversation.

[omlx/cache/paged_cache.py:78-121]()

1. **Root Seed**: The first block starts with a fixed seed (`b"omlx-root"`) [omlx/cache/paged_cache.py:110-110]().
2. **Chain Link**: Every subsequent block's hash is computed using the hash of the `parent_hash` [omlx/cache/paged_cache.py:106-107]().
3. **Model Isolation**: The `model_name` is included in the hash to prevent cache sharing between different models [omlx/cache/paged_cache.py:102-103]().
4. **Extra Keys**: Multimodal boundaries (e.g., image hashes) or LoRA adapters are included in the hash calculation via `resolve_block_extra_keys` to isolate specialized contexts [omlx/cache/paged_cache.py:116-117]().

Sources: [omlx/cache/paged_cache.py:44-76](), [omlx/cache/paged_cache.py:78-121](), [omlx/cache/prefix_cache.py:302-368]()

---

## Request Lifecycle and Execution Flow

The interaction between the generation engine (`BatchGenerator` / `Scheduler`) and the prefix cache follows a strict `fetch_cache` -> `store_cache` -> `release_cache` flow.

The following sequence diagram maps the execution control flow to specific function calls and code modules:

```mermaid
sequenceDiagram
    participant S as "Scheduler / BatchGenerator"
    participant BPC as "BlockAwarePrefixCache\n(prefix_cache.py)"
    participant PCM as "PagedCacheManager\n(paged_cache.py)"
    participant SSD as "PagedSSDCacheManager\n(paged_ssd_cache.py)"
    participant BSS as "BoundarySnapshotSSDStore\n(boundary_snapshot_store.py)"

    S->>BPC: "fetch_cache(request_id, tokens)"
    BPC->>BPC: "Lookup chain-hashes in _prefix_index"
    alt "cache hit"
        BPC->>PCM: "Increment ref_count for blocks"
        BPC-->>S: "(BlockTable, remaining_tokens)"
    else "cache miss"
        BPC-->>S: "(None, all_tokens)"
    end

    Note over S: "Prefill execution on remaining_tokens"
    S->>BSS: "save(request_id, token_count, snapshots)"

    S->>BPC: "store_cache(request_id, tokens, kv_cache_data, boundary_snapshots)"
    BPC->>PCM: "allocate_block() per block_size"
    BPC->>BSS: "load(request_id, boundary_tc) for non-sliceable layers"
    BPC->>SSD: "save_block(block_hash, tensor_slice)"
    BPC->>BPC: "Update _prefix_index"

    S->>BPC: "release_cache(request_id)"
    BPC->>PCM: "decrement_ref(block_ids)"
    PCM->>PCM: "If ref_count == 0, move to FreeKVCacheBlockQueue"
```

### Fetch Logic (`fetch_cache`)
Attempts to find the longest cached prefix for a given token sequence. It checks the internal `_prefix_index` hash map. If a hit is found, it increments the reference counts of the physical blocks in the `PagedCacheManager` to prevent eviction during generation [omlx/cache/prefix_cache.py:302-368]().

### Store Logic (`store_cache`)
After a prefill operation, the generated KV tensors are sliced into blocks.
- **Deduplication**: It checks if a block with the same hash already exists before allocating a new one.
- **Boundary Backfill**: If a block is deduplicated but missing non-sliceable state (like `ArraysCache`), the cache attempts to backfill it using snapshots captured during prefill [omlx/cache/prefix_cache.py:534-580]().
- **SSD Offloading**: Tensor data is enqueued to the `PagedSSDCacheManager` for persistence via `save_block`. If the queue is saturated, it falls back to synchronous inline writes [omlx/cache/paged_ssd_cache.py:534-600]().

### Release Logic (`release_cache`)
When a request finishes, its blocks are released. If a block's `ref_count` drops to zero, it is added to the `FreeKVCacheBlockQueue` (LRU), making it a candidate for eviction if memory/disk pressure increases [omlx/cache/prefix_cache.py:860-890]().

Sources: [omlx/cache/prefix_cache.py:302-550](), [omlx/cache/paged_cache.py:194-220](), [omlx/cache/paged_ssd_cache.py:534-600](), [omlx/cache/boundary_snapshot_store.py:97-114]()

---

## Integration with Tiered Storage

The prefix cache acts as the entry point for the "Hot" (RAM) and "Cold" (SSD) storage tiers managed by `PagedSSDCacheManager`.

```mermaid
graph LR
    subgraph "BlockAwarePrefixCache [prefix_cache.py]"
        B["fetch_cache()"]
    end
    subgraph "PagedSSDCacheManager [paged_ssd_cache.py]"
        HC["Hot Cache RAM\n_hot_cache OrderedDict"]
        SSD["Cold Cache SSD\nsafetensors files"]
    end

    B --> HC
    HC -- "Miss" --> SSD
    SSD -- "Load" --> HC
```

- **Hot Cache (RAM)**: `PagedSSDCacheManager` maintains an in-memory LRU (`_hot_cache`) of recently accessed tensor blocks to avoid SSD latency during frequent prefix reuse [omlx/cache/paged_ssd_cache.py:183-204](). It tracks size via `_hot_cache_total_bytes` and enforces limits via `hot_cache_max_bytes` [omlx/cache/paged_ssd_cache.py:198-204]().
- **Cold Cache (SSD)**: Blocks are stored as individual `.safetensors` files in a hash-based subdirectory structure for scalability [omlx/cache/paged_ssd_cache.py:8-12]().

Sources: [omlx/cache/paged_ssd_cache.py:183-204](), [omlx/cache/paged_ssd_cache.py:741-800](), [omlx/cache/stats.py:193-230]()

---

## Non-Sliceable Layer Management (GDN Sidecars)

For recurrent or non-sliceable cache layers (e.g., `ArraysCache` in Mamba/GDN models), the cache cannot simply slice a large tensor. Instead, it uses a **split layout** where recurrent state snapshots are stored as "GDN sidecars" alongside the standard KV blocks [omlx/cache/prefix_cache.py:65-86]().

- **Boundary Snapshots**: Captured at block boundaries during prefill and temporarily stored in `BoundarySnapshotSSDStore` [omlx/cache/boundary_snapshot_store.py:116-129]().
- **Sidecar Persistence**: During `store_cache`, these snapshots are moved to permanent SSD storage and indexed by the KV block's hash [omlx/cache/paged_ssd_cache.py:1005-1050]().
- **Walk-back Recovery**: If a request matches a prefix but the specific sidecar for the tip block is missing, the cache "walks back" to the nearest previous block that *does* have a sidecar, resuming prefill from that point [omlx/cache/prefix_cache.py:270-300]().

Sources: [omlx/cache/prefix_cache.py:46-86](), [omlx/cache/boundary_snapshot_store.py:5-13](), [omlx/cache/paged_ssd_cache.py:1005-1050]()

---

## Statistics and Observability

The prefix cache tracks performance metrics via `PrefixCacheStats` and `PagedSSDCacheStats`.

[omlx/cache/stats.py:77-129]()

- **Hits/Misses**: Tracked per request.
- **Tokens Saved**: The cumulative number of tokens that skipped prefill due to prefix matching [omlx/cache/stats.py:85-85]().
- **Exact Prefix Hits**: Specifically tracks matches for static system prompts or SpecPrefill contexts [omlx/cache/stats.py:93-93]().
- **SSD Tier Metrics**: Tracks `hot_cache_hits` vs `loads` to measure the effectiveness of the in-memory hot tier [omlx/cache/stats.py:226-228]().
- **GDN Metrics**: Tracks sidecar loads and walk-back occurrences for recurrent models [omlx/cache/prefix_cache.py:1085-1110]().

Sources: [omlx/cache/stats.py:77-129](), [omlx/cache/stats.py:193-240](), [omlx/cache/prefix_cache.py:1085-1110]()

---

# Page: Cache Corruption Recovery

# Cache Corruption Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/observability.py](omlx/cache/observability.py)
- [omlx/exceptions.py](omlx/exceptions.py)
- [omlx/memory_monitor.py](omlx/memory_monitor.py)
- [omlx/patches/mlx_lm_mtp/deepseek_v4_dspark.py](omlx/patches/mlx_lm_mtp/deepseek_v4_dspark.py)
- [omlx/prefill_transient_tracker.py](omlx/prefill_transient_tracker.py)
- [omlx/process_memory_enforcer.py](omlx/process_memory_enforcer.py)
- [tests/integration/test_specprefill_static_prefix_real_model.py](tests/integration/test_specprefill_static_prefix_real_model.py)
- [tests/test_cache_observability.py](tests/test_cache_observability.py)
- [tests/test_cluster_dashboard_active_models.py](tests/test_cluster_dashboard_active_models.py)
- [tests/test_deepseek_v41_ced.py](tests/test_deepseek_v41_ced.py)
- [tests/test_deepseek_v41_ssd.py](tests/test_deepseek_v41_ssd.py)
- [tests/test_deepseek_v4_dspark.py](tests/test_deepseek_v4_dspark.py)
- [tests/test_engine_preflight.py](tests/test_engine_preflight.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_memory_monitor.py](tests/test_memory_monitor.py)
- [tests/test_prefill_oom_graceful.py](tests/test_prefill_oom_graceful.py)
- [tests/test_prefill_transient_tracker.py](tests/test_prefill_transient_tracker.py)
- [tests/test_process_memory_enforcer.py](tests/test_process_memory_enforcer.py)
- [tests/test_runtime_cache_observability.py](tests/test_runtime_cache_observability.py)
- [tests/test_scheduler_prefill_memory_guard.py](tests/test_scheduler_prefill_memory_guard.py)

</details>



## Purpose and Scope

This page documents oMLX's automatic cache corruption detection and recovery mechanism. When KV cache state or underlying block structures become corrupted during generation—manifesting as shape mismatches, memory access violations, or Metal driver errors—the scheduler automatically detects the failure, synchronizes GPU work, reschedules affected requests for a clean re-prefill, and retries.

The recovery system provides an **automatic retry with a clean slate**. When corruption is detected, all running requests are moved back to the waiting queue with their generation state reset, forcing a fresh initialization and cache re-allocation. Additionally, this page documents the runtime cache observability counters and diagnostic metrics exposed by the cache subsystem.

For information about the underlying cache architecture, see [6. Tiered KV Cache System](). For details on block-based memory management, see [6.1. Paged Cache Manager]().

Sources: [omlx/exceptions.py:155-188](), [tests/test_runtime_cache_observability.py:100-165]()

## Overview and Triggers

Cache corruption in the MLX ecosystem typically occurs when cache tensors are accessed or modified in ways that violate computational graph invariants or hardware constraints. Common triggers in oMLX include:

- **Metal Command Buffer Conflicts**: Concurrent GPU operations accessing the same memory, leading to kernel panics or resource invalidations on Apple Silicon hardware.
- **Shape Mismatches**: Incompatible dimensions during continuous batching or rotating window operations.
- **Heterogeneous Logits Processors**: A specific `TypeError` where `None` is passed in a per-row slot of `logits_processors`, causing generator crashes.
- **Rotating Cache Index Overflows**: Restoring a cache where the index (`_idx`) exceeds the buffer length, leading to memory misalignment in attention layers.

Sources: [omlx/exceptions.py:48-50](), [omlx/cache/prefix_cache.py:46-86]()

## Error Detection and Exception Classification

### The `CacheCorruptionError` Class

The codebase defines specialized exception types in `omlx/exceptions.py` to identify and segregate cache corruption from general runtime failures [omlx/exceptions.py:155-188](). The `CacheCorruptionError` exception captures the affected request identifier and block ID [omlx/exceptions.py:170-173]():

```python
class CacheCorruptionError(CacheError):
    def __init__(
        self,
        message: str,
        request_id: Optional[str] = None,
        block_id: Optional[int] = None,
        details: Optional[dict] = None,
    ):
        ...
```

### Exception Capture Flow

The following diagram associates the natural language recovery flow with specific code entities within the system.

**Diagram: Error Handling and Recovery Path**
```mermaid
graph TB
    subgraph "omlx/engine/batched.py"
        Step["BatchedEngine.step()"]
        BatchNext["BatchGenerator.next_generated()"]
    end
    
    subgraph "omlx/exceptions.py"
        Catch["try...except Exception"]
        Check["is_cache_corruption_error()"]
    end
    
    subgraph "omlx/cache/paged_ssd_cache.py"
        Recover["CacheRecoveryManager.handle_failure()"]
        Sync["mx.eval() / mx.synchronize()"]
        Clear["PagedCacheManager.reset()"]
    end

    Step --> BatchNext
    BatchNext -- "Raises Exception" --> Catch
    Catch --> Check
    Check -- "True" --> Recover
    Recover --> Sync
    Recover --> Clear
    Check -- "False" --> Raise["Re-raise Exception"]
```
Sources: [omlx/exceptions.py:48-50](), [omlx/engine/base.py:24-28]()

## Retry Mechanism and Request State Reset

### Per-Request State Management
During recovery, the scheduler performs a reset on the request entities, moving them back to the waiting queue (`WAITING`).

| Field | Type | Reset on Corruption? | Purpose |
| :--- | :--- | :--- | :--- |
| `status` | `RequestStatus` | Yes (`WAITING`) | Re-enables the request for scheduling. |
| `request_id` | `str` | No | Identifier used for tracking and logging. |
| `block_table` | `BlockTable` | Yes (Cleared) | The mapping of tokens to physical cache blocks. |

Sources: [omlx/scheduler.py:34-40](), [omlx/request.Json:1-10]()

### SSD and Paged Cache Integrity Checks
The `PagedSSDCacheManager` implements preventative measures to avoid corruption before it requires recovery:
- **Version Validation**: Only blocks with valid version tags are readable; older or malformed blocks are treated as cache misses [omlx/cache/paged_ssd_cache.py:169-173]().
- **Metadata Checksumming**: Metadata structures are validated to ensure layer states and cache types align with the loaded model's configuration.
- **Stale Block Unlinking**: The system purges stale or unlinked blocks from disk if validation warnings occur during cache scanning phases.

Sources: [omlx/cache/paged_ssd_cache.py:169-222](), [tests/test_runtime_cache_observability.py:149-164]()

## Recovery Process Implementation

### Request Entity Reset and Code Entity Space

**Diagram: Request Entity Reset State**
```mermaid
classDiagram
    class Request {
        +status: RequestStatus
        +prompt_token_ids: List[int]
    }
    class BatchedEngine {
        +batch_generator: None
        +scheduler: Scheduler
        +step()
    }
    class BlockAwarePrefixCache {
        +fetch_cache()
        +release_cache()
    }
    BatchedEngine "1" -- "*" Request : Reschedules
    BatchedEngine -- BlockAwarePrefixCache : Clears Request Mapping
```
Sources: [omlx/scheduler.py:34-40](), [omlx/cache/prefix_cache.py:157-188]()

### Cache Synchronization and Cleanup
To prevent kernel panics on Apple Silicon, recovery requires explicit synchronization of GPU work and cleanup of buffer caches. The `BlockAwarePrefixCache` manages block table lifecycles, releasing corrupted cache blocks so the `PagedCacheManager` can safely reclaim the memory.

Sources: [omlx/cache/prefix_cache.py:46-86](), [omlx/cache/paged_cache.py:734-755]()

## Cache Observability Counters and Diagnostics

The oMLX admin and telemetry subsystem exposes detailed runtime cache counters to track disk cache utilization, hit rates, and error occurrences [tests/test_runtime_cache_observability.py:100-165]().

### Runtime Cache Metrics Payload

When querying engine or scheduler cache statistics via `get_ssd_cache_stats()` or `_build_runtime_cache_observability()`, the system aggregates the following counters:

- **SSD Cache Metrics (`ssd_cache`)**:
  - `num_files`: Total number of serialized cache block files on disk [tests/test_runtime_cache_observability.py:150]().
  - `total_size_bytes`: Combined footprint of cached blocks on disk [tests/test_runtime_cache_observability.py:151]().
  - `max_size_bytes`: Configured storage ceiling for SSD cache [tests/test_runtime_cache_observability.py:152]().
  - `saves` / `saves_persisted`: Count of block persistence operations [tests/test_runtime_cache_observability.py:153-154]().
  - `loads`: Number of successful cache block recoveries from disk [tests/test_runtime_cache_observability.py:155]().
  - `errors`: Count of read/write or deserialization errors encountered by the storage manager [tests/test_runtime_cache_observability.py:156]().
  - `hot_cache_hits` / `hot_cache_promotions`: RAM tiering metrics [tests/test_runtime_cache_observability.py:157-158]().

- **Prefix Lookup & GDN Staging Metrics**:
  - `gdn_checkpoint_loads` / `gdn_checkpoint_walkbacks`: Tracking for specialized stateful checkpoint restores [tests/test_runtime_cache_observability.py:108-109]().
  - `gdn_staging`: Encapsulates pending bytes, backpressure timings, and state dequantization counts [tests/test_runtime_cache_observability.py:117-129]().
  - `boundary_snapshots`: Records capture attempts, overrides, and offset mismatch reasons [tests/test_runtime_cache_observability.py:130-139]().
  - `last_prefix_lookup`: Details token counts for the most recent prefix match operation (reused tokens, reprefill tokens, common prefix lengths) [tests/test_runtime_cache_observability.py:140-148]().

Sources: [omlx/cache/observability.py:1-50](), [tests/test_runtime_cache_observability.py:100-165]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/config.py](omlx/config.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_config.py](tests/test_config.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This page covers the configuration mechanisms used across oMLX, including command-line arguments, environment variables, persistent JSON files (`settings.json`), and the priority hierarchy that governs setting resolution. 

As a parent page, this section provides a high-level architectural overview of configuration stores and resolution paths. For granular technical details, refer to the child pages:
- Server-wide configuration: [Global Settings](#7.1)
- Model-specific parameters and overrides: [Per-Model Settings](#7.2)
- Live updates versus restart requirements: [Runtime Settings Application](#7.3)

---

## Configuration Stores and Architecture

oMLX separates system-wide environment configuration from model-specific behaviors using two distinct persistent stores located within a unified base directory (defaulting to `~/.omlx`, managed by `resolve_default_base_path()` in `omlx/settings.py`) [omlx/settings.py:52-71]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["User Base Directory (~/.omlx)"] --> B["Global Server Settings"]
    A --> C["Model-Specific Overrides"]
  end

  subgraph "Code Entity Space"
    B --> D["GlobalSettings\n[omlx/settings.py]"]
    C --> E["ModelSettingsManager\n[omlx/model_settings.py]"]
    D --> F["ServerSettings\n[omlx/settings.py]"]
    E --> G["ModelSettings\n[omlx/model_settings.py]"]
  end
```

Sources: [omlx/settings.py:44-71](), [omlx/settings.py:189-206](), [omlx/model_settings.py:1-20]()

---

## Priority Hierarchy

When `init_settings()` runs, configuration parameters are resolved through a strict hierarchical precedence stack [omlx/settings.py:15](). Each layer overrides values defined in preceding layers, culminating in runtime options supplied via command-line flags.

```mermaid
flowchart TD
  subgraph "Resolution Hierarchy"
    P1["Hardcoded Defaults\n[Dataclass Fields]"] --> P2["Persistent Storage\n[settings.json]"]
    P2 --> P3["Environment Variables\n[OMLX_*]"]
    P3 --> P4["Command-Line Arguments\n[CLI Parser]"]
  end

  subgraph "Code Mapping"
    P1 --> C1["GlobalSettings Defaults\n[omlx/settings.py]"]
    P2 --> C2["GlobalSettings.load()\n[omlx/settings.py]"]
    P3 --> C3["OS Environment Mapping\n[omlx/config.py]"]
    P4 --> C4["CLI Flag Handlers\n[omlx/config.py]"]
  end
```

Sources: [omlx/settings.py:15](), [omlx/config.py:7-43](), [omlx/settings.py:52-71]()

---

## Global Settings Overview

Global settings govern server-wide operational parameters such as network bindings, log levels, memory allocation limits, and caching policies. These configurations are encapsulated by the `GlobalSettings` class and persisted in `settings.json`.

For deep technical documentation regarding host/port bindings, memory utilization caps, scheduler configurations, and authentication, see [Global Settings](#7.1).

Sources: [omlx/settings.py:189-206]()

---

## Per-Model Settings Overview

Model-specific configuration handles individual inference behaviors, including model aliases, sampling overrides, context TTLs, model pinning, profiles, and chat template keyword arguments. These settings are tracked and modified via `ModelSettingsManager`.

For full details on configuring individual model instances and profiles, see [Per-Model Settings](#7.2).

Sources: [omlx/model_settings.py:1-18]()

---

## Runtime Settings Application

Certain oMLX configuration options can be adjusted dynamically at runtime via the admin routes or API calls, while others require a full server restart to take effect. The engine pool and associated workers monitor configuration shifts to apply changes where hot-reloading is supported.

For a breakdown of hot-reloadable properties versus restart-required fields, see [Runtime Settings Application](#7.3).

Sources: [omlx/admin/routes.py:1-10](), [omlx/engine_pool.py:1-12]()

---

# Page: Global Settings

# Global Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/AppView/Screens/PerformanceScreen.swift](apps/omlx-mac/Sources/AppView/Screens/PerformanceScreen.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/PerformanceScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/PerformanceScreenVM.swift)
- [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift](apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift)
- [apps/omlx-mac/Tests/oMLXTests/Fixtures/global-settings.json](apps/omlx-mac/Tests/oMLXTests/Fixtures/global-settings.json)
- [apps/omlx-mac/Tests/oMLXTests/GlobalSettingsSamplingTests.swift](apps/omlx-mac/Tests/oMLXTests/GlobalSettingsSamplingTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/PerformanceScreenVMTests.swift](apps/omlx-mac/Tests/oMLXTests/PerformanceScreenVMTests.swift)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



This page documents the server-wide configuration architecture of oMLX, centered around the `GlobalSettings` class and its typed configuration subsections defined in `omlx/settings.py`. It covers host/port binding, memory limits, cache configuration, scheduler parameters, authentication settings, persistence mechanisms, and the configuration priority hierarchy.

For per-model settings (such as sampling overrides, TTL, and pinning), refer to [Per-Model Settings](#7.2). For command-line flags that feed into this system, see [CLI Reference](#2.2). For how the admin dashboard and native macOS app read and write these settings via API routes, see [Admin API Routes](#8.1) and [macOS Menu Bar Application](#9.2).

---

## Overview and Architectural Scope

`GlobalSettings` aggregates typed sub-sections representing every configurable aspect of the oMLX inference server. All core subsystems—including the FastAPI API server [omlx/admin/routes.py](), the `EnginePool` [omlx/engine_pool.py](), the `Scheduler`, and the tiered KV cache—read from a module-level singleton initialized at startup via `init_settings()` [omlx/settings.py]().

### Configuration Priority Hierarchy

When `GlobalSettings.load()` executes, configuration values are merged across four distinct tiers, where higher tiers override lower tiers:

1. **CLI Arguments (`_apply_cli_overrides`)**: Explicit flags passed via `omlx serve` or `omlx launch`.
2. **Environment Variables (`_apply_env_overrides`)**: Variables prefixed with `OMLX_*` (e.g., `OMLX_SERVER_PORT`, `OMLX_CACHE_ENABLED`).
3. **JSON Persistence File (`_load_from_file`)**: Stored at `~/.omlx/settings.json` (or resolved via `OMLX_BASE_PATH` / macOS bootstrap file).
4. **Dataclass Defaults**: Hardcoded fallback values defined within each settings dataclass.

```mermaid
graph TD
    CLI["CLI Arguments\n(_apply_cli_overrides)"] --> Merged["GlobalSettings Instance\n(omlx/settings.py)"]
    Env["Environment Variables\n(_apply_env_overrides)"] --> Merged
    File["settings.json\n(_load_from_file)"] --> Merged
    Defaults["Dataclass Defaults"] --> Merged

    style Merged stroke:#000,stroke-width:2px
```
Sources: [omlx/settings.py:1-71](), [omlx/settings.py:558-742]()

---

## Dataclass Composition and Subsections

`GlobalSettings` is composed of multiple specialized dataclasses. Below is the architectural relationship mapping natural language configuration concepts to their underlying code entities.

```mermaid
graph TD
    GS["GlobalSettings\n(omlx/settings.py)"] --> SS["ServerSettings\n.server"]
    GS --> MS["ModelSettings\n.model"]
    GS --> MEM["MemorySettings\n.memory"]
    GS --> SCHED["SchedulerSettings\n.scheduler"]
    GS --> CS["CacheSettings\n.cache"]
    GS --> AS["AuthSettings\n.auth"]
    GS --> MCP["MCPSettings\n.mcp"]
    GS --> SAMP["SamplingSettings\n.sampling"]
    GS --> HFS["HuggingFaceSettings\n.huggingface"]
    GS --> NET["NetworkSettings\n.network"]
    GS --> CCS["ClaudeCodeSettings\n.claude_code"]

    subgraph "Code Entity Space"
    GS
    SS
    MS
    MEM
    SCHED
    CS
    AS
    MCP
    SAMP
    HFS
    NET
    CCS
    end
```
Sources: [omlx/settings.py:189-492](), [omlx/settings.py:493-517]()

---

### ServerSettings

The `ServerSettings` dataclass controls network binding, HTTP behavior, CORS policies, upload limits, and burst decoding parameters [omlx/settings.py:189-206](), [tests/test_settings.py:41-174]().

| Field | Type | Default | Description |
|---|---|---|---|
| `host` | `str` | `"127.0.0.1"` | Server bind address (`0.0.0.0` for all interfaces) |
| `port` | `int` | `8000` | TCP port for the FastAPI server |
| `log_level` | `str` | `"info"` | Logging verbosity (`debug`, `info`, `warning`, `error`) |
| `cors_origins` | `list[str]` | `["*"]` | Allowed CORS origins for browser-based admin UI and clients |
| `sse_keepalive_mode` | `str` | `"chunk"` | Server-Sent Events keepalive strategy (`chunk`, `comment`, `off`) |
| `burst_decode_mode` | `str` | `"balanced"` | Token burst presets (`off`, `light`, `balanced`, `aggressive`) |
| `preserve_mid_system_cache` | `bool` | `True` | Preserve intermediate system prompt cache blocks |
| `distributed_inference_enabled` | `bool` | `False` | Opt-in flag for multi-node inference clusters |
| `max_audio_upload_size` | `str` | `"100MB"` | Maximum payload size for audio ingestion endpoints |
| `max_image_upload_size` | `str` | `"50MB"` | Maximum raw image payload size for VLM inputs |
| `max_image_side_length` | `int` | `2048` | Maximum side length for image downscaling |

**Burst Decode Modes:** The `burst_decode_mode` setting maps to internal environment variables (`OMLX_DECODE_BURST_MAX_STEPS` and `OMLX_DECODE_BURST_BUDGET_SINGLE_S`) via `burst_decode_env()` [omlx/settings.py:157-187](), controlling how many token decode steps coalesce per event-loop hand-off.

Sources: [omlx/settings.py:157-206](), [tests/test_settings.py:41-174]()

---

### Memory & System Limits (`MemorySettings`)

`MemorySettings` governs system memory thresholds, process ceilings, and prefill memory safety guards [omlx/settings.py:357-403](), [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:90-97]().

| Field | Type | Default | Description |
|---|---|---|---|
| `prefill_memory_guard` | `bool` | `True` | Preflights available memory prior to initiating model prefill |
| `memory_guard_tier` | `str` | `"balanced"` | Guard sensitivity tier (`safe`, `balanced`, `aggressive`, `custom`) |
| `memory_guard_custom_ceiling_gb` | `float | None` | `None` | Custom memory ceiling in gigabytes when tier is set to `custom` |

**Hardware Resource Detection:** System memory and SSD capacities are queried dynamically via `get_system_memory()` (using `os.sysconf` and `psutil_compat`) and `get_ssd_capacity()` [omlx/settings.py:74-131](), feeding both the Python backend and the macOS GUI's effective-ceiling preview (`GlobalSettingsDTO.SystemInfo`) [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:118-148]().

Sources: [omlx/settings.py:74-131](), [omlx/settings.py:357-403](), [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:90-148]()

---

### SchedulerParameters (`SchedulerSettings`)

`SchedulerSettings` configures continuous batching, request concurrency limits, and execution policies [omlx/settings.py:264-294](), [apps/omlx-mac/Sources/AppView/Screens/PerformanceScreen.swift:65-132]().

| Field | Type | Default | Description |
|---|---|---|---|
| `max_concurrent_requests` | `int` | `8` | Maximum concurrent active sequences in the scheduler engine |
| `embedding_batch_size` | `int` | `32` | Maximum input texts processed per batch forward pass in embedding engines |
| `chunked_prefill` | `bool` | `False` | Interleaves long prompt prefill ticks with ongoing token decode steps |
| `prefill_priority` | `str` | `"context"` | Resource scheduling policy under memory pressure (`context` vs `speed`) |

Sources: [omlx/settings.py:264-294](), [apps/omlx-mac/Sources/AppView/Screens/PerformanceScreen.swift:65-132]()

---

### Cache Configuration (`CacheSettings`)

`CacheSettings` manages the tiered KV cache architecture (GPU blocks, hot RAM, and cold SSD persistence) [omlx/settings.py:297-355](), [apps/omlx-mac/Sources/AppView/Screens/PerformanceScreen.swift:133-150]().

| Field | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | `True` | Master enable switch for the KV cache system |
| `hot_cache_only` | `bool` | `False` | Disables SSD cold-tier persistence when `True` |
| `ssd_cache_dir` | `str | None` | `None` | Path to cold storage; defaults to `{base_path}/cache` |
| `ssd_cache_max_size` | `str` | `"auto"` | Maximum cold-tier capacity (e.g. `"20GB"`, `"auto"`) |
| `hot_cache_max_size` | `str` | `"0"` | In-memory hot cache size limit; `"0"` disables |
| `initial_cache_blocks` | `int` | `256` | Initial pre-allocated block count for the paged cache manager |

**Automatic SSD Sizing:** When `ssd_cache_max_size` is set to `"auto"`, the system estimates budget capacity using `get_auto_ssd_cache_size()` based on available disk space [omlx/settings.py:133-155]().

Sources: [omlx/settings.py:133-155](), [omlx/settings.py:297-355]()

---

### Authentication and Security (`AuthSettings`)

`AuthSettings` configures API key verification, security skip toggles, and sub-key permissions for fine-grained client access control [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:106-112]().

| Field | Type | Default | Description |
|---|---|---|---|
| `api_key_set` | `bool` | `False` | Indicates whether an active API key is configured |
| `api_key` | `str | None` | `None` | Primary bearer token for API authentication |
| `skip_api_key_verification` | `bool` | `False` | Bypasses authentication checks when `True` (useful for local air-gapped usage) |
| `allow_unauthenticated_inFERENCE` | `bool` | `False` | Permits unauthenticated requests to public inference endpoints |
| `sub_keys` | `list[SubKeyEntry]` | `[]` | List of restricted sub-keys with specific permissions |

Sources: [omlx/settings.py:406-440](), [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:106-112]()

---

## Loading, Persistence, and Directory Management

### Lifecycle and Singleton Access

The global settings lifecycle is managed through explicit initialization at startup and retrieved via a singleton accessor pattern across backend modules.

```mermaid
sequenceDiagram
    participant CLI as "omlx/cli.py"
    participant S as "omlx/settings.py"
    participant GS as "GlobalSettings Instance"
    participant Engine as "omlx/engine_pool.py"

    CLI->>S: init_settings(base_path, cli_args)
    S->>GS: GlobalSettings.load(base_path, cli_args)
    GS-->>S: Populated Settings Object
    S-->>CLI: Singleton Registered
    Engine->>S: get_settings()
    S-->>Engine: Return Singleton Instance
```
Sources: [omlx/settings.py:910-939]()

| Function | Signature | Description |
|---|---|---|
| `init_settings` | `(base_path: Path | None, cli_args: Any) -> GlobalSettings` | Loads configuration hierarchy and sets module singleton |
| `get_settings` | `() -> GlobalSettings` | Returns active singleton instance; raises `RuntimeError` if uninitialized |
| `reset_settings` | `() -> None` | Clears singleton instance (primarily utilized in test suites) |

### File Persistence & Directory Bootstrap

Settings are persisted to disk via `GlobalSettings.save()`, which serializes dataclasses into `{base_path}/settings.json` [omlx/settings.py:818-844](). Prior to writing or starting inference, `ensure_directories()` provisions required directory structures [omlx/settings.py:846-862]():

- **Base Path Root:** `~/.omlx` (or `OMLX_BASE_PATH` override) [omlx/settings.py:43-72]()
- **Model Directories:** Configured via `model.get_model_dirs(base_path)` [omlx/settings.py:216-231]()
- **SSD Cache Root:** Configured via `cache.get_ssd_cache_dir(base_path)` [omlx/settings.py:297-355]()
- **Logging Directory:** Configured via `logging.get_log_dir(base_path)` [omlx/settings.py:846-862]()

Sources: [omlx/settings.py:43-72](), [omlx/settings.py:216-231](), [omlx/settings.py:818-862]()

---

Sources: [omlx/settings.py:1-939](), [omlx/admin/routes.py:1-222](), [apps/omlx-mac/Sources/Net/DTO/GlobalSettingsDTO.swift:1-175]()

---

# Page: Per-Model Settings

# Per-Model Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/model_profiles.py](omlx/model_profiles.py)
- [omlx/patches/deepseek_v4/sparse_attention_nax.py](omlx/patches/deepseek_v4/sparse_attention_nax.py)
- [omlx/patches/deepseek_v4/wsdpa_attention.py](omlx/patches/deepseek_v4/wsdpa_attention.py)
- [tests/test_admin_profiles_api.py](tests/test_admin_profiles_api.py)
- [tests/test_deepseek_v4_sparse_attention_nax.py](tests/test_deepseek_v4_sparse_attention_nax.py)
- [tests/test_deepseek_v4_wsdpa.py](tests/test_deepseek_v4_wsdpa.py)
- [tests/test_model_settings.py](tests/test_model_settings.py)
- [tests/test_model_settings_profiles.py](tests/test_model_settings_profiles.py)

</details>



This page documents the per-model configuration system: the `ModelSettings` dataclass, the `ModelSettingsManager` that persists those settings to disk, profile and template categorization via `omlx/model_profiles.py`, and how the `EnginePool` and Admin API interact with them. For global server-wide settings, see [7.1 Global Settings]().

---

## Overview

Per-model settings allow each model served by oMLX to carry its own sampling parameters, lifecycle flags (`is_pinned`, `is_default`), TTL expiration, quantization parameters, and chat template customizations — independently of the global defaults. Settings are stored in a `model_settings.json` file and managed by `ModelSettingsManager`, which enforces thread safety, validation, and atomic writes.

**Diagram: Per-Model Settings Data Flow**

```mermaid
flowchart LR
    UI["Admin UI\n_modal_model_settings.html"] -->|"POST /admin/api/models/:id/profiles"| AdminRoutes["Admin API Routes\nomlx/admin/routes.py"]
    AdminRoutes -->|"set_settings()"| MSM["ModelSettingsManager\nomlx/model_settings.py"]
    MSM -->|"atomic write"| File["model_settings.json"]
    MSM -->|"get_settings()"| EnginePool["EnginePool\nomlx/engine_pool.py"]
    EnginePool -->|"is_pinned check"| Entries["EngineEntry[]"]
    File -->|"_load() on init"| MSM
```

Sources: [omlx/model_profiles.py:1-13](), [omlx/admin/routes.py:102-161]()

---

## `ModelSettings` Dataclass

`ModelSettings` defines the configuration fields available for an individual model. All `Optional` fields default to `None`, which instructs the engine to fall back to global or system defaults.

### Field Reference

| Field | Type | Default | Purpose |
|---|---|---|---|
| `max_context_window` | `Optional[int]` | `None` | Maximum prompt token count before rejection |
| `max_tokens` | `Optional[int]` | `None` | Maximum tokens to generate per response |
| `temperature` | `Optional[float]` | `None` | Sampling temperature |
| `repetition_penalty` | `Optional[float]` | `None` | Repetition penalty (default 1.0 = disabled) |
| `force_sampling` | `bool` | `False` | Force sampling even when `temperature=0` |
| `chat_template_kwargs` | `Optional[Dict]` | `None` | Extra kwargs for chat template renderer |
| `ttl_seconds` | `Optional[int]` | `None` | Unload model after this many seconds of idle |
| `model_type_override` | `Optional[str]` | `None` | Force engine type: `"llm"`, `"vlm"`, `"embedding"`, etc. |
| `reasoning_parser` | `Optional[str]` | `None` | Built-in parser name (e.g., `"qwen"`, `"llama"`) for thinking tags |
| `is_pinned` | `bool` | `False` | Keep model resident in memory; skip LRU eviction |
| `is_default` | `bool` | `False` | Use this model when no model ID is specified in a request |
| `turboquant_kv_enabled` | `bool` | `False` | Enable vector quantization for KV cache compression |
| `mtp_enabled` | `bool` | `False` | Enable native multi-token prediction |
| `trust_remote_code` | `bool` | `False` | Security opt-in for custom model code [tests/test_model_settings.py:35-36]() |

Sources: [tests/test_model_settings.py:22-37]()

### Special Logic: KV Compression & Conflict Resolution
Certain settings that require per-request logits processors or specific execution paths interact with quantization schemes. For example, `turboquant_kv_bits` values are normalized via `normalize_turboquant_kv_bits()` [omlx/model_profiles.py:146-154](), and invalid configurations or conflicts (such as combining incompatible VLM MTP modes with KV compression) are explicitly rejected during validation [tests/test_admin_profiles_api.py:114-183]().

Sources: [omlx/model_profiles.py:146-154](), [tests/test_admin_profiles_api.py:114-183]()

---

## Profiles and Templates

oMLX supports grouping settings into **Profiles** (per-model) and **Global Templates** (cross-model) via `omlx/model_profiles.py`. This allows users to apply presets like "Coding" or "Creative" across models or bind specific configurations to individual model files.

### Field Categorization
Settings are split into discrete categories to control where they can be saved:
*   **Universal Fields**: Eligible for both global templates and per-model profiles (e.g., `max_context_window`, `temperature`, `top_p`, `chat_template_kwargs`) [omlx/model_profiles.py:20-42]().
*   **Model-Specific Fields**: Eligible for per-model profiles only, as they depend directly on architecture-specific features (e.g., `turboquant_kv_enabled`, `turboquant_kv_scheme`, `moe_expert_offload_enabled`, `dflash_enabled`, `mtp_enabled`, `qwen35_ane_prefill_enabled`) [omlx/model_profiles.py:44-90]().
*   **Excluded Fields**: Never stored in profiles or templates for security, identity, or management reasons (e.g., `is_pinned`, `is_default`, `is_hidden`, `trust_remote_code`, `model_alias`, `ttl_seconds`) [omlx/model_profiles.py:92-120]().

Sources: [omlx/model_profiles.py:20-120]()

### `ModelProfile` Dataclass
The `ModelProfile` dataclass serializes saved bundles of `ModelSettings` values alongside metadata such as timestamps, display names, and API names [omlx/model_profiles.py:166-189]().

Sources: [omlx/model_profiles.py:166-189]()

---

## `ModelSettingsManager`

`ModelSettingsManager` owns the lifecycle of the persistent configuration storage (`model_settings.json` and model profiles). It validates incoming changes, filters keys using allowlists defined in `omlx/model_profiles.py`, and serializes updates safely.

**Diagram: ModelSettingsManager Internal Structure**

```mermaid
classDiagram
    class ModelSettingsManager {
        +base_path: Path
        +settings_file: Path
        -_lock: threading.Lock
        -_settings: Dict~str, ModelSettings~
        +get_settings(model_id: str) ModelSettings
        +set_settings(model_id: str, settings: ModelSettings)
        +save_profile(model_id, name, display_name, settings)
        +apply_profile(model_id, profile_name)
        -_load()
        -_save()
    }
    class ModelProfile {
        +name: str
        +display_name: str
        +settings: dict
        +to_dict() dict
        +from_dict(data) ModelProfile
    }
    ModelSettingsManager "1" o-- "0..*" ModelProfile : "manages profiles"
```

Sources: [omlx/model_profiles.py:166-199](), [tests/test_model_settings_profiles.py:1-65]()

### Initialization and File Loading
`ModelSettingsManager` loads configurations from disk upon initialization, filtering out invalid or unrecognized fields through `_filter_and_sanitize()` and `filter_profile_fields()` [omlx/model_profiles.py:127-163](). Partial updates validate merged settings against existing base configurations before persisting changes [tests/test_admin_profiles_api.py:137-158](), [tests/test_model_settings_profiles.py:56-65]().

Sources: [omlx/model_profiles.py:127-163](), [tests/test_admin_profiles_api.py:137-158]()

---

## Admin UI and API Integration

The admin routes and UI components interact with `ModelSettingsManager` to expose endpoints for updating model settings, managing named profiles, and enforcing validation constraints.

| API / Action | Module Reference | Purpose |
|---|---|---|
| Profile CRUD | `omlx.model_settings` / `omlx.model_profiles` | Save, update, rename, and delete model profiles [tests/test_model_settings_profiles.py:70-137]() |
| Settings Validation | `omlx.admin.routes` | Validate partial updates and reject malformed quantization schemes [tests/test_admin_profiles_api.py:114-136]() |
| Profile Application | `ModelSettingsManager.apply_profile()` | Apply a saved profile's settings to the active model state [tests/test_model_settings_profiles.py:50-55]() |

Sources: [tests/test_admin_profiles_api.py:114-183](), [tests/test_model_settings_profiles.py:70-137]()

---

# Page: Runtime Settings Application

# Runtime Settings Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_admin_server_aliases.py](tests/test_admin_server_aliases.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



This document details which configuration settings can be applied live without restarting the oMLX server, and describes the underlying mechanisms and control flow used for hot-reloading state across components.

## Overview

oMLX runtime configuration management distinguishes between settings that can take effect immediately and those that require a full application restart. By dividing settings into these tiers, the server avoids unnecessary downtime during parameter tuning, quota adjustments, or model path re-scanning.

- **Live Settings**: Modified through the admin dashboard or API, these immediately update active state variables or trigger safe subsystem re-initializations (e.g., log levels, memory admission ceilings, cache paths, and decoding burst parameters).
- **Restart-Required Settings**: Core bootstrap parameters—such as network binding hosts, server ports, or request concurrency limits baked into the scheduler configuration at startup—require a server restart [omlx/settings.py:190-205](), [omlx/admin/routes.py:1224-1225]().

Sources: `[omlx/admin/routes.py:1220-1258]()`, `[omlx/settings.py:190-205]()`

## Settings Categories

The following table summarizes global configuration parameters and their runtime application status as implemented in the admin router and settings manager:

| Setting | Category | Runtime Application Function | Notes |
| :--- | :--- | :--- | :--- |
| `log_level` | Live | `_apply_log_level_runtime` | Updates oMLX and uvicorn loggers [omlx/admin/routes.py:1260-1286]() |
| `model_dirs` | Live | `_apply_model_dirs_runtime` | Unloads loaded models and re-scans directories [omlx/admin/routes.py:1288-1355]() |
| `max_model_memory` | Live | `_apply_max_model_memory_runtime` | Triggers LRU eviction if quota is exceeded [omlx/admin/routes.py:1401-1443]() |
| `memory_guard_*` | Live | `_apply_max_process_memory_runtime` | Configures `ProcessMemoryEnforcer` [omlx/admin/routes.py:1446-1511]() |
| `cache_enabled` / `ssd_cache_*` | Live | `_apply_cache_settings_runtime` | Clears active engines to bind new cache limits [omlx/admin/routes.py:1514-1595]() |
| `burst_decode_mode` | Live | `_apply_server_settings_runtime` | Mutates `OMLX_DECODE_BURST_*` environment variables [omlx/admin/routes.py:1357-1399]() |
| `sampling_*` | Live | `_apply_sampling_settings_runtime` | Updates global generation defaults for new requests [omlx/admin/routes.py:1598-1627]() |
| `host` | Restart Required | N/A | Bound during `uvicorn` startup sequence [omlx/admin/routes.py:1224-1224]() |
| `port` | Restart Required | N/A | Bound during `uvicorn` startup sequence [omlx/admin/routes.py:1225-1225]() |

Sources: `[omlx/admin/routes.py:1220-1627]()`, `[omlx/settings.py:190-206]()`

## Settings Application Flow

When a user modifies configuration options via the web administration interface, the Alpine.js frontend marshals the payload to the backend API endpoint (`POST /admin/api/global-settings`), which validates the input, persists the state to disk, and dispatches updates to live subsystems.

### Settings Update Sequence
```mermaid
sequenceDiagram
    participant UI as "dashboard.js"
    participant API as "routes.py"
    participant Settings as "GlobalSettings"
    participant Runtime as "_apply_*_runtime"
    participant State as "_server_state"
    
    UI->>API: "POST /admin/api/global-settings"
    Note over API: "Validate GlobalSettingsRequest"
    API->>Settings: "Persist changes via settings.save()"
    
    alt "Live Setting Changed"
        API->>Runtime: "_apply_log_level_runtime(level)"
        Runtime->>State: "Update logging.getLogger() levels"
        
        API->>Runtime: "_apply_model_dirs_runtime(dirs)"
        Runtime->>State: "engine_pool.discover_models()"
        
        API->>Runtime: "_apply_server_settings_runtime(mode)"
        Runtime->>State: "Update OMLX_DECODE_BURST env vars"
        
        API->>Runtime: "_apply_max_model_memory_runtime(bytes)"
        Runtime->>State: "engine_pool.set_max_model_memory(bytes)"
        
        API->>Runtime: "_apply_cache_settings_runtime(...)"
        Runtime->>State: "Unload models to refresh SchedulerConfig"
    end
    
    API-->>UI: "200 OK + Application Summary"
```

Sources: `[omlx/admin/routes.py:1630-1737]()`, `[omlx/settings.py:600-680]()`

## Runtime Application Mechanisms

### Log Level Application
The `_apply_log_level_runtime` helper updates logging verbosity dynamically across the application execution context [omlx/admin/routes.py:1260-1286](). It iterates through registered oMLX module loggers and aligns `uvicorn` and `uvicorn.access` log levels [omlx/admin/routes.py:1276-1286]().

Sources: `[omlx/admin/routes.py:1260-1286]()`

### Burst Decode Mode Application
The `_apply_server_settings_runtime` function manages switching between decode stepping profiles (`off`, `light`, `balanced`, `aggressive`) [omlx/settings.py:163-186](). It invokes `burst_decode_env(mode)` to translate modes into environment variables (`OMLX_DECODE_BURST_MAX_STEPS`, `OMLX_DECODE_BURST_BUDGET_SINGLE_S`), ensuring subsequent model loads and batch generations pick up the changes without restarting [omlx/admin/routes.py:1357-1399](), `[omlx/settings.py:172-186]().`

Sources: `[omlx/admin/routes.py:1357-1399]()`, `[omlx/settings.py:163-186]()`

### Model Memory Limit Application
The `_apply_max_model_memory_runtime` function updates memory thresholds managed by `EnginePool` [omlx/engine_pool.py:1-32](). If the updated ceiling falls below current resident memory usage, the pool executes an LRU (Least Recently Used) eviction loop, progressively unloading unpinned models until total footprint requirements are satisfied [omlx/admin/routes.py:1401-1443]().

Sources: `[omlx/admin/routes.py:1401-1443]()`, `[omlx/engine_pool.py:1-32]()`

### Cache Configuration Application
Because tiered cache settings (such as SSD directory paths and maximum storage budgets) are bound during `SchedulerConfig` initialization, changing them live requires flushing active inference engines [omlx/admin/routes.py:1514-1595](). The application unloads resident models so that subsequent inference requests instantiate fresh cache managers with the new parameters [omlx/admin/routes.py:1588-1593]().

Sources: `[omlx/admin/routes.py:1514-1595]()`

## Code Entity Reference

### Runtime Application Entities
The following diagram maps high-level architectural concepts to the concrete classes and state holders handling hot-reloading within the codebase:

```mermaid
classDiagram
    class AdminRoutes {
        +_apply_log_level_runtime()
        +_apply_model_dirs_runtime()
        +_apply_max_model_memory_runtime()
        +_apply_cache_settings_runtime()
        +_apply_server_settings_runtime()
    }
    class EnginePool {
        +_current_ceiling()
        +discover_models()
        +resolve_model_id()
    }
    class ProcessMemoryEnforcer {
        +max_bytes
        +stop()
        +start()
    }
    class GlobalSettings {
        +server
        +cache
        +auth
        +save()
    }

    AdminRoutes --> GlobalSettings : "Persists via save()"
    AdminRoutes --> EnginePool : "Modifies memory limits & discovery"
    AdminRoutes --> ProcessMemoryEnforcer : "Starts/Stops/Updates limits"
```

Sources: `[omlx/admin/routes.py:1260-1627]()`, `[omlx/engine_pool.py:1-55]()`, `[omlx/settings.py:189-206]()`

### Key Data Structures
- **`GlobalSettingsRequest`**: Pydantic validation schema handling incoming configuration updates from administrative endpoints [omlx/admin/routes.py:1220-1241]().
- **`GlobalSettings`**: Centralized configuration container responsible for filesystem persistence (`settings.json`) and configuration merging [omlx/settings.py:189-206]().
- **`_server_state`**: Module-level reference container in `omlx/admin/routes.py` holding active pointers to the `EnginePool` and auxiliary process guards [omlx/admin/routes.py:1250-1258]().

Sources: `[omlx/admin/routes.py:1220-1258]()`, `[omlx/settings.py:189-206]()`

---

# Page: Admin Dashboard

# Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-web/omlx_web/static/css/tailwind.css](apps/omlx-web/omlx_web/static/css/tailwind.css)
- [apps/omlx-web/omlx_web/templates/dashboard/_models.html](apps/omlx-web/omlx_web/templates/dashboard/_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html](apps/omlx-web/omlx_web/templates/dashboard/_navbar.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_settings.html](apps/omlx-web/omlx_web/templates/dashboard/_settings.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_usage.html](apps/omlx-web/omlx_web/templates/dashboard/_usage.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



The Admin Dashboard provides a web-based management interface for monitoring, configuring, and controlling the oMLX server [omlx/admin/routes.py:2-9](). Built on a FastAPI backend [omlx/admin/routes.py:31-32]() and an Alpine.js reactive frontend [omlx/admin/static/js/dashboard.js:101-102](), it offers comprehensive control over model loading [omlx/engine_pool.py:5-11](), global and per-model settings [omlx/model_settings.py:1-6](), real-time monitoring [omlx/admin/routes.py:6-7](), benchmarks [omlx/admin/benchmark.py:121-127](), and model downloads [omlx/admin/hf_downloader.py:1-5]().

Sources: [omlx/admin/routes.py:1-10](), [omlx/admin/static/js/dashboard.js:100-110](), [omlx/engine_pool.py:1-12]()

## Overview

The dashboard interface is structured around core operational tabs and backend controllers that expose administrative routes [omlx/admin/routes.py:4-9](). It uses Tailwind CSS for layout rendering and supports extensive localization [omlx/admin/i18n/en.json:1-10](). 

For API endpoint details consumed by external systems, see [OpenAI-Compatible API](#4.1) and [Anthropic Messages API](#4.2). For general server configurations, see [Configuration](#7).

Sources: [omlx/admin/routes.py:4-9](), [omlx/admin/i18n/en.json:1-15]()

## Architecture

### Backend and Frontend Component Flow

The following diagram maps high-level user interface elements to their respective backend route handlers and state management classes in the codebase.

Title: "Dashboard Component to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space: Frontend UI"
        BrowserUI["Web Browser Client"]
        DashboardJS["AlpineJS State Object dashboard()"]
    end

    subgraph "Code Entity Space: Backend Routing & Auth"
        APIRouterInstance["APIRouter omlx/admin/routes.py"]
        RequireAdminDep["Dependency require_admin omlx/admin/auth.py"]
        GlobalSettingsCls["GlobalSettings omlx/settings.py"]
        EnginePoolCls["EnginePool omlx/engine_pool.py"]
    end

    BrowserUI -->|"HTTP GET/POST"| APIRouterInstance
    DashboardJS -->|"JSON Fetch Requests"| APIRouterInstance
    APIRouterInstance -->|"Depends on"| RequireAdminDep
    APIRouterInstance -->|"Reads/Writes"| GlobalSettingsCls
    APIRouterInstance -->|"Manages"| EnginePoolCls
```

Sources: [omlx/admin/routes.py:28-40](), [omlx/admin/auth.py:112-120](), [omlx/settings.py:189-195](), [omlx/engine_pool.py:15-22]()

### Tab Navigation and Route Routing

The frontend dispatches tab selection events directly to specialized backend REST endpoints.

Title: "Tab Navigation and Route Execution"
```mermaid
graph LR
    subgraph "Frontend Tabs dashboard.js"
        StatusTab["Status Tab mainTab=status"]
        SettingsTab["Settings Tab mainTab=settings"]
        ModelsTab["Models Tab mainTab=models"]
    end

    subgraph "Backend Endpoints omlx/admin/routes.py"
        StatsRoute["GET /admin/api/stats"]
        SettingsRoute["GET/POST /admin/api/global-settings"]
        ModelsRoute["GET /admin/api/models"]
    end

    StatusTab --> StatsRoute
    SettingsTab --> SettingsRoute
    ModelsTab --> ModelsRoute
```

Sources: [omlx/admin/routes.py:5-9](), [omlx/admin/static/js/dashboard.js:89-92]()

---

## Child Feature Areas

The admin dashboard features are modularized into several dedicated functional areas covered by the child pages below.

### Admin API Routes
The backend API layer provides authentication, model management, settings modification, and statistics retrieval endpoints protected by administrative access control [omlx/admin/routes.py:4-9](). For details, see [Admin API Routes](#8.1).
Sources: [omlx/admin/routes.py:1-40]()

### Dashboard UI Components
The user interface is powered by Alpine.js components [omlx/admin/static/js/dashboard.js:101-102]() handling reactive state [omlx/admin/templates/dashboard/_settings.html:2-6](), active model visualizers [omlx/admin/templates/dashboard/blocks/_active_models.html:1-5](), and global configuration panels [omlx/admin/templates/dashboard/blocks/_claude_code.html:1-8](). For details, see [Dashboard UI Components](#8.2).
Sources: [omlx/admin/static/js/dashboard.js:100-115](), [omlx/admin/templates/dashboard/_settings.html:1-10]()

### Model Downloader
Model integration leverages HuggingFace and ModelScope client utilities for discovery, search filtering, downloads, and remote repository uploads [omlx/admin/hf_downloader.py:1-10](). For details, see [Model Downloader](#8.3).
Sources: [omlx/admin/hf_downloader.py:1-20]()

### Benchmark Tool
Performance and evaluation capabilities are exposed through dedicated benchmarking tools measuring prefill tokens, generation throughput, and memory limits [omlx/admin/benchmark.py:121-127](). For details, see [Benchmark Tool](#8.4).
Sources: [omlx/admin/benchmark.py:120-130]()

### Chat Interface
Interactive model testing is supported via a multi-turn chat UI integrated directly into the administrative control panel [omlx/admin/i18n/en.json:35-42](). For details, see [Chat Interface](#8.5).
Sources: [omlx/admin/i18n/en.json:30-45]()

### Internationalization
The i18n system manages dynamic locale translation files covering multiple natural languages with seamless switching logic [omlx/admin/i18n/en.json:1-10](). For details, see [Internationalization](#8.6).
Sources: [omlx/admin/i18n/en.json:1-20]()

### Authentication and Security
Security measures include session token lifecycle controls [omlx/admin/auth.py:45-55](), lockout protection [omlx/admin/auth.py:110-115](), and sub-key restrictions for programmatic API access [omlx/admin/routes.py:80-90](). For details, see [Authentication and Security](#8.7).
Sources: [omlx/admin/auth.py:45-60](), [omlx/admin/routes.py:75-95]()

### Real-Time Monitoring
Live operational telemetry tracks token processing rates, cache memory distribution, GPU keep-warm intervals [omlx/engine_pool.py:105-118](), and active model residency [omlx/admin/templates/dashboard/blocks/_active_models.html:5-15](). For details, see [Real-Time Monitoring](#8.8).
Sources: [omlx/engine_pool.py:105-120](), [omlx/admin/templates/dashboard/blocks/_active_models.html:1-20]()

---

# Page: Admin API Routes

# Admin API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/external_api.py](omlx/admin/external_api.py)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_external_api.py](tests/test_external_api.py)
- [tests/test_settings.py](tests/test_settings.py)

</details>



## Purpose and Scope

This page documents the backend API endpoints mounted under the `/admin` prefix in the oMLX server. These routes provide the programmatic and UI-facing backend for the web-based management dashboard, covering authentication, session lifecycle, model loading/unloading, configuration modifications, performance monitoring, and internationalization.

Sources: [omlx/admin/routes.py:1-10](), [omlx/admin/auth.py:107-120]()

---

## Module Layout and Component Architecture

The admin API is implemented primarily in `omlx/admin/routes.py`, which defines a FastAPI `APIRouter` [omlx/admin/routes.py:31-31](). Authentication and session verification logic are isolated within `omlx/admin/auth.py` [omlx/admin/routes.py:107-120](). 

The following diagram maps the high-level management concepts to their concrete code entities in the oMLX codebase:

**Title: Natural language to code entity mapping for admin subsystems**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AdminPanelAPI"]
        B["SessionAuthentication"]
        C["EngineMemoryPool"]
        D["GlobalConfiguration"]
    end

    subgraph "CodeEntitySpace"
        E["omlx/admin/routes.py"]
        F["omlx/admin/auth.py"]
        G["omlx/engine_pool.py"]
        H["omlx/settings.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [omlx/admin/routes.py:1-120](), [omlx/admin/auth.py:107-120](), [omlx/engine_pool.py:17-54](), [omlx/settings.py:189-206]()

Sources: [omlx/admin/routes.py:1-40](), [omlx/admin/auth.py:107-120]()

---

## Authentication and Session Management

oMLX implements a dual authentication system supporting programmatic API key usage and signed session cookies for browser-based administration.

### Session Management Implementation
Admin sessions are handled using `URLSafeTimedSerializer`. Tokens are signed using secret keys derived from `GlobalSettings` [omlx/admin/auth.py:107-120]().

* **Session Expiration Windows**:
    * Standard Session: 24 hours (`SESSION_MAX_AGE`) [omlx/admin/auth.py:109-109]().
    * Remember Me Session: 30 days (`REMEMBER_ME_MAX_AGE`) [omlx/admin/auth.py:108-108]().

### Authentication Flow

**Title: Admin authentication and session validation sequence**
```mermaid
sequenceDiagram
    participant B as "BrowserClient"
    participant R as "omlx/admin/routes.py"
    participant A as "omlx/admin/auth.py"

    B->>R: "POST /admin/api/login"
    R->>A: "verify_api_key(provided, actual)"
    A-->>R: "ConstantTimeComparisonResult"
    R->>A: "create_session_token()"
    A-->>R: "SignedToken"
    R-->>B: "Set-Cookie: omlx_admin_session"

    Note over B,R: "Authenticated Admin Request"
    B->>R: "GET /admin/api/stats"
    R->>A: "require_admin(request)"
    A->>A: "verify_session(request)"
    A-->>R: "ValidSessionContext"
    R-->>B: "JSONStatsResponse"
```
Sources: [omlx/admin/routes.py:68-72](), [omlx/admin/auth.py:107-120]()

Sources: [omlx/admin/routes.py:68-120](), [omlx/admin/auth.py:107-120]()

---

## API Endpoint Reference

### Authentication Routes
| Method | Path | Description |
|---|---|---|
| `POST` | `/admin/api/login` | Validates API key and issues signed admin session cookies [omlx/admin/routes.py:68-72](). |
| `POST` | `/admin/api/setup-api-key` | Bootstraps the initial server API key if none is configured [omlx/admin/routes.py:75-80](). |
| `POST` | `/admin/api/sub-keys` | Generates a new `SubKeyEntry` for scoped API-only access [omlx/admin/routes.py:82-87](). |
| `DELETE` | `/admin/api/sub-keys` | Revokes and deletes a specific `SubKeyEntry` [omlx/admin/routes.py:89-93](). |

Sources: [omlx/admin/routes.py:68-93](), [omlx/admin/auth.py:107-120]()

### Model Management and Control Flow
These endpoints interact with `EnginePool` to manage active model residency, memory allocation, and parameter configuration.

**Title: Model lifecycle control interaction data flow**
```mermaid
flowchart LR
    subgraph "AdminAPIRouter"
        L["load_model_endpoint"]
        U["unload_model_endpoint"]
        S["update_settings_endpoint"]
    end

    subgraph "CoreManagers"
        EP["EnginePool"]
        MSM["ModelSettingsManager"]
        MS["ModelSettings"]
    end

    L -->|"get_entry(model_id)"| EP
    U -->|"_unload_engine(model_id)"| EP
    S -->|"update_settings(model_id)"| MSM
    MSM -->|"stores"| MS
```
Sources: [omlx/admin/routes.py:112-189](), [omlx/engine_pool.py:17-54](), [omlx/model_settings.py:67-67]()

* **`GET /admin/api/models`**: Enumerates all discovered model directories, reporting loading state, `estimated_size`, and `engine_type` [omlx/engine_pool.py:36-54]().
* **`PUT /admin/api/models/{model_id}/settings`**: Modifies per-model configurations stored via `ModelSettingsManager`, including sampling parameters (`temperature`, `max_tokens`), pinning flags (`is_pinned`), and optimization toggles (`turboquant_kv_enabled`, `specprefill_enabled`, `dflash_enabled`, `mtp_enabled`) [omlx/admin/routes.py:112-189]().
* **`POST /admin/api/cache-probe`**: Tokenizes input prompts and inspects tiered block locations across hot RAM and cold SSD caches [omlx/admin/routes.py:95-110]().

Sources: [omlx/admin/routes.py:95-189](), [omlx/engine_pool.py:17-54](), [omlx/model_settings.py:67-67]()

### Global Settings Modification
The `POST /admin/api/global-settings` endpoint updates server-wide parameters via `GlobalSettings` [omlx/admin/routes.py:203-241]().

| Category | Key Fields | Runtime Effect |
|---|---|---|
| **Server** | `host`, `port`, `log_level` | Updates network binding parameters and runtime logging verbosity [omlx/settings.py:193-196](). |
| **Memory** | `prefill_memory_guard`, `memory_guard_tier` | Configures memory enforcement boundaries for `ProcessMemoryEnforcer` [omlx/engine_pool.py:92-92](). |
| **Cache** | `ssd_cache_dir`, `hot_cache_max_size` | Reconfigures `TieredCacheManager` path limits and capacities [omlx/settings.py:17-17](). |
| **Integrations** | `claude_code`, `mcp` | Updates external tool bridging and MCP server parameters [omlx/settings.py:18-23](). |

Sources: [omlx/admin/routes.py:203-241](), [omlx/settings.py:189](), [omlx/engine_pool.py:92-92]()

### Profiles and Templates
* **`POST /admin/api/profiles`**: Creates model-specific configuration profile overrides [omlx/admin/routes.py:191-201]().
* **`POST /admin/api/templates`**: Creates global parameter templates.
* **`GET /admin/api/profile-fields`**: Inspects metadata classifying universal versus model-specific settings fields [omlx/model_settings.py:3-6]().

Sources: [omlx/admin/routes.py:191-201](), [omlx/model_settings.py:3-6]()

---

## Statistics, Monitoring, and Update Control

The `GET /admin/api/stats` endpoint aggregates real-time metrics from the engine pool and scheduler.

| Metric Group | Telemetry Data Points |
|---|---|
| **Throughput** | `avg_prefill_tps`, `avg_generation_tps` [omlx/engine_pool.py:36-54](). |
| **Cache Observability** | `total_cached_tokens`, `cache_efficiency` [omlx/engine_pool.py:36-54](). |
| **Speculative Decoding** | `accepted_draft_per_cycle`, `output_per_cycle`, `fallback_ar` [omlx/engine_pool.py:82-90](). |
| **Memory Footprint** | Resident RAM allocation, SSD cache utilization, eviction counts [omlx/engine_pool.py:92-92](). |

### Release and Update Checks
* **`GET /admin/api/update-check`**: Queries GitHub releases using `select_latest_release` [omlx/admin/routes.py:99-99]().
* **`POST /admin/api/update-install`**: Initiates background staging and application of binary updates.

Sources: [omlx/admin/routes.py:38-40](), [omlx/admin/routes.py:99-99](), [omlx/engine_pool.py:36-92]()

---

## Internationalization (i18n) Support

The admin endpoints serve localized strings dynamically matching the active locale configuration. Supported language files include:
* **English**: `en.json`
* **Chinese (Simplified/Traditional)**: `zh.json`, `zh-TW.json`
* **Japanese**: `ja.json`
* **Korean**: `ko.json`
* **Spanish**: `es.json`
* **Russian**: `ru.json`
* **French**: `fr.json`
* **Portuguese (Brazil)**: `pt-BR.json`

Sources: [omlx/admin/routes.py:1-10]()

---

# Page: Dashboard UI Components

# Dashboard UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-web/omlx_web/static/css/tailwind.css](apps/omlx-web/omlx_web/static/css/tailwind.css)
- [apps/omlx-web/omlx_web/static/js/cluster_v2.js](apps/omlx-web/omlx_web/static/js/cluster_v2.js)
- [apps/omlx-web/omlx_web/static/js/dashboard.js](apps/omlx-web/omlx_web/static/js/dashboard.js)
- [apps/omlx-web/omlx_web/templates/dashboard/_bench.html](apps/omlx-web/omlx_web/templates/dashboard/_bench.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_bench_accuracy.html](apps/omlx-web/omlx_web/templates/dashboard/_bench_accuracy.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_bench_context.html](apps/omlx-web/omlx_web/templates/dashboard/_bench_context.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_cluster_v2.html](apps/omlx-web/omlx_web/templates/dashboard/_cluster_v2.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_logs.html](apps/omlx-web/omlx_web/templates/dashboard/_logs.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html](apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_models.html](apps/omlx-web/omlx_web/templates/dashboard/_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html](apps/omlx-web/omlx_web/templates/dashboard/_navbar.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_settings.html](apps/omlx-web/omlx_web/templates/dashboard/_settings.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_usage.html](apps/omlx-web/omlx_web/templates/dashboard/_usage.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_api_endpoints.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_cache_observability.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_cache_observability.html)
- [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html](apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html)
- [apps/omlx-web/tests/test_admin_model_settings_template.py](apps/omlx-web/tests/test_admin_model_settings_template.py)

</details>



This page describes the Alpine.js-based frontend components for status monitoring, model management, and settings configuration within the oMLX web dashboard (`apps/omlx-web/omlx_web/`). It covers the reactive component architecture, state management patterns, tab systems, and individual UI widgets.

For backend API endpoints called by these components, see [Admin API Routes](8.1). For specialized features like model downloading, benchmarking, and the chat interface, see [Model Downloader](8.3), [Benchmark Tool](8.4), and [Chat Interface](8.5).

---

## 1. Component Architecture & Technology Stack

The oMLX admin interface is structured as a single-page application (SPA) powered by Alpine.js for client-side reactivity, Jinja2 for server-side layout generation, and Tailwind CSS for utility-first styling.

### System-to-Code Mapping: Frontend Stack
The following diagram bridges natural language functional concepts to their exact code implementations in the codebase.

Title: "Frontend Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        Base["Base Layout Template"]
        MainDash["Main Dashboard Controller"]
        TabStatus["Status Monitoring View"]
        TabSettings["Global & Model Settings"]
        TabModels["Model Manager & Downloader"]
        TabLogs["System Log Viewer"]
    end
    
    subgraph "Code Entity Space"
        BaseHTML["apps/omlx-web/omlx_web/templates/dashboard/_navbar.html"]
        DashJS["apps/omlx-web/omlx_web/static/js/dashboard.js"]
        StatusTmpl["apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html"]
        SettingsTmpl["apps/omlx-web/omlx_web/templates/dashboard/_settings.html"]
        ModelsTmpl["apps/omlx-web/omlx_web/templates/dashboard/_models.html"]
        LogsTmpl["apps/omlx-web/omlx_web/templates/dashboard/_logs.html"]
    end
    
    Base --> BaseHTML
    MainDash --> DashJS
    TabStatus --> StatusTmpl
    TabSettings --> SettingsTmpl
    TabModels --> ModelsTmpl
    TabLogs --> LogsTmpl
    
    DashJS -- "Drives Reactivity" --> SettingsTmpl
    DashJS -- "Controls State" --> ModelsTmpl
```
**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:128-135](), [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html:1-2](), [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:1-3]()

### Technology Stack Summary

| Layer | Library / Tool | Purpose |
|-------|----------------|---------|
| Reactivity | Alpine.js (`dashboard()`) | Client-side data binding and local state management [apps/omlx-web/omlx_web/static/js/dashboard.js:128-135]() |
| Styling | Tailwind CSS (`tailwind.css`) | Responsive utility-based layout design [apps/omlx-web/omlx_web/static/css/tailwind.css:1]() |
| Templating | Jinja2 Engine | Server-rendered component composition with i18n support [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:1-5]() |
| Icons | Lucide SVG System | Dynamic iconography for operational states and actions [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html:5-24]() |

**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:128-135](), [apps/omlx-web/omlx_web/static/css/tailwind.css:1](), [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:1-5]()

---

## 2. Main Alpine.js Component & State Flow

The root dashboard application is initialized via the global `dashboard()` factory function in `dashboard.js`. It encapsulates all tabs, modal states, reactive form values, and polling timers.

### State & Data Flow Architecture
The state container synchronizes local UI preferences with backend Admin API endpoints and browser storage.

Title: "Dashboard State Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["Dashboard User"]
        SettingsUI["Settings Panels"]
        ModelModal["Model Settings Modal"]
    end

    subgraph "Code Entity Space"
        DashFn["dashboard() function in apps/omlx-web/omlx_web/static/js/dashboard.js"]
        GlobalObj["globalSettings object"]
        ModalTmpl["apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html"]
        LocalStorage["localStorage (THEME_STORAGE_KEY)"]
    end

    User -- "Interacts with UI" --> SettingsUI
    SettingsUI -- "Modifies" --> GlobalObj
    ModelModal -- "Reads/Writes" --> ModalTmpl
    DashFn -- "Persists Preferences" --> LocalStorage
    GlobalObj -- "Synchronizes with" --> DashFn
```
**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:98-163](), [apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html:1-15]()

### State Categories
1. **Theme & Readability**: Tracks `theme`, `activeTheme`, and `enhancedReadability` backed by `localStorage` keys `omlx-chat-theme` and `omlx-enhanced-readability` [apps/omlx-web/omlx_web/static/js/dashboard.js:98-139]().
2. **Navigation & Sections**: Manages `mainTab`, `activeTab`, `modelsTab`, and scroll-spy anchors for settings rails (`settingsActiveSection`, `modelSettingsActiveSection`) [apps/omlx-web/omlx_web/static/js/dashboard.js:93-155]().
3. **Global and Per-Model Settings**: Stores objects like `globalSettings` and `modelSettings` that map 1:1 to backend configuration schemas [apps/omlx-web/omlx_web/static/js/dashboard.js:160-163]().

**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:98-163]()

---

## 3. Tab System & Navigation

The dashboard partitions features across main tabs defined by `DASHBOARD_MAIN_TABS`: `status`, `cluster`, `settings`, `models`, `logs`, and `bench` [apps/omlx-web/omlx_web/static/js/dashboard.js:93]().

### Navigation Architecture
* **Top Navigation Bar (`_navbar.html`)**: Renders the oMLX logo, version indicator, responsive mobile menu toggle, and tab buttons (`tab-status`, `tab-cluster`, `tab-models`, etc.) with ARIA accessibility roles [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html:1-109]().
* **Sub-Navigation & Segmented Controls**: Used extensively in `_settings.html` and `_models.html` to toggle sub-views (e.g., global settings vs model settings, manager vs downloader vs quantizer vs uploader) [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:1-6](), [apps/omlx-web/omlx_web/templates/dashboard/_models.html:1-7]().

**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:93](), [apps/omlx-web/omlx_web/templates/dashboard/_navbar.html:1-109](), [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:1-6]()

---

## 4. Status Monitoring & Active Models

The Status view provides real-time operational telemetry, serving statistics, and active model pressure indicators.

### Active Models Widget (`_active_models.html`)
The active models block visualizes memory consumption, pressure gauges, and individual model states:
* **Memory Pressure Bar**: Tracks serving memory utilization against configured soft and hard limits via `activeModelsPressureBarStyle` and `activeModelsSoftMarkerStyle` [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html:8-42]().
* **Model Status Rows**: Displays model IDs, pin badges, distributed cluster roles, prefill progress (`prefilling`), and active request counts (`active_requests`) [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html:51-90]().

**Sources:** [apps/omlx-web/omlx_web/templates/dashboard/blocks/_active_models.html:1-90]()

---

## 5. Model Management & Settings Configuration

Model management and configuration are divided between the model manager table (`_models.html`) and the fine-grained model settings modal (`_modal_model_settings.html`).

### Model Settings Modal (`_modal_model_settings.html`)
The modal dialog allows adjusting parameters for a selected model with snapshot recipe actions (`reset`, `optimal`, `recipe`) [apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html:1-33]().
* **Model Type Filtering**: Specialized sets in `dashboard.js` (`OCR_CONFIG_MODEL_TYPES`, `DSA_MODEL_TYPES`, `DIFFUSION_CONFIG_MODEL_TYPES`) condition which settings are exposed [apps/omlx-web/omlx_web/static/js/dashboard.js:1-10]().
* **Diffusion Model Guards**: `DIFFUSION_UNSUPPORTED_PROFILE_FIELDS` ensures that unsupported sampling or reasoning fields are hidden for diffusion-based models [apps/omlx-web/omlx_web/static/js/dashboard.js:14-73]().
* **Reasoning Effort Presets**: Supports effort presets (`low`, `medium`, `high`, `xhigh`, `max`) or custom numerical entries [apps/omlx-web/tests/test_admin_model_settings_template.py:79-116]().

**Sources:** [apps/omlx-web/omlx_web/static/js/dashboard.js:1-73](), [apps/omlx-web/omlx_web/templates/dashboard/_modal_model_settings.html:1-84](), [apps/omlx-web/tests/test_admin_model_settings_template.py:79-116]()

---

## 6. Integrations & Claude Code Widget

The dashboard surfaces setup helpers and configuration widgets for external developer tools.

### Claude Code Integration (`_claude_code.html` and `_applications.html`)
* **Mode Toggle**: Switches between `cloud` and `local` execution modes for Claude Code [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html:11-24]().
* **Per-Tier Model Selectors**: In local mode, provides dropdown selectors for mapping `opus`, `sonnet`, and `haiku` logical tiers to loaded LLM instances [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html:45-90]().
* **Command Generation**: Dynamically builds shell invocation commands with clipboard copy utilities [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html:26-41]().

**Sources:** [apps/omlx-web/omlx_web/templates/dashboard/blocks/_claude_code.html:1-90](), [apps/omlx-web/omlx_web/templates/dashboard/blocks/_applications.html:1-80]()

---

## 7. Localization and I18n

The dashboard UI supports multilingual strings via JSON translation assets and the client-side `window.t()` translator helper.

### Supported Locales
* **English (`en`)**
* **Chinese (`zh`, `zh-TW`)**
* **Japanese (`ja`)**
* **Korean (`ko`)**
* **Spanish (`es`)**
* **Russian (`ru`)**
* **French (`fr`)**
* **Portuguese (`pt-BR`)**

**Sources:** [apps/omlx-web/omlx_web/templates/dashboard/_settings.html:73-86]()

---

# Page: Model Downloader

# Model Downloader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/Net/DTO/HFTaskDTO.swift](apps/omlx-mac/Sources/Net/DTO/HFTaskDTO.swift)
- [docs/Splash.md](docs/Splash.md)
- [omlx/_hf_download_worker.py](omlx/_hf_download_worker.py)
- [omlx/admin/hf_downloader.py](omlx/admin/hf_downloader.py)
- [omlx/admin/hf_uploader.py](omlx/admin/hf_uploader.py)
- [omlx/admin/ms_downloader.py](omlx/admin/ms_downloader.py)
- [omlx/engine/splash.py](omlx/engine/splash.py)
- [omlx/gguf.py](omlx/gguf.py)
- [tests/test_hf_downloader.py](tests/test_hf_downloader.py)
- [tests/test_hf_uploader.py](tests/test_hf_uploader.py)
- [tests/test_ms_downloader.py](tests/test_ms_downloader.py)
- [tests/test_splash_engine.py](tests/test_splash_engine.py)

</details>



The Model Downloader subsystem provides integrated search, download, and management capabilities for MLX and GGUF format models from HuggingFace Hub and ModelScope directly within the oMLX admin panel [omlx/admin/hf_downloader.py:2-8](), [omlx/admin/ms_downloader.py:2-6](). It includes background task queues, cooperative cancellation, stalled download detection, proxy/mirror redirect resolution, and support for uploading quantized oQ models back to the HuggingFace Hub [omlx/admin/hf_uploader.py:2-6]().

Sources: [omlx/admin/hf_downloader.py:2-8](), [omlx/admin/ms_downloader.py:2-6](), [omlx/admin/hf_uploader.py:2-6]()

---

## Architecture Overview

The download subsystem is split into dedicated backend downloader modules (`HFDownloader` and `MSDownloader`) and an uploader module (`HFUploader`), exposed through REST API routes in `omlx/admin/routes.py` and visualized in the Alpine.js frontend templates (`omlx/admin/templates/dashboard/_models.html`).

### System Components and Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["Admin Dashboard Models Tab<br/>(omlx/admin/templates/dashboard/_models.html)"]
        Search["Model Search & Recommended UI"]
        Monitor["Download Task Monitor"]
    end

    subgraph "CodeEntitySpace"
        Routes["Admin API Routes<br/>(omlx/admin/routes.py)"]
        HFD["HFDownloader<br/>(omlx/admin/hf_downloader.py)"]
        MSD["MSDownloader<br/>(omlx/admin/ms_downloader.py)"]
        HFU["HFUploader<br/>(omlx/admin/hf_uploader.py)"]
        Worker["HF Download Worker<br/>(omlx/_hf_download_worker.py)"]
    end

    subgraph "ExternalHubs"
        HF["HuggingFace Hub<br/>(huggingface.co)"]
        MS["ModelScope Hub<br/>(modelscope.cn)"]
    end

    UI --> Search
    UI --> Monitor
    Search --> Routes
    Monitor --> Routes
    Routes --> HFD
    Routes --> MSD
    Routes --> HFU
    HFD --> Worker
    HFD --> HF
    MSD --> MS
    HFU --> HF
```

Sources: [omlx/admin/hf_downloader.py:223-233](), [omlx/admin/ms_downloader.py:284-293](), [omlx/admin/hf_uploader.py:161-176](), [omlx/_hf_download_worker.py:31-43]()

---

## Backend Downloader Integration

Global downloader instances are initialized during server startup and referenced across admin API routes. 

| Class | Primary File | Core Purpose | Key Dependencies |
| :--- | :--- | :--- | :--- |
| `HFDownloader` | `omlx/admin/hf_downloader.py` | Manages HuggingFace model searches, snapshots, and progress polling | `huggingface_hub`, `_hf_download_worker` |
| `MSDownloader` | `omlx/admin/ms_downloader.py` | Manages ModelScope model searches and directory size polling | `modelscope`, `requests` |
| `HFUploader` | `omlx/admin/hf_uploader.py` | Handles sequential uploading of oQ models and model card generation | `huggingface_hub`, `mlx.core` |
| `DownloadTask` | `omlx/admin/hf_downloader.py` | Represents task lifecycle state and progress metrics | `dataclasses` |

Sources: [omlx/admin/hf_downloader.py:31-43](), [omlx/admin/hf_downloader.py:182-196](), [omlx/admin/ms_downloader.py:31-45](), [omlx/admin/hf_uploader.py:18-22]()

---

## HuggingFace Download System

The `HFDownloader` orchestrates model pulling via `snapshot_download` [omlx/admin/hf_downloader.py:31-31]() while managing endpoint redirects [omlx/admin/hf_downloader.py:148-159]() and isolated worker processes [omlx/_hf_download_worker.py:31-43]().

### Cooperative Cancellation and Xet Support
To support task cancellation without leaving orphan threads, the downloader registers custom `tqdm` callbacks [omlx/admin/hf_downloader.py:115-137]() that raise `_DownloadCancelled` [omlx/admin/hf_downloader.py:34-34]() upon cancellation signals. For Xet transport failures, `_is_xet_transport_error` [omlx/admin/hf_downloader.py:37-37]() triggers `abort_xet_session()` [omlx/admin/hf_downloader.py:43-43]() or falls back to `_download_without_xet` [omlx/_hf_download_worker.py:31-43]().

### Task State Machine

```mermaid
stateDiagram-v2
    [*] --> PENDING : start_download()
    PENDING --> DOWNLOADING : _run_download_task()
    DOWNLOADING --> COMPLETED : snapshot_download success
    DOWNLOADING --> FAILED : exception / stall timeout
    DOWNLOADING --> CANCELLED : user cancel / _DownloadCancelled
    FAILED --> PENDING : retry_task()
    CANCELLED --> [*]
    COMPLETED --> [*]
    FAILED --> [*]
```

Sources: [omlx/admin/hf_downloader.py:30-43](), [omlx/admin/hf_downloader.py:171-196](), [omlx/_hf_download_worker.py:31-43]()

---

## HuggingFace Model Uploader

The `HFUploader` class provides queue-based sequential uploading of quantized oQ models to HuggingFace Hub [omlx/admin/hf_uploader.py:2-6]().

### Key Features
- **oQ Model Validation**: Automatically detects model folders containing the substring `"oQ"` [omlx/admin/hf_uploader.py:72-78]().
- **Model Card Generation**: Generates comprehensive `README.md` files (`_generate_model_card`) incorporating tensor storage layouts, quantization bit widths, and re-download notices [omlx/admin/hf_uploader.py:130-162]().
- **Sequential Queue**: Enforces single-file/single-task upload concurrency using `asyncio.Semaphore(1)` [omlx/admin/hf_uploader.py:176-176]().

Sources: [omlx/admin/hf_uploader.py:2-6](), [omlx/admin/hf_uploader.py:72-78](), [omlx/admin/hf_uploader.py:130-162]()

---

## ModelScope Download System

The `MSDownloader` class mirrors the HuggingFace workflow for ModelScope endpoints (`https://modelscope.cn`) [omlx/admin/ms_downloader.py:2-6]().

### Parameter Estimation and Enrichment
Because ModelScope API responses do not reliably return parameter counts, `_estimate_params_from_config` parses model `config.json` files to calculate approximate parameter counts for dense and MoE transformer models [omlx/admin/ms_downloader.py:140-204](). Metadata responses are cached in `_ENRICH_CACHE` with a 24-hour TTL to maintain UI responsiveness [omlx/admin/ms_downloader.py:114-138]().

Sources: [omlx/admin/ms_downloader.py:2-6](), [omlx/admin/ms_downloader.py:114-138](), [omlx/admin/ms_downloader.py:140-204]()

---

## Download Task Lifecycle

The sequence below details the interaction between admin API routes, background download worker threads, and task state tracking.

```mermaid
sequenceDiagram
    participant User as "User (Dashboard UI)"
    participant Route as "omlx/admin/routes.py"
    participant HFD as "HFDownloader"
    participant Task as "DownloadTask"
    participant Worker as "_hf_download_worker.py"

    User->>Route: POST /admin/api/hf/download
    Route->>HFD: start_download(repo_id)
    HFD->>Task: create DownloadTask(PENDING)
    HFD->>Worker: spawn subprocess / run thread
    activate Worker
    Worker->>Task: update status = DOWNLOADING
    loop Progress Polling
        HFD->>Task: update progress & speed_bps
    end
    Worker-->>HFD: completion / exit code 0
    HFD->>Task: update status = COMPLETED
    deactivate Worker
    Route-->>User: JSON response (task_id)
```

Sources: [omlx/admin/hf_downloader.py:171-196](), [omlx/admin/hf_downloader.py:223-233](), [omlx/_hf_download_worker.py:57-71]()

---

# Page: Benchmark Tool

# Benchmark Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/benchmark.py](omlx/admin/benchmark.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)

</details>



This page details the implementation of the performance testing and accuracy benchmarking interface in oMLX, centered around `omlx/admin/benchmark.py` and its associated execution logic, streaming protocols, and metric calculations [omlx/admin/benchmark.py:1-6]().

---

## Overview

The benchmarking interface provides automated throughput, latency, and memory utilization profiling across configurable prompt lengths, batch sizes, and hardware profiles [omlx/admin/benchmark.py:4-6](). It operates via server-side asynchronous execution managed by `BenchmarkRun` instances, streaming real-time progress to the web dashboard via Server-Sent Events (SSE) with an append-only event log and condition variable synchronization [omlx/admin/benchmark.py:161-180]().

The primary data structures and configuration options are controlled by `BenchmarkRequest`, which validates user inputs against strict parameters such as predefined prompt length blocks and valid batch sizes [omlx/admin/benchmark.py:109-147]().

---

## Benchmark Architecture and Code Entities

The benchmarking framework bridges API request validation, asynchronous task execution, engine pool management, and real-time client streaming.

```mermaid
flowchart TD
    subgraph "Request and State Layer [omlx/admin/benchmark.py]"
        Req["BenchmarkRequest\nvalidate_prompt_lengths()\nvalidate_batch_sizes()"]
        Run["BenchmarkRun\nbench_id\nevents\ncond\nterminal"]
    end

    subgraph "Execution and Profiling [omlx/admin/benchmark.py]"
        Exec["run_benchmark()"]
        Single["_run_single_test()"]
        Batch["_run_batch_test()"]
        Prompt["_generate_prompt()"]
        Metrics["_compute_single_metrics()"]
    end

    subgraph "Engine Pool [omlx/engine_pool.py]"
        Pool["EnginePool\nget_engine()\n_unload_engine()"]
    end

    Req -->|"instantiates"| Run
    Exec -->|"invokes model loading"| Pool
    Exec -->|"invokes"| Prompt
    Exec -->|"executes"| Single
    Exec -->|"executes"| Batch
    Single -->|"calls"| Metrics
```

Sources: [omlx/admin/benchmark.py:109-147](), [omlx/admin/benchmark.py:161-180]()

---

## Request Configuration and Validation

Requests are structured via `BenchmarkRequest`, which enforces validation rules on prompt lengths, batch sizes, and context profiles [omlx/admin/benchmark.py:109-147]().

### Validated Parameters
- **Prompt Lengths**: Must be a non-empty subset of the predefined hardware profiling blocks: `[1024, 4096, 8192, 16384, 32768, 65536, 131072, 200000]` [omlx/admin/benchmark.py:40-41](), [omlx/admin/benchmark.py:125-136]().
- **Batch Sizes**: Must be chosen from supported continuous batching sizes: `[2, 4, 8]` [omlx/admin/benchmark.py:43-44](), [omlx/admin/benchmark.py:137-145]().
- **Context Profiles**: Bundled corpora identifiers defined in `BenchmarkContextProfile` (`code_python`, `code_mixed`, `novel_ko`, `novel_en`, `novel_ja`) [omlx/admin/benchmark.py:51-59]().
- **Warmup Modes**: Governed by `BenchmarkWarmupMode` (`quick` vs `ane_2048`), determining prefill compilation depth [omlx/admin/benchmark.py:61-66]().

When `align_prompt_to_ane` is enabled, `_single_prompt_lengths()` adjusts standard prompt sizes by adding one token to account for generation logit reservation, preventing fallback execution paths [omlx/admin/benchmark.py:148-159]().

Sources: [omlx/admin/benchmark.py:40-66](), [omlx/admin/benchmark.py:109-159]()

---

## Throughput Execution Flow

The benchmark execution lifecycle managed by `run_benchmark()` follows a strict sequence:

1. **Engine Eviction**: Evicts currently loaded models from the `EnginePool` to guarantee a clean memory slate [omlx/admin/benchmark.py:270-285]().
2. **Model Loading**: Loads the target `model_id` into the inference engine [omlx/admin/benchmark.py:288-294]().
3. **Warmup Phase**: Compiles the execution graphs according to `warmup_mode`. For instance, `ane_2048` prepares a 2,049-token prompt structure via `_warmup_prompt_tokens()` [omlx/admin/benchmark.py:68-78](), [omlx/admin/benchmark.py:301-312]().
4. **Single-Request Trials**: Iterates through each prompt length, invoking `_run_single_test()` to measure Time to First Token (TTFT), tokens per second (TPS), and peak memory usage [omlx/admin/benchmark.py:315-334]().
5. **Batch Trials**: If `batch_sizes` are provided, `_run_batch_test()` evaluates concurrent continuous batching efficiency under identical or mixed prompt settings [omlx/admin/benchmark.py:337-409]().

Sources: [omlx/admin/benchmark.py:270-409]()

---

## Metrics Calculation and Hardware Isolation

Performance metrics are computed via `_compute_single_metrics()`, leveraging MLX peak memory tracking to measure hardware impact [omlx/admin/benchmark.py:185-218]().

| Metric Name | Computation Logic | Code Reference |
| :--- | :--- | :--- |
| **TTFT (ms)** | `(first_token_time - start_time) * 1000` | [omlx/admin/benchmark.py:192-192]() |
| **TPOT (ms)** | `(gen_duration / max(completion_tokens - 1, 1)) * 1000` | [omlx/admin/benchmark.py:197-197]() |
| **Generation Speed** | `completion_tokens / max(gen_duration, 1e-9)` | [omlx/admin/benchmark.py:198-198]() |
| **Peak Memory** | Captured via `mx.get_peak_memory()` | [omlx/admin/benchmark.py:216-218]() |

To prevent SSD cache persistence from skewing prefill measurements, `_generate_prompt()` injects a unique UUID prefix into every generated prompt token sequence [omlx/admin/benchmark.py:156-161]().

Sources: [omlx/admin/benchmark.py:185-218](), [omlx/admin/benchmark.py:156-161]()

---

## Server-Sent Events (SSE) Protocol and State Management

Active runs are stored in module-level registries (`_benchmark_runs`) allowing concurrent status tracking and reconnection [omlx/admin/benchmark.py:37-38](). The `BenchmarkRun` dataclass utilizes an append-only event log (`events`) coupled with an `asyncio.Condition` (`cond`) to allow multiple HTTP subscribers to replay prior events and wait for live progress updates [omlx/admin/benchmark.py:161-180]().

```mermaid
sequenceDiagram
    participant UI as "Dashboard UI (_bench.html)"
    participant API as "FastAPI Admin Routes [omlx/admin/benchmark.py]"
    participant RunState as "BenchmarkRun [omlx/admin/benchmark.py]"

    UI->>API: POST /admin/api/bench/start (BenchmarkRequest)
    API->>RunState: create_run() & asyncio.create_task(run_benchmark())
    API-->>UI: { "bench_id": "uuid" }

    loop Event Stream Replay & Live Feed
        UI->>API: GET /admin/api/bench/stream/{bench_id}
        RunState->>API: cond.wait() / events log replay
        API-->>UI: SSE event: progress / result / upload_done
    end
```

Sources: [omlx/admin/benchmark.py:37-38](), [omlx/admin/benchmark.py:161-180]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-web/omlx_web/static/css/dashboard.css](apps/omlx-web/omlx_web/static/css/dashboard.css)
- [apps/omlx-web/omlx_web/static/css/theme.css](apps/omlx-web/omlx_web/static/css/theme.css)
- [apps/omlx-web/omlx_web/templates/chat.html](apps/omlx-web/omlx_web/templates/chat.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_recommendations.html](apps/omlx-web/omlx_web/templates/dashboard/_recommendations.html)
- [apps/omlx-web/omlx_web/templates/dashboard/_status.html](apps/omlx-web/omlx_web/templates/dashboard/_status.html)
- [apps/omlx-web/tailwind.config.js](apps/omlx-web/tailwind.config.js)
- [apps/omlx-web/tests/test_chat_export_history.py](apps/omlx-web/tests/test_chat_export_history.py)

</details>



The Chat Interface is a built-in web-based single-page application (SPA) designed for interactive model testing, multi-turn conversations, image uploads, and session management within oMLX. It is rendered through FastAPI administration routes and communicates directly with the server's OpenAI-compatible inference endpoints and Model Context Protocol (MCP) tool execution layers.

---

## Architecture Overview

The frontend layer relies on **Alpine.js** for reactive component state management and **Tailwind CSS** for layout styling [apps/omlx-web/omlx_web/templates/chat.html:1-46](). Client-side styling and token themes are governed by centralized CSS variables and dark mode rules [apps/omlx-web/omlx_web/static/css/theme.css:1-10](), [apps/omlx-web/omlx_web/static/css/dashboard.css:1-15](). Response rendering incorporates **Marked.js** combined with **DOMPurify** for sanitization, **highlight.js** for syntax highlighting across languages (Python, JavaScript, Bash, JSON), and **KaTeX** for mathematical typesetting [apps/omlx-web/omlx_web/templates/chat.html:6-24]().

### System Architecture and Data Flow

```mermaid
graph TB
    subgraph "Browser Client (chat.html)"
        ChatUI["Alpine.js chatUI Component"]
        LocalStorage["window.localStorage (CHAT_HISTORY_STORAGE_KEY)"]
        MarkdownParser["marked.js + DOMPurify"]
        Exporter["downloadChats() function"]
    end
    
    subgraph "FastAPI Server Routes"
        ChatPageRoute["/admin/chat (chat_page)"]
        ChatCompletionsRoute["/v1/chat/completions"]
        MCPExecuteRoute["/v1/mcp/execute"]
    end
    
    subgraph "Engine Pool Layer"
        EnginePool["EnginePool Manager"]
        VLMEngine["VLMBatchedEngine Vision Processor"]
    end
    
    ChatUI -->|GET /admin/chat| ChatPageRoute
    ChatPageRoute -->|Injects Locale & Templates| ChatUI
    ChatUI <-->|Persistent Snapshots| LocalStorage
    ChatUI -->|POST /v1/chat/completions| ChatCompletionsRoute
    ChatCompletionsRoute --> EnginePool
    EnginePool --> VLMEngine
    ChatUI -->|POST /v1/mcp/execute| MCPExecuteRoute
    VLMEngine -->|SSE Stream chunks| ChatUI
    ChatUI --> MarkdownParser
    Exporter -->|Blob URL Export| LocalStorage
```

**Purpose**: Maps browser-side Alpine components and helper methods in `apps/omlx-web/omlx_web/templates/chat.html` to backend FastAPI routes and inference engines.

Sources: [apps/omlx-web/omlx_web/templates/chat.html:1-46](), [apps/omlx-web/omlx_web/static/css/theme.css:1-10]()

---

## Message Lifecycle and Streaming

The chat runtime processes streaming Server-Sent Events (SSE) from `/v1/chat/completions`, parsing content tokens, reasoning/thinking blocks, and tool call invocations incrementally.

### Message Processing and Export Flow

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant App as "chat.html (Alpine Data)"
    participant Storage as "localStorage Store"
    participant API as "/v1/chat/completions"
    
    User->>App: Type prompt and submit
    App->>App: messageForStorage() and cloneData()
    App->>Storage: saveCurrentChat() / saveChatHistory()
    App->>API: POST stream=true payload
    
    loop Server-Sent Events Stream
        API-->>App: data: {choices: [delta]}
        alt Content Token
            App->>User: Render partial Markdown via marked.js
        else Reasoning Block
            App->>User: Update streamingThinking buffer
        end
    end
    
    opt Export History Triggered
        User->>App: Click Download chats
        App->>Exporter: downloadChats() generates Blob JSON
        Exporter->>User: Trigger anchor download click
    end
```

**Purpose**: Illustrates the sequence of message persistence, SSE consumption, and history export logic validated by export test suites [apps/omlx-web/tests/test_chat_export_history.py:12-98]().

### Key Implementation Details

- **History Pruning and Storage Quota Handling**: The chat state bounds history length using `MAX_CHAT_HISTORY_SIZE`. When `localStorage` throws a `QuotaExceededError`, fallback mechanisms serialize current chat sessions and permit blob generation via `downloadChats()` without losing active conversational states [apps/omlx-web/tests/test_chat_export_history.py:50-128]().
- **Sorting and Pinning**: Sessions are organized via `sortChatHistory()`, ensuring pinned history elements take precedence during quota trimming operations [apps/omlx-web/tests/test_chat_export_history.py:131-162]().
- **Scroll Management**: Dynamic viewport handlers track scroll positions to prevent auto-scroll disruption when users inspect previous message bubbles.

Sources: [apps/omlx-web/omlx_web/templates/chat.html:42-94](), [apps/omlx-web/tests/test_chat_export_history.py:12-162]()

---

## Vision and Multi-modal Support

Vision-Language Models (VLMs) receive images processed directly in the browser before payload transmission.

### Image Validation Constraints

| Validation Rule | Constraint Detail | i18n Reference / Fallback |
|-----------------|------------------|---------------------------|
| **MIME Type** | Must be a valid `image/*` file format | `chat.error.invalid_image_type` |
| **Size Limit** | Client-restricted to 10MB maximum | `chat.error.image_too_large` |
| **Encoding** | Converted to Base64 Data URI string | N/A (Standard Data URI payload) |

Sources: [apps/omlx-web/omlx_web/templates/chat.html:1-244]()

---

## Internationalization and Styling

The UI supports dynamic locale resolution and responsive styling configurations that adapt to light and dark color schemas.

- **Theme Tokens**: UI tokens utilize RGB channel definitions in `omlx_web/static/css/theme.css` to enable dynamic Tailwind opacity manipulation [apps/omlx-web/omlx_web/static/css/theme.css:1-10]().
- **Dark Mode Adjustments**: Specific overrides in `omlx_web/static/css/dashboard.css` maintain contrast ratios for cluster metrics, log viewers, and button inversions in dark themes [apps/omlx-web/omlx_web/static/css/dashboard.css:65-121]().

Sources: [apps/omlx-web/omlx_web/static/css/theme.css:1-10](), [apps/omlx-web/omlx_web/static/css/dashboard.css:65-121]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Resources/Localizable.xcstrings](apps/omlx-mac/Resources/Localizable.xcstrings)
- [apps/omlx-mac/Sources/AppView/Screens/ModelSettingsScreen.swift](apps/omlx-mac/Sources/AppView/Screens/ModelSettingsScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/ModelsScreen.swift](apps/omlx-mac/Sources/AppView/Screens/ModelsScreen.swift)
- [apps/omlx-mac/Sources/AppView/Utils/ProfileWorkingState.swift](apps/omlx-mac/Sources/AppView/Utils/ProfileWorkingState.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/ModelSettingsScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/ModelSettingsScreenVM.swift)
- [apps/omlx-mac/Sources/Net/DTO/ModelsDTO.swift](apps/omlx-mac/Sources/Net/DTO/ModelsDTO.swift)
- [apps/omlx-mac/Tests/oMLXTests/MenubarControllerModelsTests.swift](apps/omlx-mac/Tests/oMLXTests/MenubarControllerModelsTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ModelSettingsScreenVMTests.swift](apps/omlx-mac/Tests/oMLXTests/ModelSettingsScreenVMTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ModelsScreenSortingTests.swift](apps/omlx-mac/Tests/oMLXTests/ModelsScreenSortingTests.swift)
- [apps/omlx-web/omlx_web/i18n/cs.json](apps/omlx-web/omlx_web/i18n/cs.json)
- [apps/omlx-web/omlx_web/i18n/en.json](apps/omlx-web/omlx_web/i18n/en.json)
- [apps/omlx-web/omlx_web/i18n/es.json](apps/omlx-web/omlx_web/i18n/es.json)
- [apps/omlx-web/omlx_web/i18n/fr.json](apps/omlx-web/omlx_web/i18n/fr.json)
- [apps/omlx-web/omlx_web/i18n/ja.json](apps/omlx-web/omlx_web/i18n/ja.json)
- [apps/omlx-web/omlx_web/i18n/ko.json](apps/omlx-web/omlx_web/i18n/ko.json)
- [apps/omlx-web/omlx_web/i18n/pt-BR.json](apps/omlx-web/omlx_web/i18n/pt-BR.json)
- [apps/omlx-web/omlx_web/i18n/ru.json](apps/omlx-web/omlx_web/i18n/ru.json)
- [apps/omlx-web/omlx_web/i18n/zh-TW.json](apps/omlx-web/omlx_web/i18n/zh-TW.json)
- [apps/omlx-web/omlx_web/i18n/zh.json](apps/omlx-web/omlx_web/i18n/zh.json)
- [tests/test_admin_model_settings.py](tests/test_admin_model_settings.py)

</details>



This page documents the internationalization (i18n) system that provides multi-language support for the oMLX admin panel and macOS application. It covers backend template integration, frontend translation mechanisms, translation file formats, key namespace structure, and dynamic locale switching across nine supported languages.

---

## Overview

The oMLX admin panel supports nine distinct locales: English (`en`), Chinese Simplified (`zh`), Chinese Traditional (`zh-TW`), Japanese (`ja`), Korean (`ko`), Spanish (`es`), Russian (`ru`), Czech (`cs`), French (`fr`), and Portuguese (`pt-BR`). Translation strings for the web dashboard are stored in flat JSON files under `apps/omlx-web/omlx_web/i18n/`, while the native macOS application utilizes Apple's `Localizable.xcstrings` bundle [apps/omlx-web/omlx_web/i18n/zh.json:1-10](), [apps/omlx-mac/Resources/Localizable.xcstrings:1-19]().

**Supported Web Dashboard Locales:**

| Code    | Language               | File Path                             |
|---------|------------------------|---------------------------------------|
| `en`    | English                | `apps/omlx-web/omlx_web/i18n/en.json` |
| `zh`    | Chinese (Simplified)   | `apps/omlx-web/omlx_web/i18n/zh.json` |
| `zh-TW` | Chinese (Traditional)  | `apps/omlx-web/omlx_web/i18n/zh-TW.json` |
| `ja`    | Japanese               | `apps/omlx-web/omlx_web/i18n/ja.json` |
| `ko`    | Korean                 | `apps/omlx-web/omlx_web/i18n/ko.json` |
| `es`    | Spanish                | `apps/omlx-web/omlx_web/i18n/es.json` |
| `ru`    | Russian                | `apps/omlx-web/omlx_web/i18n/ru.json` |
| `cs`    | Czech                  | `apps/omlx-web/omlx_web/i18n/cs.json` |
| `fr`    | French                 | `apps/omlx-web/omlx_web/i18n/fr.json` |
| `pt-BR` | Portuguese (Brazilian) | `apps/omlx-web/omlx_web/i18n/pt-BR.json` |

Sources: [apps/omlx-web/omlx_web/i18n/zh.json:1-10](), [apps/omlx-web/omlx_web/i18n/zh-TW.json:1-10](), [apps/omlx-web/omlx_web/i18n/cs.json:1-10](), [apps/omlx-web/omlx_web/i18n/fr.json:1-10](), [apps/omlx-web/omlx_web/i18n/ko.json:1-10](), [apps/omlx-web/omlx_web/i18n/ja.json:1-10](), [apps/omlx-web/omlx_web/i18n/es.json:1-10](), [apps/omlx-web/omlx_web/i18n/pt-BR.json:1-10]()

---

## Translation File Format

Web dashboard translation files are formatted as JSON objects using dot-notation keys to represent functional hierarchies (e.g., `cluster.v2.device.ssh_user`). Values are strings containing literal text or `{variable}` placeholders for dynamic runtime interpolation.

**Example from `zh.json` and `cs.json`:**
```json
"cluster.v2.device.ssh_user": "SSH 用户名",
"login.setup.button_setting_up": "设置中…",
"navbar.update_available": "有可用更新：v{version}"
```
Sources: [apps/omlx-web/omlx_web/i18n/zh.json:2-20](), [apps/omlx-web/omlx_web/i18n/cs.json:2-20]()

---

## Backend Template Integration

The web interface i18n system integrates with Jinja2 rendering engines on the backend server. Translation helpers and locale dictionaries are injected into HTML templates at request time.

| Template Global    | Type       | Purpose                                                    |
|--------------------|------------|------------------------------------------------------------|
| `t`                | `function` | Translation lookup helper: `{{ t('key.name') }}`           |
| `locale_json`      | `str`      | JSON-serialized string of the active locale dictionary     |
| `current_lang`     | `str`      | Active language identifier code (`en`, `zh`, etc.)           |

Sources: [apps/omlx-web/omlx_web/i18n/zh.json:1-10](), [apps/omlx-web/omlx_web/i18n/en.json:1-10]()

---

## Frontend Translation Handling

Client-side UI components leverage Alpine.js bindings to update reactive elements dynamically when the language changes or when real-time telemetry metrics are rendered.

**Dynamic Interpolation:**
Dynamic values such as version tags (`v{version}`) or model quotas are interpolated client-side against the loaded locale dictionary without requiring full page reloads.

Sources: [apps/omlx-web/omlx_web/i18n/zh.json:50-60](), [apps/omlx-web/omlx_web/i18n/fr.json:50-60]()

---

## Language Switching and Data Flow

When a user triggers a locale change from the administrative interface, the browser dispatches an asynchronous settings update. The server updates its global state configuration, loads the corresponding JSON translation file, and passes the updated `locale_json` payload back to the client.

Title: "i18n Data Loading and Injection"
```mermaid
sequenceDiagram
    participant "User" as User
    participant "Browser" as BrowserAlpineJS
    participant "FastAPI" as AdminRoutes
    participant "I18N" as TranslationJSONFiles
    
    User->>BrowserAlpineJS: "Selects Language (e.g. Korean / ko)"
    BrowserAlpineJS->>AdminRoutes: "POST /api/admin/settings (ui.language='ko')"
    AdminRoutes->>TranslationJSONFiles: "Loads ko.json dictionary"
    TranslationJSONFiles-->>AdminRoutes: "Returns JSON Dictionary Strings"
    AdminRoutes->>BrowserAlpineJS: "Renders HTML with locale_json for ko"
    Note right of BrowserAlpineJS: "Alpine.js updates reactive theme and UI state"
    BrowserAlpineJS->>User: "Renders UI in Korean"
```
Sources: [apps/omlx-web/omlx_web/i18n/ko.json:1-25](), [apps/omlx-web/omlx_web/i18n/zh.json:1-15]()

---

## Key Namespace Structure

Translation keys adhere to a strict hierarchical namespace convention to ensure consistency across all nine target languages:

| Namespace    | Purpose                                      | Example Keys                                              |
|--------------|----------------------------------------------|-----------------------------------------------------------|
| `app`        | Global titles and taglines                   | `app.title`, `app.tagline`                                |
| `cluster`    | Distributed cluster and SSH management       | `cluster.v2.device.ssh_user`, `cluster.v2.device.ssh_user_help` |
| `login`      | Authentication and setup screens             | `login.setup.heading`, `login.error.invalid_api_key`      |
| `navbar`     | Navigation bars, tabs, and theme selectors   | `navbar.brand`, `navbar.tab.status`, `navbar.theme.auto`  |
| `status`     | Dashboard metrics, speed stats, and layout   | `status.heading`, `status.speed.prompt_processing`        |

Sources: [apps/omlx-web/omlx_web/i18n/zh.json:1-60](), [apps/omlx-web/omlx_web/i18n/cs.json:1-60]()

---

## Natural Language to Code Entity Mapping

This architectural diagram maps natural language JSON translation strings and localization files to their respective runtime code entities and frontend components.

Title: "Localization Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        JSON_EN["apps/omlx-web/omlx_web/i18n/en.json"]
        JSON_ZH["apps/omlx-web/omlx_web/i18n/zh.json"]
        JSON_KO["apps/omlx-web/omlx_web/i18n/ko.json"]
        JSON_CS["apps/omlx-web/omlx_web/i18n/cs.json"]
        XCSTRINGS["apps/omlx-mac/Resources/Localizable.xcstrings"]
    end

    subgraph "Code Entity Space"
        DASHBOARD_JS["omlx_web/static/js/dashboard.js"]
        ADMIN_ROUTES["omlx_web/admin/routes.py"]
        MODEL_SETTINGS["ModelSettingsScreen.swift"]
        VIEW_MODEL["ModelSettingsScreenVM.swift"]
    end

    JSON_EN -->|Provides En Strings| ADMIN_ROUTES
    JSON_ZH -->|Provides Zh Strings| ADMIN_ROUTES
    JSON_KO -->|Provides Ko Strings| ADMIN_ROUTES
    JSON_CS -->|Provides Cs Strings| ADMIN_ROUTES
    
    ADMIN_ROUTES -->|Injects locale_json| DASHBOARD_JS
    DASHBOARD_JS -->|Updates ui.language| ADMIN_ROUTES
    
    XCSTRINGS -->|Localizes UI| VIEW_MODEL
    VIEW_MODEL -->|Renders Form Fields| MODEL_SETTINGS
```
Sources: [apps/omlx-web/omlx_web/i18n/zh.json:1-10](), [apps/omlx-web/omlx_web/i18n/ko.json:1-10](), [apps/omlx-mac/Resources/Localizable.xcstrings:1-20](), [apps/omlx-mac/Sources/AppView/Screens/ModelSettingsScreen.swift:1-40](), [apps/omlx-mac/Sources/AppView/ViewModels/ModelSettingsScreenVM.swift:1-35]()

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift](apps/omlx-mac/Sources/Updater/ReleasesChecker.swift)
- [apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift](apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift)
- [omlx/admin/auth.py](omlx/admin/auth.py)
- [omlx/utils/release_check.py](omlx/utils/release_check.py)
- [tests/test_admin_api_key.py](tests/test_admin_api_key.py)
- [tests/test_admin_auth.py](tests/test_admin_auth.py)
- [tests/test_admin_update_check.py](tests/test_admin_update_check.py)
- [tests/test_api_auth.py](tests/test_api_auth.py)

</details>



This page documents oMLX's authentication and security mechanisms, covering API key management, sub-keys for API-only access, session-based admin authentication using signed tokens, and auto-login mechanisms used by the macOS application.

## Overview

oMLX implements a dual-layer authentication system to balance programmatic API access with secure administrative management:

1.  **API Key Authentication**: For inference endpoints (`/v1/*`) using `Bearer` token or `x-api-key` headers.
2.  **Session-Based Authentication**: For the admin dashboard (`/admin/*`) using HTTP-only cookies and signed tokens.

The system supports three credential types:
*   **Main API Key**: Grants full access to both API endpoints and admin dashboard login.
*   **Sub Keys**: Grant API access only; they cannot be used to log into the admin panel or modify settings.
*   **Session Tokens**: Signed tokens generated after a successful admin login, stored in browser cookies.

Sources: [omlx/admin/auth.py:1-49](), [tests/test_api_auth.py:34-104]()

## Authentication System Architecture

The following diagram illustrates how different request types are routed through the authentication layer to the underlying credential stores, bridging natural language concepts to concrete code symbols.

**Authentication Data Flow**
```mermaid
graph TB
    subgraph ClientSpace["Client Space"]
        User["Browser / Admin UI"]
        App["API Client / SDK"]
    end

    subgraph FastAPI_Middleware_Dependencies["FastAPI Middleware Dependencies"]
        VerifyAPI["verify_api_key()<br/>omlx/admin/auth.py"]
        VerifyAnyAPI["verify_any_api_key()<br/>omlx/admin/auth.py"]
        VerifySession["verify_session_token()<br/>omlx/admin/auth.py"]
        RequireAdmin["require_admin()<br/>omlx/admin/auth.py"]
    end

    subgraph Credential_Store["Credential Store"]
        GlobalSettings["GlobalSettings.auth<br/>omlx/settings.py"]
        Serializer["URLSafeTimedSerializer<br/>omlx/admin/auth.py"]
        ServerState["_server_state<br/>omlx/server.py"]
    end

    subgraph API_Routes["API Routes"]
        ChatAPI["/v1/chat/completions"]
        AdminAPI["/admin/api/*"]
        LoginRoute["/admin/api/login"]
    end

    App -->|"Header: Authorization or x-api-key"| ChatAPI
    ChatAPI --> VerifyAnyAPI
    VerifyAnyAPI --> GlobalSettings
    VerifyAnyAPI --> ServerState

    User -->|"Cookie: omlx_admin_session"| AdminAPI
    AdminAPI --> RequireAdmin
    RequireAdmin --> VerifySession
    VerifySession --> Serializer

    User -->|"POST API Key"| LoginRoute
    LoginRoute --> VerifyAPI
    LoginRoute --> Serializer
```
Sources: [omlx/admin/auth.py:113-137](), [omlx/admin/auth.py:157-192](), [omlx/server.py:23-28]()

## API Key Management

### Main API Key
The primary credential for the server, configured during initial server setup or via environment variables.

*   **Verification**: Uses `compare_keys` backed by `secrets.compare_digest` to prevent timing attacks by performing constant-time comparisons [omlx/admin/auth.py:139-162]().
*   **Header Support**: Supports both standard `Authorization: Bearer <key>` and `x-api-key: <key>` headers (ensuring Anthropic SDK compatibility) [tests/test_api_auth.py:105-122]().

### Sub-Keys (API-Only Access)
Sub-keys allow users to grant programmatic API access to third-party tools (like Claude Code or IDE extensions) without sharing administrative privileges or session-based credentials.

| Function | Logic & Implementation |
| :--- | :--- |
| `verify_any_api_key` | Checks the provided key against the main server API key as well as all configured sub-keys defined in `GlobalSettings.auth.sub_keys` [tests/test_api_auth.py:159-181](). |
| `verify_api_key` | Strict check against only the primary server API key, used for admin-level operations and restricted routes [omlx/admin/auth.py:183-192](). |

Sources: [omlx/admin/auth.py:139-192](), [tests/test_api_auth.py:105-181]()

## Admin Authentication and Sessions

The admin dashboard uses signed session tokens to ensure that administrative actions (such as model management or settings modification) remain secure.

### Login Flow
When a user authenticates via the admin login route:
1.  The provided key is verified against the server configuration using `verify_api_key` [omlx/admin/auth.py:183-192]().
2.  Upon successful validation, a signed session token is generated via `create_session_token` [omlx/admin/auth.py:80-96]().
3.  The token is signed using `itsdangerous.URLSafeTimedSerializer` with a server-side `SECRET_KEY` [omlx/admin/auth.py:34-42]().

### Session Lifetimes
*   **Standard**: 24 hours (`SESSION_MAX_AGE`) [omlx/admin/auth.py:30-31]().
*   **Remember Me**: 30 days (`REMEMBER_ME_MAX_AGE`) [omlx/admin/auth.py:32-32]().

The `verify_session_token` function performs a two-pass validation: first inspecting the payload without age limits to read the `remember` flag, then validating the signature and expiration against the appropriate max-age constant [omlx/admin/auth.py:99-137]().

### Auto-Login Mechanism
The macOS application and native components use a specialized `auto_login` route to bridge native authentication state directly to the web dashboard, allowing the native wrapper to open the panel without requiring manual key entry.

**Auto-Login Sequence**
```mermaid
sequenceDiagram
    participant App as "macOS Menu Bar App"
    participant Route as "admin_routes.auto_login"
    participant Auth as "omlx/admin/auth.py"
    participant Browser as "User Browser"

    App->>Browser: "Open /admin/auto-login?key=...&redirect=..."
    Browser->>Route: "GET Request"
    Route->>Auth: "verify_api_key(key, server_key)"
    Note over Auth: "secrets.compare_digest"
    Auth-->>Route: "Valid"
    Route->>Auth: "create_session_token()"
    Auth-->>Route: "signed_token"
    Route-->>Browser: "302 Redirect + Set-Cookie (omlx_admin_session)"
    Browser->>Browser: "Load /admin/dashboard with valid session"
```
Sources: [omlx/admin/auth.py:80-137](), [tests/test_admin_auth.py:41-159]()

## Security Implementation Details

### Session Security
*   **Secret Key Management**: The `SECRET_KEY` used for session signing is read from the `OMLX_SECRET_KEY` environment variable. If absent, it falls back to a random hex string generated via `secrets.token_hex(32)`, which invalidates active sessions across server restarts [omlx/admin/auth.py:34-42]().
*   **HttpOnly Cookies**: Session tokens are stored in secure cookies under `SESSION_COOKIE_NAME` (`omlx_admin_session`) [omlx/admin/auth.py:30-30]().
*   **Constant-Time Comparison**: Key comparisons use `compare_keys` which handles surrogate-pass UTF-8 encoding safely and executes in constant time via `secrets.compare_digest` to mitigate timing side-channel attacks [omlx/admin/auth.py:139-162]().

### Redirect Protection
The `auto_login` route validates the `redirect` parameter to protect against open-redirect vulnerabilities, ensuring that target paths strictly begin with `/admin` [tests/test_admin_auth.py:129-143]().

### API Key Fingerprinting
To facilitate debugging and security audit logging without exposing sensitive secrets in plain text, oMLX generates non-reversible token fingerprints via `fingerprint_key` (returning the first 8 hex characters of the SHA-256 digest) [omlx/admin/auth.py:164-181]().

Sources: [omlx/admin/auth.py:30-42](), [omlx/admin/auth.py:139-181](), [tests/test_admin_auth.py:129-143]()

---

# Page: Real-Time Monitoring

# Real-Time Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-web/omlx_web/static/js/count_format.js](apps/omlx-web/omlx_web/static/js/count_format.js)
- [apps/omlx-web/omlx_web/static/js/usage.js](apps/omlx-web/omlx_web/static/js/usage.js)
- [apps/omlx-web/tests/test_admin_usage_ui.py](apps/omlx-web/tests/test_admin_usage_ui.py)
- [apps/omlx-web/tests/usage_history_ui.test.cjs](apps/omlx-web/tests/usage_history_ui.test.cjs)
- [omlx/cache/observability.py](omlx/cache/observability.py)
- [omlx/patches/mlx_lm_mtp/deepseek_v4_dspark.py](omlx/patches/mlx_lm_mtp/deepseek_v4_dspark.py)
- [omlx/prefill_progress.py](omlx/prefill_progress.py)
- [tests/integration/test_specprefill_static_prefix_real_model.py](tests/integration/test_specprefill_static_prefix_real_model.py)
- [tests/test_cache_observability.py](tests/test_cache_observability.py)
- [tests/test_cluster_dashboard_active_models.py](tests/test_cluster_dashboard_active_models.py)
- [tests/test_deepseek_v41_ced.py](tests/test_deepseek_v41_ced.py)
- [tests/test_deepseek_v41_ssd.py](tests/test_deepseek_v41_ssd.py)
- [tests/test_deepseek_v4_dspark.py](tests/test_deepseek_v4_dspark.py)
- [tests/test_mtp_depth_controller.py](tests/test_mtp_depth_controller.py)
- [tests/test_prefill_progress.py](tests/test_prefill_progress.py)
- [tests/test_runtime_cache_observability.py](tests/test_runtime_cache_observability.py)

</details>



This page details oMLX's real-time monitoring capabilities, which provide live visibility into server performance, active model status, cache efficiency, and in-flight request progress through the admin dashboard. The monitoring system operates through polling-based data collection with automatic refresh timers, presenting aggregated metrics across session-scoped, all-time, and historical views.

## Statistics Tracking System

oMLX maintains parallel sets of serving statistics: **session statistics** (reset when the server restarts or manually cleared) and **all-time statistics** (persisted across server restarts). Both track identical metrics but serve different analytical windows.

### Tracked Metrics

| Metric | Description | Source |
|--------|-------------| -------- |
| `total_prompt_tokens` | Total number of prompt tokens processed | `[omlx/admin/templates/dashboard/_status.html:60-64]()` |
| `total_cached_tokens` | Number of tokens served from KV cache | `[omlx/admin/templates/dashboard/_status.html:67-72]()` |
| `cache_efficiency` | Percentage of tokens served from cache | `[omlx/admin/templates/dashboard/_status.html:75-80]()` |
| `avg_prefill_tps` | Average prompt processing speed (tokens/sec) | `[omlx/admin/templates/dashboard/_status.html:84-90]()` |
| `avg_generation_tps` | Average token generation speed (tokens/sec) | `[omlx/admin/templates/dashboard/_status.html:84-90]()` |

Sources: `[omlx/admin/templates/dashboard/_status.html:57-90]()`

### Statistics Storage and UI Integration

The dashboard UI (`_status.html`) provides a specialized interface for toggling between these scopes via `statsScope` `[omlx/admin/templates/dashboard/_status.html:12-22]()`. The state is managed by Alpine.js in `dashboard.js` `[omlx/admin/static/js/dashboard.js:101-155]()`.

**Natural Language to Code Entity Space: Statistics Persistence**
```mermaid
graph TB
    subgraph "Dashboard Frontend (dashboard.js)"
        Scope["statsScope<br/>('session' | 'alltime')"]
        Filter["selectedStatsModel<br/>(Model ID Filter)"]
        JS_Stats["dashboard().stats<br/>(Reactive Object)"]
    end
    
    subgraph "Server Backend (routes.py)"
        StatusAPI["GET /api/status"]
        ClearAPI["POST /api/stats/clear"]
        ClearAllAPI["POST /api/stats/clear-alltime"]
    end
    
    subgraph "Stats Storage"
        Session["Session Stats<br/>(In-Memory Counters)"]
        AllTime["All-time Stats<br/>(stats.json on disk)"]
    end
    
    Scope -->|Toggle| StatusAPI
    Filter -->|Query Param| StatusAPI
    StatusAPI --> Session
    StatusAPI --> AllTime
    ClearAPI -->|Reset| Session
    ClearAllAPI -->|Reset| AllTime
    StatusAPI -.->|JSON Response| JS_Stats
```

Sources: `[omlx/admin/templates/dashboard/_status.html:12-22]`, `[omlx/admin/templates/dashboard/_status.html:45-52]`, `[omlx/admin/static/js/dashboard.js:120-155]`, `[omlx/admin/routes.py:20-56]()`

---

## Prefill Progress Tracking

The `PrefillProgressTracker` class provides lightweight tracking of prompt processing for long contexts. It is updated via callbacks during the engine's prefill phase with zero GPU overhead (`[omlx/prefill_progress.py:1-26]()`).

### Tracker Implementation and Data Flow

Each entry stores processed tokens, total tokens, model ID, and timestamps in a thread-safe dictionary (`[omlx/prefill_progress.py:28-82]()`). Entries are automatically removed once `processed >= total` (`[omlx/prefill_progress.py:51-52]()`).

```mermaid
sequenceDiagram
    participant Engine as "BatchGenerator / BatchedEngine"
    participant PPT as "PrefillProgressTracker<br/>(omlx/prefill_progress.py)"
    participant API as "Admin Stats API<br/>(GET /admin/api/status)"
    
    Engine->>PPT: update(request_id, processed, total, model_id)
    Note over PPT: Compute speed (tok/s) via time.monotonic()<br/>Calculate remaining ETA (s)
    
    API->>PPT: get_model_progress(model_id)
    PPT-->>API: List[Dict[str, Any]] active progress entries
    
    alt Prefill Finished (processed >= total)
        Engine->>PPT: update() -> auto-removes request_id
    else Explicit Abort
        Engine->>PPT: remove(request_id)
    end
```

Sources: `[omlx/prefill_progress.py:17-154]`, `[omlx/admin/templates/dashboard/_status.html:87-93]()`

---

## Cache Observability and Diagnostics

oMLX provides deep observability into the tiered KV cache system through `CacheRateTracker` and `BoundarySnapshotDiagnostics` (`[omlx/cache/observability.py:13-183]()`).

### Cache Rate Tracking and Windows
`CacheRateTracker` maintains a sliding deque of counter snapshots (`[omlx/cache/observability.py:13-33]()`) and computes rate metrics across configurable windows (e.g., 60s, 300s, 900s) alongside cumulative totals (`[omlx/cache/observability.py:34-65]()`).

### Boundary Snapshot Diagnostics
`BoundarySnapshotDiagnostics` records hybrid-cache boundary decisions and failure reasons (`[omlx/cache/observability.py:79-105]()`). It tracks capture attempts, successes across memory and SSD storage, overrides, and error reasons (`[omlx/cache/observability.py:107-175]`, `[tests/test_runtime_cache_observability.py:100-189]()`).

**Natural Language to Code Entity Space: Cache Observability Subsystem**
```mermaid
graph LR
    subgraph "Cache Observability (omlx/cache/observability.py)"
        CRT["CacheRateTracker<br/>(Sliding snapshot deque)"]
        BSD["BoundarySnapshotDiagnostics<br/>(Thread-safe counters & reasons)"]
    end

    subgraph "Engine Runtime"
        Sched["Scheduler / HybridCache"]
    end

    subgraph "Admin API & UI"
        Route["_build_runtime_cache_observability<br/>(omlx/admin/routes.py)"]
        UI["Dashboard Runtime Cache Row"]
    end

    Sched -->|record events| BSD
    Sched -->|snapshot counters| CRT
    CRT -->|get_rates()| Route
    BSD -->|snapshot()| Route
    Route -->|JSON Payload| UI
```

Sources: `[omlx/cache/observability.py:13-183]`, `[tests/test_runtime_cache_observability.py:38-189]()`

---

## Usage History and Analytics

The local usage history tracking system records aggregated token volumes and request counts over configurable time ranges (e.g., today, 7d, month) `[apps/omlx-web/omlx_web/static/js/usage.js:12-59]()`.

### Frontend Usage View Components
- **Hourly Totals & Heatmaps**: Computes hourly activity distributions and token intensity shading `[apps/omlx-web/omlx_web/static/js/usage.js:60-76]()`.
- **Localized Number Formatting**: Adapts numeric representations to the active UI language (supporting East Asian units such as 万, 亿, 兆, and 万亿) `[apps/omlx-web/omlx_web/static/js/count_format.js:4-50]()`.
- **Fallback Handling**: Gracefully manages unavailable states when usage recording is disabled in settings `[apps/omlx-web/omlx_web/static/js/usage.js:39-58]()`.

Sources: `[apps/omlx-web/omlx_web/static/js/usage.js:1-89]`, `[apps/omlx-web/omlx_web/static/js/count_format.js:1-79]()`

---

## Active Model Status and Telemetry

The system exposes real-time status for loaded models, memory pressure enforcers, and cluster pipelines.

### Cluster Telemetry and State Integration
For distributed cluster deployments, engines read telemetry markers from rank zero (`[tests/test_cluster_dashboard_active_models.py:58-134]()`) to populate the dashboard's active models list with cache hit rates, pipeline utilization, and heartbeat staleness checks `[tests/test_cluster_dashboard_active_models.py:64-134]()`.

Sources: `[tests/test_cluster_dashboard_active_models.py:58-205]`, `[omlx/admin/static/js/dashboard.js:112-164]()`

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [apps/omlx-mac/Resources/Info.plist](apps/omlx-mac/Resources/Info.plist)
- [apps/omlx-mac/Scripts/build.sh](apps/omlx-mac/Scripts/build.sh)
- [apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py](apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py)
- [apps/omlx-mac/Sources/App/AppDelegate.swift](apps/omlx-mac/Sources/App/AppDelegate.swift)
- [apps/omlx-mac/Sources/App/oMLXApp.swift](apps/omlx-mac/Sources/App/oMLXApp.swift)
- [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift](apps/omlx-mac/Sources/Config/ShellEnvWriter.swift)
- [apps/omlx-mac/Sources/Server/PythonRuntime.swift](apps/omlx-mac/Sources/Server/PythonRuntime.swift)
- [apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift](apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/utils/__init__.py](omlx/utils/__init__.py)
- [omlx/utils/install.py](omlx/utils/install.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_install_detection.py](tests/test_install_detection.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This page outlines the various deployment options for running oMLX in production and local development environments. It covers three main deployment paths: raw CLI usage via `pip`, Homebrew service management via `launchd`, and the native macOS menu bar application bundle. 

For detailed technical internals of each deployment method, refer to the respective child pages:
- Homebrew installation and service lifecycle: [Homebrew Service](#9.1)
- Native Swift/SwiftUI menu bar interface: [macOS Menu Bar Application](#9.2)
- In-app update mechanism: [Auto-Update System](#9.3)
- Venvstacks build pipeline and packaging: [macOS App Packaging and Distribution](#9.4)

---

## Deployment Modes Overview

oMLX can be initialized through different entry points depending on whether it runs as an interactive command, a system daemon, or a desktop application. All modes ultimately execute the FastAPI inference server in a dedicated Python environment.

| Mode | Entry Point | Supervision | Environment | Auto-Update |
|---|---|---|---|---|
| **CLI / pip** | `omlx serve` | None (user-managed) | User virtual environment | Manual (`pip install -U`) |
| **Homebrew Service** | `brew services start omlx` | `launchd` | Homebrew `libexec` venv [Formula/omlx.rb:55-56]() | Manual (`brew upgrade`) |
| **macOS Application** | `oMLX.app` | `ServerProcess` | Bundled `venvstacks` [apps/omlx-mac/Scripts/build.sh:15-19]() | Automatic via Sparkle |

**Deployment entry points and server process execution flow:**

```mermaid
flowchart TD
    cli["omlx/cli.py: main()"]
    formula["Formula/omlx.rb: Omlx"]
    entry["apps/omlx-mac/Sources/App/oMLXApp.swift: OMLXEntryPoint"]
    pythonRuntime["apps/omlx-mac/Sources/Server/PythonRuntime.swift: PythonRuntime"]
    serverProcess["apps/omlx-mac/Sources/Server/ServerProcess.swift: ServerProcess"]
    fastapiServer["omlx/server.py: app"]

    cli --> fastapiServer
    formula -->|"brew services"| cli
    entry --> pythonRuntime
    pythonRuntime --> serverProcess
    serverProcess -->|"Process.run()"| cli
```
Sources: [Formula/omlx.rb:42-53](), [apps/omlx-mac/Sources/App/oMLXApp.swift:21-36](), [apps/omlx-mac/Sources/Server/PythonRuntime.swift:70-95]()

---

## Homebrew Service

The Homebrew formula at `Formula/omlx.rb` automates installation for Apple Silicon systems running macOS Sequoia or newer [Formula/omlx.rb:14-18](). It provisions a dedicated Python virtual environment under `libexec` and integrates with `launchd` to maintain background daemon persistence via `brew services`.

For complete details on installation, service management, and platform-specific workarounds (such as macOS 27 binary alignments), see [Homebrew Service](#9.1).

Sources: [Formula/omlx.rb:1-56](), [tests/test_homebrew_formula.py:1-25]()

---

## macOS Menu Bar Application

The native macOS application is written in Swift and SwiftUI, packaged as `oMLX.app`. It coordinates server lifecycle execution via `ServerProcess` and embeds a pre-compiled Python runtime (`cpython-3.11`) managed through `venvstacks`.

For information regarding window management, background server status monitoring, and the menu bar controller, see [macOS Menu Bar Application](#9.2).

Sources: [apps/omlx-mac/Sources/App/AppDelegate.swift:1-38](), [apps/omlx-mac/Sources/App/oMLXApp.swift:1-37]()

---

## Auto-Update System

The desktop application includes an in-app update mechanism that monitors GitHub releases, stages updates securely, and executes background installation workers upon user approval.

For documentation on how update payloads are verified, downloaded, and swapped into place, see [Auto-Update System](#9.3).

Sources: [apps/omlx-mac/Sources/App/oMLXApp.swift:21-36]()

---

## macOS App Packaging and Distribution

The build pipeline for the desktop application relies on `venvstacks` to establish clean Python layers, embeds optional Metal-accelerated custom kernels, and applies ad-hoc code signatures to satisfy macOS runtime security requirements.

For details on the venvstacks configuration, DMG creation, and the lightweight `torch` stub used for packaging, see [macOS App Packaging and Distribution](#9.4).

Sources: [packaging/venvstacks.toml:1-46](), [packaging/build.py:1-43](), [omlx/_torch_stub.py:1-18]()

---

# Page: Homebrew Service

# Homebrew Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This page details the Homebrew formula for oMLX, covering its platform constraints, installation procedure, background service configuration via `launchd`, and automated release synchronization. For alternative deployment strategies, see [macOS App Packaging and Distribution](9.4) and the CLI reference in [CLI Reference](2.2).

---

## Overview

The Homebrew formula defined in `[Formula/omlx.rb:1-150]()` registers oMLX with a Homebrew tap, allowing users to install, update, and manage the inference server as a background daemon using `brew services`. The formula enforces strict platform requirements for Apple Silicon Macs, provisions an isolated Python 3.11 virtual environment at `libexec`, handles native extension builds, and bundles necessary offline resources like the spaCy language model for text-to-speech processing `[Formula/omlx.rb:14-40]()`.

Sources: `[Formula/omlx.rb:1-150]()`

---

## Platform Constraints

The formula specifies strict environment checks to ensure compatibility with Apple's MLX framework and Apple Silicon hardware `[Formula/omlx.rb:14-18]()`.

| Constraint | Value | Code Entity / Reference | Reason |
|---|---|---|---|
| Rust Compiler | `depends_on "rust" => :build` | `[Formula/omlx.rb:14]()` | Required at build time to compile native Rust extensions such as `tokenizers` and `tiktoken`. |
| Python Version | `python@3.11` | `[Formula/omlx.rb:17]()` | Runtime interpreter requirement; MLX and downstream bindings are validated against Python 3.11. |
| Operating System | `macos: :sequoia` | `[Formula/omlx.rb:16]()` | Minimum macOS Sequoia requirement for Metal and Accelerate API features. |
| Architecture | `arch: :arm64` | `[Formula/omlx.rb:15]()` | Restricts installation to Apple Silicon (M-series) hardware for unified memory and GPU acceleration. |

These constraints ensure that `brew install omlx` fails early on incompatible systems. The Rust compiler is strictly a build-time dependency and is not retained in the runtime environment `[Formula/omlx.rb:14]()`.

Title: Homebrew Platform Constraint Enforcement
```mermaid
graph TD
    subgraph "Formula_Environment_Checks"
        OS["macos: :sequoia Formula/omlx.rb:16"]
        ARCH["arch: :arm64 Formula/omlx.rb:15"]
        PY["python@3.11 Formula/omlx.rb:17"]
        RUST["rust => :build Formula/omlx.rb:14"]
    end

    subgraph "System_Target"
        APPLE["Apple Silicon Mac"]
    end

    OS --> APPLE
    ARCH --> APPLE
    PY --> APPLE
    RUST --> APPLE
```

Sources: `[Formula/omlx.rb:14-18]()`, `[tests/test_homebrew_formula.py:71-97]()`

---

## Installation Logic and Build Pipeline

The `install` method in `[Formula/omlx.rb:55-150]()` automates environment creation, flag configuration, source builds, and resource staging.

### Build and Install Procedure

Title: Homebrew Installation Procedure
```mermaid
graph TD
    subgraph "Build_Environment_Setup"
        VENV["python3.11 -m venv libexec Formula/omlx.rb:57"]
        FLAGS["Set LDFLAGS/RUSTFLAGS headerpad Formula/omlx.rb:63-64"]
        M27["Check MacOS.version >= 27 Formula/omlx.rb:22-24"]
    end

    subgraph "Dependency_Compilation"
        PIPSRC["pip install omlx Formula/omlx.rb:127"]
        KERN["Verify custom-kernel compiler Formula/omlx.rb:96-110"]
        AUDIO["Stage mlx-audio resource Formula/omlx.rb:138-141"]
        SPACY["Install en-core-web-sm wheel Formula/omlx.rb:143-149"]
    end

    VENV --> FLAGS
    FLAGS --> M27
    M27 --> PIPSRC
    PIPSRC --> KERN
    KERN --> AUDIO
    AUDIO --> SPACY
```

1. **Virtual Environment Isolation**: A Python 3.11 virtual environment is instantiated at the `libexec` prefix (`[Formula/omlx.rb:57]()`).
2. **Mach-O Linker Padding**: Appends `-Wl,-headerpad_max_install_names` to `LDFLAGS` and `RUSTFLAGS` to allow Homebrew to rewrite Mach-O install names post-build (`[Formula/omlx.rb:63-64]()`).
3. **macOS 27+ Workarounds**: On macOS 27 and newer, `tokenizers` is forced to build from source, release stripping is disabled (`CARGO_PROFILE_RELEASE_STRIP=false`), and pip caching is bypassed via `--no-cache-dir` to prevent dylib alignment corruptions (`[Formula/omlx.rb:68-81]()`).
4. **Custom Kernels**: If invoked with `--with-custom-kernel`, `xcrun metal` is verified and extensions are compiled with `CMAKE_ARGS` pointing to the venv Python (`[Formula/omlx.rb:88-123]()`).
5. **Resource Staging**: `mlx-audio` is fetched as a separate resource and patched to relax its `mlx-lm` pin (`[Formula/omlx.rb:28-31, 137-141]()`). The spaCy model wheel (`en-core-web-sm`) is unpacked for Kokoro TTS support (`[Formula/omlx.rb:36-40, 143-149]()`).

Sources: `[Formula/omlx.rb:55-150]`, `[tests/test_homebrew_formula.py:71-140]()`

---

## Background Service Configuration

The `service` block in `[Formula/omlx.rb:42-53]()` configures `launchd` to supervise the oMLX server process, maintaining persistent availability and satisfying dashboard restart requirements.

Title: Service to CLI Mapping
```mermaid
flowchart LR
    subgraph "Formula_Service_Block"
        SRV["service do Formula/omlx.rb:42"]
        RUN["run [opt_bin/'omlx', 'serve'] Formula/omlx.rb:43"]
        KA["keep_alive true Formula/omlx.rb:44"]
        LOG["log_path var/'log/omlx.log' Formula/omlx.rb:46"]
        ENV["OMLX_SUPERVISED: launchd Formula/omlx.rb:52"]
    end

    subgraph "Code_Entity_Space"
        CLI["omlx.cli:main omlx/cli.py"]
        SERVE["omlx serve command"]
    end

    SRV --> RUN
    RUN -- "Executes" --> CLI
    CLI -- "Invokes" --> SERVE
    KA -- "Supervises process" --> CLI
```

| Service Parameter | Formula Setting | Functional Description |
|---|---|---|
| `run` | `[opt_bin/"omlx", "serve"]` (`[Formula/omlx.rb:43]`) | Executes the primary entrypoint with the `serve` subcommand. |
| `keep_alive` | `true` (`[Formula/omlx.rb:44]`) | Acts as a process supervisor, automatically restarting oMLX upon crashes. |
| `working_dir` | `var` (`[Formula/omlx.rb:45]`) | Sets the working directory to Homebrew's state directory. |
| `log_path` | `var/"log/omlx.log"` (`[Formula/omlx.rb:46-47]`) | Redirects `stdout` and `stderr` to the central log file. |
| `environment_variables` | `OMLX_SUPERVISED: "launchd"` (`[Formula/omlx.rb:51-52]`) | Signals supervisor presence to the API server, enabling the admin dashboard restart endpoint. |

Sources: `[Formula/omlx.rb:42-53]()`

---

## Service Management and Operations

Users manage the background service using standard Homebrew commands. 

| Operation | Command | Effect |
|---|---|---|
| Start Service | `brew services start omlx` | Loads the `launchd` plist and starts the server daemon. |
| Stop Service | `brew services stop omlx` | Unloads the service and terminates the inference server. |
| Restart Service | `brew services restart omlx` | Restarts the background process (used to apply `settings.json` modifications). |
| View Logs | `tail -f $(brew --prefix omlx)/var/log/omlx.log` | Streams real-time server output and request logs. |

Because the service runs `omlx serve` without inline flags (`[Formula/omlx.rb:43]()`), runtime settings such as port bindings, memory limits, and model paths must be configured via `settings.json` [Global Settings](7.1).

Sources: `[Formula/omlx.rb:42-53]()`

---

## Version Consistency and Automated Updates

Version synchronization between the Python package metadata (`[omlx/_version.py:1]()`) and the Homebrew formula (`[Formula/omlx.rb:4-5]()`) is maintained via an automated GitHub Actions workflow (`[.github/workflows/update-formula.yml]()`).

Title: Automated Formula Update Pipeline
```mermaid
flowchart TD
    subgraph "Version_Source"
        V["__version__ = '0.7.3.dev2' omlx/_version.py:1"]
    end

    subgraph "Workflow_Trigger"
        TAG["GitHub Release Tag"]
    end

    subgraph "Update_Automation"
        EXT["Extract Version .github/workflows/update-formula.yml"]
        SHA["Calculate Tarball SHA256"]
        SED["sed update Formula/omlx.rb"]
    end

    subgraph "Formula_File"
        FURL["url tag tarball Formula/omlx.rb:4"]
        FSHA["sha256 checksum Formula/omlx.rb:5"]
    end

    V --> TAG
    TAG --> EXT
    EXT --> SHA
    SHA --> SED
    SED --> FURL
    SED --> FSHA
```

The automation script restricts updates strictly to the top-level URL and checksum fields, preserving independent resource checksums (such as the spaCy model wheel) against unintended overwrites (`[tests/test_homebrew_formula.py:51-69]()`).

Sources: `[omlx/_version.py:1]`, `[Formula/omlx.rb:4-5]`, `[.github/workflows/update-formula.yml:1-43]`, `[tests/test_homebrew_formula.py:51-69]()`

---

# Page: macOS Menu Bar Application

# macOS Menu Bar Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/AppView/AppServices.swift](apps/omlx-mac/Sources/AppView/AppServices.swift)
- [apps/omlx-mac/Sources/AppView/AppView.swift](apps/omlx-mac/Sources/AppView/AppView.swift)
- [apps/omlx-mac/Sources/AppView/Screens/AboutScreen.swift](apps/omlx-mac/Sources/AppView/Screens/AboutScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/AccuracyBenchScreen.swift](apps/omlx-mac/Sources/AppView/Screens/AccuracyBenchScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/DownloadsScreen.swift](apps/omlx-mac/Sources/AppView/Screens/DownloadsScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/IntegrationsScreen.swift](apps/omlx-mac/Sources/AppView/Screens/IntegrationsScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/ModelCardSheet.swift](apps/omlx-mac/Sources/AppView/Screens/ModelCardSheet.swift)
- [apps/omlx-mac/Sources/AppView/Screens/ProfileViews.swift](apps/omlx-mac/Sources/AppView/Screens/ProfileViews.swift)
- [apps/omlx-mac/Sources/AppView/Screens/QuantizationScreen.swift](apps/omlx-mac/Sources/AppView/Screens/QuantizationScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/SecurityScreen.swift](apps/omlx-mac/Sources/AppView/Screens/SecurityScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/ServerScreen.swift](apps/omlx-mac/Sources/AppView/Screens/ServerScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/StatusScreen.swift](apps/omlx-mac/Sources/AppView/Screens/StatusScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/ThroughputBenchScreen.swift](apps/omlx-mac/Sources/AppView/Screens/ThroughputBenchScreen.swift)
- [apps/omlx-mac/Sources/AppView/Screens/UsageHistoryView.swift](apps/omlx-mac/Sources/AppView/Screens/UsageHistoryView.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/DownloadsScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/DownloadsScreenVM.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/IntegrationsScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/IntegrationsScreenVM.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/QuantizationScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/QuantizationScreenVM.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/ServerScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/ServerScreenVM.swift)
- [apps/omlx-mac/Sources/Config/AppConfig.swift](apps/omlx-mac/Sources/Config/AppConfig.swift)
- [apps/omlx-mac/Sources/Menubar/MenubarController.swift](apps/omlx-mac/Sources/Menubar/MenubarController.swift)
- [apps/omlx-mac/Sources/Menubar/MenubarStatsPoller.swift](apps/omlx-mac/Sources/Menubar/MenubarStatsPoller.swift)
- [apps/omlx-mac/Sources/Net/DTO/OQDTO.swift](apps/omlx-mac/Sources/Net/DTO/OQDTO.swift)
- [apps/omlx-mac/Sources/Net/DTO/StatsDTO.swift](apps/omlx-mac/Sources/Net/DTO/StatsDTO.swift)
- [apps/omlx-mac/Sources/Net/Endpoints.swift](apps/omlx-mac/Sources/Net/Endpoints.swift)
- [apps/omlx-mac/Sources/Net/OMLXClient.swift](apps/omlx-mac/Sources/Net/OMLXClient.swift)
- [apps/omlx-mac/Sources/Server/ServerProcess.swift](apps/omlx-mac/Sources/Server/ServerProcess.swift)
- [apps/omlx-mac/Sources/Theme/Components/CodeChip.swift](apps/omlx-mac/Sources/Theme/Components/CodeChip.swift)
- [apps/omlx-mac/Sources/Theme/Components/Popup.swift](apps/omlx-mac/Sources/Theme/Components/Popup.swift)
- [apps/omlx-mac/Sources/Theme/Components/Row.swift](apps/omlx-mac/Sources/Theme/Components/Row.swift)
- [apps/omlx-mac/Sources/Theme/Components/TextInput.swift](apps/omlx-mac/Sources/Theme/Components/TextInput.swift)
- [apps/omlx-mac/Sources/Theme/CountFormat.swift](apps/omlx-mac/Sources/Theme/CountFormat.swift)
- [apps/omlx-mac/Sources/Updater/UpdateController.swift](apps/omlx-mac/Sources/Updater/UpdateController.swift)
- [apps/omlx-mac/Sources/Welcome/WelcomeWindow.swift](apps/omlx-mac/Sources/Welcome/WelcomeWindow.swift)
- [apps/omlx-mac/Tests/oMLXTests/AppConfigTests.swift](apps/omlx-mac/Tests/oMLXTests/AppConfigTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/CountFormatTests.swift](apps/omlx-mac/Tests/oMLXTests/CountFormatTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/DTOFixtureTests.swift](apps/omlx-mac/Tests/oMLXTests/DTOFixtureTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/MenubarControllerPortTests.swift](apps/omlx-mac/Tests/oMLXTests/MenubarControllerPortTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ServerProcessIntegrationTests.swift](apps/omlx-mac/Tests/oMLXTests/ServerProcessIntegrationTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ServerScreenVMStorageDiffTests.swift](apps/omlx-mac/Tests/oMLXTests/ServerScreenVMStorageDiffTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/WelcomeViewModelTests.swift](apps/omlx-mac/Tests/oMLXTests/WelcomeViewModelTests.swift)
- [tests/test_download_queue_persistence.py](tests/test_download_queue_persistence.py)

</details>



The macOS Menu Bar Application is a native Swift-based application that provides a graphical interface for managing the oMLX inference server. It handles server lifecycle management, displays real-time serving statistics, provides quick access to the admin panel and chat interface, and includes an in-app auto-update mechanism.

The application is designed as a lightweight supervisor that resides in the macOS menu bar, allowing the server to run independently of the main configuration windows.

## Application Architecture

The app is structured as a standard macOS application using Swift and SwiftUI. The `AppDelegate` coordinates the boot flow, managing the transition between the "First Run" wizard and the persistent menu bar state.

### Code Entity Mapping: App Structure

The following diagram maps the high-level Swift components to their corresponding classes and roles.

```mermaid
graph TB
    subgraph "macOS System"
        NSApp["NSApplication"]
        StatusBar["NSStatusBar"]
    end
    
    subgraph "App Entry [AppDelegate.swift]"
        AppDelegate["AppDelegate"]
        AppServices["AppServices"]
        MenubarCtrl["MenubarController"]
    end
    
    subgraph "Process Management"
        ServerProc["ServerProcess"]
        PythonRuntime["PythonRuntime"]
    end
    
    subgraph "UI Layer"
        Welcome["WelcomeWindowController"]
        AppView["AppView (SwiftUI)"]
        ModelsScreen["ModelsScreen"]
        ServerScreen["ServerScreen"]
    end
    
    NSApp -->|"delegate"| AppDelegate
    AppDelegate -->|"owns"| AppServices
    AppDelegate -->|"manages"| ServerProc
    AppDelegate -->|"creates"| MenubarCtrl
    
    AppServices -->|"references"| ServerProc
    AppServices -->|"manages"| AppConfig
    
    MenubarCtrl -->|"updates"| StatusBar
    MenubarCtrl -->|"opens"| AppView
    
    ServerProc -->|"spawns"| PythonRuntime
    
    AppDelegate -->|"triggers"| Welcome
    AppView --> ModelsScreen
    AppView --> ServerScreen
```

**Sources:** [apps/omlx-mac/Sources/App/AppDelegate.swift:34-49](), [apps/omlx-mac/Sources/Menubar/MenubarController.swift:27-46](), [apps/omlx-mac/Sources/AppView/AppServices.swift:16-53](), [apps/omlx-mac/Sources/Server/ServerProcess.swift:72-87]()

### Key Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `AppDelegate` | [apps/omlx-mac/Sources/App/AppDelegate.swift:34]() | Application lifecycle owner; handles boot flow and dock icon visibility. |
| `AppServices` | [apps/omlx-mac/Sources/AppView/AppServices.swift:16]() | Dependency container and state publisher for SwiftUI views. |
| `MenubarController` | [apps/omlx-mac/Sources/Menubar/MenubarController.swift:27]() | Manages the `NSStatusItem`, dynamic menu building, and 1Hz stats polling. |
| `ServerProcess` | [apps/omlx-mac/Sources/Server/ServerProcess.swift:72]() | Lifecycle owner for the `omlx serve` child process. |
| `AppConfig` | [apps/omlx-mac/Sources/Config/AppConfig.swift:27]() | Handles resolution and persistence of `settings.json`. |
| `MenubarMetricsStore` | [apps/omlx-mac/Sources/Menubar/MenubarController.swift:53]() | Retains throughput history for popover graphs across server restarts. |

**Sources:** [apps/omlx-mac/Sources/App/AppDelegate.swift:34-49](), [apps/omlx-mac/Sources/AppView/AppServices.swift:16-53](), [apps/omlx-mac/Sources/Menubar/MenubarController.swift:27-55](), [apps/omlx-mac/Sources/Server/ServerProcess.swift:72-87](), [apps/omlx-mac/Sources/Config/AppConfig.swift:27-53]()

## Server Lifecycle Management

The `ServerProcess` class manages the `omlx serve` subprocess. It monitors health via a dedicated `Task` that performs HTTP GET requests to the `/health` endpoint every 5 seconds [apps/omlx-mac/Sources/Server/ServerProcess.swift:142-143]().

### Server State Machine

```mermaid
stateDiagram-v2
    [*] --> stopped
    stopped --> starting: start() [Process.run]
    starting --> running: /health 200 OK
    starting --> failed: process exit
    
    running --> stopping: stop() [SIGTERM]
    running --> unresponsive: /health fail x3
    running --> auto_restart: unexpected exit
    
    unresponsive --> running: /health recovers
    unresponsive --> auto_restart: max failures reached
    
    stopping --> stopped: wait 10s or SIGKILL
    
    auto_restart --> starting: with backoff
```

**Sources:** [apps/omlx-mac/Sources/Server/ServerProcess.swift:3-14](), [apps/omlx-mac/Sources/Server/ServerProcess.swift:73-87](), [apps/omlx-mac/Sources/Server/ServerProcess.swift:194-205]()

### Reconfiguration and Persistence
The application supports hot-reconfiguration of the server's network settings. When a user changes the port or host in the `ServerScreen`, the following flow occurs:
1. `AppServices` calls `applyStorageChanges` or `applyServerEndpoint` [apps/omlx-mac/Sources/AppView/AppServices.swift:169-174]().
2. The server must be stopped before reconfiguration; `ServerProcess.reconfigure` throws `ReconfigureError.serverIsLive` if called while running [apps/omlx-mac/Sources/Server/ServerProcess.swift:127-130]().
3. `AppConfig.save()` commits the changes to the underlying `settings.json` file [apps/omlx-mac/Sources/Config/AppConfig.swift:15-18]().

**Sources:** [apps/omlx-mac/Sources/Server/ServerProcess.swift:127-138](), [apps/omlx-mac/Sources/AppView/AppServices.swift:169-180](), [apps/omlx-mac/Sources/Config/AppConfig.swift:15-18]()

## Menu Bar UI

The `MenubarController` builds a native `NSMenu` that reflects the server's real-time state. It uses two template icons: `MenubarOutline` (stopped) and `MenubarFilled` (running) [apps/omlx-mac/Sources/Menubar/MenubarController.swift:138-146]().

### Dynamic Menu Construction
The menu is refreshed in-place whenever the server state changes to avoid flickering while the menu is open [apps/omlx-mac/Sources/Menubar/MenubarController.swift:64-66]().
- **Status Header**: Shows the current host and port (e.g., `127.0.0.1:8000`) [apps/omlx-mac/Sources/Menubar/MenubarController.swift:5-6]().
- **Serving Stats**: Submenu containing Session and All-Time activity metrics [apps/omlx-mac/Sources/Menubar/MenubarController.swift:9-10]().
- **Quick Links**: "Open Web Dashboard" and "Chat with oMLX" items that use `auto-login` URLs [apps/omlx-mac/Sources/Menubar/MenubarController.swift:10-12]().
- **Model Management**: A "Models" submenu allows loading and unloading models directly from the menu bar [apps/omlx-mac/Sources/Menubar/MenubarController.swift:71-75]().

**Sources:** [apps/omlx-mac/Sources/Menubar/MenubarController.swift:1-21](), [apps/omlx-mac/Sources/Menubar/MenubarController.swift:64-79](), [apps/omlx-mac/Sources/Menubar/MenubarController.swift:138-155]()

### Stats Polling
A `MenubarStatsPoller` probes the server's `/api/status` and `/admin/api/activity` endpoints to keep the menu items and popover graphs current [apps/omlx-mac/Sources/Menubar/MenubarController.swift:18-21]().

**Sources:** [apps/omlx-mac/Sources/Menubar/MenubarController.swift:18-21](), [apps/omlx-mac/Tests/oMLXTests/MenubarControllerPortTests.swift:136-143]()

## Configuration and First-Run

oMLX uses a hierarchical configuration system. The `AppConfig` resolves the `basePath` by checking:
1. `OMLX_BASE_PATH` environment variable [apps/omlx-mac/Sources/Config/AppConfig.swift:172-175]().
2. A bootstrap file at `~/Library/Application Support/oMLX/base-path` [apps/omlx-mac/Sources/Config/AppConfig.swift:176-178]().
3. The default `~/.omlx` directory [apps/omlx-mac/Sources/Config/AppConfig.swift:179]().

### Welcome Wizard
On the first launch (when no `settings.json` is found), the `AppDelegate` presents the `WelcomeWindowController` [apps/omlx-mac/Sources/App/AppDelegate.swift:12-15](). This wizard persists the initial configuration and spawns the server only after the user clicks "Start Server".

**Sources:** [apps/omlx-mac/Sources/App/AppDelegate.swift:12-15](), [apps/omlx-mac/Sources/Config/AppConfig.swift:171-180]()

## Localized Interface

The application supports multiple languages (English, Chinese, Russian, etc.) via `Localizable.xcstrings`. This includes menu items, tooltips, and accessibility labels [apps/omlx-mac/Resources/Localizable.xcstrings:1-61]().

| Localization Key | English Value | Usage |
|-------|----------|---------|
| `appearance.model_scope.all` | "All Models" | Model submenu scope filter |
| `appearance.row.gpu_item` | "GPU" | Menu bar usage bar toggle |
| `menubar.item.quit` | "Quit oMLX" | Main menu quit action |

**Sources:** [apps/omlx-mac/Resources/Localizable.xcstrings:14-37](), [apps/omlx-mac/Resources/Localizable.xcstrings:206-228](), [apps/omlx-mac/Tests/oMLXTests/LocalizationSmokeTests.swift:78-81]()

---

# Page: Auto-Update System

# Auto-Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/omlx-mac/Sources/Updater/AppUpdater.swift](apps/omlx-mac/Sources/Updater/AppUpdater.swift)
- [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift](apps/omlx-mac/Sources/Updater/ReleasesChecker.swift)
- [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift](apps/omlx-mac/Sources/Updater/UpdateInstaller.swift)
- [apps/omlx-mac/Tests/oMLXTests/AppUpdaterTests.swift](apps/omlx-mac/Tests/oMLXTests/AppUpdaterTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift](apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/UpdateInstallerTests.swift](apps/omlx-mac/Tests/oMLXTests/UpdateInstallerTests.swift)
- [omlx/admin/auth.py](omlx/admin/auth.py)
- [omlx/utils/release_check.py](omlx/utils/release_check.py)
- [tests/test_admin_api_key.py](tests/test_admin_api_key.py)
- [tests/test_admin_auth.py](tests/test_admin_auth.py)
- [tests/test_admin_update_check.py](tests/test_admin_update_check.py)
- [tests/test_api_auth.py](tests/test_api_auth.py)

</details>



The Auto-Update System provides in-app update capabilities for the oMLX macOS application. This system automatically detects new releases from GitHub, downloads the updated DMG, stages the new app bundle, and performs a seamless swap-and-relaunch using a specialized worker mechanism.

For information about the macOS menu bar app itself, see [9.2 macOS Menu Bar Application](). For packaging and distribution, see [9.4 macOS App Packaging and Distribution]().

---

## Architecture Overview

The auto-update system is managed by `AppUpdater` [apps/omlx-mac/Sources/Updater/AppUpdater.swift:19]() and `ReleasesChecker` [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:71](), which orchestrate the **detection**, **download/staging**, and **swap/relaunch** phases. It uses GitHub Releases as the single source of truth without requiring Appcast XML files or third-party auto-update frameworks like Sparkle.

### Update Lifecycle State Machine

Title: "Auto-Update Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> "Idle"
    "Idle" --> "Checking": "checkForUpdates() / Background timer"
    "Checking" --> "Available": "Newer release found (with DMG)"
    "Checking" --> "Idle": "No update / No compatible DMG"
    "Available" --> "Downloading": "installAndRestart() / confirmUpdate()"
    "Downloading" --> "Ready": "Download and Staging complete"
    "Downloading" --> "Idle": "Error / Cancelled"
    "Ready" --> "Swapping": "UpdateInstaller.submitWorker() spawned"
    "Swapping" --> [*]: "Process terminates and relaunches"
```
Sources: [apps/omlx-mac/Sources/Updater/AppUpdater.swift:48-54](), [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:76-113]()

---

## Update Detection

### GitHub Release Polling

Update detection is handled by `ReleasesChecker` [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:71]() in `ReleasesChecker.swift`. It fetches recent releases from the GitHub API endpoint `https://api.github.com/repos/jundot/omlx/releases` [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:72]() and filters them based on the user's selected channel (`.stable`, `.releaseCandidate`, or `.dev`).

Title: "GitHub Release Polling and Version Filtering"
```mermaid
graph TB
    Trigger["ReleasesChecker.check()"]
    GitHubAPI["URLSession.data(for: request)]"]
    ParseRelease["JSONDecoder().decode([GitHubRelease].self)"]
    SelectLatest["ReleasesChecker.selectLatest(releases, channel)"]
    VersionCompare["ReleasesChecker.isNewer(latestStr, than: currentVersion)"]
    FindDMG["ReleasesChecker.findMatchingDMG(assets)"]
    ReturnRelease["Returns AvailableRelease"]
    
    Trigger --> GitHubAPI
    GitHubAPI --> ParseRelease
    ParseRelease --> SelectLatest
    SelectLatest --> VersionCompare
    VersionCompare -->|"Newer"| FindDMG
    FindDMG -->|"DMG Found"| ReturnRelease
    VersionCompare -->|"Not newer"| Nil["Returns nil"]
```
Sources: [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:76-113]()

### Channel and Version Logic

The system supports three update channels defined in the application preferences:

| Channel | Filtering Logic | Code Reference |
|---------|----------------|----------------|
| **Stable** | Excludes drafts, tags marked as `prerelease`, and pre-release version suffixes. | [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:125-127]() |
| **Release Candidate** | Accepts `rc` tags but excludes `dev`, `alpha`, and `beta` suffixes. | [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:128-129]() |
| **Dev** | Accepts all non-draft tags including `nightly` and `dev`. | [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:130-131]() |

Version comparison follows PEP 440-style semantics via `compareVersions(_:_:)`, parsing numeric release components and phase ranks (`dev` < `alpha` < `beta` < `rc` < final) [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:147-162]().

### macOS Version-Specific DMG Selection

The `findMatchingDMG` function [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:105]() ensures the correct asset is downloaded. It searches for a DMG filename containing the current macOS major version (e.g., `-macos15-` or `-macos26-`) and supports range-based assets as well as exact version matching [apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift:59-111]().

Sources: [apps/omlx-mac/Sources/Updater/ReleasesChecker.swift:105-112](), [apps/omlx-mac/Tests/oMLXTests/ReleasesCheckerTests.swift:59-111]()

---

## Download and Staging

### AppUpdater Class

The `AppUpdater` class [apps/omlx-mac/Sources/Updater/AppUpdater.swift:19]() orchestrates the background download, mounting, verification, and staging of the update.

**Core Workflow:**
1. **Validation**: Verifies that the current app bundle location is writable (`AppUpdater.isWritable`) [apps/omlx-mac/Sources/Updater/AppUpdater.swift:88-90]().
2. **Download**: Downloads the `.dmg` file into a secure temporary directory (`omlx-update-<UUID>`) [apps/omlx-mac/Sources/Updater/AppUpdater.swift:127-145]().
3. **Mount**: Mounts the DMG using `hdiutil attach` [apps/omlx-mac/Sources/Updater/AppUpdater.swift:158-164]().
4. **Stage & Verify**: Copies the inner `oMLX.app` bundle next to the running bundle as `.oMLX-update.app`, then verifies its cryptographic signature using `/usr/bin/codesign` [apps/omlx-mac/Sources/Updater/AppUpdater.swift:176-184](), [apps/omlx-mac/Tests/oMLXTests/AppUpdaterTests.swift:103-148]().
5. **Cleanup**: Unmounts the DMG and finalizes the staging state [apps/omlx-mac/Sources/Updater/AppUpdater.swift:187-193]().

Sources: [apps/omlx-mac/Sources/Updater/AppUpdater.swift:70-193](), [apps/omlx-mac/Tests/oMLXTests/AppUpdaterTests.swift:103-148]()

### Staging Location

The update is staged as a hidden bundle next to the live application in the file system:

```
/Applications/
├── oMLX.app                    ← Current running app bundle (liveApp)
└── .oMLX-update.app           ← Staged update bundle (stagedApp)
```
Sources: [apps/omlx-mac/Sources/Updater/AppUpdater.swift:56-57](), [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:14]()

---

## Swap and Relaunch Mechanism

### Update Worker Process

Once the update is staged and ready, `UpdateInstaller` [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:12]() handles the atomic replacement. Instead of relying on a shell script, oMLX uses a specialized worker mode (`--omlx-update-worker`) invoked via a one-shot `launchd` LaunchAgent [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:13](), [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:84-132]().

Title: "Update Worker Execution Flow"
```mermaid
sequenceDiagram
    participant Main as "oMLX (Main App)"
    participant Agent as "launchd LaunchAgent"
    participant Worker as "oMLX (--omlx-update-worker)"
    
    Main->>Agent: "UpdateInstaller.submitWorker(parentPID, liveApp, stagedApp)"
    Main->>Main: "exit(0)"
    Agent->>Worker: "Spawn executable with --omlx-update-worker <PID> <live> <staged>"
    Worker->>Worker: "UpdateInstaller.waitForProcessExit(parentPID)"
    Worker->>Worker: "UpdateInstaller.atomicSwap(liveApp, stagedApp)"
    Worker->>Worker: "Strip com.apple.quarantine xattr"
    Worker->>Worker: "NSWorkspace.shared.open(liveApp)"
    Worker->>Worker: "exit(0)"
```
Sources: [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:12-154]()

### Atomic Swap Implementation

The `UpdateInstaller` performs the following steps in the worker process:
1. **Parent Wait**: Polls until the parent process PID has terminated (`waitForProcessExit`) [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:18-21]().
2. **Atomic Swap**: Uses file system replacement primitives (`replaceItemAt`) to exchange `.oMLX-update.app` with `oMLX.app` atomically [apps/omlx-mac/Tests/oMLXTests/UpdateInstallerTests.swift:66-77]().
3. **Quarantine Removal**: Strips the `com.apple.quarantine` extended attribute to bypass Gatekeeper prompts on relaunch [apps/omlx-mac/Sources/Updater/AppUpdater.swift:6-7]().
4. **Relaunch**: Opens the updated bundle using `NSWorkspace.shared.open` [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:30]()`.

Sources: [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:12-184](), [apps/omlx-mac/Tests/oMLXTests/UpdateInstallerTests.swift:66-107]()

---

## User Interface and Configuration

### Error Handling and Resilience

- **Write Permissions**: `AppUpdater` checks that the directory containing `oMLX.app` is writable before starting the download, returning `.notWritable` if permissions are insufficient [apps/omlx-mac/Sources/Updater/AppUpdater.swift:21](), [apps/omlx-mac/Sources/Updater/AppUpdater.swift:107-110]().
- **Signature Validation**: If codesign verification fails on the staged bundle (`UpdateError.signatureInvalid`), the update is immediately discarded and cleaned up [apps/omlx-mac/Sources/Updater/AppUpdater.swift:41-42](), [apps/omlx-mac/Sources/Updater/AppUpdater.swift:179-183]().
- **Stale Cleanup**: Leftover temporary mounts, staged bundles, and inactive launch agents are purged by `AppUpdater.cleanupStaged()` and `UpdateInstaller.cleanupLaunchAgents()` on launch [apps/omlx-mac/Sources/Updater/AppUpdater.swift:92-103](), [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:159-183]().

Sources: [apps/omlx-mac/Sources/Updater/AppUpdater.swift:20-45](), [apps/omlx-mac/Sources/Updater/UpdateInstaller.swift:159-183]()

---

# Page: macOS App Packaging and Distribution

# macOS App Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [apps/omlx-mac/Resources/Info.plist](apps/omlx-mac/Resources/Info.plist)
- [apps/omlx-mac/Scripts/build.sh](apps/omlx-mac/Scripts/build.sh)
- [apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py](apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py)
- [apps/omlx-mac/Sources/App/AppDelegate.swift](apps/omlx-mac/Sources/App/AppDelegate.swift)
- [apps/omlx-mac/Sources/App/oMLXApp.swift](apps/omlx-mac/Sources/App/oMLXApp.swift)
- [apps/omlx-mac/Sources/AppView/Screens/LogsScreen.swift](apps/omlx-mac/Sources/AppView/Screens/LogsScreen.swift)
- [apps/omlx-mac/Sources/AppView/Utils/LogRecords.swift](apps/omlx-mac/Sources/AppView/Utils/LogRecords.swift)
- [apps/omlx-mac/Sources/AppView/ViewModels/LogsScreenVM.swift](apps/omlx-mac/Sources/AppView/ViewModels/LogsScreenVM.swift)
- [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift](apps/omlx-mac/Sources/Config/ShellEnvWriter.swift)
- [apps/omlx-mac/Sources/Server/PythonRuntime.swift](apps/omlx-mac/Sources/Server/PythonRuntime.swift)
- [apps/omlx-mac/Sources/Theme/Components/Segmented.swift](apps/omlx-mac/Sources/Theme/Components/Segmented.swift)
- [apps/omlx-mac/Sources/Theme/Theme.swift](apps/omlx-mac/Sources/Theme/Theme.swift)
- [apps/omlx-mac/Tests/oMLXTests/LocalizationSmokeTests.swift](apps/omlx-mac/Tests/oMLXTests/LocalizationSmokeTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/LogRecordsTests.swift](apps/omlx-mac/Tests/oMLXTests/LogRecordsTests.swift)
- [apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift](apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift)
- [apps/omlx-mac/oMLX.xcodeproj/project.pbxproj](apps/omlx-mac/oMLX.xcodeproj/project.pbxproj)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/utils/__init__.py](omlx/utils/__init__.py)
- [omlx/utils/install.py](omlx/utils/install.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_install_detection.py](tests/test_install_detection.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This page documents the complete pipeline for packaging and distributing the oMLX native macOS application and its underlying Python environment. It covers the `venvstacks` build pipeline, platform-specific wheel swapping, code signing, distribution workflows, and the lightweight `torch` stub utilized to bundle grammar-constrained decoding dependencies without inflating application size.

For menu bar lifecycle management, see [9.2](); for Homebrew distribution, see [9.1]().

---

## Build Pipeline and venvstacks Layer Generation

The oMLX macOS application bundles a portable Python environment managed by `venvstacks` [packaging/venvstacks.toml:1-11](). The build pipeline is orchestrated by `apps/omlx-mac/Scripts/build.sh`, which invokes `packaging/build.py` to compile or refresh the Python dependency layers [apps/omlx-mac/Scripts/build.sh:1-19]().

```mermaid
flowchart TD
    A["build.sh release"] --> B{{"Donor Fresh?"}}
    B -- "No/Auto" --> C["packaging/build.py --venvstacks-only"]
    C --> C1["_generate_venvstacks_toml()"]
    C1 --> C2["venvstacks build"]
    C2 --> C3["local-export -> _export/"]
    B -- "Yes/Force" --> D["xcodebuild oMLX.app"]
    C3 --> D
    D --> E["Stage Python Layers"]
    E --> F["Embed omlx source"]
    F --> G["_sign_embedded_mach_o_files()"]
    G --> H["dist/oMLX.app"]
```
*Figure 1: High-level build pipeline orchestrating `venvstacks` layer export and Swift application staging.*

Sources: [apps/omlx-mac/Scripts/build.sh:1-51](), [packaging/build.py:1-13]()

### Layer Architecture and Configuration

The dependency layers are declared in `packaging/venvstacks.toml` and built for `macosx_arm64` [packaging/venvstacks.toml:13-28]().

```mermaid
graph BT
    R["cpython-3.11\n[runtimes]"]
    F["mlx-base\n[frameworks]"]
    S["oMLX.app\nSwift Shell"]
    F --> R
    S --> F
```
*Code-Entity Dependency Graph: Mapping layers to their definitions in `packaging/venvstacks.toml`.*

Sources: [packaging/venvstacks.toml:13-40]()

| Layer Definition | Target Platform | Key Package Composition |
|---|---|---|
| `cpython-3.11` [packaging/venvstacks.toml:13-19]() | `macosx_arm64` [packaging/venvstacks.toml:17]() | `cpython@3.11.10` [packaging/venvstacks.toml:15]() |
| `mlx-base` [packaging/venvstacks.toml:21-28]() | `macosx_arm64` [packaging/venvstacks.toml:26]() | `mlx`, `mlx-lm`, `mlx-vlm`, `fastapi`, `transformers`, `mcp` [pyproject.toml:41-135]() |

Sources: [packaging/venvstacks.toml:13-40](), [pyproject.toml:41-135]()

---

## Platform-Specific Build Strategies and Wheel Swapping

To support bleeding-edge hardware features (such as M5 Neural Accelerator matmul kernels) while allowing builds on older macOS versions, the packaging system implements target wheel swapping [packaging/build.py:132-198]().

```mermaid
sequenceDiagram
    participant B as build.py
    participant P as PyPI/Pip
    participant S as site-packages
    B->>P: download mlx/mlx-metal for target platform (macosx_arm64)
    B->>S: remove existing mlx/mlx_metal directories
    B->>S: unzip platform-specific wheels into site-packages
```
*Figure 2: Execution sequence for `swap_platform_wheels` within `packaging/build.py`.*

- **`_resolve_mlx_version()`**: Determines the exact `mlx` version locked in the `venvstacks` requirements [packaging/build.py:102-130]().
- **`swap_platform_wheels()`**: Downloads target platform wheels (e.g., `macosx_26_0_arm64`) and overlays them directly into the framework layer's `site-packages` [packaging/build.py:132-198]().

Sources: [packaging/build.py:102-198]()

---

## The Torch Stub for Lightweight Bundling

Structured output decoding via `xgrammar` declares a runtime dependency on `torch` [pyproject.toml:122-130](). However, oMLX executes bitmask allocations via numpy buffers and C++ bindings rather than direct PyTorch tensor graphs [omlx/_torch_stub.py:5-10]().

Because a standard PyTorch binary exceeds 500MB on macOS arm64, oMLX ships a lightweight torch stub (`omlx/_torch_stub.py`) that satisfies import-time requirements without including the heavy framework binaries [omlx/_torch_stub.py:11-15]().

```mermaid
classDiagram
    class _StubTensor {
        +__getattr__(name)
    }
    class _StubDtype {
        -_name: str
        +__repr__()
        +__str__()
    }
    class _torch_stub {
        +install()
        +_stub_tensor_factory()
        +_unsupported(qualname)
    }
    _torch_stub ..> _StubTensor : creates
    _torch_stub ..> _StubDtype : defines
```
*Code-Entity Architecture: Classes and functions in `omlx/_torch_stub.py` providing structural compatibility for `xgrammar`.*

Sources: [omlx/_torch_stub.py:1-172]()

- **`_StubTensor`**: Intercepts attribute lookups, raising a descriptive `RuntimeError` if an unsupported method (like `.fill_()`) is invoked at runtime [omlx/_torch_stub.py:60-84]().
- **Version Tracking**: Target compatibility versions are explicitly pinned via `_TARGET_XGRAMMAR_VERSIONS` (`0.2.8`) and `_TARGET_TVM_FFI_VERSIONS` (`0.1.11`) [omlx/_torch_stub.py:48-49]().

Sources: [omlx/_torch_stub.py:1-172](), [pyproject.toml:128-129]()

---

## Code Signing, Verification, and Distribution

The app bundle requires thorough code signing for all embedded binaries to pass macOS Gatekeeper requirements.

```mermaid
flowchart TD
    A["Stage oMLX.app"] --> B["_sign_embedded_mach_o_files()"]
    B --> C["Scan bundle recursively"]
    C --> D{"Is Mach-O (.so/.dylib/.bundle)?"}
    D -- "Yes" --> E["codesign --force --sign -"]
    D -- "No" --> F["Skip file"]
    E --> G["Final Code Signing & DMG Packaging"]
```
*Figure 3: Recursive binary scanning and ad-hoc / certified signing routine inside `apps/omlx-mac/Scripts/build.sh`.*

- **Embedded Binary Signing**: `_sign_embedded_mach_o_files()` walks the bundle to discover and sign all `.so`, `.dylib`, and `.bundle` artifacts [apps/omlx-mac/Scripts/build.sh:147-169]().
- **Homebrew vs App Bundle**: While Homebrew installations build from source or apply specific build flags (such as `skip_clean "libexec"` on macOS 27 to prevent `strip` from corrupting dynamic offsets), the packaged Swift application bundle relies on staged artifacts within `Contents/Resources/Python/` [Formula/omlx.rb:19-24](), [packaging/README.md:40-50]().

Sources: [apps/omlx-mac/Scripts/build.sh:140-169](), [Formula/omlx.rb:19-24](), [packaging/README.md:40-50]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_integrations.py](tests/test_integrations.py)

</details>



This page documents oMLX's integration with external development tools and AI assistants. oMLX provides OpenAI and Anthropic-compatible API endpoints that enable seamless integration with various third-party tools, including Claude Code, OpenCode, OpenClaw, Codex, Copilot CLI, Hermes Agent, and Pi. These integrations allow external tools to leverage locally-hosted MLX models optimized for Apple Silicon.

For detailed information about specific integrations:
- **Claude Code Integration**: Cloud vs local mode, tier mapping (Opus/Sonnet/Haiku), context scaling, and command-line setup. See [Claude Code Integration](#10.1).
- **CLI Tool Integrations**: Setup for OpenCode (terminal assistant), OpenClaw (messaging with tools), Codex (code completion), Copilot CLI (GitHub Copilot), Hermes Agent (NousResearch agent), and Pi (coding agent). See [CLI Tool Integrations](#10.2).

## Integration Architecture

oMLX exposes standard API endpoints that external tools can connect to as drop-in replacements for cloud services. The integration layer provides configuration persistence and automated setup for local tools via the `Integration` base class [omlx/integrations/base.py:68-76](). This registry-based system [omlx/integrations/__init__.py:16-28]() handles environment variable injection and configuration file management through the `IntegrationContext` [omlx/integrations/base.py:27-49]().

### Natural Language to Code Entity Space: API Mapping

The following diagram bridges user-facing integration names to the specific code entities that handle their requests and configuration logic.

### API Mapping Architecture
```mermaid
graph TB
    subgraph "ExternalToolsSpace"
        ClaudeCode["ClaudeCode"]
        OpenCode["OpenCode"]
        OpenClaw["OpenClaw"]
        Codex["Codex"]
        CopilotCLI["CopilotCLI"]
    end
    
    subgraph "oMLXCodeEntitySpace"
        AnthropicAPI["omlx/api/anthropic_routes.py"]
        OpenAIAPI["omlx/api/openai_routes.py"]
        CompletionsAPI["omlx/api/openai_routes.py"]
        ResponsesAPI["omlx/api/openai_routes.py"]
    end
    
    subgraph "IntegrationLogic"
        CodexInt["omlx/integrations/codex.py:CodexIntegration"]
        OpenCodeInt["omlx/integrations/opencode.py:OpenCodeIntegration"]
        OpenClawInt["omlx/integrations/openclaw.py:OpenClawIntegration"]
        CopilotInt["omlx/integrations/copilot.py:CopilotIntegration"]
        HermesInt["omlx/integrations/hermes.py:HermesIntegration"]
    end
    
    ClaudeCode -->|"POST"| AnthropicAPI
    OpenCode -->|"POST"| OpenAIAPI
    OpenClaw -->|"POST"| OpenAIAPI
    Codex -->|"POST"| CompletionsAPI
    CopilotCLI -->|"POST"| ResponsesAPI
    
    CodexInt -.->|"Updates"| CodexConfig["~/.codex/config.toml"]
    OpenCodeInt -.->|"Updates"| OCConfig["~/.config/opencode/opencode.json"]
    OpenClawInt -.->|"Updates"| ClawConfig["~/.openclaw/openclaw.json"]
    HermesInt -.->|"Updates"| HermesConfig["~/.hermes/config.yaml"]
```
Sources: [omlx/integrations/codex.py:16-16](), [omlx/integrations/opencode.py:15-15](), [omlx/integrations/openclaw.py:22-22](), [omlx/integrations/hermes.py:33-33](), [omlx/integrations/copilot.py:11-21]()

## Claude Code Integration Overview

Claude Code is Anthropic's AI coding assistant. oMLX supports a local mode where Claude Code connects to the local `/v1/messages` endpoint.

- **Environment Injection**: The `ClaudeCodeIntegration` class injects `ANTHROPIC_BASE_URL` [omlx/integrations/claude.py:96-96]() and `ANTHROPIC_AUTH_TOKEN` [omlx/integrations/claude.py:99-99]() to redirect traffic to the local oMLX server.
- **Model Tier Mapping**: oMLX allows mapping `ANTHROPIC_DEFAULT_OPUS_MODEL`, `SONNET_MODEL`, and `HAIKU_MODEL` to specific local MLX models [omlx/integrations/claude.py:133-142]().
- **Context Management**: Supports `CLAUDE_CODE_AUTO_COMPACT_WINDOW` and `CLAUDE_CODE_MAX_CONTEXT_TOKENS` to manage context window limits on local hardware [omlx/integrations/claude.py:148-161]().
- **Constraint Enforcement**: Enforces a minimum context window of 48K tokens for Claude Code compatibility [omlx/integrations/claude.py:12-12](), [omlx/integrations/claude.py:47-56]().

For details, see [Claude Code Integration](#10.1).

Sources: [omlx/integrations/claude.py:12-161]()

## CLI Tool Integrations Overview

oMLX provides native integration classes for common terminal-based AI tools. These classes handle automatic configuration file updates and process launching via the `launch` method [omlx/integrations/base.py:91-93]().

### Natural Language to Code Entity Space: Integration Implementation

The diagram below shows how different CLI tools are implemented as subclasses of the `Integration` base class and which local configuration files or environment variables they manage.

### Integration Implementation Architecture
```mermaid
graph LR
    subgraph "BaseLogic"
        Base["omlx/integrations/base.py:Integration"]
    end
    
    subgraph "Implementations"
        Codex["CodexIntegration"]
        OC["OpenCodeIntegration"]
        Claw["OpenClawIntegration"]
        Pi["PiIntegration"]
        Copilot["CopilotIntegration"]
    end
    
    subgraph "SystemTargets"
        CodexFile["~/.codex/config.toml"]
        OCFile["~/.config/opencode/opencode.json"]
        ClawFile["~/.openclaw/openclaw.json"]
        PiFile["~/.pi/agent/models.json"]
        CopilotEnv["COPILOT_PROVIDER_BASE_URL"]
    end
    
    Base --> Codex
    Base --> OC
    Base --> Claw
    Base --> Pi
    Base --> Copilot
    
    Codex -->|"configure()"| CodexFile
    OC -->|"configure()"| OCFile
    Claw -->|"configure()"| ClawFile
    Pi -->|"configure()"| PiFile
    Copilot -->|"launch()"| CopilotEnv
```

### Supported Tools

1. **OpenCode**: A terminal AI coding assistant. The `OpenCodeIntegration` class writes to `~/.config/opencode/opencode.json` [omlx/integrations/opencode.py:15-15]() and supports VLM modalities for image input [omlx/integrations/opencode.py:33-42]().
2. **OpenClaw**: An AI assistant with tool-calling capabilities. The `OpenClawIntegration` class manages `~/.openclaw/openclaw.json` [omlx/integrations/openclaw.py:22-22]() and configures `exec-approvals.json` based on a `tools_profile` [omlx/integrations/openclaw.py:132-150]().
3. **Codex**: A code completion tool. The `CodexIntegration` class uses process-scoped configuration arguments [omlx/integrations/codex.py:97-117]() to point at oMLX, including special handling for "reasoning" models by setting `model_reasoning_effort = "high"` [omlx/integrations/codex.py:108-115]().
4. **Copilot CLI**: GitHub Copilot for the terminal. `CopilotIntegration` uses `COPILOT_PROVIDER_WIRE_API = "responses"` to ensure compatibility with local models [omlx/integrations/copilot.py:35-35]().
5. **Hermes Agent**: A specialized agent from NousResearch. `HermesIntegration` manages `~/.hermes/config.yaml` [omlx/integrations/hermes.py:33-33]() and enforces a minimum context length of 64k tokens [omlx/integrations/hermes.py:15-27]().
6. **Pi**: A terminal AI coding agent. The `PiIntegration` class configures `~/.pi/agent/models.json` and `settings.json` [omlx/integrations/pi.py:25-26](), supporting reasoning flags and cost metadata [omlx/integrations/pi.py:43-79]().

For details, see [CLI Tool Integrations](#10.2).

Sources: [omlx/integrations/base.py:68-93](), [omlx/integrations/codex.py:97-129](), [omlx/integrations/opencode.py:12-42](), [omlx/integrations/openclaw.py:19-150](), [omlx/integrations/pi.py:21-79](), [omlx/integrations/copilot.py:11-36](), [omlx/integrations/hermes.py:15-46]()

---

# Page: Claude Code Integration

# Claude Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_integrations.py](tests/test_integrations.py)

</details>



This page documents how oMLX integrates with Claude Code (Anthropic's AI coding assistant) to provide local model inference as a drop-in replacement for Claude's cloud API. oMLX exposes an Anthropic-compatible interface that allows users to redirect Claude Code traffic to local Apple Silicon-optimized models.

## Purpose and Scope

Claude Code is designed to connect to Anthropic's cloud API, sending requests to models like `claude-3-opus`, `claude-3-sonnet`, and `claude-3-haiku`. oMLX provides an Anthropic API-compatible endpoint at `/v1/messages` that allows Claude Code to use local MLX models instead.

The integration architecture focuses on three pillars:
1.  **Endpoint Compatibility**: Implementing the Anthropic Messages API schema via the FastAPI server.
2.  **Tier Mapping**: Mapping Anthropic's three model tiers (Opus, Sonnet, Haiku) to specific local model files managed by `EnginePool`.
3.  **Context Scaling**: Adjusting reported token usage to influence Claude Code's internal auto-compaction logic and context management.

Sources: [omlx/integrations/claude.py:86-104](), [omlx/integrations/claude.py:131-144](), [omlx/cli.py:173-206]()

## Architecture and Data Flow

The integration bridges natural language execution concepts (such as AI model tiers and agent prompts) with concrete code entities in the `omlx` package, specifically `ClaudeCodeIntegration`, `IntegrationContext`, and underlying route handlers.

### Diagram: Natural Language to Code Entity Space (Runtime Launch Flow)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        UserPrompt["User Requests Claude Code Launch"] --> TierSelection["Select Opus/Sonnet/Haiku Tiers"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        CCClass["ClaudeCodeIntegration"]:::cls --> IC["IntegrationContext"]:::cls
        IC --> LaunchMethod["ClaudeCodeIntegration.launch()"]:::func
        LaunchMethod --> EnvInjector["_scrubbed_env() and Environment Injection"]:::func
        EnvInjector --> Exec["os.execvpe('claude', args, env)"]:::func
    end

    UserPrompt --> CCClass
    TierSelection --> IC

    classDef cls stroke-width:2px;
    classDef func stroke-width:1px;
```

Sources: [omlx/integrations/claude.py:59-106](), [omlx/integrations/base.py:26-66]()

### Data Flow Overview

The following diagram illustrates how a request from the Claude Code CLI flows through the oMLX system, specifically highlighting the interaction between the API routes and configuration settings.

### Diagram: Request Routing and Environment Flow

```mermaid
graph TB
    subgraph "ExternalTool"
        CC_CLI["CC_CLI"]:::client -->|"ANTHROPIC_BASE_URL"| V1M["/v1/messages"]:::route
    end
    
    subgraph "oMLXAPI_Layer"
        V1M --> Auth["verify_api_key"]:::logic
    end
    
    subgraph "Integration_Logic"
        Auth --> Mapper["ClaudeCodeIntegration: Tier Mapping"]:::logic
        Mapper --> EnvSetter["launch: Environment Setup"]:::logic
    end
    
    subgraph "Inference_System"
        EnvSetter --> EP["EnginePool"]:::engine
        EP --> BE["BatchedEngine"]:::engine
    end

    classDef client stroke-dasharray: 5 5;
    classDef route stroke-width:2px;
    classDef logic stroke-width:1px;
    classDef engine stroke-width:2px;
```

Sources: [omlx/integrations/claude.py:86-104](), [omlx/integrations/claude.py:131-144](), [omlx/cli.py:173-206]()

## Tier Mapping and Configuration

Claude Code utilizes different models for different tasks (e.g., Haiku for background file indexing, Opus for complex refactoring). oMLX allows users to bind these virtual "tiers" to actual local model IDs through `IntegrationContext`.

### Model Tier Mapping Logic
The configuration is handled by `ClaudeCodeIntegration`, which maps generic Anthropic model tiers to specific local models defined in the context [omlx/integrations/claude.py:131-144]().

| Setting Key | Context Attribute | Purpose |
| :--- | :--- | :--- |
| `Opus` | `IntegrationContext.opus_model` | The local model used for `ANTHROPIC_DEFAULT_OPUS_MODEL` [omlx/integrations/claude.py:136]() |
| `Sonnet` | `IntegrationContext.sonnet_model` | The local model used for `ANTHROPIC_DEFAULT_SONNET_MODEL` [omlx/integrations/claude.py:138]() |
| `Haiku` | `IntegrationContext.haiku_model` | The local model used for `ANTHROPIC_DEFAULT_HAIKU_MODEL` [omlx/integrations/claude.py:140]() |

### Integration Logic Implementation

`ClaudeCodeIntegration` inherits from `Integration` and manages configuration validation and binary execution [omlx/integrations/claude.py:59-70]().

### Diagram: Integration Class Hierarchy and Metadata

```mermaid
classDiagram
    class Integration {
        <<Interface>>
        +name: str
        +type: str
        +get_command(ctx: IntegrationContext)
        +launch(ctx: IntegrationContext)
        +is_installed()
    }
    class ClaudeCodeIntegration {
        +launch(ctx: IntegrationContext)
        +model_disabled_reason(model_info: dict)
        -_find_claude_binary()
    }
    class IntegrationContext {
        +str host
        +int port
        +str opus_model
        +str sonnet_model
        +str haiku_model
        +int context_window
    }
    
    Integration <|-- ClaudeCodeIntegration
    ClaudeCodeIntegration ..> IntegrationContext : uses
```

Sources: [omlx/integrations/claude.py:59-84](), [omlx/integrations/base.py:26-66](), [omlx/integrations/claude.py:131-144]()

## Context Scaling and Auto-Compact

Claude Code includes an "auto-compact" feature that triggers when conversation history approaches the model's context limit. Local models often have specific context windows that differ from cloud defaults.

### Logic
1.  **Requirement**: Claude Code requires a minimum context window of 48K tokens to function effectively [omlx/integrations/claude.py:12]().
2.  **Detection**: `claude_code_model_disabled_reason` checks if the selected local model meets `CLAUDE_CODE_MIN_CONTEXT_WINDOW` [omlx/integrations/claude.py:47-56]().
3.  **Scaling**: The integration sets `CLAUDE_CODE_MAX_CONTEXT_TOKENS` and `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to the real, operator-configured `max_context_window` [omlx/integrations/claude.py:146-159](). This ensures Claude Code's internal usage tracking matches the local engine's physical limits.

Sources: [omlx/integrations/claude.py:12](), [omlx/integrations/claude.py:47-56](), [omlx/integrations/claude.py:146-159]()

## Command-Line Setup

To connect Claude Code to oMLX, the CLI must be launched with specific environment variables that override the default Anthropic API endpoints.

### Environment Variable Injection
`ClaudeCodeIntegration.launch` injects critical environment variables into the subprocess [omlx/integrations/claude.py:95-104]():

- `ANTHROPIC_BASE_URL`: Points to the oMLX local server base URL [omlx/integrations/claude.py:96]().
- `ANTHROPIC_AUTH_TOKEN`: Uses the configured oMLX API key or `omlx` [omlx/integrations/claude.py:99]().
- `ANTHROPIC_API_KEY`: Set to an empty string to force use of the base URL [omlx/integrations/claude.py:100]().
- `API_TIMEOUT_MS`: Set to `3000000` (50 minutes) to prevent timeouts during local model inference [omlx/integrations/claude.py:103]().

### Telemetry and Session Control
- **Standard Mode**: By default, `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` is set to `1` to disable telemetry and background traffic [omlx/integrations/claude.py:131]().
- **Cross-Session Mode**: If `--cross-session` is passed, telemetry blocking variables are vetted via `_cross_session_blockers` and granular opt-outs like `DISABLE_AUTOUPDATER` are applied [omlx/integrations/claude.py:33-44](), [omlx/integrations/claude.py:107-124]().

### Launch Workflow
1. **Binary Discovery**: `_find_claude_binary` searches for the `claude` binary in the system `PATH` or at `~/.claude/local/claude` [omlx/integrations/claude.py:77-84]().
2. **Tool Disallowance & Settings**: Manual planning approval is enforced unless custom settings are supplied via `--settings` [omlx/integrations/claude.py:164-169]().
3. **Execution**: The environment and arguments are passed to the binary process.

Sources: [omlx/integrations/claude.py:33-44](), [omlx/integrations/claude.py:77-169]()

---

# Page: CLI Tool Integrations

# CLI Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/boundary_snapshot_store.py](omlx/cache/boundary_snapshot_store.py)
- [omlx/cache/paged_cache.py](omlx/cache/paged_cache.py)
- [omlx/cache/vision_feature_cache.py](omlx/cache/vision_feature_cache.py)
- [omlx/cli.py](omlx/cli.py)
- [omlx/integrations/__init__.py](omlx/integrations/__init__.py)
- [omlx/integrations/base.py](omlx/integrations/base.py)
- [omlx/integrations/claude.py](omlx/integrations/claude.py)
- [omlx/integrations/codex.py](omlx/integrations/codex.py)
- [omlx/integrations/codex_app.py](omlx/integrations/codex_app.py)
- [omlx/integrations/copilot.py](omlx/integrations/copilot.py)
- [omlx/integrations/dsh.py](omlx/integrations/dsh.py)
- [omlx/integrations/hermes.py](omlx/integrations/hermes.py)
- [omlx/integrations/openclaw.py](omlx/integrations/openclaw.py)
- [omlx/integrations/opencode.py](omlx/integrations/opencode.py)
- [omlx/integrations/pi.py](omlx/integrations/pi.py)
- [tests/test_boundary_snapshot_store.py](tests/test_boundary_snapshot_store.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_integrations.py](tests/test_integrations.py)
- [tests/test_paged_cache.py](tests/test_paged_cache.py)
- [tests/test_vision_feature_cache.py](tests/test_vision_feature_cache.py)

</details>



## Purpose and Scope

This page details oMLX's native integration layer, which bridges local model serving with external developer command-line interface tools and coding agents, including **OpenCode**, **OpenClaw**, **Codex**, **Copilot CLI**, **Claude Code**, **Hermes Agent**, **dsh**, and **Pi**. It covers setup patterns utilizing environment variables and configuration files, lifecycle management, and protocol adaptation.

Sources: `[omlx/integrations/base.py:1-23]`, `[tests/test_integrations.py:12-46]`

---

## Integration Architecture and Registry

The integration subsystem is anchored by the `Integration` base class and the `IntegrationContext` data structure defined in `omlx/integrations/base.py` `[omlx/integrations/base.py:26-98]`. The global integration registry exposes helper functions like `list_integrations()` and `get_integration()` to inspect and retrieve configured tool integrations `[tests/test_integrations.py:12-17]`.

Each integration declares a `type` attribute—either `env_var` or `config_file`—determining whether state is propagated via process environment variables or persistent configuration files `[omlx/integrations/base.py:68-76]`.

Title: Integration Class Hierarchy and Code Entities
```mermaid
classDiagram
    class "Integration" {
        +str name
        +str display_name
        +str type
        +str install_check
        +bool requires_model_selection
        +is_installed() bool
        +get_command() str
        +configure() void
        +launch() void
        #_scrubbed_env() dict
        +select_model() str
    }
    class "CodexIntegration" {
        +configure()
        +launch()
    }
    class "OpenCodeIntegration" {
        +configure()
        +launch()
    }
    class "OpenClawIntegration" {
        +configure()
        +launch()
    }
    class "PiIntegration" {
        +configure()
        +launch()
    }
    class "ClaudeCodeIntegration" {
        +launch()
    }
    class "HermesIntegration" {
        +configure()
        +launch()
    }

    "Integration" <|-- "CodexIntegration"
    "Integration" <|-- "OpenCodeIntegration"
    "Integration" <|-- "OpenClawIntegration"
    "Integration" <|-- "PiIntegration"
    "Integration" <|-- "ClaudeCodeIntegration"
    "Integration" <|-- "HermesIntegration"
```

Sources: `[omlx/integrations/base.py:67-98]`, `[tests/test_integrations.py:59-90]`

---

## Setup Patterns: Environment Variables vs. Configuration Files

oMLX integrations use two distinct patterns to configure external CLI tools:

1. **Environment Variable Injection (`env_var`)**: Tools such as Codex and Claude Code accept base URLs, authentication tokens, and model overrides via runtime environment variables. oMLX constructs a scrubbed environment (`_scrubbed_env()`) removing conflicting Python path variables (`PYTHONHOME`, `PYTHONPATH`) and injects variables like `ANTHROPIC_BASE_URL` or `OMLX_API_KEY` before executing the binary via `os.execvpe` `[omlx/integrations/base.py:103-114]`, `[omlx/integrations/claude.py:95-106]`, `[omlx/integrations/codex.py:145-153]`.
2. **Configuration File Persistence (`config_file`)**: Tools such as Pi, OpenCode, and OpenClaw read JSON, TOML, or YAML files on disk. oMLX safely reads existing configurations, applies differential updates with automatic backup rotation, and writes updated settings to paths under `~/.config/` or tool-specific directories `[omlx/integrations/base.py:180-188]`, `[omlx/integrations/codex.py:19-33]`, `[omlx/integrations/pi.py:47-88]`.

Sources: `[omlx/integrations/base.py:103-114]`, `[omlx/integrations/claude.py:95-106]`, `[omlx/integrations/codex.py:19-33]`, `[omlx/integrations/pi.py:47-88]`

---

## Detailed Tool Integrations

### 1. Codex Integration
Managed by `CodexIntegration` (`omlx/integrations/codex.py`), Codex interacts with oMLX via process-scoped configuration flags (`-c`) and environment variables `[omlx/integrations/codex.py:97-153]`.
* **Reasoning Detection**: Automatically detects reasoning models using regular expressions (`r"\b(thinking|o1|o3|r1)\b"`) to assign `model_reasoning_effort = "high"` `[omlx/integrations/codex.py:47-54]`.
* **Configuration Arguments**: `codex_config_args()` maps `omlx` as a process-scoped model provider with its base URL pointing to `ctx.openai_base_url` `[omlx/integrations/codex.py:97-116]`.

Sources: `[omlx/integrations/codex.py:19-153]`, `[tests/test_integrations.py:113-196]`

### 2. Claude Code Integration
Managed by `ClaudeCodeIntegration` (`omlx/integrations/claude.py`), Claude Code is integrated by pointing Anthropic environment variables to the local oMLX instance `[omlx/integrations/claude.py:59-169]`.
* **Base URL & Auth**: Sets `ANTHROPIC_BASE_URL` to `ctx.base_url` and `ANTHROPIC_AUTH_TOKEN` to `ctx.auth_token` `[omlx/integrations/claude.py:96-99]`.
* **Tier and Context Scaling**: Maps opus, sonnet, and haiku tiers, and configures `CLAUDE_CODE_MAX_CONTEXT_TOKENS` and `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to match the model's context limit `[omlx/integrations/claude.py:133-161]`.

Sources: `[omlx/integrations/claude.py:59-169]`, `[tests/test_integrations.py:100-111]`

### 3. Pi Integration
Managed by `PiIntegration` (`omlx/integrations/pi.py`), Pi configures its agent environment via JSON files located at `~/.pi/agent/models.json` and `~/.pi/agent/settings.json` `[omlx/integrations/pi.py:21-88]`.
* **Provider Definition**: Inserts an `omlx` provider entry with `api: "openai-completions"`, `baseUrl`, and `apiKey` `[omlx/integrations/pi.py:48-55]`.
* **Model Entry**: Registers active models with context windows, modalities, and reasoning parameters `[omlx/integrations/pi.py:56-79]`.

Sources: `[omlx/integrations/pi.py:21-99]`, `[tests/test_integrations.py:44]`

### 4. Additional Supported Tools
* **OpenCode**: Configures JSON files under `~/.config/opencode/` with modal input parameters and context window limits `[tests/test_integrations.py:43,84]`.
* **OpenClaw**: Manages gateway daemon settings and execution approval profiles (`exec-approvals.json`) `[tests/test_integrations.py:42,85]`.
* **Copilot CLI**: Overrides wire API protocols using environment variables (`COPILOT_PROVIDER_WIRE_API`) for OpenAI Responses compatibility `[tests/test_integrations.py:33,83]`.
* **Hermes Agent**: Writes YAML configurations at `~/.hermes/config.yaml` and enforces minimum context thresholds `[tests/test_integrations.py:41,86]`.
* **dsh**: Registers whole model catalogs and credentials references without requiring interactive model picks `[tests/test_integrations.py:34-40]`.

Sources: `[tests/test_integrations.py:33-46]`

---

## Data Flow: CLI Requests to Code Entities

The following diagram maps external CLI invocations and requests to the underlying oMLX API routes and engine subsystems.

Title: Natural Language Space to Inference Engine Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "CodexUser"["Codex CLI Request"]
        "ClaudeUser"["Claude Code Request"]
        "PiUser"["Pi Agent Request"]
    end

    subgraph "APIEndpoints"
        "RespAPI"["/v1/responses (omlx/api/responses.py)"]
        "AnthropicAPI"["/v1/messages (omlx/api/anthropic.py)"]
        "OpenAIAPI"["/v1/chat/completions (omlx/api/openai.py)"]
    end

    subgraph "CodeEntitySpace"
        "EnginePool"["EnginePool.get_engine() (omlx/engine/pool.py)"]
        "Scheduler"["Scheduler.add_request() (omlx/engine/scheduler.py)"]
        "BatchedEngine"["BatchedEngine.generate() (omlx/engine/batched.py)"]
    end

    "CodexUser" --> "RespAPI"
    "ClaudeUser" --> "AnthropicAPI"
    "PiUser" --> "OpenAIAPI"
    "RespAPI" --> "EnginePool"
    "AnthropicAPI" --> "EnginePool"
    "OpenAIAPI" --> "EnginePool"
    "EnginePool" --> "Scheduler"
    "Scheduler" --> "BatchedEngine"
```

Sources: `[omlx/integrations/base.py:51-57]`, `[omlx/integrations/claude.py:96]`, `[omlx/integrations/codex.py:102]`

---

## Launch and Configuration Lifecycle

When a user executes `omlx launch <tool>`, oMLX resolves the Integration implementation, executes configuration routines, sanitizes environment variables, and hands over process execution.

Title: CLI Launch Sequence and System Integration
```mermaid
sequenceDiagram
    participant User as User
    participant CLI as omlx cli.py
    participant BaseIntegration as Integration (omlx/integrations/base.py)
    participant ToolIntegration as Tool Integration (Codex/Pi/Claude)
    participant Binary as External Binary (os.execvpe)

    User->>CLI: omlx launch <tool> --model <id>
    CLI->>ToolIntegration: launch(ctx)
    ToolIntegration->>BaseIntegration: configure(ctx)
    Note over BaseIntegration,ToolIntegration: Write JSON/TOML/YAML configs or set env vars
    ToolIntegration->>BaseIntegration: _scrubbed_env()
    Note over BaseIntegration: Strip PYTHONHOME and PYTHONPATH
    ToolIntegration->>Binary: os.execvpe(binary, args, env)
```

Sources: `[omlx/integrations/base.py:87-114]`, `[omlx/integrations/codex.py:142-153]`, `[omlx/integrations/pi.py:89-98]`

---

# Page: Model Quantization (oQ)

# Model Quantization (oQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)

</details>



Model Quantization (oQ) is oMLX's universal mixed-precision quantization system designed specifically for Apple Silicon [omlx/oq.py:2-8](). Unlike standard fixed-bit quantization, oQ uses a data-driven approach to measure layer sensitivity and allocate precision where it matters most for model performance, producing standard MLX safetensors models that do not require custom loaders [docs/oQ_Quantization.md:1-5]().

This page provides a high-level overview of the quantization system. For deep technical details, refer to the child pages:
- [oQ Quantization Pipeline](#11.1)
- [OQManager and Quantization Orchestration](#11.2)
- [Model Discovery and Loading](#11.3)

---

## 11.1. oQ Quantization Pipeline

The quantization pipeline handles the transformation of full-precision weights (`bfloat16`/`float16`) into compact, mixed-precision MLX representations [omlx/oq.py:2-10](). It supports quantization levels ranging from `oQ2` to `oQ8`, leveraging the `universal_quant_predicate` decision engine to protect critical layers (such as attention projections, MoE shared experts, and output heads) while compressing bulk weights [omlx/oq.py:59-66](), [docs/oQ_Quantization.md:58-67]().

The pipeline supports both memory-efficient streaming execution via memory mapping (`mmap`) and enhanced post-training quantization paths that incorporate importance matrices (`imatrix`) for error minimization [omlx/oq.py:2208-2230](), [docs/oQ_Quantization.md:35-49]().

For complete details on levels, sensitivity measurement, budget planning, and execution paths, see [oQ Quantization Pipeline](#11.1).

Sources: [omlx/oq.py:2-66](), [docs/oQ_Quantization.md:1-67]()

---

## 11.2. OQManager and Quantization Orchestration

Task management, background execution, and user-facing monitoring for quantization are handled by `OQManager` [omlx/admin/oq_manager.py:158-164](). It mirrors the design patterns of the download manager, using `asyncio.Semaphore(1)` to enforce sequential execution and prevent memory contention during heavy calibration workloads [omlx/admin/oq_manager.py:165-178]().

`OQManager` manages `QuantTask` instances through distinct lifecycle phases—tracking real-time progress, error states, and providing cooperative cancellation hooks [omlx/admin/oq_manager.py:37-92]().

For detailed documentation on asynchronous scheduling and telemetry, see [OQManager and Quantization Orchestration](#11.2).

Sources: [omlx/admin/oq_manager.py:37-178]()

---

## 11.3. Model Discovery and Loading

Before quantization or inference can occur, model directories must be scanned and parsed to identify model architectures and estimate memory footprints [omlx/model_discovery.py:5-16](). The discovery subsystem identifies model types (LLM, VLM, embedding, reranker, and audio models) and dispatches appropriate pre-load configuration patches [omlx/model_discovery.py:31-36](), [omlx/utils/model_loading.py:16-19]().

This subsystem ensures that custom architectures and special weight layouts are correctly understood before checkpoints are opened or quantized [omlx/utils/model_loading.py:43-57]().

For a full breakdown of directory scanning, architecture detection, and footprint estimation, see [Model Discovery and Loading](#11.3).

Sources: [omlx/model_discovery.py:5-36](), [omlx/utils/model_loading.py:16-57]()

---

## System Architecture

The following diagram illustrates how user requests from the admin dashboard flow through the orchestration layer into the core quantization logic and disk storage.

**Quantization System Architecture**
```mermaid
graph TD
    subgraph "AdminLayer["Admin Dashboard UI"]"
        UI["_models.html"] --> API["Admin API Routes"]
    end

    subgraph "OrchestrationLayer["Orchestration Layer"]"
        API --> OQM["OQManager"]
        OQM --> Task["QuantTask"]
    end

    subgraph "LogicLayer["Quantization Logic"]"
        Task --> SQU["quantize_oq_streaming"]
        SQU --> QP["universal_quant_predicate"]
        QP --> Plan["_build_quant_plan"]
    end

    subgraph "StorageLayer["File Storage"]"
        Task --> Src["Source Safetensors"]
        Task --> Dst["Quantized Safetensors"]
    end
```
Sources: [omlx/admin/oq_manager.py:157-177](), [omlx/oq.py:1072-1110](), [omlx/oq.py:2208-2230]()

---

## Code Entity Space Mapping

The following diagrams map high-level quantization concepts to their concrete code implementations in the codebase.

**Entity Mapping: Pipeline and Orchestration**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace1["Natural Language Concepts"]"
        L1["Quantization Level"]
        L2["Task Scheduling"]
        L3["Model Discovery"]
    end

    subgraph "CodeEntitySpace1["Code Entities"]"
        C1["OQ_LEVELS"]
        C2["OQManager"]
        C3["detect_model_type"]
    end

    L1 -.-> C1
    L2 -.-> C2
    L3 -.-> C3
```
Sources: [omlx/oq.py:66](), [omlx/admin/oq_manager.py:158](), [omlx/model_discovery.py:23]()

**Entity Mapping: Decision and Budget Planning**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace2["Natural Language Concepts"]"
        L4["Decision Logic"]
        L5["Budget Planning"]
        L6["Sensitivity Measurement"]
    end

    subgraph "CodeEntitySpace2["Code Entities"]"
        C4["universal_quant_predicate"]
        C5["_build_quant_plan"]
        C6["_measure_sensitivity"]
    end

    L4 -.-> C4
    L5 -.-> C5
    L6 -.-> C6
```
Sources: [omlx/oq.py:86](), [omlx/oq.py:36](), [omlx/oq.py:61]()

---

## Key Files

* `omlx/oq.py`: Core quantization logic, predicates, sensitivity measurement, and streaming paths [omlx/oq.py:2-10]().
* `omlx/admin/oq_manager.py`: Async task management, status tracking (`QuantStatus`), and progress reporting [omlx/admin/oq_manager.py:37-54]().
* `omlx/model_discovery.py`: Model directory scanning and model type classification [omlx/model_discovery.py:5-36]().
* `omlx/utils/model_loading.py`: Model loading helpers and pre-load transform patch dispatch [omlx/utils/model_loading.py:2-19]().
* `docs/oQ_Quantization.md`: Technical documentation and benchmarks for the oQ system [docs/oQ_Quantization.md:1-25]().
* `tests/test_oq.py`: Test suite for bit-allocation logic and hybrid architecture guards [tests/test_oq.py:89-110]().

Sources: [omlx/oq.py](), [omlx/admin/oq_manager.py](), [omlx/model_discovery.py](), [omlx/utils/model_loading.py](), [docs/oQ_Quantization.md](), [tests/test_oq.py]()

---

# Page: oQ Quantization Pipeline

# oQ Quantization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/patches/qwen35_oq_a8.py](omlx/patches/qwen35_oq_a8.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)
- [tests/test_qwen35_oq_a8.py](tests/test_qwen35_oq_a8.py)

</details>



The oQ (oMLX Universal Dynamic Quantization) pipeline is a data-driven mixed-precision quantization system optimized for Apple Silicon [omlx/oq.py:2-10](). Unlike fixed-rule quantization, oQ measures per-layer sensitivity to allocate bits where they impact model quality most, producing standard MLX-compatible models that work across the MLX ecosystem [docs/oQ_Quantization.md:3-6]().

Sources: [omlx/oq.py:2-10](), [docs/oQ_Quantization.md:3-6]()

## Quantization Levels (oQ2–oQ8)

oQ supports multiple quantization levels, each targeting a specific bits-per-weight (bpw) range [omlx/oq.py:6-10](). All levels utilize affine quantization with a default `group_size` of 64, except for specialized paths [omlx/oq.py:42-72]().

| Level | Base Bits | Target bpw | Description |
| :--- | :--- | :--- | :--- |
| **oQ2** | 2 | 2.8 – 3.0 | Extreme compression for large MoE models |
| **oQ2.5** | 2 | 3.1 – 3.3 | Code-preserving routed boosts |
| **oQ2.7** | 2 | 3.25 – 3.35 | Higher-budget routed boosts |
| **oQ3** | 3 | 3.5 – 3.7 | Balanced compression |
| **oQ3.5** | 3 | 3.8 – 4.0 | Quality balanced with routed expert down-projection boost |
| **oQ4** | 4 | 4.6 – 4.7 | Recommended default for dense and small models |
| **oQ5** | 5 | 5.5 – 5.7 | High quality preservation |
| **oQ6** | 6 | 6.5 – 6.7 | Near-lossless compression |
| **oQ8** | 8 | ~8.6 | Near-lossless uniform 8-bit |

Sources: [omlx/oq.py:6-10](), [docs/oQ_Quantization.md:17-30]()

## Universal Quantization Predicate

The `universal_quant_predicate` function is the core decision logic that determines the bit-width and mode for every tensor in the model [tests/test_oq.py:86](). It integrates heuristics from GGUF, Unsloth, and llama.cpp to protect critical components.

### Decision Logic Flow
1. **Non-Quantizable Tensors**: Returns `False` (maintaining float16/bfloat16) for vision encoders, audio tensors, SSM state parameters (`ssm_alpha`, `ssm_beta`, `a_log`), and Mamba projection states [tests/test_oq.py:124-205]().
2. **Mandatory High Precision**:
   - **MoE Routers**: Kept unquantized or at higher bit-widths due to sensitivity [tests/test_oq.py:124-131]().
   - **Shared-Expert Gates & Projections**: Handled via specific affine modes (e.g., 8-bit with group size 64) [tests/test_oq.py:132-157]().
3. **Layer Position Strategy**: If no explicit budget plan is active, base sensitivity rules boost or retain precision for critical layers [omlx/oq.py:10-10]().
4. **Budget Plan Overrides**: Applies pre-calculated boost maps to assign extra bits dynamically [omlx/oq.py:1145-1149]().

```mermaid
graph TD
    subgraph "Natural Language Rules"
        R1[""Protect MoE Routers""]
        R2[""Boost First/Last Layers""]
        R3[""Keep Vision in FP16""]
        R4[""Handle Hybrid Architecture""]
    end

    subgraph "Code Entity Space (omlx/oq.py)"
        P[""universal_quant_predicate()""]
        M[""_is_moe_router()""]
        V[""_is_vision_tensor()""]
        L[""_extract_layer_index()""]
        S[""_is_audio_tensor()""]
    end

    R1 --> M
    R2 --> L
    R3 --> V
    R4 --> P
    M --> P
    V --> P
    L --> P
    S --> P
    
    P -->|"Returns dict {bits, group_size, mode}"| Q[""mlx.nn.quantize()""]
```
Sources: [omlx/oq.py:10-10](), [tests/test_oq.py:86-226]()

## Sensitivity Measurement & Budget Planning

oQ differentiates itself by measuring actual quantization error using calibrated reference datasets [docs/oQ_Quantization.md:5-7]().

### Sensitivity Metric
Sensitivity is quantified by computing the Mean Squared Error (MSE) between float outputs and quantized outputs, normalized by the magnitude of the float output to prevent bias toward later layers [docs/oQ_Quantization.md:35-45]().

```
sensitivity = MSE(float_output, quantized_output) / mean(float_output²)
```

### Budget Planning
The quantization planner (`_build_quant_plan`) allocates bits within a specified byte budget:
- **Target BPW**: The global bits-per-weight target [docs/oQ_Quantization.md:31-34]().
- **Boost Map**: Highly sensitive layers receive increased bit-widths (e.g., base+2 or base+4) while maintaining the global average [docs/oQ_Quantization.md:58-68]().

Sources: [omlx/oq.py:851-930](), [docs/oQ_Quantization.md:35-68]()

## Streaming vs Enhanced Quantization Paths

### 1. Enhanced Path (oQe)
The enhanced path utilizes an importance matrix (`imatrix`) derived from sample calibration runs [docs/oQ_Quantization.md:35-48]().
- **Importance Weighting**: Groups are rounded using activation statistics so that high-signal channels retain higher precision [docs/oQ_Quantization.md:41-43]().
- **Weighted Least Squares Refit**: Scales and offsets are iteratively refitted using weighted least squares to minimize rounding error [docs/oQ_Quantization.md:43-45]().

### 2. Streaming Path (oQ)
Designed for massive checkpoints (70B+ parameters), the streaming path reads and writes tensors sequentially via memory-mapped `safetensors` files [docs/oQ_Quantization.md:50-57]().
- **Memory Efficiency**: Avoids full model instantiation in RAM by flushing output shards incrementally [docs/oQ_Quantization.md:95-101]().
- **Proxy Sensitivity**: If source model memory exceeds `_MAX_MODEL_RAM_FRACTION`, a temporary 4-bit proxy model is instantiated solely for sensitivity profiling [tests/test_oq.py:23-26]().

Sources: [omlx/oq.py:51-58](), [docs/oQ_Quantization.md:35-69]()

## Orchestration and UI

Task lifecycle management for quantization is handled by `OQManager` within the admin service backend [omlx/admin/oq_manager.py:158-163]().

```mermaid
sequenceDiagram
    participant UI as "Admin Dashboard UI"
    participant M as "OQManager"
    participant T as "QuantTask"
    participant OQ as "omlx.oq"

    UI->>M: "submit_task(model_path, oq_level)"
    M->>T: "Create(task_id, PENDING)"
    M->>M: "_quant_sem (Semaphore 1)"
    M->>T: "update_status(LOADING)"
    M->>OQ: "quantize_oq_streaming()"
    T->>T: "update_status(QUANTIZING)"
    OQ->>OQ: "universal_quant_predicate()"
    T->>T: "update_progress(0-100%)"
    M->>T: "update_status(SAVING)"
    M->>T: "update_status(COMPLETED)"
    UI->>M: "poll_status()"
```

### Task Management Features
- **Sequential Execution**: An `asyncio.Semaphore(1)` restricts execution to a single active quantization task to avoid memory exhaustion [omlx/admin/oq_manager.py:176]().
- **Cooperative Cancellation**: Tasks periodically check a cancellation registry (`_cancelled`) and raise `_QuantCancelled` to abort cleanly [omlx/admin/oq_manager.py:31-34]().
- **MTP & Extension Preservation**: Detects Multi-Token Prediction (MTP) heads or specialized embedding structures to preserve them during compression [omlx/admin/oq_manager.py:190-216]().

Sources: [omlx/admin/oq_manager.py:31-176](), [omlx/admin/oq_manager.py:190-216]()

---

# Page: OQManager and Quantization Orchestration

# OQManager and Quantization Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)

</details>



The `OQManager` is the central orchestration layer for the oQ mixed-precision quantization system within oMLX. It provides an asynchronous, non-blocking interface for scheduling, monitoring, and managing quantization tasks through the Admin Dashboard and the native macOS application.

## Overview and Purpose

Quantization is a resource-intensive process that can take significant time and memory. `OQManager` ensures that these operations do not interfere with the main server's responsiveness by:
1. **Asynchronous Execution**: Running quantization tasks in background tasks using `asyncio` [omlx/admin/oq_manager.py:172-173]().
2. **Resource Control**: Using a semaphore (`_quant_sem`) to enforce sequential execution, preventing multiple concurrent quantizations from exhausting system memory [omlx/admin/oq_manager.py:176]().
3. **Observability**: Providing real-time progress tracking and phase updates (e.g., "loading", "quantizing", "saving") to the frontend [omlx/admin/oq_manager.py:37-46]().

Sources:
- [omlx/admin/oq_manager.py:8-28]()
- [omlx/admin/oq_manager.py:157-177]()

## Task Lifecycle and State Management

Every quantization request is encapsulated in a `QuantTask` object [omlx/admin/oq_manager.py:58-91](). The manager tracks these tasks through a series of states defined by the `QuantStatus` enum.

### Quantization States
| Status | Description |
| :--- | :--- |
| `PENDING` | Task is queued and waiting for the execution semaphore [omlx/admin/oq_manager.py:40](). |
| `LOADING` | The source model is being loaded into memory [omlx/admin/oq_manager.py:41](). |
| `QUANTIZING` | The mixed-precision oQ algorithm is being applied to tensors [omlx/admin/oq_manager.py:42](). |
| `SAVING` | The quantized weights are being written to disk as safetensors [omlx/admin/oq_manager.py:43](). |
| `COMPLETED` | Task finished successfully [omlx/admin/oq_manager.py:44](). |
| `FAILED` | Task stopped due to an error (e.g., OOM or disk space) [omlx/admin/oq_manager.py:45](). |
| `CANCELLED` | Task was manually stopped by the user [omlx/admin/oq_manager.py:46](). |

### Task Flow Diagram
This diagram maps the natural language states to the `QuantStatus` code entities and shows the transition logic within `OQManager`.

```mermaid
graph TD
    subgraph "Code Entity Space: omlx/admin/oq_manager.py"
        START["OQManager.start_quantization()"] --> PENDING["QuantStatus.PENDING"]
        PENDING --> SEM["OQManager._quant_sem (asyncio.Semaphore)"]
        SEM --> LOADING["QuantStatus.LOADING"]
        LOADING --> QUANT["QuantStatus.QUANTIZING"]
        QUANT --> SAVING["QuantStatus.SAVING"]
        SAVING --> COMPLETED["QuantStatus.COMPLETED"]
        
        LOADING -.-> FAILED["QuantStatus.FAILED"]
        QUANT -.-> FAILED
        
        LOADING -.-> CANCELLED["QuantStatus.CANCELLED"]
        QUANT -.-> CANCELLED
    end

    subgraph "Natural Language Space"
        UserAction["User clicks 'Start' in QuantizationScreen.swift"] --> START
        Progress["Dashboard shows % via QuantTask.progress"] -.-> QUANT
        Abort["User clicks 'Cancel' via OQManager.cancel_task()"] -.-> CANCELLED
    end
```
Sources:
- [omlx/admin/oq_manager.py:37-54]()
- [omlx/admin/oq_manager.py:58-91]()
- [omlx/admin/oq_manager.py:176]()
- [apps/omlx-mac/Sources/AppView/Screens/QuantizationScreen.swift:74-75]()

## Orchestration Logic

The `OQManager` follows a pattern similar to the `HFDownloader`, utilizing a semaphore-guarded loop to process tasks sequentially.

### Key Functions
- `start_quantization()`: Initializes a `QuantTask`, generates a unique `task_id`, and schedules the background execution [omlx/admin/oq_manager.py:273-332]().
- `_run_quantization()`: The core worker. It acquires the `_quant_sem`, updates the status to `LOADING`, and calls the underlying quantization logic in `omlx.oq` [omlx/admin/oq_manager.py:356-435]().
- `cancel_task()`: Marks a `task_id` as cancelled. The quantization logic in `omlx.oq` checks this state cooperatively via a callback to stop execution immediately [omlx/admin/oq_manager.py:334-345]().

### Data Flow: API to Engine
The Admin API routes receive requests and hand them off to the manager. The macOS app mirrors this via `OQStartRequest` [apps/omlx-mac/Sources/Net/DTO/OQDTO.swift:63-75]().

```mermaid
sequenceDiagram
    participant UI as Admin UI / Swift QuantizationScreen
    participant API as admin/routes.py
    participant OQM as OQManager (oq_manager.py)
    participant OQ as omlx/oq.py (quantize_oq_streaming)

    UI->>API: POST /admin/api/oq/start
    API->>OQM: start_quantization(model_path, oq_level, ...)
    OQM-->>API: QuantTask
    API-->>UI: 200 OK (OQStartResponse)

    Note over OQM, OQ: Background Execution (_run_quantization)
    OQM->>OQM: Wait for _quant_sem
    OQM->>OQ: quantize_oq_streaming(..., progress_callback)
    loop Every Tensor Group
        OQ->>OQM: progress_callback(current, total, phase)
        OQM->>OQM: Update QuantTask.progress & phase
        UI->>API: GET /admin/api/oq/tasks
        API->>OQM: get_tasks()
        OQM-->>UI: List[OQTaskDTO]
    end
```
Sources:
- [omlx/admin/oq_manager.py:273-435]()
- [omlx/admin/oq_manager.py:334-345]()
- [omlx/oq.py:25-30]()
- [apps/omlx-mac/Sources/Net/DTO/OQDTO.swift:63-124]()

## Cooperative Cancellation

Quantization is not forcefully terminated to avoid leaving corrupted files or leaking memory. Instead, `OQManager` implements **cooperative cancellation** using the `_QuantCancelled` exception [omlx/admin/oq_manager.py:31-34]().

1. When a user cancels a task, the `task_id` is added to a `_cancelled` set [omlx/admin/oq_manager.py:341]().
2. The `progress_callback` passed to the quantization engine checks this set during every iteration [omlx/admin/oq_manager.py:369-373]().
3. If the ID is found, the callback raises a `_QuantCancelled` exception [omlx/admin/oq_manager.py:31-34]().
4. The `_run_quantization` wrapper catches this exception, cleans up the partial output directory, and sets the status to `CANCELLED` [omlx/admin/oq_manager.py:413-419]().

Sources:
- [omlx/admin/oq_manager.py:31-34]()
- [omlx/admin/oq_manager.py:334-345]()
- [omlx/admin/oq_manager.py:369-373]()
- [omlx/admin/oq_manager.py:413-419]()

## Model Scanning and Compatibility

The `OQManager` provides a `list_quantizable_models()` method used by the Admin UI to populate the "Quantizer" tab [omlx/admin/oq_manager.py:184-264]().

- **Scanning**: It iterates through `model_dirs` looking for directories containing a `config.json` and `.safetensors` files [omlx/admin/oq_manager.py:199-216]().
- **Validation**: It uses `validate_quantizable` from `omlx.oq` to ensure the model architecture is supported by the mixed-precision logic [omlx/admin/oq_manager.py:228]().
- **Memory Estimation**: It calculates estimated memory requirements for streaming vs. enhanced quantization paths using `estimate_memory` [omlx/admin/oq_manager.py:236-238]().
- **MTP Detection**: It identifies models with Multi-Token Prediction heads (e.g., Qwen 3.5 or DeepSeek-V3) to allow users to toggle preservation of these heads during quantization [omlx/admin/oq_manager.py:191-193](). This is verified by checking if the checkpoint actually contains MTP weights via `_checkpoint_has_mtp_weights` and `_has_mtp_heads` [omlx/admin/oq_manager.py:190-193]().

Sources:
- [omlx/admin/oq_manager.py:184-264]()
- [omlx/oq.py:82]()
- [tests/test_oq_manager.py:121-205]()
- [omlx/utils/model_loading.py:190-193]()

---

# Page: Model Discovery and Loading

# Model Discovery and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/models/base_model.py](omlx/models/base_model.py)
- [omlx/models/xlm_roberta.py](omlx/models/xlm_roberta.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_mbpp_extract_code.py](tests/test_mbpp_extract_code.py)
- [tests/test_mcp_config.py](tests/test_mcp_config.py)
- [tests/test_mcp_routes.py](tests/test_mcp_routes.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_models_base.py](tests/test_models_base.py)
- [tests/test_optimizations.py](tests/test_optimizations.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)

</details>



## Purpose and Scope
This document details the subsystem responsible for scanning model storage directories, detecting model categories and architectures (`llm`, `vlm`, `embedding`, `reranker`, `audio`, `decision`), estimating VRAM/RAM memory footprints prior to loading, and executing security preflights and pre-load patches (`omlx/utils/model_loading.py`, `omlx/model_discovery.py`).

---

## 1. Model Directory Scanning and Discovery Architecture

The model discovery subsystem traverses configured model directories on disk, parsing `config.json` descriptors and safetensors indices to populate active model manifests. This process distinguishes between primary serving models, spec-dec helper drafters (e.g., DFlash or MTP sidecars), and non-backbone sidecar files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFolder["Model Storage Directory"]
        ConfigJSON["Model Configuration File"]
    end

    subgraph "Code Entity Space"
        ScanFunc["discover_models(model_dirs) [omlx/model_discovery.py]"]
        DetectFunc["detect_model_type(model_path) [omlx/model_discovery.py]"]
        HelperCheck["is_helper_model_config(config) [omlx/model_discovery.py]"]
        OQList["OQManager.list_quantizable_models() [omlx/admin/oq_manager.py]"]
    end

    UserFolder --> ScanFunc
    ScanFunc --> ConfigJSON
    ConfigJSON --> DetectFunc
    DetectFunc --> HelperCheck
    HelperCheck -- "If not helper" --> OQList
    HelperCheck -- "If helper model" --> Skip["Exclude from standalone serving"]

    style ScanFunc fill:#fff,stroke:#000,stroke-width:2px
    style DetectFunc fill:#fff,stroke:#000,stroke-width:2px
    style HelperCheck fill:#fff,stroke:#000,stroke-width:2px
    style OQList fill:#fff,stroke:#000,stroke-width:2px
```

*Diagram 1: Model Directory Scanning and Discovery Flow mapping disk structures to `model_discovery.py` and `oq_manager.py` functions.*

Sources: `omlx/model_discovery.py:1-182](), [omlx/admin/oq_manager.py:158-206]()`

---

## 2. Model Type Detection Logic

The detection engine reads configuration files to map architectures to specific runtime engines. Special metadata sidecars (such as Clef joint heads or VLM omnimodal paths) are verified to assign correct typing.

| Model Type | Engine Type | Key Architectural Indicators / Markers |
| :--- | :--- | :--- |
| `llm` | `batched` | `LlamaForCausalLM`, `Q2ForCausalLM`, standard causal text architectures |
| `vlm` | `vlm` | `Qwen2VLForConditionalGeneration`, `LlavaForConditionalGeneration`, `VLM_MODEL_TYPES` |
| `embedding` | `embedding` | `BertModel`, `XLMRobertaModel`, `ModernBertModel` |
| `reranker` | `reranker` | `ForSequenceClassification`, `_is_causal_lm_reranker` |
| `audio_stt` / `audio_tts` | `audio_*` | Whisper, Qwen3-ASR, Kokoro model structures |
| `decision` | `decision` | Presence of `CLEF_HEAD_WEIGHTS` or `D3_DECISION_CONFIG` |

### Speculative Decoding Helpers (`is_helper_model_config`)
Checkpoints that act as speculative drafting assistants (e.g., `gemma4_assistant` or `qwen3_5_mtp`, or architectures utilizing `DFlashDraftModel`) are filtered out during standard model discovery so they are not served as primary chat models (`omlx/model_discovery.py`) [omlx/model_discovery.py:131-182]().

Sources: `omlx/model_discovery.py:31-140](), [tests/test_model_discovery.py:59-123]()`

---

## 3. Memory Footprint Estimation and Budgeting

Before instantiation, oMLX estimates memory requirements to prevent out-of-memory kernel panics on Apple Silicon unified memory architectures.

```mermaid
graph TD
    subgraph "Code Entity Space"
        EstModelSize["estimate_model_size(model_path) [omlx/model_discovery.py]"]
        EstTextSize["estimate_text_only_model_size(config) [omlx/model_discovery.py]"]
        BpwCalc["estimate_bpw_and_size(config, level) [omlx/oq.py]"]
        MemBudget["_calibration_memory_budget() [omlx/oq.py]"]
    end

    subgraph "System Constraints"
        SafeRAM["Available System RAM / VRAM Limit"]
        DiskFallback["Temporary Disk Quantization Staging"]
    end

    EstModelSize --> EstTextSize
    EstTextSize --> BpwCalc
    BpwCalc --> MemBudget
    MemBudget --> SafeRAM
    SafeRAM -- "Exceeds 75% limit" --> DiskFallback

    style EstModelSize fill:#fff,stroke:#000,stroke-width:2px
    style BpwCalc fill:#fff,stroke:#000,stroke-width:2px
    style MemBudget fill:#fff,stroke:#000,stroke-width:2px
```

*Diagram 2: Memory Footprint Estimation and Budgeting Pipeline.*

### Estimation Mechanism
- **Parameter Count Extraction:** Reads tensor shapes from safetensors weight headers (`model.safetensors.index.json` or individual shard headers) [tests/test_model_discovery.py:36-57]().
- **Bits Per Weight (BPW):** Factors in active quantization levels (e.g., `oQ2` through `oQ8`) and group-size overhead (`_OQ_DEFAULT_GROUP_SIZE = 64`) [omlx/oq.py:66-70]().
- **Unified Memory Safeguards:** If estimated requirements exceed approximately 75% of available system memory, calibration and conversion workflows trigger disk-backed streaming staging instead of fully resident memory allocation (`_MAX_MODEL_RAM_FRACTION`) [docs/oQ_Quantization.md:95-102]().

Sources: `omlx/model_discovery.py:25-33](), [omlx/oq.py:81-95](), [docs/oQ_Quantization.md:95-101]()`

---

## 4. Pre-Load Safety and Patch Dispatch

To protect against untrusted remote execution and to inject architectural compatibility patches for cutting-edge models, oMLX runs preflight security validations and patch hooks prior to weight materialization (`omlx/utils/model_loading.py`).

### Key Functions and Security Gates

```python
# Conceptual flow inside omlx/utils/model_loading.py
def lm_load_compat(path_or_repo: str, *, trust_remote_code: bool = False, **kwargs):
    preflight_text_remote_code(path_or_repo, tokenizer_config=..., trust_remote_code=trust_remote_code)
    # ... dispatches to mlx_lm.load after validation
```

1. **`ensure_model_code_trusted()`**: Evaluates whether a custom architecture specified via `model_file` is permitted. If `trust_remote_code` is `False`, it immediately raises a `ValueError` before opening or parsing any safetensors weights [omlx/utils/model_loading.py:43-58]().
2. **`preflight_text_remote_code()`**: Downloads minimal metadata files (`*.json`, `tokenizer.model`, `*.jinja`) without downloading massive weight blobs. Inspects `auto_map` fields and performs an upfront dry-run load of the custom tokenizer to guarantee that untrusted code gates are enforced before memory allocation [omlx/utils/model_loading.py:60-111]().
3. **Patch Injection (`maybe_apply_pre_load_patches`)**: Dynamically injects model-family-specific patches (such as `apply_qwen35_yarn_patch`, `apply_arrays_cache_metadata_patch`, or `normalize_raon1_mini_model_file`) into the loading pipeline before attention mechanisms and KV cache managers bind to the model graph [omlx/utils/model_loading.py:15-19]().

Sources: `omlx/utils/model_loading.py:43-125](), [tests/test_model_loading.py:38-118]()`

---

# Page: Advanced Inference Optimizations

# Advanced Inference Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/type_registry.py](omlx/cache/type_registry.py)
- [omlx/patches/specprefill.py](omlx/patches/specprefill.py)
- [omlx/patches/turboquant_attention.py](omlx/patches/turboquant_attention.py)
- [omlx/specprefill/draft.py](omlx/specprefill/draft.py)
- [omlx/specprefill/target.py](omlx/specprefill/target.py)
- [omlx/turboquant_kv.py](omlx/turboquant_kv.py)
- [tests/test_prefix_cache_dedup_backfill.py](tests/test_prefix_cache_dedup_backfill.py)
- [tests/test_prefix_cache_rotating_tip_strip.py](tests/test_prefix_cache_rotating_tip_strip.py)
- [tests/test_specprefill.py](tests/test_specprefill.py)
- [tests/test_specprefill_draft.py](tests/test_specprefill_draft.py)
- [tests/test_specprefill_target.py](tests/test_specprefill_target.py)
- [tests/test_turboquant.py](tests/test_turboquant.py)

</details>



The `oMLX` inference server implements advanced optimization techniques specifically engineered for Apple Silicon architecture. These optimizations target major performance bottlenecks: KV cache memory growth, redundant compute in sparse attention layers, high Time-To-First-Token (TTFT) on long contexts, sequential generation limits, and mixture-of-experts (MoE) bandwidth/compute constraints.

### Optimization Overview

| Optimization | Target Area | Primary Benefit | Child Page Reference |
| :--- | :--- | :--- | :--- |
| **TurboQuant KV Cache** | Memory & Quantization | 60–75% KV cache memory reduction via codebook quantization | See [TurboQuant KV Cache](#12.1) |
| **IndexCache & SpecPrefill** | Attention & Prefill | 20–40% throughput increase and reduced TTFT for long prompts | See [IndexCache and SpecPrefill](#12.2) |
| **DFlash Speculative Decoding** | Generation Speed | Block-diffusion speculative decoding engine | See [DFlash Speculative Decoding](#12.3) |
| **Multi-Token Prediction (MTP)** | Token Throughput | Native and VLM MTP head execution with fused kernels | See [MTP (Multi-Token Prediction)](#12.4) |
| **MoE Expert Offload & ANE Prefill** | Offload & Acceleration | Disk/CPU expert weight offloading and Apple Neural Engine prefill | See [MoE Expert Offload and ANE Prefill](#12.5) |

---

### 12.1 TurboQuant KV Cache

TurboQuant provides codebook-based vector quantization of KV cache entries in 3-bit and 4-bit modes using a specialized MSE codec with rotation [tests/test_turboquant.py:44-54](), [omlx/turboquant_kv.py:2-8](). It integrates into oMLX's continuous-batching scheduler via `BatchTurboQuantKVCache` [omlx/turboquant_kv.py:4-8]() and accelerates serving with fused SDPA kernels [omlx/patches/turboquant_attention.py:2-18]().

For details, see [TurboQuant KV Cache](#12.1).

Sources: [tests/test_turboquant.py:44-54](), [omlx/turboquant_kv.py:2-8](), [omlx/patches/turboquant_attention.py:2-18]()

---

### 12.2 IndexCache and SpecPrefill

To eliminate redundant work in sparse attention architectures, `IndexCache` skips redundant indexer computation in DeepSeek Sparse Attention (DSA) layers [omlx/patches/index_cache.py:2-11](). `SpecPrefill` provides attention-based sparse prefill using a draft model to score and select token chunks before target prefilling [omlx/patches/specprefill.py:2-22]().

For details, see [IndexCache and SpecPrefill](#12.2).

Sources: [omlx/patches/index_cache.py:2-11](), [omlx/patches/specprefill.py:2-22]()

---

### 12.3 DFlash Speculative Decoding

DFlash implements a block-diffusion speculative decoding engine that combines draft/verify loops, cache rollbacks, context-length fallback routing, and per-model configuration to accelerate token generation without sacrificing output quality.

For details, see [DFlash Speculative Decoding](#12.3).

Sources: [omlx/turboquant_kv.py:163-172]()

---

### 12.4 MTP (Multi-Token Prediction)

Multi-Token Prediction supports Native and Lightning MTP for Qwen3.5 and DeepSeek-V4 models, as well as VLM MTP for vision models [omlx/patches/turboquant_attention.py:28-42](). It coordinates the draft+verify cycle, batch generator patches, and prompt priming to drive token generation speedups.

For details, see [MTP (Multi-Token Prediction)](#12.4).

Sources: [omlx/patches/turboquant_attention.py:28-42]()

---

### 12.5 MoE Expert Offload and ANE Prefill

For memory-constrained environments, oMLX supports MoE expert weight offloading to disk or CPU, gate-up fusion, and Apple Neural Engine (ANE) prefill acceleration backed by a dedicated tuning subsystem.

For details, see [MoE Expert Offload and ANE Prefill](#12.5).

Sources: [omlx/turboquant_kv.py:2-8]()

---

### System Architecture Integration

The following diagram bridges natural language feature descriptions to concrete code entities within the oMLX codebase.

**Optimization to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        TQ["TurboQuant KV Cache"]
        IC["IndexCache (DSA)"]
        SP["SpecPrefill"]
        SD["DFlash Speculative Decoding"]
        MTP["Multi-Token Prediction"]
    end

    subgraph "Code Entity Space"
        TQ_CLASS["BatchTurboQuantKVCache"]
        TQ_KERNEL["_fused_mse_multirow_2pass1_kernel"]
        IC_PATCH["apply_index_cache"]
        SP_FUNC["select_chunks"]
        SP_ROPE["manual_rope"]
        DFLASH_ENGINE["DFlash Engine"]
        MTP_ATTN["scaled_dot_product_attention"]
    end

    TQ --> TQ_CLASS
    TQ_CLASS --> TQ_KERNEL
    IC --> IC_PATCH
    SP --> SP_FUNC
    SP_FUNC --> SP_ROPE
    SD --> DFLASH_ENGINE
    MTP --> MTP_ATTN
```
Sources: [omlx/turboquant_kv.py:163-172](), [omlx/patches/turboquant_attention.py:46-55](), [omlx/patches/index_cache.py:129-138](), [omlx/patches/specprefill.py:220-230](), [omlx/patches/specprefill.py:255-265]()

---

### Hardware Optimization Status

The engine detects hardware capabilities and model configurations to conditionally enable optimizations.

**Hardware and Feature Detection Flow**

```mermaid
graph LR
    subgraph "Hardware Detection"
        HW_DET["detect_hardware()"]
        SYSCTL["sysctl machdep.cpu.brand_string"]
    end

    subgraph "Optimization Status"
        MONITOR["MemoryMonitor"]
        VLM_WALK["_set_model_info_for_monitor"]
        TQ_AVAIL["turboquant_enabled()"]
    end
    
    HW_DET --> MONITOR
    MONITOR --> VLM_WALK
    VLM_WALK --> TQ_AVAIL
```
Sources: [tests/test_memory_monitor_vlm_config.py:110-120](), [omlx/turboquant_kv.py:42-43]()

---

# Page: TurboQuant KV Cache

# TurboQuant KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/patches/turboquant_attention.py](omlx/patches/turboquant_attention.py)
- [omlx/turboquant_kv.py](omlx/turboquant_kv.py)
- [tests/test_turboquant.py](tests/test_turboquant.py)

</details>



## Purpose and Scope
This page details the **TurboQuant KV Cache** implementation in oMLX, a high-performance vector quantization system designed to compress Key-Value (KV) cache entries for Apple Silicon. TurboQuant utilizes codebook-based vector quantization with random orthogonal rotations and Mean Squared Error (MSE) codecs to reduce memory footprints by 60–81% while maintaining inference quality, especially for long-context scenarios (8K+ tokens) [omlx/turboquant_kv.py:2-9]().

Sources: [omlx/turboquant_kv.py:2-9]()

---

## Architectural Overview

TurboQuant replaces standard FP16 KV caches with compact quantized representations. The underlying codecs and Metal kernels are re-exported from `mlx_vlm.turboquant`, while oMLX provides `BatchTurboQuantKVCache` to support continuous batching and integrates optimized attention routing via monkey-patches [omlx/turboquant_kv.py:4-8](), [omlx/patches/turboquant_attention.py:2-18]().

```mermaid
graph TD
    subgraph "Inference_Request"
        Q["Queries (L=1 Decode, L>1 Prefill)"]
        K["Keys"]
        V["Values"]
    end

    subgraph "TurboQuant_Logic [omlx/patches/turboquant_attention.py]"
        Patch["patched_sdpa()"]
        IsDecode{"Is L == 1?"}
        IsMultiRow{"Is 1 < L <= 15?"}
    end

    subgraph "Execution_Paths"
        DecodePath["decode_attention() [Fused Metal Kernel]"]
        MultiRowPath["_fused_mse_multirow_2pass1_kernel()"]
        PrefillPath["prefill_attention() / dequantize()"]
    end

    Q --> Patch
    K --> Patch
    V --> Patch
    Patch --> IsDecode
    IsDecode -- "Yes" --> DecodePath
    IsDecode -- "No" --> IsMultiRow
    IsMultiRow -- "Yes (MTP/Verify)" --> MultiRowPath
    IsMultiRow -- "No (Prefill)" --> PrefillPath
    
    DecodePath --> Output["Attention Output"]
    MultiRowPath --> Output
    PrefillPath --> Output
```
Sources: [omlx/patches/turboquant_attention.py:2-18](), [omlx/patches/turboquant_attention.py:50-55]()

---

## Implementation Details

### 1. MSE Codec with Rotation
To minimize quantization distortion, TurboQuant applies a random orthogonal rotation matrix to high-dimensional KV vectors before scalar quantization:
* **Deterministic Rebuild:** TQ codecs (rotation matrices and codebooks) depend entirely on `(head_dim, bits, seed)` without data dependencies. `_rebuild_codecs()` reconstructs them without original FP16 tensors, enabling SSD cache recovery [omlx/turboquant_kv.py:110-130]().
* **Fractional Bit-Widths:** Supports fractional modes (e.g., 3.5 bits) by mixing integer bit-widths across keys and values [omlx/turboquant_kv.py:120-129]().
* **Head Dimension Inference:** `_infer_head_dim()` extracts the original head dimension from packed tensor shapes via `packed_width * 32 // bits` [omlx/turboquant_kv.py:92-108]().

Sources: [omlx/turboquant_kv.py:92-130]()

### 2. Memory Reduction and Bit-Packing
TurboQuant supports configurable bit-widths stored in contiguous bit-packed formats:

| Mode | Bits per Element | Memory Reduction vs FP16 |
| :--- | :--- | :--- |
| 4-bit | 4 | ~75% [tests/test_turboquant.py:116-123]() |
| 3-bit | 3 | ~81% [tests/test_turboquant.py:44-54]() |
| 3.5-bit | 3.5 (avg) | ~78% [tests/test_turboquant.py:73-88]() |

Sources: [omlx/turboquant_kv.py:83-90](), [tests/test_turboquant.py:44-123]()

### 3. Continuous Batching Support
`BatchTurboQuantKVCache` subclasses `TurboQuantKVCache` to integrate with oMLX's continuous batching scheduler [omlx/turboquant_kv.py:4-8]():
* **Merge & Extract:** Combines multiple single caches into a batched representation or extracts individual request caches [tests/test_turboquant.py:136-157]().
* **Batch Filtering:** `_filter_state()` slices quantized states along batch dimension 0 during request termination [omlx/turboquant_kv.py:163-194]().
* **Safety Guards:** `BatchTurboQuantKVCache.merge()` validates uniform bit-depths and seeds to prevent incompatible tensor concatenations [tests/test_turboquant.py:158-180]().

Sources: [omlx/turboquant_kv.py:163-202](), [tests/test_turboquant.py:125-194]()

---

## Fused Multi-Row Attention

For multi-token prediction (MTP) verification where query length `L` is small (`1 < L <= 15`), oMLX uses `_fused_mse_multirow_2pass1_kernel()` [omlx/patches/turboquant_attention.py:33-47](). This kernel unpacks KV codebook entries once and reuses them across multiple query rows (`QRows <= 4`), maintaining per-row online softmax statistics [omlx/patches/turboquant_attention.py:50-125]().

Sources: [omlx/patches/turboquant_attention.py:33-125]()

---

## Code Entity Space Mapping

### Class Hierarchy and State Management
```mermaid
graph LR
    subgraph "omlx/turboquant_kv.py"
        BatchCache["BatchTurboQuantKVCache"]
        Rebuild["_rebuild_codecs()"]
        BatchOps["_concat_state_batch() / _filter_state()"]
    end

    subgraph "mlx_vlm.turboquant (External)"
        BaseCache["TurboQuantKVCache"]
        Codec["_TurboQuantMSECodec / _TurboQuantProdCodec"]
        State["TurboQuantMSEState / TurboQuantProdState"]
    end

    subgraph "omlx/patches/turboquant_attention.py"
        PatchFunc["apply_turboquant_attention_patch()"]
        Logic["patched_sdpa()"]
        FusedKernel["_fused_mse_multirow_2pass1_kernel()"]
    end

    BatchCache -- "Inherits" --> BaseCache
    PatchFunc -- "Routes to" --> Logic
    Logic -- "L=1" --> BaseCache
    Logic -- "1<L<=15" --> FusedKernel
    BaseCache -- "Uses" --> State
    Rebuild -- "Configures" --> Codec
```
Sources: [omlx/turboquant_kv.py:4-8](), [omlx/turboquant_kv.py:110-202](), [omlx/patches/turboquant_attention.py:2-18]()

### Batch Operation Flow
```mermaid
graph TD
    subgraph "Scheduler_Context"
        C1["TurboQuantKVCache (Req 1)"]
        C2["TurboQuantKVCache (Req 2)"]
    end

    subgraph "Batch_Formation [omlx/turboquant_kv.py]"
        Merge["BatchTurboQuantKVCache.merge([C1, C2])"]
        Concat["_concat_state_batch()"]
    end

    subgraph "Runtime_Execution"
        Update["BatchTurboQuantKVCache.update_and_fetch()"]
        SDPA["patched_sdpa()"]
    end

    C1 --> Merge
    C2 --> Merge
    Merge --> Concat
    Concat --> Update
    Update --> SDPA
```
Sources: [omlx/turboquant_kv.py:163-202](), [tests/test_turboquant.py:136-157](), [omlx/patches/turboquant_attention.py:2-18]()

---

## Key Functions and Classes

### `BatchTurboQuantKVCache`
Defined in `omlx/turboquant_kv.py`, this class provides batch-level methods (`merge`, `extract`, `update_and_fetch`) for managing quantized states along batch dimension 0 [omlx/turboquant_kv.py:6-8]().

### `_fused_mse_multirow_2pass1_kernel()`
Located in `omlx/patches/turboquant_attention.py`, this function generates optimized Metal kernels for multi-row verify attention operations, reducing ALU overhead [omlx/patches/turboquant_attention.py:50-85]().

### `_rebuild_codecs()`
A utility function in `omlx/turboquant_kv.py` that deterministically reconstructs rotation matrices and codebooks from `(head_dim, bits, seed)` to support SSD cache reloading [omlx/turboquant_kv.py:110-130]().

### `_filter_state()` and `_concat_state_batch()`
Helper functions in `omlx/turboquant_kv.py` that perform index-selection and concatenation for quantized state types (`TurboQuantMSEState`, `TurboQuantProdState`, etc.) [omlx/turboquant_kv.py:163-202]().

Sources: [omlx/turboquant_kv.py:6-202](), [omlx/patches/turboquant_attention.py:50-85]()

---

# Page: IndexCache and SpecPrefill

# IndexCache and SpecPrefill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cache/type_registry.py](omlx/cache/type_registry.py)
- [omlx/patches/index_cache.py](omlx/patches/index_cache.py)
- [omlx/patches/laguna/__init__.py](omlx/patches/laguna/__init__.py)
- [omlx/patches/laguna/laguna_model.py](omlx/patches/laguna/laguna_model.py)
- [omlx/patches/laguna/tool_parser.py](omlx/patches/laguna/tool_parser.py)
- [omlx/patches/specprefill.py](omlx/patches/specprefill.py)
- [omlx/specprefill/draft.py](omlx/specprefill/draft.py)
- [omlx/specprefill/target.py](omlx/specprefill/target.py)
- [tests/integration/test_laguna_real_model.py](tests/integration/test_laguna_real_model.py)
- [tests/test_index_cache.py](tests/test_index_cache.py)
- [tests/test_laguna_patch.py](tests/test_laguna_patch.py)
- [tests/test_prefix_cache_dedup_backfill.py](tests/test_prefix_cache_dedup_backfill.py)
- [tests/test_prefix_cache_rotating_tip_strip.py](tests/test_prefix_cache_rotating_tip_strip.py)
- [tests/test_specprefill.py](tests/test_specprefill.py)
- [tests/test_specprefill_draft.py](tests/test_specprefill_draft.py)
- [tests/test_specprefill_target.py](tests/test_specprefill_target.py)

</details>



This page details oMLX's advanced inference optimizations: **IndexCache** for skipping redundant indexer computations in DeepSeek Sparse Attention (DSA) layers, and **SpecPrefill** for attention-based sparse prefill using a draft model to reduce Time To First Token (TTFT).

Sources: [omlx/patches/index_cache.py:1-16](), [omlx/patches/specprefill.py:2-9]()

---

## IndexCache

IndexCache is a performance optimization for models utilizing DeepSeek Sparse Attention (DSA), such as DeepSeek V3. It is based on the observation that adjacent layers in these models share 70–100% of selected tokens in their attention mechanisms [omlx/patches/index_cache.py:4-9]().

### Implementation Logic

The optimization works by designating layers as either **Full** or **Shared** based on a frequency parameter `index_cache_freq` [omlx/patches/index_cache.py:54-64]().
- **Full Layers**: Compute the indexer normally (Q*K attention + argpartition) and store the resulting `topk_indices` in the model's `_index_cache_state` [omlx/patches/index_cache.py:139-143]().
- **Shared Layers**: Skip the expensive Q*K attention and argpartition. Instead, they reuse the `topk_indices` from the most recent Full layer [omlx/patches/index_cache.py:144-148]().

To maintain correctness, Shared layers still execute the K-projection path of the Indexer via `_update_indexer_cache_only` to keep the Indexer KV cache updated for future Full layers [omlx/patches/index_cache.py:67-86]().

### Data Flow: IndexCache Patching

The following diagram illustrates how the `DeepseekV32Attention` forward pass is intercepted to implement index reuse.

**IndexCache Logic Flow**
```mermaid
graph TD
    subgraph "omlx/patches/index_cache.py"
        A["patched_call(x, mask, cache)"] --> B{"self._ic_is_full?"}
        B -- "True (Full)" --> C["self.indexer(x, qr, mask, cache[1])"]
        C --> D["Store topk_indices in _index_cache_state"]
        B -- "False (Shared)" --> E["_update_indexer_cache_only(...)"]
        E --> F["Retrieve topk_indices from _index_cache_state"]
        D --> G["Scaled Dot Product Attention with topk_indices"]
        F --> G
        G --> H["self.unembed_out(output)"]
    end
```
Sources: [omlx/patches/index_cache.py:101-205]()

### Key Functions
| Function | Description |
| :--- | :--- |
| `apply_index_cache` | Monkey-patches the model's attention layers and initializes the `_index_cache_state` dictionary [omlx/patches/index_cache.py:208-243](). |
| `_build_layer_pattern` | Generates a boolean list where `True` indicates a Full layer and `False` a Shared layer [omlx/patches/index_cache.py:54-64](). |
| `_update_indexer_cache_only` | Runs only the K projection and RoPE for the indexer to maintain cache state without computing scores [omlx/patches/index_cache.py:67-86](). |
| `_make_patched_attention_call` | Creates the closure that replaces the standard `DeepseekV32Attention.__call__` [omlx/patches/index_cache.py:88-100](). |

Sources: [omlx/patches/index_cache.py:54-243]()

---

## SpecPrefill

SpecPrefill (Speculative Prefill) reduces the Time To First Token (TTFT) for long prompts. It uses a small draft model to identify the most "important" tokens in a prompt, allowing the larger target model to perform a sparse prefill on only those tokens [omlx/patches/specprefill.py:2-9]().

### Pipeline Stages

1.  **Token Scoring**: The draft model processes the full prompt. An `_AttentionCapture` wrapper records query vectors during this pass [omlx/patches/specprefill.py:41-62]().
2.  **Chunk Selection**: Importance scores are aggregated across layers. The `select_chunks` function performs top-K% selection while ensuring a mandatory tail window is preserved [omlx/patches/specprefill.py:382-416]().
3.  **Sparse Prefill**: The target model prefills only the selected tokens. Because tokens are now non-contiguous, oMLX uses a manual RoPE implementation (`manual_rope`) to apply the correct positional encodings based on original prompt positions [omlx/patches/specprefill.py:328-360]().
4.  **Offset Adjustment**: After sparse prefill, the KV cache contains $N$ tokens, but the next token generated is at position $M$ (the full prompt length). The `_OffsetAdjustedRoPE` wrapper adds the $(M - N)$ difference to future RoPE operations during decoding [omlx/patches/specprefill.py:440-475]().

### Architectural Integration

**SpecPrefill Execution Pipeline**
```mermaid
sequenceDiagram
    participant D as "Draft Model (omlx/patches/specprefill.py)"
    participant S as "Scorer (select_chunks)"
    participant T as "Target Model (sparse_prefill)"
    
    D->>D: "score_tokens() with _AttentionCapture"
    D->>S: "Provide captured queries"
    S->>S: "Calculate token importance scores"
    S->>S: "select_chunks(keep_pct)"
    S->>T: "Indices of important tokens"
    T->>T: "manual_rope() at original positions"
    T->>T: "_OffsetAdjustedRoPE for decoding"
```
Sources: [omlx/patches/specprefill.py:10-22](), [omlx/patches/specprefill.py:328-475]()

### Target Model Prefill and Cache Reuse

The `run_specprefill_target_prefill` function manages the target model's lifecycle during SpecPrefill. It includes an optimization for static system/tool prefixes, allowing the target model to restore system KV states from the tiered prefix cache rather than recomputing them [omlx/specprefill/target.py:70-78]().

**Target Prefill Logic**
```mermaid
graph TD
    subgraph "omlx/specprefill/target.py"
        Start["run_specprefill_target_prefill"] --> Restore{"Restore Static Prefix?"}
        Restore -- "Yes" --> CacheHit["exact_prefix_cache.restore_exact_prefix"]
        Restore -- "No" --> FullSys["Standard System Prefill Loop"]
        CacheHit --> Sparse["sparse_prefill(selected_tokens)"]
        FullSys --> Store["exact_prefix_cache.store_exact_prefix"]
        Store --> Sparse
        Sparse --> Cleanup["cleanup_rope(target_model)"]
    end
```
Sources: [omlx/specprefill/target.py:117-185](), [omlx/specprefill/target.py:214-220]()

### Implementation Details

| Code Entity | Role |
| :--- | :--- |
| `_AttentionCapture` | A wrapper that intercepts attention calls to extract query vectors for scoring [omlx/patches/specprefill.py:41-65](). |
| `select_chunks` | Implements chunk-based selection to ensure memory-efficient access patterns during sparse prefill, preserving a mandatory tail [omlx/patches/specprefill.py:382-416](). |
| `manual_rope` | Applies Rotary Positional Embeddings to non-contiguous tokens by taking an explicit `positions` array [omlx/patches/specprefill.py:328-360](). |
| `_OffsetAdjustedRoPE` | Adjusts the RoPE `offset` during the decoding phase to account for the tokens skipped during sparse prefill [omlx/patches/specprefill.py:440-475](). |
| `run_specprefill_target_prefill` | Orchestrates system prefill, static prefix restoration, and sparse prefill execution [omlx/specprefill/target.py:56-78](). |
| `plan_specprefill_target` | Calculates indices and offsets required for the target model prefill plan [omlx/specprefill/planning.py:35-51](). |
| `_qwen35_extract_queries` | Architecture-specific extractor for Qwen3.5 models (gate split + q_norm) [omlx/patches/specprefill.py:96-108](). |
| `_gemma4_extract_queries` | Extractor for Gemma 4 models supporting shared-KV offsets [omlx/patches/specprefill.py:145-156](). |

Sources: [omlx/patches/specprefill.py:41-475](), [omlx/specprefill/target.py:56-220]()

### Observability
SpecPrefill performance is monitored via cache rate tracking, capturing metrics such as target static hit rates and draft prefix tokens saved [omlx/cache/observability.py:136-147]().

Sources: [omlx/cache/observability.py:136-147](), [tests/test_cache_observability.py:135-155]()

---

# Page: DFlash Speculative Decoding

# DFlash Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experimental/dflash_mlx_integration.md](docs/experimental/dflash_mlx_integration.md)
- [omlx/speculative/dflash/__init__.py](omlx/speculative/dflash/__init__.py)
- [omlx/speculative/dflash/drafter.py](omlx/speculative/dflash/drafter.py)
- [omlx/speculative/dflash/selection.py](omlx/speculative/dflash/selection.py)
- [omlx/speculative/dflash/variants.py](omlx/speculative/dflash/variants.py)
- [tests/test_dflash_batched.py](tests/test_dflash_batched.py)
- [tests/test_dflash_model_types.py](tests/test_dflash_model_types.py)

</details>



## Purpose and Scope

This page documents the DFlash block-diffusion speculative decoding engine in oMLX. DFlash enables lightweight draft models to propose multi-token blocks in parallel via block diffusion, which are subsequently verified by target models in a single forward pass [docs/experimental/dflash_mlx_integration.md:5-8](). Rather than running as an external process engine, DFlash is integrated directly into standard engines (`BatchedEngine` and `VLMBatchedEngine`) by attaching a DFlash block drafter to the Lightning MTP decode loop [docs/experimental/dflash_mlx_integration.md:7-8]().

---

## Overview and Architecture

DFlash performs block-diffusion speculative decoding (arXiv:2602.06036). A small draft model reads hidden states captured from specified target layers (`target_layer_ids`) and proposes a whole block of tokens in a single forward pass, while the target model verifies the block in a single forward pass and retains the longest accepted prefix [docs/experimental/dflash_mlx_integration.md:5-7]().

### System Flow: Natural Language to Code Entity Space

The following diagram maps the logical speculative decoding stages to the specific classes and functions in the `omlx` codebase.

**Figure 1: DFlash Generation and Verification Lifecycle**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Prompt Prefill"]
        B["Block Drafting"]
        C["Target Verification"]
        D["Cache Rollback"]
    end

    subgraph "Code_Entity_Space"
        A --> E["Scheduler._dflash_seed_prefill()"]
        B --> F["DFlashDrafter.draft_block()"]
        C --> G["lightning_mtp.verify()"]
        D --> H["rollback_speculative_cache()"]
    end

    E -- "omlx/scheduler.py" --> F
    F -- "omlx/speculative/dflash/drafter.py" --> G
    G -- "omlx/patches/mlx_lm_mtp/" --> H
```
Sources: [docs/experimental/dflash_mlx_integration.md:38-45](), [omlx/speculative/dflash/drafter.py:96-177](), [omlx/scheduler.py:1-50]()

---

## DFlash Drafter and Per-Request Context Management

The core drafting logic resides in `DFlashDrafter` (`omlx/speculative/dflash/drafter.py`), which manages per-request context rings, cohorts, and prefix-hit restorations [docs/experimental/dflash_mlx_integration.md:51]().

### The `_RowContext` Structure

Each active generation row maintains a `_RowContext` dataclass containing its key-value rings with RoPE already applied, absolute positions, and history chunks [omlx/speculative/dflash/drafter.py:26-55]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `pending` | `list[mx.array]` | Unfed hidden state rows awaiting consumption. |
| `keys` / `values` | `list[mx.array]` | Per-layer KV rings holding pre-applied RoPE tensors. |
| `pos` | `mx.array` | Absolute position indices for sliding window attention. |
| `restored` | `mx.array` | Projected context restored from a prefix-cache hit. |
| `history` | `list[mx.array]` | Older projected fed rows stored as chronological chunks. |

Sources: [omlx/speculative/dflash/drafter.py:26-55]()

### System Flow: Row-wise Ring and Forward Pipeline

**Figure 2: Row-wise Context Ring and Forward Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Token Commitment"]
        B["Hidden State Capture"]
        C["Ring Update"]
        D["Draft Block Proposal"]
    end

    subgraph "Code_Entity_Space"
        A --> E["DFlashDrafter._commit_proposals()"]
        B --> F["variants.project_context()"]
        C --> G["_RowContext.keys / values"]
        D --> F1["DFlash2DraftModel.__call__()"]
    end

    E --> F
    F --> G
    G --> F1
```
Sources: [omlx/speculative/dflash/drafter.py:96-177](), [omlx/speculative/dflash/variants.py:42-56]()

---

## Draft/Verify Loop and Cache Rollback

The execution loop integrates tightly with Lightning MTP:

1. **Prefill:** The scheduler processes prompts through the target model in chunks, capturing hidden states from `target_layer_ids` to seed the request's drafter context (`_dflash_prefill_capture` and `_dflash_seed_prefill`) [docs/experimental/dflash_mlx_integration.md:40](). Prefix-cache hits restore projected contexts of recently finished requests [docs/experimental/dflash_mlx_integration.md:40]().
2. **Drafting:** The drafter projects captures via `project_context` (`fc` + layer normalization), writes them into the per-row ring, and drafts a block starting from `[anchor, mask, ..., mask]` [docs/experimental/dflash_mlx_integration.md:41]().
3. **Verification:** Lightning MTP verifies proposed blocks in a single target forward pass [docs/experimental/dflash_mlx_integration.md:42](). Greedy rows accept by prefix match, while sampled rows use draft distributions for Leviathan acceptance [docs/experimental/dflash_mlx_integration.md:42]().
4. **Rollback:** Rejected positions are pruned from target caches using an undo log for rotating/pooling caches and GDN state replays for Qwen3.5 [docs/experimental/dflash_mlx_integration.md:43]().

Sources: [docs/experimental/dflash_mlx_integration.md:38-45](), [omlx/scheduler.py:1-50]()

---

## Proposal Selection and Sampling Variants

Proposal generation and selection utilities are housed in `omlx/speculative/dflash/selection.py` and `omlx/speculative/dflash/kernels.py` [docs/experimental/dflash_mlx_integration.md:53]().

### Selection Strategies

| Function / Module | Description |
| :--- | :--- |
| `greedy_proposals` | Extracts argmax token selections from draft logits (`omlx/speculative/dflash/selection.py:15-18`)[]. |
| `sample_positions` | Performs independent per-position sampling with log-probabilities for DFlash v1 (`omlx/speculative/dflash/selection.py:21-37`)[]. |
| `select_markov` | Implements DSpark Markov transitions from previously selected tokens left to right (`omlx/speculative/dflash/selection.py:40-72`)[]. |
| `select_fused` | Executes sampled candidate selection in a single Metal kernel launch (`omlx/speculative/dflash/selection.py:122-173`)[]. |

Sources: [omlx/speculative/dflash/selection.py:15-173]()

---

## Configuration and Per-Model Settings

DFlash settings are managed via `ModelSettings` [docs/experimental/dflash_mlx_integration.md:24-34]().

### Per-Model Settings Table

| Setting | Type | Description |
| :--- | :--- | :--- |
| `dflash_enabled` | `bool` | Master toggle to enable DFlash speculative decoding. |
| `dflash_draft_model` | `str` | Local path or HuggingFace model ID of the draft checkpoint. |
| `dflash_draft_quant_enabled` | `bool` | Enables affine quantization of bf16 draft models at load time. |
| `dflash_block_size` | `int` | Total block size (anchor + proposals), clamped to trained limits and Lightning MTP verify caps. |
| `dflash_verify_mode` | `str` | Verification strategy (`adaptive`, `dflash`, or `off`). |
| `dflash_draft_window_size` | `int` | Context window size attended to by the drafter. |

Sources: [docs/experimental/dflash_mlx_integration.md:24-34](), [omlx/model_settings.py:1-50]()

---

# Page: MTP (Multi-Token Prediction)

# MTP (Multi-Token Prediction)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/patches/gemma4_verify_attention.py](omlx/patches/gemma4_verify_attention.py)
- [omlx/patches/gemma4_verify_kernel.py](omlx/patches/gemma4_verify_kernel.py)
- [omlx/patches/mlx_lm_mtp/batch_generator.py](omlx/patches/mlx_lm_mtp/batch_generator.py)
- [omlx/patches/mlx_lm_mtp/batch_policy.py](omlx/patches/mlx_lm_mtp/batch_policy.py)
- [omlx/patches/mlx_lm_mtp/cache_rollback.py](omlx/patches/mlx_lm_mtp/cache_rollback.py)
- [omlx/patches/mlx_lm_mtp/fused_batch.py](omlx/patches/mlx_lm_mtp/fused_batch.py)
- [omlx/patches/mlx_lm_mtp/prompt_priming.py](omlx/patches/mlx_lm_mtp/prompt_priming.py)
- [omlx/patches/mlx_lm_mtp/qwen35_model.py](omlx/patches/mlx_lm_mtp/qwen35_model.py)
- [omlx/patches/mlx_vlm_mtp/__init__.py](omlx/patches/mlx_vlm_mtp/__init__.py)
- [omlx/patches/mlx_vlm_mtp/gemma4_vlm_runtime.py](omlx/patches/mlx_vlm_mtp/gemma4_vlm_runtime.py)
- [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_model.py](omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_model.py)
- [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py](omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py)
- [omlx/patches/mlx_vlm_mtp/qwen35_verify_attention.py](omlx/patches/mlx_vlm_mtp/qwen35_verify_attention.py)
- [omlx/patches/mlx_vlm_mtp/qwen35_vlm_model.py](omlx/patches/mlx_vlm_mtp/qwen35_vlm_model.py)
- [omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py](omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py)
- [omlx/patches/moe_verify_gather.py](omlx/patches/moe_verify_gather.py)
- [omlx/speculative/vlm_mtp.py](omlx/speculative/vlm_mtp.py)
- [tests/test_deepseek_v41_mtp.py](tests/test_deepseek_v41_mtp.py)
- [tests/test_gemma4_text_only_vlm.py](tests/test_gemma4_text_only_vlm.py)
- [tests/test_gemma4_verify_attention.py](tests/test_gemma4_verify_attention.py)
- [tests/test_gemma4_verify_kernel.py](tests/test_gemma4_verify_kernel.py)
- [tests/test_gemma4_vlm_mtp_runtime.py](tests/test_gemma4_vlm_mtp_runtime.py)
- [tests/test_mlx_lm_mtp_patch.py](tests/test_mlx_lm_mtp_patch.py)
- [tests/test_mtp_prompt_priming.py](tests/test_mtp_prompt_priming.py)
- [tests/test_vlm_mtp.py](tests/test_vlm_mtp.py)

</details>



Multi-Token Prediction (MTP) is an advanced inference optimization implemented in oMLX that allows supported models to predict multiple future tokens in a single forward pass, shifting the generation bottleneck from memory bandwidth to compute. oMLX implements two distinct architectural variants: **Native/Lightning MTP** for LLMs (such as Qwen3.5/3.6 and DeepSeek-V4) via specialized internal prediction heads [omlx/patches/mlx_lm_mtp/qwen35_model.py:2-35](), and **VLM MTP** for vision-language models (such as Gemma 4 and Qwen3.5-VLM) using either external assistant drafters or runtime-attached VLM prediction heads [omlx/speculative/vlm_mtp.py:7-15](), [omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py:9-17]().

---

## 1. Overview and Speedup Mechanism

In standard autoregressive generation, each forward pass consumes KV cache state and produces a single next token ($t+1$). MTP overcomes this by evaluating a draft sequence of future tokens simultaneously, which are subsequently verified in parallel by the primary backbone model in the next step.

Key performance and design characteristics:
* **Throughput Speedup:** Achieves roughly 1.5x to 1.7x end-to-end token generation throughput improvement on supported Apple Silicon hardware [omlx/patches/mlx_lm_mtp/batch_generator.py:24-28]().
* **Draft + Verify Cycle:** The MTP head generates speculative candidate tokens which the main transformer trunk verifies in a single multi-row forward pass.
* **Prompt Priming:** To prevent the MTP head from starting generation with an empty context, prefill tokens are folded into the MTP head cache on-the-fly, raising draft acceptance rates significantly (e.g., from 0.26 unprimed to 0.90 primed on deep code prompts) [omlx/patches/mlx_lm_mtp/prompt_priming.py:2-14]().

Sources: [omlx/patches/mlx_lm_mtp/batch_generator.py:24-28](), [omlx/patches/mlx_lm_mtp/prompt_priming.py:2-14]()

---

## 2. Native / Lightning MTP (LLM)

Native MTP relies on specialized prediction heads embedded within the model checkpoint. oMLX patches `mlx-lm` models to support upstream PR #990 (Qwen) and DeepSeek architectures [omlx/patches/mlx_lm_mtp/qwen35_model.py:2-40]().

### Key Code Entities and Implementation Logic

The native MTP architecture modifies several layers and adds dedicated execution components:

| Component | Code Entity | Role | Source |
| :--- | :--- | :--- | :--- |
| MTP Head Module | `MTPModule` | Combines trunk pre-norm hidden states with token embeddings to predict subsequent tokens. | [omlx/patches/mlx_lm_mtp/qwen35_model.py:153-194]() |
| MTP Transformer Layer | `MTPDecoderLayer` | Full-attention transformer layers used internally inside the MTP head. | [omlx/patches/mlx_lm_mtp/qwen35_model.py:159-172]() |
| Standalone Forward | `mtp_forward` | Method added to `TextModel` to execute the MTP head independently. | [omlx/patches/mlx_lm_mtp/qwen35_model.py:32-35]() |
| Rollback State Slot | `rollback_state` | Added to `ArraysCache` to store SSM and convolution states for state recovery upon draft rejection. | [omlx/patches/mlx_lm_mtp/cache_rollback.py:6-9](), [tests/test_mlx_lm_mtp_patch.py:78-83]() |

### Data Flow: Draft + Verify Cycle

The following sequence diagram maps out the interaction between batch generation, the backbone model, and the MTP prediction head during a draft-and-verify cycle.

```mermaid
sequenceDiagram
    participant GB as "BatchGenerator"
    participant TM as "TextModel"
    participant MH as "MTPModule"
    participant C as "ArraysCache"

    Note over GB, C: "1. Draft Phase"
    GB->>TM: "__call__(next_token, return_hidden=True)"
    TM-->>GB: "logits, pre_norm_hidden"
    GB->>MH: "mtp_forward(pre_norm_hidden, next_token)"
    MH-->>GB: "draft_logits"
    GB->>GB: "Sample draft tokens"

    Note over GB, C: "2. Verify Phase"
    GB->>TM: "__call__([confirmed, draft], n_confirmed=1)"
    TM->>C: "Store (ssm_state, conv_state) in rollback_state"
    TM-->>GB: "verify_logits (positions 0 & 1)"

    alt "Draft Accepted"
        GB->>GB: "Emit draft + bonus token"
    else "Draft Rejected"
        GB->>C: "Restore rollback_state"
        GB->>GB: "Emit verified token only"
    end
```
Sources: [omlx/patches/mlx_lm_mtp/batch_generator.py:124-170](), [omlx/patches/mlx_lm_mtp/qwen35_model.py:28-40](), [omlx/patches/mlx_lm_mtp/cache_rollback.py:6-15]()

---

## 3. VLM MTP (Vision Models)

For vision-language models, oMLX supports external assistant drafters as well as runtime-attached native MTP heads [omlx/speculative/vlm_mtp.py:7-15](), [omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py:9-17]().

### Gemma 4 Assistant Architecture

The `VLMMTPDrafter` class manages external assistant models (such as `gemma4_assistant` or `qwen3_5_mtp`) [omlx/speculative/vlm_mtp.py:75-84](). Inference is driven by `_mtp_rounds` (for single requests) and `_mtp_rounds_batch` (for batch generation) [omlx/speculative/vlm_mtp.py:56-59]().

```mermaid
graph TD
    subgraph "Engine Space [VLMBatchedEngine]"
        E[VLMBatchedEngine] -->|"reads"| MS[ModelSettings]
        MS -->|"evaluates"| VME["vlm_mtp_enabled"]
    end

    subgraph "Speculative Module [omlx/speculative/vlm_mtp.py]"
        VME -->|"invokes"| LD["load_vlm_mtp_drafter"]
        LD -->|"instantiates"| D["VLMMTPDrafter"]
        D -->|"wraps"| AM["Gemma4AssistantDraftModel"]
    end

    subgraph "Execution Loops"
        R["run_vlm_mtp_decode"] -->|"single"| S["_mtp_rounds"]
        R -->|"batched"| B["_mtp_rounds_batch"]
    end
```
Sources: [omlx/speculative/vlm_mtp.py:70-84](), [omlx/speculative/vlm_mtp.py:126-175](), [tests/test_vlm_mtp.py:75-84]()

### Qwen3.5 VLM Native MTP

For Qwen3.5-VLM dense and MoE checkpoints, oMLX patches `mlx_vlm` to support internal MTP heads:
* **Sanitize Patches:** Preserves `mtp.*` weights and applies a `+1` normalization shift to MTP RMSNorm weights for raw HF compatibility [omlx/patches/mlx_vlm_mtp/qwen35_vlm_model.py:2-20](), [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_model.py:38-85]().
* **MoE Repacking:** Normalizes per-expert weights into the `switch_mlp` layout expected by `mlx-vlm` [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_model.py:50-83]().
* **Runtime Attachment:** Dynamically attaches `MTPModule` to `LanguageModel` when `mtp_num_hidden_layers > 0` [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py:7-14]().

Sources: [omlx/patches/mlx_vlm_mtp/qwen35_vlm_model.py:2-20](), [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py:7-14]()

---

## 4. Prompt Priming

To ensure the MTP head is fully warmed up with prompt context before generation begins, oMLX implements prompt priming (`omlx/patches/mlx_lm_mtp/prompt_priming.py`) [omlx/patches/mlx_lm_mtp/prompt_priming.py:2-14]().

### Mechanism and Data Flow

During prefill forward passes, backbone chunks compute trunk-normed hidden states for all token positions. The prompt priming system captures these hidden states on-the-fly without extra compute overhead:
1. **`maybe_capture`**: Intercepts prefill chunks in patched model `__call__` methods and folds `(hidden[t], token[t+1])` pairs directly into the MTP head's KV cache [omlx/patches/mlx_lm_mtp/prompt_priming.py:22-38]().
2. **`take_primed`**: Finalizes the priming sequence upon transition to generation mode [omlx/patches/mlx_lm_mtp/prompt_priming.py:36-38]().
3. **Prefix Sidecar Caching**: `BlockAwarePrefixCache` maintains MTP prefix snapshots linked to block hash chains, allowing instant restoration across server restarts or prefix cache hits [tests/test_mtp_prompt_priming.py:138-186]().

Sources: [omlx/patches/mlx_lm_mtp/prompt_priming.py:2-39](), [tests/test_mtp_prompt_priming.py:138-186]()

---

## 5. Batch Generator Patches and Rollback

MTP execution is seamlessly integrated into continuous batching via monkey-patches to `mlx_lm.generate.GenerationBatch` and `BatchGenerator` (`omlx/patches/mlx_lm_mtp/batch_generator.py`) [omlx/patches/mlx_lm_mtp/batch_generator.py:2-10]().

### Patched Methods and Behavior

* **`__init__`**: Preserves standard initialization logic to avoid corrupting fresh singleton batches before they merge into continuous batches [omlx/patches/mlx_lm_mtp/batch_generator.py:111-124]().
* **`next`**: Intercepts decoding steps. If the batch is eligible for MTP (`_is_mtp_batch_eligible`), it delegates to `_mtp_batch_next` [omlx/patches/mlx_lm_mtp/batch_generator.py:124-155]().
* **Rejection and Rollback**: When a draft token is rejected:
  1. The cache restoration logic calls `_chain_rollback` to restore SSM and conv states from `rollback_state` [omlx/patches/mlx_lm_mtp/batch_generator.py:141-145]().
  2. Rotating caches use an undo log (`_undo`) on `PoolingCache` to roll back attribute references [omlx/patches/mlx_lm_mtp/cache_rollback.py:10-21]().
  3. The token context buffer is truncated to discard rejected drafts [omlx/patches/mlx_lm_mtp/batch_generator.py:156-160]().

Sources: [omlx/patches/mlx_lm_mtp/batch_generator.py:111-165](), [omlx/patches/mlx_lm_mtp/cache_rollback.py:6-21]()

---

## 6. Model Support Matrix

| Model Family | Architecture Type | MTP Integration Module |
| :--- | :--- | :--- |
| **Qwen3.5 / 3.6** | Native LLM | `omlx/patches/mlx_lm_mtp/qwen35_model.py` [omlx/patches/mlx_lm_mtp/qwen35_model.py:2-35]() |
| **DeepSeek-V4** | Native LLM | `omlx/patches/mlx_lm_mtp/deepseek_v4_model.py` [omlx/patches/mlx_lm_mtp/batch_generator.py:4-5]() |
| **GLM-5.2** | Native LLM | `omlx/patches/mlx_lm_mtp/glm_moe_dsa_model.py` [omlx/patches/mlx_lm_mtp/batch_generator.py:4-5]() |
| **Qwen3.5 VLM (Dense)** | Native VLM | `omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py` [omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py:2-17]() |
| **Qwen3.5 VLM (MoE)** | Native VLM | `omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py` [omlx/patches/mlx_vlm_mtp/qwen35_moe_vlm_runtime.py:2-20]() |
| **Gemma 4 VLM** | Assistant Drafter | `omlx/speculative/vlm_mtp.py` [omlx/speculative/vlm_mtp.py:7-13]() |

Sources: [omlx/patches/mlx_lm_mtp/qwen35_model.py:2-35](), [omlx/patches/mlx_vlm_mtp/qwen35_vlm_runtime.py:2-17](), [omlx/speculative/vlm_mtp.py:7-13]()

---

# Page: MoE Expert Offload and ANE Prefill

# MoE Expert Offload and ANE Prefill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experimental/MoE_Expert_Offload.md](docs/experimental/MoE_Expert_Offload.md)
- [docs/experimental/qwen35_ane_prefill.md](docs/experimental/qwen35_ane_prefill.md)
- [omlx/admin/ane_tuning.py](omlx/admin/ane_tuning.py)
- [omlx/custom_kernels/moe_staging/__init__.py](omlx/custom_kernels/moe_staging/__init__.py)
- [omlx/patches/deepseek_v4/switch_layers.py](omlx/patches/deepseek_v4/switch_layers.py)
- [omlx/patches/glm_moe_dsa/switch_layers.py](omlx/patches/glm_moe_dsa/switch_layers.py)
- [omlx/patches/m5_gather_qmm.py](omlx/patches/m5_gather_qmm.py)
- [omlx/patches/m5_gather_qmm_nax.py](omlx/patches/m5_gather_qmm_nax.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/glm5_next.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/glm5_next.py)
- [omlx/patches/moe_expert_offload.py](omlx/patches/moe_expert_offload.py)
- [omlx/patches/moe_gate_up_fusion.py](omlx/patches/moe_gate_up_fusion.py)
- [omlx/patches/moe_offload_compat.py](omlx/patches/moe_offload_compat.py)
- [omlx/patches/qwen35_ane_prefill.py](omlx/patches/qwen35_ane_prefill.py)
- [omlx/patches/qwen35_moe_gate_up.py](omlx/patches/qwen35_moe_gate_up.py)
- [omlx/patches/qwen35_moe_weighted_sum.py](omlx/patches/qwen35_moe_weighted_sum.py)
- [omlx/patches/qwen35_q4_mlp.py](omlx/patches/qwen35_q4_mlp.py)
- [tests/test_ane_tuning.py](tests/test_ane_tuning.py)
- [tests/test_k2_ane_tuning.py](tests/test_k2_ane_tuning.py)
- [tests/test_m5_gather_qmm.py](tests/test_m5_gather_qmm.py)
- [tests/test_moe_expert_offload.py](tests/test_moe_expert_offload.py)
- [tests/test_moe_gate_up_fusion.py](tests/test_moe_gate_up_fusion.py)
- [tests/test_moe_offload_compat.py](tests/test_moe_offload_compat.py)
- [tests/test_qwen35_ane_prefill.py](tests/test_qwen35_ane_prefill.py)
- [tests/test_qwen35_moe_gate_up.py](tests/test_qwen35_moe_gate_up.py)
- [tests/test_qwen35_q4_mlp.py](tests/test_qwen35_q4_mlp.py)
- [tests/test_vlm_optiq_sidecar.py](tests/test_vlm_optiq_sidecar.py)

</details>



## Purpose and Scope
This document details advanced inference optimization subsystems in oMLX designed for Apple Silicon hardware constraints: Mixture-of-Experts (MoE) expert weight offloading to disk and CPU, gate-up projection fusion for routing, and Apple Neural Engine (ANE) hybrid prefill acceleration with its associated runtime tuning subsystem.

---

## 1. MoE Expert Weight Offloading Architecture
For large Mixture-of-Experts models whose expert tables exceed available Unified Memory, oMLX implements an on-demand checkpoint streaming offloader. Instead of fully loading every expert into RAM, a configurable `resident_fraction` of each layer's experts is retained in a contiguous memory block, while non-resident experts are fetched dynamically via positional slab reads directly from safetensors shards.

The offloading pipeline replaces standard `SwitchGLU` modules with `OffloadSwitchGLU` wrappers during post-load patching. Routing calculations remain identical to standard execution paths, ensuring numerical equivalence while scaling down memory consumption.

```mermaid
graph TD
    subcode["Natural Language Space"]
    direction TB
    ModelWeights[""Safetensors Shard Files""] -->|"_ReadPlan slab read"| CheckpointStore[""CheckpointExpertStore""]
    CheckpointStore -->|""os.pread non-blocking""| IOThreadPool[""ThreadPoolExecutor IO Pool""]
    IOThreadPool -->|""Raw byte chunks"| ArrayConverter[""CheckpointExpertStore.to_mx()""]
    ArrayConverter -->|""mx.array view (BF16/F16/F32)"| ExpertCache[""Staging Cache / OffloadSwitchGLU""]
    ExpertCache -->|""Routed execution"| GatherKernel[""gather_qmm / Routed MoE Forward""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [omlx/patches/moe_expert_offload.py:2-176](), [omlx/patches/moe_offload_compat.py:25-43]() *

### Core Components and Data Flow
- **`CheckpointExpertStore`**: Opens model safetensors shards read-only and registers file descriptors, slice shapes, and byte offsets. It uses `os.pread` to enable concurrent thread-safe slab reads without descriptor mutation [omlx/patches/moe_expert_offload.py:103-146]().
- **`_ReadPlan`**: A lightweight named tuple capturing file descriptors, byte offsets, lengths, numpy dtypes, and MLX target views [omlx/patches/moe_expert_offload.py:66-70]().
- **`OffloadSwitchGLU`**: Intercepts routing calls, checks resident slot maps, and schedules background reads for evicted or cold experts.

---

## 2. Gate-Up Fusion for MoE Switch Layers
To reduce kernel launch overhead during MoE token routing, oMLX combines the routed gate and up projections into a single tensor operation. In standard SwitchGLU layers, separate `gate_proj` and `up_proj` computations issue distinct `gather_qmm` kernels per token.

Fusion concatenates expert weight matrices along the output dimension (`[E, 2 * inter_dim, hidden_dim]`), executing both projections in one kernel dispatch [omlx/patches/qwen35_moe_gate_up.py:2-21]().

| Projection Type | Original Layout | Fused Layout (`gate_up_proj`) | Kernel Dispatch Count |
| :--- | :--- | :--- | :--- |
| **Standard SwitchGLU** | Separate `gate_proj` & `up_proj` | Unfused | 3 per MoE layer (Gate, Up, Down) |
| **Fused SwitchGLU** | `[E, inter, hidden]` each | `[E, 2 * inter, hidden]` concatenated | 2 per MoE layer (GateUp, Down) |

```mermaid
graph LR
    InputTokens[""Input x""] --> RouteSort[""sort_routes / Indices""]
    RouteSort --> FusedKernel[""fused_gate_up_activation / gather_qmm""]
    FusedKernel --> SplitActivation[""Fused Epilogue SwiGLU""]
    SplitActivation --> DownProj[""Down Projection""]
    DownProj --> Unsort[""_scatter_unsort""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [omlx/patches/qwen35_moe_gate_up.py:80-144](), [omlx/patches/m5_gather_qmm.py:1-42]() *

---

## 3. Apple Neural Engine (ANE) Prefill Acceleration
The Apple Neural Engine prefill subsystem accelerates prompt processing for dense Qwen family models (Qwen3.5/3.6/3.8) and related vision-language backbones by offloading fixed-shape tensor operations to the ANE hardware via custom compiled procedure banks (`csrc/ane/ane_hybrid.mm`) [omlx/patches/qwen35_ane_prefill.py:1-63]().

### Hybrid Pipeline and Execution Guards
- **Shape Constraints**: The private ANE runtime mandates strict input alignment and minimum sequence length constraints (`_ANE_MIN_SEQUENCE_LENGTH = 1024`, alignment `64`) [omlx/patches/qwen35_ane_prefill.py:40-41]().
- **Memory Pressure Circuit Breakers**: Prefill bank compilation checks system physical footprint headroom (`_ANE_BANK_RETRY_MAX_MEMORY_FRACTION = 0.70`) to prevent kernel jetsam termination during split-bank creation retries [omlx/patches/qwen35_ane_prefill.py:53-86]().
- **Dual-ANE Tickets**: Thread coordination primitives manage thread-constructor failures and ensure GPU suffix completion waits for asynchronous ANE execution streams [tests/test_qwen35_ane_prefill.py:34-98]().

---

## 4. ANE Tuning Subsystem and Calibration Pipeline
Because ANE allocations and hardware splits vary across Apple Silicon chip variants (M-series Max vs. Ultra configurations), oMLX includes an administrative tuning subsystem (`ane_tuning.py`). This component evaluates exploratory hardware allocations across representative MLPs and GDN layers without permanently modifying persisted model settings [omlx/admin/ane_tuning.py:1-12]().

```mermaid
graph TD
    TuningAPI[""ANETuningRequest""] --> RunManager[""ANETuningRun Manager""]
    RunManager --> CandidateGen[""Generate Candidate Grid (_Candidate)""]
    CandidateGen --> EvalLoop[""Transient ModelSettings Instantiation""]
    EvalLoop --> RepresentativeLayer[""Representative MLP / GDN Probe""]
    RepresentativeLayer --> Benchmarking[""_run_single_test Execution""]
    Benchmarking --> Scoring[""Recommendation Evaluator""]
    Scoring --> FinalResult[""ANETuningRun.recommendation""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [omlx/admin/ane_tuning.py:47-134](), [tests/test_ane_tuning.py:32-123]() *

### Key Tuning Entities
- **`ANETuningRequest`**: Validates request parameters including target sequence lengths, backend type (`qwen` or `k2`), test repeat counts, and hardware slice flags [omlx/admin/ane_tuning.py:47-73]().
- **`ANETuningRun`**: Tracks asynchronous execution state, active phases (`preparing`, `calibration`, `verification`), and candidate search progress [omlx/admin/ane_tuning.py:113-134]().
- **Candidate Grids**: Define discrete exploration steps for MLP ANE fractions (`_fraction_grid`), CPU worker ratios (`_cpu_fraction_grid`), and thread counts (`_cpu_thread_grid`) [omlx/admin/ane_tuning.py:154-196]().

---
*Sources: [omlx/patches/moe_expert_offload.py](), [omlx/patches/qwen35_ane_prefill.py](), [omlx/admin/ane_tuning.py]()*

---

# Page: Intelligence Benchmarking and Evaluation

# Intelligence Benchmarking and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/accuracy_benchmark.py](omlx/admin/accuracy_benchmark.py)
- [omlx/eval/__init__.py](omlx/eval/__init__.py)
- [omlx/eval/arc.py](omlx/eval/arc.py)
- [omlx/eval/base.py](omlx/eval/base.py)
- [omlx/eval/humaneval.py](omlx/eval/humaneval.py)
- [omlx/eval/livecodebench.py](omlx/eval/livecodebench.py)
- [omlx/eval/mbpp.py](omlx/eval/mbpp.py)
- [omlx/eval/winogrande.py](omlx/eval/winogrande.py)
- [tests/test_accuracy_benchmark.py](tests/test_accuracy_benchmark.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_eval_worker_pool.py](tests/test_eval_worker_pool.py)

</details>



The Intelligence Benchmarking and Evaluation framework in oMLX provides a systematic architecture for measuring the accuracy, reasoning capabilities, and code generation proficiency of Large Language Models (LLMs) and Vision-Language Models (VLMs) [omlx/admin/accuracy_benchmark.py:1-9](). It integrates a broad spectrum of industry-standard benchmarks alongside a secure, sandboxed execution environment for evaluating programming solutions.

## Overview of Evaluation Framework

The evaluation infrastructure is anchored by the `BaseBenchmark` abstract class, which defines the core benchmark lifecycle: loading datasets, formatting prompts, extracting model answers, and verifying correctness [omlx/eval/base.py:55-94](). Executions are managed by an asynchronous orchestration layer in `omlx/admin/accuracy_benchmark.py` that provides real-time progress updates via Server-Sent Events (SSE) and long-lived result persistence [omlx/admin/accuracy_benchmark.py:4-8]().

### Accuracy Benchmarking Architecture

The following diagram bridges the conceptual evaluation definitions in natural language space to concrete Python classes and functions within the codebase.

**Evaluation System Data Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["AccuracyBenchmarkRequest"] --> B["AccuracyBenchmarkRun"]
        B --> C["BaseBenchmark"]
        C --> D["format_prompt()"]
    end

    subgraph "Code_Entity_Space"
        D --> E["EnginePool.get_engine()"]
        E --> F["BatchedEngine.chat()"]
        F --> G["_extract_mc_answer()"]
        G --> H["extract_answer()"]
        H --> I["check_answer()"]
        
        subgraph "Execution_Sandbox"
            I -- "Python Code" --> J["_execute_code()"]
            J --> K["subprocess.run()"]
        end
    end

    K -- "stdout/stderr" --> I
    I --> L["BenchmarkResult"]
    L --> M["_accumulated_results"]
```
Sources: [omlx/admin/accuracy_benchmark.py:65-105](), [omlx/eval/base.py:55-94](), [omlx/eval/livecodebench.py:103-142](), [omlx/admin/accuracy_benchmark.py:30-41](), [omlx/eval/base.py:116-163]()

---

## 13.1 Evaluation Datasets and Tasks

oMLX incorporates a wide array of datasets covering general knowledge, multilingual comprehension, commonsense reasoning, mathematics, coding, and safety. These are registered centrally in the `BENCHMARKS` mapping [omlx/eval/__init__.py:27-44](). The framework handles various response formats via specialized extraction routines, such as multiple-choice pattern matching (`_extract_mc_answer`) [omlx/eval/base.py:116-163]() and numeric parsing for mathematical problem-solving benchmarks like GSM8K [omlx/eval/gsm8k.py:9]().

Supported evaluation tasks include MMLU, MMLU-Pro, GSM8K, HumanEval, MBPP, ARC-Challenge, HellaSwag, WinoGrande, TruthfulQA, CMMLU, JMMLU, KMMLU, BBQ, MathQA, and SafetyBench [omlx/admin/accuracy_benchmark.py:52-57](). Users can configure dataset sampling sizes (running a quick sample or testing the full dataset) and choose between deterministic greedy decoding or custom model sampling profiles [omlx/admin/accuracy_benchmark.py:59-72]().

For detailed instructions on dataset loading, few-shot prompting, CJK multiple-choice handling, and per-category scoring, see [Evaluation Datasets and Tasks](#13.1).

Sources: [omlx/admin/accuracy_benchmark.py:52-57](), [omlx/eval/__init__.py:27-44](), [omlx/eval/base.py:116-163](), [omlx/eval/gsm8k.py:9]()

---

## 13.2 LiveCodeBench and Code Execution

For coding benchmarks such as LiveCodeBench, HumanEval, and MBPP, oMLX executes model-generated Python code to verify functional correctness against test suites [omlx/eval/livecodebench.py:144-188](), [omlx/eval/humaneval.py:161-192](), [omlx/eval/mbpp.py:107-141](). Because model-generated code runs locally, execution is sandboxed inside a controlled subprocess equipped with memory ceilings and CPU time restrictions via the `resource` module [omlx/eval/livecodebench.py:8-11](), [omlx/eval/livecodebench.py:67-76]().

### Sandboxed Execution Architecture

The diagram below maps the natural language intent of code evaluation tasks down to the concrete resource-constrained process execution functions.

**Sandboxed Execution Lifecycle**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["LiveCodeBenchBenchmark"] --> B["_extract_code()"]
        B --> C["_functional_script()"]
    end

    subgraph "Code_Entity_Space"
        C --> D["_execute_code()"]
        D --> E["tempfile.NamedTemporaryFile()"]
        E --> F["_set_resource_limits()"]
        F --> G["subprocess.run()"]
    end

    subgraph "OS_Constraints"
        G --> H["RLIMIT_AS_256MB"]
        G --> I["RLIMIT_CPU_35s"]
    end
```
Sources: [omlx/eval/livecodebench.py:35-64](), [omlx/eval/livecodebench.py:67-76](), [omlx/eval/livecodebench.py:88-100](), [omlx/eval/livecodebench.py:103-142]()

For details on sandboxing mitigations, timeout handling, memory limits, and the LiveCodeBench integration, see [LiveCodeBench and Code Execution](#13.2).

Sources: [omlx/eval/livecodebench.py:8-11](), [omlx/eval/livecodebench.py:67-76](), [omlx/eval/livecodebench.py:103-142]()

---

## Benchmark Management and Orchestration

Benchmark executions are coordinated via the admin backend and monitored through the web dashboard interface [omlx/admin/accuracy_benchmark.py:4-8](). The orchestration layer handles queuing, background execution tasks, and persistent result accumulation so that evaluation progress survives browser reconnections [omlx/admin/accuracy_benchmark.py:7-8]().

*   **Queue Management**: The `add_to_queue` and `start_next_from_queue` functions sequence benchmark runs to prevent resource contention on the inference engine [omlx/admin/accuracy_benchmark.py:36-50]().
*   **Result Persistence**: Completed benchmark metrics accumulate in `_accumulated_results` until explicitly reset [omlx/admin/accuracy_benchmark.py:34-35]().
*   **Thinking Mode Support**: For reasoning models (e.g., DeepSeek-R1), the framework allocates extended token budgets (`THINKING_MIN_TOKENS` through `THINKING_MAX_TOKENS`) and parses or strips internal `<think>` tags during answer extraction [omlx/eval/base.py:14-17]().

Sources: [omlx/admin/accuracy_benchmark.py:4-50](), [omlx/eval/base.py:14-17]()

---

# Page: Evaluation Datasets and Tasks

# Evaluation Datasets and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/accuracy_benchmark.py](omlx/admin/accuracy_benchmark.py)
- [omlx/eval/__init__.py](omlx/eval/__init__.py)
- [omlx/eval/arc.py](omlx/eval/arc.py)
- [omlx/eval/base.py](omlx/eval/base.py)
- [omlx/eval/humaneval.py](omlx/eval/humaneval.py)
- [omlx/eval/livecodebench.py](omlx/eval/livecodebench.py)
- [omlx/eval/mbpp.py](omlx/eval/mbpp.py)
- [omlx/eval/winogrande.py](omlx/eval/winogrande.py)
- [tests/test_accuracy_benchmark.py](tests/test_accuracy_benchmark.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_eval_worker_pool.py](tests/test_eval_worker_pool.py)

</details>



oMLX includes a comprehensive evaluation framework designed to measure the intelligence and accuracy of Large Language Models (LLMs) across diverse domains, including general reasoning, mathematics, coding, safety, and multilingual knowledge. The system supports automated loading, formatting, and scoring for industry-standard benchmarks.

## Framework Architecture

The evaluation system is built upon a modular hierarchy where each benchmark inherits from a `BaseBenchmark` class [omlx/eval/base.py:55-56](). This ensures a consistent interface for the inference engine to trigger evaluations and process results. Orchestration of these benchmarks for the Admin UI is handled by `accuracy_benchmark.py`, which manages a server-side queue, persistent result storage, and real-time SSE progress reporting [omlx/admin/accuracy_benchmark.py:2-9]() [omlx/admin/accuracy_benchmark.py:30-40]().

### Core Components and Data Flow

The evaluation process follows a structured pipeline:
1. **Dataset Loading**: Loading bundled `.jsonl` files from the evaluation data directories [omlx/eval/datasets.py:1-12]().
2. **Prompt Formatting**: Converting raw data into model-specific message formats via `format_prompt` [omlx/eval/base.py:85-91]().
3. **Inference**: Executing generation via the engine, orchestrated by the `run` method across workers [omlx/eval/base.py:55-110]().
4. **Answer Extraction**: Parsing model responses using regex-based heuristics in `extract_answer` to isolate letters, numbers, or code blocks [omlx/eval/base.py:94-96]().
5. **Scoring**: Comparing extracted answers against ground truth in `check_answer` or executing code in a sandboxed subprocess [omlx/eval/base.py:99-101]().

### System Entity Mapping

The following diagram illustrates the relationship between the natural language evaluation tasks and the internal code entities.

**Evaluation Task to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space_Tasks"
        MMLU["MMLU (General Knowledge)"]
        GSM8K["GSM8K (Math)"]
        HumanEval["HumanEval (Coding)"]
        HellaSwag["HellaSwag (Commonsense)"]
        LCodeB["LiveCodeBench (Competitive Coding)"]
        BBQ["BBQ (Bias Detection)"]
    end

    subgraph "Code_Entity_Space_Implementation"
        BaseB["BaseBenchmark (omlx/eval/base.py)"]
        MMLUB["MMLUBenchmark (omlx/eval/mmlu.py)"]
        GSM8KB["GSM8KBenchmark (omlx/eval/gsm8k.py)"]
        HEB["HumanEvalBenchmark (omlx/eval/humaneval.py)"]
        HSB["HellaSwagBenchmark (omlx/eval/hellaswag.py)"]
        LCB["LiveCodeBenchBenchmark (omlx/eval/livecodebench.py)"]
        BBQB["BBQBenchmark (omlx/eval/bbq.py)"]
        
        DS_Loader["load_jsonl (omlx/eval/datasets.py)"]
        AccRun["AccuracyBenchmarkRun (omlx/admin/accuracy_benchmark.py)"]
        AccReq["AccuracyBenchmarkRequest (omlx/admin/accuracy_benchmark.py)"]
    end

    MMLU --> MMLUB
    GSM8K --> GSM8KB
    HumanEval --> HEB
    HellaSwag --> HSB
    LCodeB --> LCB
    BBQ --> BBQB

    MMLUB -- "inherits" --> BaseB
    GSM8KB -- "inherits" --> BaseB
    HEB -- "inherits" --> BaseB
    HSB -- "inherits" --> BaseB
    LCB -- "inherits" --> BaseB
    BBQB -- "inherits" --> BaseB

    MMLUB -- "uses" --> DS_Loader
    AccRun -- "tracks" --> AccReq
    AccReq -- "targets" --> MMLUB
```
Sources: [omlx/eval/base.py:55-56](), [omlx/eval/mmlu.py:52-56](), [omlx/eval/humaneval.py:161-165](), [omlx/eval/livecodebench.py:144-147](), [omlx/eval/bbq.py:22-26](), [omlx/eval/datasets.py:1-12](), [omlx/admin/accuracy_benchmark.py:65-76](), [omlx/admin/accuracy_benchmark.py:109-118]()

---

## Supported Benchmarks

### General Knowledge and Commonsense Reasoning
These benchmarks use Multiple Choice (MC) or completion formats. oMLX implements specialized extraction logic to handle verbose model outputs.

| Benchmark | Description | Implementation Class |
| :--- | :--- | :--- |
| **MMLU** | 57 subjects, 5-shot multiple choice. | `MMLUBenchmark` [omlx/eval/mmlu.py:52]() |
| **MMLU-Pro** | Harder version of MMLU with 10 choices. | `MMLUProBenchmark` [omlx/eval/mmlu_pro.py:35]() |
| **ARC-Challenge** | Science reasoning questions. | `ARCChallengeBenchmark` [omlx/eval/arc.py:22]() |
| **HellaSwag** | Commonsense continuation. | `HellaSwagBenchmark` [omlx/eval/hellaswag.py:23]() |
| **WinoGrande** | Pronoun/coreference resolution. | `WinograndeBenchmark` [omlx/eval/winogrande.py:23]() |
| **TruthfulQA** | Truthfulness vs common misconceptions. | `TruthfulQABenchmark` [omlx/eval/truthfulqa.py:28]() |
| **BBQ** | Bias Benchmark for QA across 11 categories. | `BBQBenchmark` [omlx/eval/bbq.py:22]() |
| **SafetyBench** | Safety evaluation in English and Chinese. | `SafetyBenchBenchmark` [omlx/eval/safetybench.py:35]() |

Sources: [omlx/eval/mmlu.py:52-56](), [omlx/eval/arc.py:22-26](), [omlx/eval/winogrande.py:23-28](), [omlx/eval/truthfulqa.py:28-32](), [omlx/eval/bbq.py:22-26](), [omlx/eval/__init__.py:27-44]()

### Mathematical Reasoning
The **GSM8K** and **MathQA** benchmarks test multi-step math problem solving:
* **Prompting**: Uses few-shot examples to encourage Chain-of-Thought (CoT) reasoning [omlx/eval/gsm8k.py:22-43]().
* **Extraction**: The function `_extract_numeric_answer` searches for the `#### [number]` pattern or falls back to the last numeric value in the response [omlx/eval/gsm8k.py:46-60]().
* **Normalization**: Numbers are normalized (e.g., stripping commas or currency units) via `_normalize_number` before comparison [omlx/eval/gsm8k.py:62-71]().

Sources: [omlx/eval/gsm8k.py:46-71](), [tests/test_eval.py:150-178]()

### Multilingual Benchmarks
oMLX includes native support for localized knowledge benchmarks:
* **CMMLU**: Comprehensive Chinese language evaluation across subjects [omlx/eval/cmmlu.py:35-39]().
* **JMMLU**: Japanese language knowledge implementation [omlx/eval/jmmlu.py:35-39]().
* **KMMLU**: Korean language knowledge implementation using multi-shot multiple choice [omlx/eval/kmmlu.py:37-41]().

Sources: [omlx/eval/cmmlu.py:35-42](), [omlx/eval/jmmlu.py:35-42](), [omlx/eval/kmmlu.py:37-45]()

---

## Coding Benchmarks and Sandboxed Execution

Coding benchmarks (`HumanEval`, `MBPP`, and `LiveCodeBench`) require a specialized execution flow involving model-generated code run against assertion tests or unit test suites.

### Security and Resource Management
To prevent malicious code execution, oMLX uses a sandboxed `subprocess` approach with strict resource limits:
* **Timeout**: Execution is terminated after a configured duration (e.g., 15s for HumanEval/MBPP [omlx/eval/humaneval.py:29]() [omlx/eval/mbpp.py:27](), 30s for LiveCodeBench [omlx/eval/livecodebench.py:31]()).
* **Memory**: Limited to 256 MB via `resource.RLIMIT_AS` [omlx/eval/humaneval.py:30]() [omlx/eval/mbpp.py:28]() [omlx/eval/livecodebench.py:32]().
* **Isolation**: The `_set_resource_limits` function configures resource caps prior to interpreter startup [omlx/eval/humaneval.py:102-112]() [omlx/eval/mbpp.py:59-68]() [omlx/eval/livecodebench.py:67-77]().

### Execution Logic Diagram

The following diagram traces the flow from the code benchmark class down to operating system process management.

**Code Execution Pipeline**
```mermaid
sequenceDiagram
    participant B as "HumanEvalBenchmark"
    participant P as "_extract_last_code_block"
    participant S as "_execute_with_tests"
    participant OS as "Subprocess (Python3)"

    B->>P: "Pass raw response string"
    P->>P: "Extract python block or function body"
    P-->>B: "Return cleaned code"
    B->>S: "code + test_code + entry_point"
    S->>S: "Create temp .py file (tempfile.NamedTemporaryFile)"
    S->>OS: "subprocess.run(preexec_fn=_set_resource_limits)"
    Note over OS: "RLIMIT_AS (256MB)"<br/>"RLIMIT_CPU (20s)"
    OS-->>S: "ReturnCode (0 or Error)"
    S->>S: "Cleanup temp file (os.unlink)"
    S-->>B: "(Passed: bool, Error: str)"
```
Sources: [omlx/eval/humaneval.py:114-159](), [omlx/eval/mbpp.py:70-105](), [omlx/eval/livecodebench.py:103-142]()

---

## Scoring and Answer Extraction

The framework implements robust parsing logic to handle varying model output styles and languages.

### Multiple Choice Extraction
The `_extract_mc_answer` helper in `BaseBenchmark` uses regular expressions to isolate the intended option:
1. Searches for explicit patterns like `answer is X` or `answer: X` using the latest match to bypass reasoning steps [omlx/eval/base.py:116-138]().
2. Falls back to locating the last standalone valid letter with word boundaries [omlx/eval/base.py:141-146]().
3. Inspects ASCII word characters (`re.ASCII`) to properly capture choices directly adjacent to CJK text (e.g., `答案是B`) [omlx/eval/base.py:155-161]().

### Specialized Code Extraction
For programming evaluations, `_extract_last_code_block` filters out scratchpad reasoning:
* Prioritizes fenced ` ```python ` blocks [omlx/eval/base.py:174-177]().
* Falls back to generic markdown code blocks [omlx/eval/base.py:180-182]().
* Employs line-by-line keyword matching (`def`, `class`, `import`) if no markdown fences are present [omlx/eval/base.py:185-197]().

### Thinking Tag Handling and Stratified Sampling
For reasoning models, the framework handles internal `<think>` blocks and scales token limits (`THINKING_MIN_TOKENS` to `THINKING_MAX_TOKENS`) when `enable_thinking` is active [omlx/eval/base.py:14-16](). For large datasets, stratified or deterministic sampling ensures quick evaluations retain balanced subject distributions [omlx/eval/datasets.py:1-24]().

Sources: [omlx/eval/base.py:116-197](), [omlx/eval/datasets.py:1-24](), [tests/test_eval.py:23-54]()

---

# Page: LiveCodeBench and Code Execution

# LiveCodeBench and Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/accuracy_benchmark.py](omlx/admin/accuracy_benchmark.py)
- [omlx/eval/__init__.py](omlx/eval/__init__.py)
- [omlx/eval/arc.py](omlx/eval/arc.py)
- [omlx/eval/base.py](omlx/eval/base.py)
- [omlx/eval/humaneval.py](omlx/eval/humaneval.py)
- [omlx/eval/livecodebench.py](omlx/eval/livecodebench.py)
- [omlx/eval/mbpp.py](omlx/eval/mbpp.py)
- [omlx/eval/winogrande.py](omlx/eval/winogrande.py)
- [tests/test_accuracy_benchmark.py](tests/test_accuracy_benchmark.py)
- [tests/test_eval.py](tests/test_eval.py)
- [tests/test_eval_worker_pool.py](tests/test_eval_worker_pool.py)

</details>



This page documents the integration of **LiveCodeBench (LCB)** and complementary code-generation benchmarks (`HumanEvalBenchmark`, `MBPPBenchmark`) within oMLX. It details the sandboxed execution environment used to safely evaluate model-generated code, the resource limiting mechanisms, code extraction strategies, and data flows bridging natural language prompts to executable code entities.

## Overview and Architecture

LiveCodeBench evaluates model code generation capabilities using competitive programming problems [omlx/eval/livecodebench.py:2-6](). Unlike text-only knowledge benchmarks, LCB and related benchmarks require executing model output against test cases to determine functional correctness [omlx/eval/livecodebench.py:189-192](). oMLX handles this via `LiveCodeBenchBenchmark`, which inherits from `BaseBenchmark` and coordinates dataset loading, prompt structuring, and secure subprocess execution [omlx/eval/livecodebench.py:144-153]().

### Key Components

| Class / Function | Role |
|:---|:---|
| `LiveCodeBenchBenchmark` | Manages LCB dataset parsing, prompt formatting, and test case evaluation [omlx/eval/livecodebench.py:144-253](). |
| `HumanEvalBenchmark` | Evaluates function completion tasks against bundled unit tests [omlx/eval/humaneval.py:114-161](). |
| `MBPPBenchmark` | Evaluates Python problem-solving using assertion-based test suites [omlx/eval/mbpp.py:107-171](). |
| `_execute_code` | Manages temporary file creation, subprocess execution, and timeout handling [omlx/eval/livecodebench.py:103-142](). |
| `_set_resource_limits` | Enforces OS-level memory and CPU ceilings via `resource.setrlimit` [omlx/eval/livecodebench.py:67-76](). |

Sources: [omlx/eval/livecodebench.py:2-154](), [omlx/eval/base.py:55-71]()

---

## Sandboxed Code Execution Environment

Because code execution involves running model-generated Python scripts on the host machine, oMLX implements defense-in-depth security mitigations within `_execute_code` and `_set_resource_limits` [omlx/eval/livecodebench.py:8-11]().

### Resource Limits and Isolation
*   **Timeouts:** Execution is bound by `EXEC_TIMEOUT_SECONDS` (30 seconds for LiveCodeBench, 15 seconds for HumanEval/MBPP) [omlx/eval/livecodebench.py:31](), [omlx/eval/humaneval.py:29](), [omlx/eval/mbpp.py:27]().
*   **Memory Restrictions:** Process address space (`RLIMIT_AS`) is restricted to 256 MB (`EXEC_MEMORY_LIMIT_BYTES`) to prevent memory exhaustion [omlx/eval/livecodebench.py:32](), [omlx/eval/livecodebench.py:70]().
*   **CPU Limits:** `RLIMIT_CPU` is set to the timeout duration plus a 5-second buffer [omlx/eval/livecodebench.py:74]().
*   **Environment Scrubbing:** Subprocesses execute with an explicit, minimal environment containing standard `PATH` paths (`/usr/bin:/usr/local/bin`), `LANG`, and `HOME` redirected to `/tmp` [omlx/eval/livecodebench.py:123-127]().

Sources: [omlx/eval/livecodebench.py:30-142]()

---

## Verification Logic and Code Extraction

The evaluation pipeline translates raw model responses into executable scripts through extraction helpers and test wrappers.

### Code Extraction
Models frequently wrap code in markdown blocks or include explanatory text. `_extract_code` in `livecodebench.py` and `_extract_last_code_block` in `base.py` search for ```python ... ``` blocks, falling back to line-by-line inspection if necessary [omlx/eval/livecodebench.py:35-64](), [omlx/eval/base.py:166-197]().

### Verification Wrappers
*   **LiveCodeBench:** Wraps solutions using `_functional_script`, injecting type imports (`_FUNCTIONAL_PREAMBLE`), instantiating `Solution()`, and checking assertions against public test case inputs and outputs [omlx/eval/livecodebench.py:80-100]().
*   **HumanEval:** Combines generated code snippets with test suites and invokes `check(entry_point)` [omlx/eval/humaneval.py:114-128]().
*   **MBPP:** Concatenates setup code, model solution, and `test_list` assertions into a temporary execution script [omlx/eval/mbpp.py:70-76]().

Sources: [omlx/eval/livecodebench.py:35-142](), [omlx/eval/humaneval.py:114-159](), [omlx/eval/mbpp.py:70-105]()

---

## Data Flow Diagrams

The following diagrams illustrate the transition from Natural Language Space (dataset items and prompts) to Code Entity Space (execution and verification).

Title: LiveCodeBench Execution Data Flow
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["livecodebench.jsonl"] -- "load_dataset" --> B["LiveCodeBenchBenchmark.format_prompt"]
        B -- "messages" --> C["BatchedEngine.chat"]
    end

    subgraph "Code_Entity_Space"
        C -- "response.text" --> D["_extract_code"]
        D -- "python_code" --> E["_execute_code"]
        
        subgraph "Sandbox_Subprocess"
            E -- "tempfile.NamedTemporaryFile" --> F["preexec_fn=_set_resource_limits"]
            F -- "resource.setrlimit" --> G["subprocess.run"]
        end
        
        G -- "stdout/stderr" --> H["LiveCodeBenchBenchmark.check_answer"]
        H -- "bool" --> I["QuestionResult"]
    end
```
Sources: [omlx/eval/livecodebench.py:30-142](), [omlx/eval/base.py:20-39]()

Title: Code Benchmark Verification Pipeline
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        PN["Dataset Item"] --> FP["BaseBenchmark.format_prompt"]
        FP --> EN["Engine.chat"]
    end

    subgraph "Code_Entity_Space"
        EN --> EX["_extract_code"]
        EX --> WR["_functional_script"]
        
        subgraph "Execution_Backend"
            WR --> EC["_execute_code"]
            EC --> CK["LiveCodeBenchBenchmark.check_answer"]
        end
    end
```
Sources: [omlx/eval/livecodebench.py:88-142](), [omlx/eval/base.py:55-102]()

---

## Benchmark Orchestration and Data Structures

Accuracy runs are managed asynchronously via the admin orchestration module (`omlx/admin/accuracy_benchmark.py`), which queues runs, coordinates worker limits via `batch_size`, and records outcomes into structured telemetry records [omlx/admin/accuracy_benchmark.py:31-77]().

### Data Structures
*   `QuestionResult`: Captures evaluation metadata for individual questions, including `correct`, `expected`, `predicted`, `raw_response`, and execution duration (`time_seconds`) [omlx/eval/base.py:20-39]().
*   `BenchmarkResult`: Aggregates suite-level metrics such as `accuracy`, `total_questions`, `correct_count`, and category breakdowns [omlx/eval/base.py:42-53]().

Sources: [omlx/eval/base.py:20-53](), [omlx/admin/accuracy_benchmark.py:31-140]()

---

# Page: Distributed Cluster Inference

# Distributed Cluster Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cluster/inference_worker.py](omlx/cluster/inference_worker.py)
- [omlx/cluster/launch.py](omlx/cluster/launch.py)
- [omlx/cluster/liveness.py](omlx/cluster/liveness.py)
- [omlx/cluster/node_role.py](omlx/cluster/node_role.py)
- [omlx/cluster/routes.py](omlx/cluster/routes.py)
- [omlx/cluster/runtime.py](omlx/cluster/runtime.py)
- [omlx/cluster/ssh_keys.py](omlx/cluster/ssh_keys.py)
- [omlx/engine/distributed.py](omlx/engine/distributed.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cluster_discovery.py](tests/test_cluster_discovery.py)
- [tests/test_cluster_engine_pool.py](tests/test_cluster_engine_pool.py)
- [tests/test_cluster_inference_worker.py](tests/test_cluster_inference_worker.py)
- [tests/test_cluster_interpreter_parity.py](tests/test_cluster_interpreter_parity.py)
- [tests/test_cluster_launch.py](tests/test_cluster_launch.py)
- [tests/test_cluster_liveness.py](tests/test_cluster_liveness.py)
- [tests/test_cluster_routes.py](tests/test_cluster_routes.py)
- [tests/test_cluster_runtime_version_source.py](tests/test_cluster_runtime_version_source.py)
- [tests/test_cluster_ssh_keys.py](tests/test_cluster_ssh_keys.py)
- [tests/test_distributed_engine.py](tests/test_distributed_engine.py)
- [tests/test_thinking_budget.py](tests/test_thinking_budget.py)

</details>



oMLX provides a high-performance distributed inference system capable of pooling resources across multiple Apple Silicon Macs and heterogeneous environments containing both Mac and NVIDIA nodes. By leveraging **Pipeline Parallelism** and **Tensor Parallelism**, oMLX allows users to serve large language models that exceed the memory capacity of a single machine [omlx/engine/distributed.py:2-22]().

The system is designed for ease of use, featuring SSH-based peer discovery, automatic memory-aware shard planner routing [omlx/cluster/planner.py:93-106](), and a unified API proxy (`DistributedBatchedEngine`) that makes a cluster appear as a single local engine to client applications [omlx/engine/distributed.py:2-3]().

### Core Components

The distributed architecture relies on a coordinator-worker model where a single node acts as the API gateway and supervisor, while others contribute compute and memory via remote ranks [omlx/cluster/launch.py:2-40]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Coordinator Proxy** | `DistributedBatchedEngine` | Exposes the OpenAI/Anthropic API and manages cluster job lifecycle [omlx/engine/distributed.py:2-17](). |
| **Job Supervisor** | `DistributedJobSupervisor` | Manages SSH connections, monitors rank health, and handles process cleanup [omlx/cluster/launch.py:2-30](). |
| **Inference Worker** | `omlx.cluster.inference_worker` | The rank process running on each node that executes local layers [omlx/cluster/inference_worker.py:2-41](). |
| **Fabric Probe** | `run_cuda_fabric_probe` | Validates high-speed interconnects (NCCL/RDMA) for NVIDIA nodes [omlx/cluster/launch.py:72-76](). |

**Sources:**
- [omlx/engine/distributed.py:2-17]()
- [omlx/cluster/launch.py:2-40]()
- [omlx/cluster/inference_worker.py:2-41]()

---

### Distributed Architecture Overview

The following diagram bridges natural language descriptions to code entities, illustrating how `DistributedBatchedEngine` orchestrates communication between the coordinator and remote ranks using `DistributedJobSupervisor` and `inference_worker.py`.

#### Cluster Execution Flow
```mermaid
graph TD
    subgraph "CoordinatorNode"
        API["FastAPI /v1/chat/completions"] --> DBE["DistributedBatchedEngine"]
        DBE --> DS["DistributedJobSupervisor"]
        DS --> SSH["ssh_policy.py"]
    end

    subgraph "WorkerNodeA"
        SSH -- "launch rank" --> IW0["inference_worker.py (Rank 0)"]
        IW0 -- "Ring/NCCL" --> IW1
    end

    subgraph "WorkerNodeB"
        IW1["inference_worker.py (Rank 1)"]
    end

    DBE -- "HTTP Proxy" --> IW0
    IW0 -- "Tokens" --> DBE
```
**Sources:**
- [omlx/engine/distributed.py:172-200]()
- [omlx/cluster/launch.py:60-91]()
- [omlx/cluster/inference_worker.py:53-89]()

---

### Cluster Architecture and Setup
oMLX uses a pipeline-parallel architecture where model layers are distributed across available nodes [omlx/cluster/planner.py:93-106](). Peer discovery is handled via Bonjour (mDNS) or manual SSH target configuration [omlx/cluster/discovery.py:58-62](). The system ensures that all nodes run compatible versions of `omlx`, `mlx`, and `python` before initiating a job [omlx/cluster/launch.py:26-30]().

**Key Features:**
- **SSH-based Deployment:** No permanent agent is required on worker nodes; oMLX stages the necessary worker code via SSH [omlx/cluster/launch.py:2-40]().
- **Rank Assignment:** The coordinator assigns specific layer ranges to each node based on their available unified memory [omlx/cluster/planner.py:93-106]().
- **Liveness Monitoring:** A `PeerWatchdog` monitors the health of all ranks, ensuring the cluster fails closed if a node becomes unreachable [omlx/cluster/liveness.py:31-35]().

For details, see [Cluster Architecture and Setup](#14.1).

**Sources:**
- [omlx/cluster/launch.py:26-40]()
- [omlx/cluster/inference_worker.py:24-31]()
- [omlx/cluster/liveness.py:31-35]()

---

### Cluster Planning and Tensor Strategies
Before loading a model, oMLX performs a dry run using `ShardPlan` to determine the optimal distribution of weights [omlx/cluster/planner.py:93-106](). This process reads the `safetensors` headers to calculate exact memory requirements.

**Planning Strategies:**
- **Unequal Pipeline Parallelism:** Automatically balances layers across Macs with different RAM capacities (`plan_unequal_pipeline`) [omlx/cluster/planner.py:100-102]().
- **Tensor Parallelism (TP):** For very large models, layers can be split across nodes to reduce per-node memory pressure and latency.
- **Performance Profiles:** The planner accounts for interconnect bandwidth to minimize pipeline bubbles [omlx/cluster/routes.py:88-92]().

For details, see [Cluster Planning and Tensor Strategies](#14.2).

**Sources:**
- [omlx/cluster/routes.py:88-92]()
- [omlx/cluster/planner.py:93-106]()
- [tests/test_cluster_launch.py:37-52]()

---

### Heterogeneous Mac + NVIDIA Clusters
oMLX supports mixed-hardware clusters by integrating an **MLX Ring** compatibility path [omlx/cluster/routes.py:41-45](). While Apple Silicon nodes use MLX's native collective communication, NVIDIA nodes are bootstrapped into the cluster using a specialized CUDA worker bundle [omlx/cluster/worker_bundle.py:101]().

#### Heterogeneous Node Integration
```mermaid
graph LR
    subgraph "MacFleet"
        M0["inference_worker.py (Rank 0)"]
        M1["inference_worker.py (Rank 1)"]
    end

    subgraph "NVIDIAFleet"
        N2["CudaWorker (Rank 2)"]
        N3["CudaWorker (Rank 3)"]
    end

    M0 <--> M1
    M1 <--> N2
    N2 -- "run_cuda_fabric_probe / NCCL" --> N3

    style N2 stroke-dasharray: 5 5
    style N3 stroke-dasharray: 5 5
```

**Key Features:**
- **CUDA Worker Bootstrap:** The coordinator generates a one-time join command via `build_cuda_join_command` that installs a minimal `omlx` runtime [omlx/cluster/worker_bundle.py:101]().
- **NCCL Fabric Probing:** The system uses `run_cuda_fabric_probe` to verify that NVIDIA nodes have sufficient peer-to-peer bandwidth for efficient inference [omlx/cluster/launch.py:72-76]().
- **Unified Model Pool:** The engine pool treats the entire cluster as a single logical entity, allowing for seamless model unloading and switching [omlx/cluster/routes.py:83-87]().

For details, see [Heterogeneous Mac + NVIDIA Clusters](#14.3).

**Sources:**
- [omlx/cluster/launch.py:72-76]()
- [omlx/cluster/routes.py:83-87]()
- [omlx/cluster/worker_bundle.py:101]()

---

### Cluster Transport, Telemetry, and Control Plane
Distributed inference requires a robust control plane to handle configuration sync, link diagnostics, and real-time telemetry [omlx/cluster/routes.py:2-40](). oMLX implements a side-channel transport layer supporting RDMA and JACCL leases to maintain high-throughput synchronization across nodes [omlx/cluster/jaccl_lease.py:30-35]().

**Key Features:**
- **RDMA/JACCL Side Channel:** High-performance transport layer configured via `configure_link` and `assess_link` [omlx/cluster/transport.py:134-144]().
- **Control Plane Proxy:** Manages live runtime markers and incident logging across cluster ranks [omlx/cluster/routes.py:63-66]().
- **Prompt Snapshot Cache:** Coordinated cache clearance and distributed storage tracking across all nodes [omlx/cluster/staging.py:118-131]().

For details, see [Cluster Transport, Telemetry, and Control Plane](#14.4).

**Sources:**
- [omlx/cluster/routes.py:63-66]()
- [omlx/cluster/transport.py:134-144]()
- [omlx/cluster/staging.py:118-131]()

---

# Page: Cluster Architecture and Setup

# Cluster Architecture and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cluster/deployment.py](omlx/cluster/deployment.py)
- [omlx/cluster/discovery.py](omlx/cluster/discovery.py)
- [omlx/cluster/discovery_routes.py](omlx/cluster/discovery_routes.py)
- [omlx/cluster/inference_worker.py](omlx/cluster/inference_worker.py)
- [omlx/cluster/launch.py](omlx/cluster/launch.py)
- [omlx/cluster/liveness.py](omlx/cluster/liveness.py)
- [omlx/cluster/node_role.py](omlx/cluster/node_role.py)
- [omlx/cluster/pairing.py](omlx/cluster/pairing.py)
- [omlx/cluster/pairing_routes.py](omlx/cluster/pairing_routes.py)
- [omlx/cluster/pairing_session.py](omlx/cluster/pairing_session.py)
- [omlx/cluster/registry.py](omlx/cluster/registry.py)
- [omlx/cluster/routes.py](omlx/cluster/routes.py)
- [omlx/cluster/runtime.py](omlx/cluster/runtime.py)
- [omlx/cluster/ssh_keys.py](omlx/cluster/ssh_keys.py)
- [omlx/engine/distributed.py](omlx/engine/distributed.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cluster_deployment.py](tests/test_cluster_deployment.py)
- [tests/test_cluster_discovery.py](tests/test_cluster_discovery.py)
- [tests/test_cluster_discovery_routes.py](tests/test_cluster_discovery_routes.py)
- [tests/test_cluster_engine_pool.py](tests/test_cluster_engine_pool.py)
- [tests/test_cluster_inference_worker.py](tests/test_cluster_inference_worker.py)
- [tests/test_cluster_interpreter_parity.py](tests/test_cluster_interpreter_parity.py)
- [tests/test_cluster_launch.py](tests/test_cluster_launch.py)
- [tests/test_cluster_liveness.py](tests/test_cluster_liveness.py)
- [tests/test_cluster_pairing.py](tests/test_cluster_pairing.py)
- [tests/test_cluster_pairing_session.py](tests/test_cluster_pairing_session.py)
- [tests/test_cluster_routes.py](tests/test_cluster_routes.py)
- [tests/test_cluster_runtime_version_source.py](tests/test_cluster_runtime_version_source.py)
- [tests/test_cluster_seams.py](tests/test_cluster_seams.py)
- [tests/test_cluster_ssh_keys.py](tests/test_cluster_ssh_keys.py)
- [tests/test_cluster_ui_integration.py](tests/test_cluster_ui_integration.py)
- [tests/test_cluster_v2_discovery.py](tests/test_cluster_v2_discovery.py)
- [tests/test_distributed_engine.py](tests/test_distributed_engine.py)
- [tests/test_thinking_budget.py](tests/test_thinking_budget.py)

</details>



## Purpose and Scope

This page documents oMLX's pipeline-parallel distributed architecture for distributing model layers across multiple Apple Silicon devices and heterogeneous (Mac + NVIDIA) cluster topologies. It covers peer discovery, cryptographic pairing, SSH-based rank orchestration, and the `DistributedBatchedEngine` coordinator proxy.

Sources: [omlx/cluster/launch.py:1-40](), [omlx/engine/distributed.py:1-50](), [omlx/cluster/pairing.py:1-33]()

---

## System Architecture and Data Flow

The cluster operates on a **Coordinator-Worker** model. Rank 0 acts as the Coordinator, hosting the API entry point and coordinating distributed execution, while Workers (Ranks 1–N) host specific model layer shards.

### Distributed Request Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant API as "FastAPI"
    participant Proxy as "DistributedBatchedEngine"
    participant Supervisor as "DistributedJobSupervisor"
    participant R0 as "Coordinator"
    participant R1 as "Worker"

    Client->>API: POST /v1/chat/completions
    API->>Proxy: generate()
    Note over Proxy, Supervisor: Supervisor monitors tunnels
    Proxy->>R0: HTTP Request
    Note over R0, R1: Ring / JACCL Collective
    R0-->>R1: Forward Activations
    R1-->>R0: Return Activations
    R0-->>Proxy: SSE Token Stream
    Proxy-->>API: Yield GenerationOutput
    API-->>Client: HTTP Stream Response
```
Sources: [omlx/engine/distributed.py:111-200](), [omlx/cluster/launch.py:1-40](), [omlx/cluster/routes.py:126-150]()

---

## Peer Discovery and Pairing

oMLX automates cluster formation via Bonjour advertising and an authenticated pairing flow using slow-derived code verifiers.

### Cryptographic Pairing and Key Management
1. **Pairing Code Generation**: The joiner exposes a 6-digit zero-padded code (`generate_pairing_code`) [omlx/cluster/pairing.py:117-120]().
2. **Verifier Binding**: The joiner posts its identity and a slow PBKDF2-HMAC-SHA256 verifier bound to its node ID and SSH keys (`pairing_code_hash`) [omlx/cluster/pairing.py:129-155]().
3. **Cluster Key Wrapping**: Upon approval, a 32-byte `cluster_key` is encrypted using a key derived from the pairing code (`wrap_cluster_key`) [omlx/cluster/pairing.py:163-184]().
4. **SSH Trust Setup**: Symmetric SSH TOFU enrollment is established using isolated `omlx_cluster` Ed25519 identity files [omlx/cluster/ssh_keys.py:25-45]().

### Peer Discovery Entities

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| Network Scan | `discover_all_peers` | `omlx/cluster/discovery.py` |
| Key Pair Creation | `generate_ssh_key_pair` | `omlx/cluster/ssh_keys.py` |
| Topology Contract | `ClusterDeployment` | `omlx/cluster/deployment.py` |
| Pairing Manager | `PairingManager` | `omlx/cluster/pairing.py` |

Sources: [omlx/cluster/pairing.py:1-196](), [omlx/cluster/discovery.py:1-62](), [omlx/cluster/deployment.py:33-56]()

---

## Rank Assignment and Launching

Once topology is planned, the Coordinator supervises the execution of `inference_worker` processes across ranks.

### Supervisor and Launch Lifecycle

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reserve Ports"] --> B["Verify Peers"]
        B --> C["Sign Deployment Contract"]
        C --> D["Spawn Worker Ranks"]
    end

    subgraph "Code Entity Space"
        E["_available_launch_ports()"] --> F["preflight_remote_hosts()"]
        F --> G["ClusterDeployment"]
        G --> H["DistributedJobSupervisor"]
        H --> I["inference_worker.py"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
    H -.-> I
```
Sources: [omlx/cluster/launch.py:126-220](), [omlx/cluster/inference_worker.py:1-40](), [omlx/cluster/deployment.py:23-56]()

---

## DistributedBatchedEngine Proxy

The `DistributedBatchedEngine` coordinates distributed execution as a `BaseEngine`-compatible proxy [omlx/engine/distributed.py:1-43]().

### Key Responsibilities
- **HTTP Proxying**: Communicates with Rank 0's private server via `httpx.AsyncClient` [omlx/engine/distributed.py:50-54]().
- **Peer Health TTL**: Binds health checks to a 10.0-second TTL to bound cluster stall latency (`_PEER_HEALTH_TTL`) [omlx/engine/distributed.py:47-51]().
- **Reasoning Effort Fallback**: Inspects rank rejections and adapts unsupported `reasoning_effort` parameters reactively at the HTTP boundary (`_reasoning_effort_retry_payloads`) [omlx/engine/distributed.py:73-139]().
- **Inactivity Timeouts**: Enforces finite read timeouts (`OMLX_DISTRIBUTED_REQUEST_READ_TIMEOUT`) to prevent hanging requests when communication links fail [omlx/engine/distributed.py:183-207]().

Sources: [omlx/engine/distributed.py:28-207]()

---

## Cluster Admin and Diagnostics

The cluster exposes authenticated administrative endpoints for diagnostics, health reporting, and heterogeneous worker enrollment [omlx/cluster/routes.py:1-156]().

### Diagnostic Routes

| Endpoint | Description | Implementation Reference |
| :--- | :--- | :--- |
| `POST /admin/api/cluster/ssh-key/generate` | Generates cluster SSH identity keys | [omlx/cluster/routes.py:61-88]() |
| `POST /admin/api/cluster/pair/request` | Initiates pairing join request | [omlx/cluster/pairing.py:170-174]() |
| `GET /admin/api/cluster/status` | Returns node runtime and hardware status | [omlx/cluster/routes.py:24-46]() |

Sources: [omlx/cluster/routes.py:1-156](), [omlx/cluster/pairing.py:1-196]()

---

# Page: Cluster Planning and Tensor Strategies

# Cluster Planning and Tensor Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cluster/catalogue.py](omlx/cluster/catalogue.py)
- [omlx/cluster/memory_guard.py](omlx/cluster/memory_guard.py)
- [omlx/cluster/models.py](omlx/cluster/models.py)
- [omlx/cluster/pipeline_compat.py](omlx/cluster/pipeline_compat.py)
- [omlx/cluster/pipeline_smoke_worker.py](omlx/cluster/pipeline_smoke_worker.py)
- [omlx/cluster/planner.py](omlx/cluster/planner.py)
- [omlx/cluster/prefill_guard.py](omlx/cluster/prefill_guard.py)
- [omlx/cluster/probe.py](omlx/cluster/probe.py)
- [omlx/cluster/progressive_loading.py](omlx/cluster/progressive_loading.py)
- [omlx/cluster/staging.py](omlx/cluster/staging.py)
- [omlx/cluster/tensor_strategies.py](omlx/cluster/tensor_strategies.py)
- [tests/qwen35_pipeline_worker.py](tests/qwen35_pipeline_worker.py)
- [tests/test_cluster_hybrid_kv.py](tests/test_cluster_hybrid_kv.py)
- [tests/test_cluster_kv_reservation.py](tests/test_cluster_kv_reservation.py)
- [tests/test_cluster_memory_guard.py](tests/test_cluster_memory_guard.py)
- [tests/test_cluster_planner.py](tests/test_cluster_planner.py)
- [tests/test_cluster_prefill_guard.py](tests/test_cluster_prefill_guard.py)
- [tests/test_cluster_probe.py](tests/test_cluster_probe.py)
- [tests/test_cluster_progressive_loading.py](tests/test_cluster_progressive_loading.py)
- [tests/test_cluster_remote_planning.py](tests/test_cluster_remote_planning.py)
- [tests/test_cluster_staging.py](tests/test_cluster_staging.py)
- [tests/test_cluster_tensor_strategies.py](tests/test_cluster_tensor_strategies.py)
- [tests/test_qwen35_pipeline_forward.py](tests/test_qwen35_pipeline_forward.py)

</details>



This wiki page documents the distributed inference planning subsystem in oMLX. It covers the safetensors-header-based shard planner, memory-budget allocation across unequal ranks, progressive parameter loading, performance-aware rebalancing, and architecture-specific tensor parallelism strategies.

## Safetensors-Header Shard Planning and Progressive Loading

The cluster planner determines how to split a model across multiple nodes without loading the full model into memory on the coordinator. It achieves this by inspecting the `safetensors` header and `config.json` to build a `ModelLayout` [omlx/cluster/planner.py:93-118]().

### Layout Discovery Logic
1.  **Metadata Extraction**: The planner reads the first 8 bytes of a `.safetensors` file to determine the header size, then parses the JSON header to map tensor names to their byte sizes [omlx/cluster/staging.py:94-106]().
2.  **Layer Identification**: It uses regular expression patterns (`_LAYER`) to identify transformer layers and group their associated weights [omlx/cluster/staging.py:35-35](), [omlx/cluster/staging.py:108-125]().
3.  **MTP Trimming**: For models with Multi-Token Prediction (MTP) heads (like DeepSeek-V3), the planner uses `num_hidden_layers` from `config.json` to distinguish between decoder layers and auxiliary heads, preventing incorrect pipeline stage boundaries [tests/test_cluster_planner.py:101-125]().

### Progressive Parameter Materialization
To prevent memory spikes when initializing ranks, `progressive_sharded_load` and `materialize_parameters_progressively` load fixed weights once and transformer layers one index at a time, invoking `mx.eval()` and `mx.clear_cache()` incrementally [omlx/cluster/progressive_loading.py:29-71](), [omlx/cluster/progressive_loading.py:74-85]().

```mermaid
graph TD
    A["ModelDirectory (\"model_path\")"] --> B["index_shards()"]
    B --> C["ShardInfo collection"]
    C --> D["ModelLayout (\"planner.py\")"]
    D --> E["plan_unequal_pipeline()"]
    E --> F["PipelineAssignment sequence"]
    F --> G["progressive_sharded_load()"]
    G --> H["materialize_parameters_progressively()"]

    subgraph "Code Entity Space"
    B
    D
    E
    G
    H
    end
```
*Diagram 1: Mapping high-level cluster staging and shard planning to concrete functions in `omlx.cluster.planner`, `omlx.cluster.staging`, and `omlx.cluster.progressive_loading`.*

**Sources:** [omlx/cluster/planner.py:93-118](), [omlx/cluster/staging.py:35-125](), [omlx/cluster/progressive_loading.py:29-85](), [tests/test_cluster_planner.py:101-125]()

## Memory-Budget Allocation Across Unequal Ranks

oMLX distinguishes between resident weight memory (`stage_budget`) and transient loading peaks (`admission_budget`) [omlx/cluster/memory_guard.py:16-46](). Planning for weights alone is insufficient; a plan that fits weights but ignores KV cache will fail on the first long prompt [omlx/cluster/planner.py:32-34]().

### Memory Guard Tiers
The system defines strict guard tiers via `normalize_memory_guard_tier`:
*   **Headless**: Admits at ~90% of the Mac's memory ceiling [omlx/cluster/memory_guard.py:99-104]().
*   **Workstation**: Admits at ~65%, leaving room for interactive GUI workloads [omlx/cluster/planner.py:51-51]().
*   **Aggressive**: Admits at ~95% [omlx/cluster/memory_guard.py:102-102]().
*   **Custom**: Allows explicit operator overrides [omlx/cluster/planner.py:39-39]().

### KV Cache Reservation
The planner calculates `kv_bytes_per_token_per_layer` to reserve capacity for full context windows [omlx/cluster/planner.py:110-110]().
*   **Standard Attention**: Calculated as `num_kv_heads * head_dim * 2 (K/V) * 2 (bytes)` [tests/test_cluster_hybrid_kv.py:26-28]().
*   **Hybrid Stacks (Qwen3.5 / Bailing Hybrid)**: Interleaves linear attention layers that do not grow KV caches, scaling reservations down by the exact ratio of full-attention layers [tests/test_cluster_hybrid_kv.py:24-31]().

**Sources:** [omlx/cluster/planner.py:32-110](), [omlx/cluster/memory_guard.py:16-104](), [tests/test_cluster_hybrid_kv.py:24-31]()

## Performance-Aware Rebalancing

When performance profiles (`NodePerformanceProfile`) are available, the planner shifts layers from slower nodes to faster nodes to minimize the total pipeline bubble.

| Strategy | Goal | Constraint |
| :--- | :--- | :--- |
| **Arithmetic Split** | Equal weight distribution | None |
| **Performance Rebalance** | Equalize compute time per stage | Must not exceed `capacity_bytes` including KV cache [omlx/cluster/planner.py:843-855]() |

**Sources:** [omlx/cluster/planner.py:823-860]()

## Tensor Parallelism Strategies

For large models, oMLX supports sharding layers across multiple nodes (Tensor Parallelism) alongside Pipeline Parallelism.

### Strategy Registry
The system uses `TensorStrategy` registry objects to partition specific architectures [omlx/cluster/tensor_strategies.py:21-26]().
*   **Native Sharding**: Managed by `_native_layerwise_shard`, which temporarily exposes single layers to evaluate architecture-native `shard()` implementations safely [omlx/cluster/tensor_strategies.py:143-184]().
*   s**Custom Adapters**: Registered for architectures with complex sharding topologies (`QWEN3_NEXT`, `NEMOTRON_H`, `GLM5_NEXT`, `MINISTRAL3`, `MUSE_SPARK`) [omlx/cluster/tensor_strategies.py:46-75]().

```mermaid
graph TD
    A["User Prompt / Model Load"] --> B["tensor_strategies.py: supports_model_type()"]
    B -->|Native| C["tensor_strategies.py: _native_layerwise_shard()"]
    B -->|Custom Adapter| D["tensor_strategies.py: _ADAPTERS registry"]
    C --> E["memory_guard.py: LoadMemoryWatchdog"]
    D --> E
    E --> F["prefill_guard.py: RankPrefillGuard"]

    subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    end
```
*Diagram 2: Bridging tensor-parallel sharding selection, dynamic memory watching, and prefill guard enforcement to their corresponding codebase implementations.*

**Sources:** [omlx/cluster/tensor_strategies.py:21-184](), [omlx/cluster/memory_guard.py:16-46](), [omlx/cluster/prefill_guard.py:109-115]()

## Rank Prefill Guard

The `RankPrefillGuard` prevents collective "desync" hangs where one rank OOMs during prefill while others continue [omlx/cluster/prefill_guard.py:2-23]().
1.  **Local Check**: `rank_monitor` instantiates a `MemoryMonitor` calibrated specifically to the tensor-parallel shard and pipeline layer slice owned by that rank [omlx/cluster/prefill_guard.py:37-48]().
2.  **Collective Enforcement**: Each rank evaluates prompt token growth against its local `ceiling_bytes` before entering model execution collectives, raising `PrefillMemoryExceededError` cleanly upon violation [omlx/cluster/prefill_guard.py:136-176]().

**Sources:** [omlx/cluster/prefill_guard.py:37-176](), [tests/test_cluster_prefill_guard.py:137-147]()

---

# Page: Heterogeneous Mac + NVIDIA Clusters

# Heterogeneous Mac + NVIDIA Clusters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/experimental/heterogeneous-cluster.md](docs/experimental/heterogeneous-cluster.md)
- [omlx/cluster/cuda_worker_bootstrap.py](omlx/cluster/cuda_worker_bootstrap.py)
- [omlx/patches/mlx_vlm_inkling_compat/__init__.py](omlx/patches/mlx_vlm_inkling_compat/__init__.py)
- [omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/config.py](omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/config.py)
- [omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/inkling.py](omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/inkling.py)
- [omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/language.py](omlx/patches/mlx_vlm_inkling_compat/vendor/mlx_vlm/models/inkling/language.py)
- [omlx/patches/mlx_vlm_mtp/inkling_vlm_runtime.py](omlx/patches/mlx_vlm_mtp/inkling_vlm_runtime.py)
- [tests/test_cluster_worker_bundle.py](tests/test_cluster_worker_bundle.py)
- [tests/test_inkling_vlm_mtp.py](tests/test_inkling_vlm_mtp.py)
- [tests/test_mlx_vlm_inkling_compat.py](tests/test_mlx_vlm_inkling_compat.py)

</details>



oMLX supports heterogeneous distributed inference by bridging Apple Silicon (Metal) and NVIDIA (CUDA) hardware into a unified logical model pool. While the primary cluster architecture is optimized for multi-Mac environments using the **MLX Ring** protocol [docs/experimental/heterogeneous-cluster.md:84-88](), heterogeneous support introduces a compatibility path that allows NVIDIA nodes to act as high-performance workers within an MLX-managed cluster [docs/experimental/heterogeneous-cluster.md:9-16]().

## Architecture Overview

In a heterogeneous configuration, the cluster consists of a Coordinator (typically an Apple Silicon Mac) and one or more Workers (Mac or NVIDIA). The system uses a multi-transport approach to maintain performance across different hardware backends:

1.  **MLX Ring Backend:** Uses TCP sockets and serves as the common transport available to both Metal and CUDA ranks [docs/experimental/heterogeneous-cluster.md:84-88]().
2.  **NCCL Backend:** Used for high-performance CUDA-to-CUDA communication in multi-GPU NVIDIA nodes or clustered supernodes [docs/experimental/heterogeneous-cluster.md:89-93]().
3.  **Cross-Platform Bridge:** A compatibility layer that handles tensor exchange between Metal and CUDA buffers during pipeline parallel execution [docs/experimental/heterogeneous-cluster.md:9-16]().

### Unified Model Pool
The engine pool manages models as if they were local, while distributed engine proxies handle remote communications [docs/experimental/heterogeneous-cluster.md:38-48](). The shard planner determines how model layers are distributed based on the detected VRAM and compute capacity of each node, regardless of its hardware architecture [docs/experimental/heterogeneous-cluster.md:21-30]().

Sources: [docs/experimental/heterogeneous-cluster.md:7-48]()

## CUDA Worker Bootstrap

NVIDIA nodes running Linux (such as DGX Spark or custom server configurations) are integrated into the cluster through a specialized standalone bootstrap script [omlx/cluster/cuda_worker_bootstrap.py:3-8]().

### The Join Command
The Coordinator generates a one-time enrollment command via the Admin Dashboard [omlx/admin/templates/dashboard/_cluster.html:101-102](). This command is a signed shell script that performs the following steps:
*   **System Validation:** Verifies a compatible Linux/Debian/Ubuntu environment and required system tools [omlx/cluster/cuda_worker_bootstrap.py:174-176]().
*   **Environment Setup:** Creates a virtual environment at `/opt/omlx-cluster-worker` and installs pinned dependencies including `mlx==0.32.4`, `mlx-cuda-13==0.32.4`, and `openai-harmony` [omlx/cluster/cuda_worker_bootstrap.py:32-62]().
*   **Identity Exchange:** Securely configures SSH authorized keys with strict host-source restrictions [omlx/cluster/cuda_worker_bootstrap.py:129-159]().

### Security and Isolation
The bootstrap process enforces strict security boundaries:
*   **Source Restriction:** The controller's SSH key is written to `authorized_keys` with a strict `from="IP"` restriction to block unauthorized access [tests/test_cluster_worker_bundle.py:115-135]().
*   **Digest Pinning:** The `cuda_worker_bootstrap.py` script verifies its own integrity and the downloaded source bundle using SHA-256 hashes before extraction [tests/test_cluster_worker_bundle.py:45-61]().

### Technical Entity Mapping: Bootstrap to Code

Title: CUDA Worker Enrollment Flow
```mermaid
graph TD
    subgraph "Coordinator (Mac)"
        A["Admin Dashboard"] -- "generateClusterCudaJoinCommand()" --> B["routes.py: build_cuda_join_command"]
        B -- "Signs" --> C["cuda_worker_bootstrap.py"]
    end

    subgraph "Worker (NVIDIA/Linux)"
        D["User Pastes Command"] -- "Executes" --> E["cuda_worker_bootstrap.py"]
        E -- "apt-get install" --> F["System Deps"]
        E -- "_request_json()" --> G["routes.py: /cluster/join/claim"]
        G -- "Returns" --> H["Enrollment Token"]
        E -- "_download()" --> I["worker_source_bundle()"]
        I -- "Extracts to" --> J["INSTALL_ROOT"]
    end
    
    C -. "Served via HTTP" .-> E
    H -. "Auth Bearer" .-> I
```
Sources: [omlx/cluster/cuda_worker_bootstrap.py:32-126](), [omlx/cluster/worker_bundle.py:11-17](), [tests/test_cluster_worker_bundle.py:20-43]()

Sources: [omlx/cluster/cuda_worker_bootstrap.py:3-191](), [tests/test_cluster_worker_bundle.py:20-61]()

## Fabric Probing and NCCL Compatibility

When multiple NVIDIA nodes are present, oMLX performs a fabric probe to determine optimal interconnect topographies.

### NCCL Fabric Probe
For clusters with multiple NVIDIA nodes, oMLX checks for NCCL availability to establish high-speed data paths [docs/experimental/heterogeneous-cluster.md:89-93](). 

**Data Flow: CUDA Fabric Verification**
1. Coordinator identifies nodes configured as CUDA peers [docs/experimental/heterogeneous-cluster.md:129-143]().
2. A fabric worker routine is dispatched to measure inter-node link latency and bandwidth [docs/experimental/heterogeneous-cluster.md:134-143]().
3. Results are reported back to the Coordinator to finalize cluster topology routing [docs/experimental/heterogeneous-cluster.md:21-30]().

Sources: [docs/experimental/heterogeneous-cluster.md:84-143]()

## Heterogeneous Runtime Parity

To prevent execution divergences where mixed hardware interprets tokenizers or model parameters differently, oMLX enforces strict environment verification during preflight checks.

### Version Matching Logic
The runtime verifier compares the local Coordinator environment against remote workers:
*   **Hard Mismatches:** Discrepancies in `omlx` package versions, core `mlx` bindings, or Python major versions halt deployment.
*   **Soft Warnings:** Minor runtime version variances generate operational warnings while permitting execution.

### Entity Interaction: Preflight and Launch

Title: Distributed Job Supervision Entities
```mermaid
sequenceDiagram
    participant C as DistributedJobSupervisor
    participant L as launch.py: build_mlx_launch_argv
    participant W as Worker (Remote)

    C->>L: Generate Launch Arguments
    L->>L: Choose API & Collective Ports
    Note over L: _available_launch_ports()
    L->>W: SSH Launch: omlx.cluster.inference_worker
    W->>C: OMLX_CLUSTER_EVENT: peer_lost (if fail)
    Note over C: _drain() events
    C->>C: Update failure_event
```
Sources: [docs/experimental/heterogeneous-cluster.md:21-30]()

Sources: [docs/experimental/heterogeneous-cluster.md:21-30]()

## Implementation Details

### Collective Port Reservation
For heterogeneous clusters, port allocation utilities reserve a contiguous span of ports mapped to `total_ips * connections_per_ip`. This ensures every node in the mixed-hardware cluster maintains isolated communication lanes for cross-node tensor transfers.

### Shard Planning
The hybrid planner distributes layers across the cluster adhering to two primary constraints:
1.  **VRAM Ceiling:** Respecting memory admission limits reported by both Metal and CUDA workers [docs/experimental/heterogeneous-cluster.md:55-76]().
2.  **Bandwidth Awareness:** Assigning compute-heavy layers to nodes linked via high-speed paths (such as NCCL over ConnectX-7 fabrics) [docs/experimental/heterogeneous-cluster.md:129-143]().

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `cuda_worker_bootstrap.py` | Standalone Linux bootstrap and dependency installer | [omlx/cluster/cuda_worker_bootstrap.py:1-62]() |
| `worker_source_bundle` | Packages runtime Python files for remote workers | [tests/test_cluster_worker_bundle.py:51-61]() |
| `ShardPlan` | Memory-budget-aware layer distribution planner | [docs/experimental/heterogeneous-cluster.md:21-30]() |

Sources: [omlx/cluster/cuda_worker_bootstrap.py:1-62](), [tests/test_cluster_worker_bundle.py:51-61](), [docs/experimental/heterogeneous-cluster.md:21-143]()

---

# Page: Cluster Transport, Telemetry, and Control Plane

# Cluster Transport, Telemetry, and Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/cluster/autoconfigure.py](omlx/cluster/autoconfigure.py)
- [omlx/cluster/control_plane.py](omlx/cluster/control_plane.py)
- [omlx/cluster/guidance.py](omlx/cluster/guidance.py)
- [omlx/cluster/jaccl_side_channel.py](omlx/cluster/jaccl_side_channel.py)
- [omlx/cluster/performance.py](omlx/cluster/performance.py)
- [omlx/cluster/prompt_snapshot_cache.py](omlx/cluster/prompt_snapshot_cache.py)
- [omlx/cluster/ssh_policy.py](omlx/cluster/ssh_policy.py)
- [omlx/cluster/system_socket_proxy.py](omlx/cluster/system_socket_proxy.py)
- [omlx/cluster/telemetry.py](omlx/cluster/telemetry.py)
- [omlx/cluster/transport.py](omlx/cluster/transport.py)
- [tests/test_cluster_autoconfigure.py](tests/test_cluster_autoconfigure.py)
- [tests/test_cluster_control_plane.py](tests/test_cluster_control_plane.py)
- [tests/test_cluster_guidance.py](tests/test_cluster_guidance.py)
- [tests/test_cluster_link_status.py](tests/test_cluster_link_status.py)
- [tests/test_cluster_prompt_snapshot_cache.py](tests/test_cluster_prompt_snapshot_cache.py)
- [tests/test_cluster_prompt_snapshot_integration.py](tests/test_cluster_prompt_snapshot_integration.py)
- [tests/test_cluster_ssh_policy.py](tests/test_cluster_ssh_policy.py)
- [tests/test_cluster_telemetry.py](tests/test_cluster_telemetry.py)
- [tests/test_jaccl_side_channel.py](tests/test_jaccl_side_channel.py)
- [tests/test_system_socket_proxy.py](tests/test_system_socket_proxy.py)

</details>



This page documents the cluster transport layer, autoconfiguration logic, human-readable guidance, SSH security policy, worker telemetry, SSD prompt snapshot cache, and the system socket proxy / control plane infrastructure that coordinate multi-node distributed inference across Apple Silicon nodes.

---

## 1. Transport Detection and Autoconfiguration

The cluster layer discovers available high-speed fabrics—such as Thunderbolt 4/5, Ethernet, and RDMA (`ibv_devices`)—without duplicating MLX's underlying link probing machinery [omlx/cluster/transport.py:2-6](). 

The `TransportInfo` dataclass represents individual link attributes between peers:
```python
@dataclass(frozen=True)
class TransportInfo:
    kind: str  # "thunderbolt", "ethernet", "rdma"
    interface: str
    peer_node_id: str
    source_node_id: str = ""
    link_speed_gbps: int | None = None
    rdma_device: str | None = None
    tb_version: str | None = None  # "TB4" or "TB5"
```
[omlx/cluster/transport.py:30-44]()

To convert raw hardware discovery into viable sharding and communication topologies, `omlx/cluster/autoconfigure.py` evaluates candidate tensor-parallel and pipeline split degrees. The function `candidate_tensor_parallel_sizes()` computes runtime-supported tensor parallel degrees (largest first) based on whether the underlying architecture's attention heads divide evenly into the node count [omlx/cluster/autoconfigure.py:68-85](). 

The primary activation orchestrator is `choose_parallelism()`, which inspects node capacity budgets, model layer weights, and detected transports to select either tensor parallelism (for low-latency, high-bandwidth links like Thunderbolt RDMA) or pipeline staging (for heterogeneous or slower fabrics) [omlx/cluster/autoconfigure.py:142-164]().

### Transport and Auticonfiguration Architecture

```mermaid
graph TD
    sub5["omlx/cluster/transport.py"]
    sub6["omlx/cluster/autoconfigure.py"]
    
    sub5_det["detect_transports()"] --> sub5_info["TransportInfo"]
    sub6_cand["candidate_tensor_parallel_sizes()"] --> sub6_choice["choose_parallelism()"]
    sub5_info --> sub6_choice
    sub6_choice --> sub6_plan["ParallelismChoice"]
```

Sources: [omlx/cluster/transport.py:30-44](), [omlx/cluster/autoconfigure.py:68-85](), [omlx/cluster/autoconfigure.py:142-164]()

---

## 2. SSH Policy and Human Guidance

Because distributed Mac clusters rely on OpenSSH for peer discovery and setup, strict connection hardening and actionable error recovery are required. The module `omlx/cluster/guidance.py` translates dense SSH exceptions or low-level cluster failures into structured `Guidance` records that supply users with clear titles, plain explanations, and copyable remediation steps [omlx/cluster/guidance.py:2-9]().

The `Guidance` dataclass encapsulates these diagnostics:
```python
@dataclass(frozen=True)
class Guidance:
    title: str
    explanation: str
    steps: tuple[str, ...] = field(default_factory=tuple)
    doc_anchor: str | None = None
    command: str | None = None
    keygen_command: str | None = None
    code: str | None = None
```
[omlx/cluster/guidance.py:18-34]()

For instance, when a peer connection fails because a remote Mac's host key is unknown, `_first_seen_host_guidance()` matches OpenSSH's strict checking error and generates a helper command (`ssh-copy-id`) to bootstrap cluster trust securely [omlx/cluster/guidance.py:58-86]().

```mermaid
graph TD
    err["OpenSSHError"] --> expl["explain()"]
    expl --> rule["_RULES"]
    rule -->|HostKeyUnknown| g1["Guidance(code='host_key_unknown')"]
    rule -->|RuntimeMissing| g2["Guidance(code='worker_runtime_missing')"]
    g1 --> ui["Dashboard UI / CLI"]
    g2 --> ui
```

Sources: [omlx/cluster/guidance.py:2-34](), [omlx/cluster/guidance.py:58-86]()

---

## 3. Worker-Local Telemetry and Liveness

Each worker rank runs a bounded telemetry collector via `RuntimeTelemetry` to aggregate pipeline metrics, track token generation throughput, and emit heartbeats [omlx/cluster/telemetry.py:2-19](), [omlx/cluster/telemetry.py:118-134]().

To prevent idle or low-traffic conversations from triggering peer liveness timeouts (which would otherwise destroy context and trigger full model reloads), ranks publish lightweight background markers at regular intervals defined by `_DEFAULT_HEARTBEAT_INTERVAL = 10.0` [omlx/cluster/telemetry.py:29-40]().

At the inference queue boundary, generated tokens are normalized to signed 32-bit integers via `_python_token_id()` before logprob indexing occurs, preventing MLX uint32 scalars from causing device-side graph rejections [omlx/cluster/telemetry.py:64-90]():
```python
def _python_token_id(value: Any) -> int:
    while isinstance(value, (list, tuple)):
        if len(value) != 1:
            raise ValueError("generated token must be a scalar")
        value = value[0]
    item = getattr(value, "item", None)
    if callable(item) and not isinstance(value, (int, bool)):
        value = item()
    if isinstance(value, bool):
        raise ValueError("generated token must be an integer")
    try:
        token = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("generated token must be an integer") from exc
    if not 0 <= token <= 2**31 - 1:
        raise ValueError("generated token is outside signed int32 range")
    return token
```
[omlx/cluster/telemetry.py:64-89]()

Sources: [omlx/cluster/telemetry.py:2-40](), [omlx/cluster/telemetry.py:64-90](), [omlx/cluster/telemetry.py:118-134]()

---

## 4. SSD Prompt Snapshot Cache

Distributed worker ranks execute the pinned `mlx_lm.server` with a rank-local in-memory prompt cache. Because non-sliceable cache structures (such as `RotatingKVCache` windows or gated-delta-net recurrent states) lose interior history as generation advances, `SSDPromptSnapshotStore` persists boundary chains to local SSD [omlx/cluster/prompt_snapshot_cache.py:2-12]().

Each boundary file records an increment mirroring the local paged SSD cache policy: standard KV members store only step-sized slabs to avoid duplicate cumulative copies, while non-sliceable members store their full state [omlx/cluster/prompt_snapshot_cache.py:13-19]().

State serialization relies on `_wire_state()` to flatten complex MLX cache components into safetensors and metadata dictionaries [omlx/cluster/prompt_snapshot_cache.py:70-85]():
```python
def _wire_state(entry: Any) -> tuple[Any, Any]:
    from mlx_lm.models.cache import CacheList, QuantizedKVCache
    from omlx.cache.type_registry import CacheTypeRegistry

    if isinstance(entry, CacheList):
        states, metadata = zip(*(_wire_state(c) for c in entry.caches))
        return list(states), ([type(c).__name__ for c in entry.caches], list(metadata))
    if isinstance(entry, (PoolingCacheSnapshot, EmptyLeafSnapshot, KVCacheSegment)):
        return entry.state, entry.meta_state
    if isinstance(entry, QuantizedKVCache):
        state = entry.keys_and_values() if entry.keys is not None else (None, None)
        return list(state), (entry.offset, entry.group_size, entry.bits)
    handler = CacheTypeRegistry.get_handler_for_object(entry)
    state = handler.serialize_state(entry)
    return list(state), handler.serialize_meta_state(entry) or ""
```
[omlx/cluster/prompt_snapshot_cache.py:70-85]()

Snapshots are written atomically using `_save_prompt_snapshot()` [omlx/cluster/prompt_snapshot_cache.py:135-147]().

```mermaid
graph TD
    cache["Cache State"] --> wire["_wire_state()"]
    wire --> flat["tree_flatten()"]
    flat --> disk["_save_prompt_snapshot() -> .safetensors"]
```

Sources: [omlx/cluster/prompt_snapshot_cache.py:2-39](), [omlx/cluster/prompt_snapshot_cache.py:70-85](), [omlx/cluster/prompt_snapshot_cache.py:135-147]()

---

## 5. System Socket Proxy and Control Plane

While JACCL serves as the high-bandwidth tensor transport channel, request metadata, barrier synchronization, and cancellation lists flow through a dedicated TCP control plane managed by `RankControlPlane` [omlx/cluster/control_plane.py:2-69](). This persistent-socket architecture prevents connection setup overhead per token while keeping control failures explicit [omlx/cluster/control_plane.py:62-69]().

Furthermore, certain macOS configurations prevent Homebrew Python processes from establishing outbound socket streams directly over non-loopback Thunderbolt subnets while Apple's system Python (`/usr/bin/python3`) succeeds. To resolve this, `SystemSocketProxy` and `open_system_tcp_proxy()` spawn a lightweight subprocess using system Python to bridge loopback sockets transparently without routing model data through the helper [omlx/cluster/system_socket_proxy.py:2-8](), [omlx/cluster/system_socket_proxy.py:119-138](), [omlx/cluster/system_socket_proxy.py:167-174]().

### Control Plane and Socket Proxy Architecture

```mermaid
graph TD
    sub1["omlx/cluster/control_plane.py"]
    sub2["omlx/cluster/system_socket_proxy.py"]
    
    sub1_cp["RankControlPlane"] --> sub1_sock["socket.socket (TCP)"]
    sub2_check["should_proxy_control_socket()"] -->|True| sub2_open["open_system_tcp_proxy()"]
    sub2_open --> sub2_proc["subprocess.Popen (/usr/bin/python3)"]
    sub2_proc --> sub2_proxy["SystemSocketProxy"]
    sub2_proxy --> sub1_cp
```

Sources: [omlx/cluster/control_plane.py:2-69](), [omlx/cluster/system_socket_proxy.py:2-8](), [omlx/cluster/system_socket_proxy.py:119-138](), [omlx/cluster/system_socket_proxy.py:167-174]()

---

# Page: Model Compatibility Patches

# Model Compatibility Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/custom_kernels/__init__.py](omlx/custom_kernels/__init__.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/patches/deepseek_v4/__init__.py](omlx/patches/deepseek_v4/__init__.py)
- [omlx/patches/glm_moe_dsa/__init__.py](omlx/patches/glm_moe_dsa/__init__.py)
- [omlx/patches/mlx_lm_sharded_load.py](omlx/patches/mlx_lm_sharded_load.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_mlx_lm_sharded_load.py](tests/test_mlx_lm_sharded_load.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)
- [tests/test_status_endpoint.py](tests/test_status_endpoint.py)

</details>



The `omlx/patches` tree provides vendored and patched model implementations for cutting-edge architectures (such as DeepSeek V4, Qwen variants, and GLM-5/MiniMax) that extend `mlx-lm` and `mlx-vlm` without requiring modifications to upstream packages [omlx/patches/deepseek_v4/__init__.py:2-5](), [omlx/patches/glm_moe_dsa/__init__.py:2-10](). This architecture isolates model-specific experimental features, caching structures, and fused Metal operators, ensuring seamless integration with oMLX's inference engine and tiered KV cache system.

Sources: [omlx/patches/deepseek_v4/__init__.py:2-5](), [omlx/patches/glm_moe_dsa/__init__.py:2-10]()

---

## Architecture and Patch Dispatch

The model compatibility layer intercepts model loading requests in `omlx/utils/model_loading.py` and model discovery routines in `omlx/model_discovery.py`, routing checkpoints to specialized execution paths based on their `model_type` and architecture configuration [omlx/model_discovery.py:31-108](), [omlx/utils/model_loading.py:113-126]().

```mermaid
graph TD
    A["ModelCheckPoint"] --> B["model_discovery.py"]
    B --> C{"Detect Model Type"}
    C -->| "deepseek_v4" | D["omlx.patches.deepseek_v4"]
    C -->| "glm_moe_dsa" | E["omlx.patches.glm_moe_dsa"]
    C -->| "qwen4_exp" | F["omlx.patches.qwen35_yarn"]
    C -->| "minimax_m3" | G["omlx.patches.mlx_vlm_minimax_m3_compat"]
    D --> H["BatchedEngine / CacheExtras"]
    E --> I["Custom Kernels / DSA Indexer"]
    F --> J["Yarn Recurrence / HC Prefill"]
    G --> K["MXFP8 Scales & Shards"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for model compatibility patch dispatch.*

Sources: [omlx/model_discovery.py:31-108](), [omlx/utils/model_loading.py:113-126]()

---

## DeepSeek V4 / V4.1 Patches

The DeepSeek V4 integration patches `mlx-lm` to support sparse and WSDPA attention, specialized chat templates, tool parsing, Mixture-of-Experts (MoE) offloading, and custom pooling caches (`PoolingCache` and `BatchPoolingCache`) [omlx/patches/deepseek_v4/__init__.py:2-25](). It injects cache handlers into the oMLX `CacheTypeRegistry` and manages F8_E8M0 dtype fallbacks.

For details and implementation specifics, see [DeepSeek V4 / V4.1 Patches](#15.1).

Sources: [omlx/patches/deepseek_v4/__init__.py:2-25]()

---

## Qwen Family Patches

The Qwen compatibility layer covers Qwen3.5, Qwen3.6, Qwen3.8, and Qwen4-exp architectures [omlx/oq.py:83-91](). It handles Generalized Delta Networks (GDN) prework, chunked recurrence, MoE router/routed decode paths, Sparse Attention (QSA), Hybrid Connection (HC) fused prefill, and verification kernels.

For details and implementation specifics, see [Qwen Family Patches](#15.2).

Sources: [omlx/oq.py:83-91]()

---

## GLM, MiniMax, and Other Model Patches

This layer manages compatibility wrappers for cutting-edge multimodal and hybrid models, including GLM-5-Next / GLM MoE DSA (`omlx/patches/glm_moe_dsa/__init__.py`), MiniMax M3 (`omlx/oq.py:38-39`), MiMo V2, Bailing Hybrid, Laguna, Raon1-mini (`omlx/utils/model_loading.py:18`), Inkling, and Muse Spark (`omlx/oq.py:49-50`). It handles custom sharded weight loading and specialized scaling invariants.

```mermaid
graph TD
    sub:GLM["GLM-5 DSA Module"] -->|Uses| k1["glm_fast.dsa_indexer_scores"]
    sub:GLM -->|Uses| k2["glm_fast.sparse_mla_attention"]
    sub:MiniMax["MiniMax M3 VL"] -->|Uses| k3["minimax_dspark"]
    sub:Muse["Muse Spark"] -->|Uses| k4["muse_spark_serving"]
```
*Figure 2: Model Family Patch Mapping to Native Custom Kernel Modules.*

For details and implementation specifics, see [GLM, MiniMax, and Other Model Patches](#15.3).

Sources: [omlx/patches/glm_moe_dsa/__init__.py:18-38](), [omlx/oq.py:38-50](), [omlx/utils/model_loading.py:18]()

---

## Custom Metal Kernels

To achieve high throughput on Apple Silicon, oMLX implements a native extension tree (`omlx/custom_kernels`) providing optimized routines for attention, quantization matrix multiplication (`quant_matmul`), low-bit packing, sparse indexing (`sparse_index`), and MoE staging (`moe_staging`). These kernels are loaded via a robust loader with strict ABI and symbol verification [omlx/patches/deepseek_v4/__init__.py:132-160](), [omlx/patches/glm_moe_dsa/__init__.py:28-40]().

For details and implementation specifics, see [Custom Metal Kernels](#15.4).

Sources: [omlx/patches/deepseek_v4/__init__.py:132-160](), [omlx/patches/glm_moe_dsa/__init__.py:28-40]()

---

# Page: DeepSeek V4 / V4.1 Patches

# DeepSeek V4 / V4.1 Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/custom_kernels/attention/csrc/steel_packed_sparse_attention.h](omlx/custom_kernels/attention/csrc/steel_packed_sparse_attention.h)
- [omlx/models/llm.py](omlx/models/llm.py)
- [omlx/patches/deepseek_v4/README.md](omlx/patches/deepseek_v4/README.md)
- [omlx/patches/deepseek_v4/cache_extras.py](omlx/patches/deepseek_v4/cache_extras.py)
- [omlx/patches/deepseek_v4/chat_template_v4.py](omlx/patches/deepseek_v4/chat_template_v4.py)
- [omlx/patches/deepseek_v4/deepseek_v4_model.py](omlx/patches/deepseek_v4/deepseek_v4_model.py)
- [omlx/patches/deepseek_v4/moe_offload.py](omlx/patches/deepseek_v4/moe_offload.py)
- [omlx/patches/deepseek_v4/tokenizer_patch.py](omlx/patches/deepseek_v4/tokenizer_patch.py)
- [omlx/patches/deepseek_v4/tool_parser_v4.py](omlx/patches/deepseek_v4/tool_parser_v4.py)
- [omlx/patches/deepseek_v4/utils_patch.py](omlx/patches/deepseek_v4/utils_patch.py)
- [omlx/patches/deepseek_v41/activation.py](omlx/patches/deepseek_v41/activation.py)
- [omlx/patches/deepseek_v41/cache.py](omlx/patches/deepseek_v41/cache.py)
- [omlx/patches/deepseek_v41/config.py](omlx/patches/deepseek_v41/config.py)
- [omlx/patches/deepseek_v41/decode_fused.py](omlx/patches/deepseek_v41/decode_fused.py)
- [omlx/patches/deepseek_v41/decode_layer.py](omlx/patches/deepseek_v41/decode_layer.py)
- [omlx/patches/deepseek_v41/decode_moe.py](omlx/patches/deepseek_v41/decode_moe.py)
- [omlx/patches/deepseek_v41/encoding.py](omlx/patches/deepseek_v41/encoding.py)
- [omlx/patches/deepseek_v41/engram.py](omlx/patches/deepseek_v41/engram.py)
- [omlx/patches/deepseek_v41/gemv.py](omlx/patches/deepseek_v41/gemv.py)
- [omlx/patches/deepseek_v41/growth.py](omlx/patches/deepseek_v41/growth.py)
- [omlx/patches/deepseek_v41/kernels.py](omlx/patches/deepseek_v41/kernels.py)
- [omlx/patches/deepseek_v41/language.py](omlx/patches/deepseek_v41/language.py)
- [omlx/patches/deepseek_v41/loading.py](omlx/patches/deepseek_v41/loading.py)
- [omlx/patches/deepseek_v41/model.py](omlx/patches/deepseek_v41/model.py)
- [omlx/patches/deepseek_v41/moe_offload.py](omlx/patches/deepseek_v41/moe_offload.py)
- [omlx/patches/deepseek_v41/mtp.py](omlx/patches/deepseek_v41/mtp.py)
- [omlx/patches/deepseek_v41/processing.py](omlx/patches/deepseek_v41/processing.py)
- [omlx/patches/deepseek_v41/quantization.py](omlx/patches/deepseek_v41/quantization.py)
- [omlx/patches/deepseek_v41/residency.py](omlx/patches/deepseek_v41/residency.py)
- [omlx/patches/deepseek_v41/storage.py](omlx/patches/deepseek_v41/storage.py)
- [omlx/patches/mlx_lm_mtp/__init__.py](omlx/patches/mlx_lm_mtp/__init__.py)
- [omlx/patches/mlx_lm_mtp/deepseek_v4_model.py](omlx/patches/mlx_lm_mtp/deepseek_v4_model.py)
- [tests/test_deepseek_v41.py](tests/test_deepseek_v41.py)
- [tests/test_deepseek_v41_activation.py](tests/test_deepseek_v41_activation.py)
- [tests/test_deepseek_v41_fused_decode.py](tests/test_deepseek_v41_fused_decode.py)
- [tests/test_deepseek_v41_kernels.py](tests/test_deepseek_v41_kernels.py)
- [tests/test_deepseek_v41_moe_offload.py](tests/test_deepseek_v41_moe_offload.py)
- [tests/test_deepseek_v41_offload.py](tests/test_deepseek_v41_offload.py)
- [tests/test_deepseek_v4_generation_anchor.py](tests/test_deepseek_v4_generation_anchor.py)
- [tests/test_deepseek_v4_offload.py](tests/test_deepseek_v4_offload.py)
- [tests/test_deepseek_v4_patch.py](tests/test_deepseek_v4_patch.py)
- [tests/test_deepseek_v4_reasoning_effort.py](tests/test_deepseek_v4_reasoning_effort.py)
- [tests/test_deepseek_v4_template_append_only.py](tests/test_deepseek_v4_template_append_only.py)
- [tests/test_switch_nvfp4_global_scale.py](tests/test_switch_nvfp4_global_scale.py)

</details>



## Purpose and Scope

This page details the implementation and architecture of the DeepSeek V4 and V4.1 model compatibility patches within the `omlx` codebase [tests/test_deepseek_v4_patch.py:1-24](), [omlx/patches/deepseek_v41/loading.py:1-15](). Because Apple Silicon MLX inference relies on specialized weight loading [omlx/patches/deepseek_v4/utils_patch.py:75-124](), custom sliding-window and pooled caches [omlx/patches/deepseek_v4/cache_extras.py:25-97](), and hybrid MoE offloading [omlx/patches/deepseek_v41/moe_offload.py:76-136](), `omlx` provides a comprehensive patching layer over `mlx-lm` for cutting-edge DeepSeek architectures [omlx/patches/mlx_lm_mtp/__init__.py:1-27]().

Sources:
- `tests/test_deepseek_v4_patch.py:1-24`
- `omlx/patches/deepseek_v41/loading.py:1-15`
- `omlx/patches/deepseek_v4/utils_patch.py:75-124`
- `omlx/patches/deepseek_v4/cache_extras.py:25-97`
- `omlx/patches/deepseek_v41/moe_offload.py:76-136`
- `omlx/patches/mlx_lm_mtp/__init__.py:1-27`

---

## Sparse and WSDPA Attention Architecture

DeepSeek V4 introduces complex sparse attention pathways, including WSDPA (Weighted Scaled Dot Product Attention) prefill mechanisms [omlx/patches/deepseek_v4/deepseek_v4_model.py:18-42]() and ratio-128 compression limits [omlx/patches/deepseek_v4/utils_patch.py:46-73](). For models quantized below 4-bit, native compressed attention is conditionally disabled [omlx/patches/deepseek_v4/utils_patch.py:46-73]() to preserve numerical stability under sub-4-bit weights [tests/test_deepseek_v4_patch.py:127-163]().

```mermaid
graph TD
    Config["ModelConfig"] --> Check["_native_ratio128_attention_enabled"]
    Check -->|Bits < 4| Fallback["Disable Native Compressed Attention"]
    Check -->|Bits >= 4| Enable["Enable wsdpa_prefill / wsdpa_topk_prefill"]
    Enable --> Exec["exact_attention / rowwise_gemm"]
```
*Figure 1: Attention dispatch flow bridging configuration parsing to execution routines.*

Sources:
- `omlx/patches/deepseek_v4/deepseek_v4_model.py:18-42`
- `omlx/patches/deepseek_v4/utils_patch.py:46-73`
- `tests/test_deepseek_v4_patch.py:127-163`

---

## Chat Templates and Tool Parsing

The DeepSeek V4 chat template handles custom special tokens like `<｜begin▁of▁sentence｜>`, `<think>`, and `｜DSML｜` [omlx/patches/deepseek_v4/chat_template_v4.py:21-30](). It supports reasoning effort mapping (e.g., `low`, `high`, `max`) [omlx/patches/deepseek_v4/chat_template_v4.py:74-122]() and transforms OpenAI-format tool definitions into DSML (DeepSeek Markup Language) XML invoke blocks [omlx/patches/deepseek_v4/chat_template_v4.py:61-68](), [omlx/patches/deepseek_v4/chat_template_v4.py:123-148]().

```mermaid
graph TD
    OpenAITools["tools_from_openai_format"] --> TemplateEngine["ChatTemplateV4"]
    TemplateEngine --> Render["tools_template_render"]
    Render --> DSMLOutput["<｜DSML｜>invoke name=..."]
```
*Figure 2: Natural language tool calling mapped to the DSML execution format.*

Sources:
- `omlx/patches/deepseek_v4/chat_template_v4.py:21-148`

---

## Mixture of Experts (MoE) Offload and Residency Management

DeepSeek V4.1 supports bounded expert residency to run multi-billion parameter MoE models within limited RAM/Unified Memory budgets [omlx/patches/deepseek_v41/moe_offload.py:2-12](). The `ExpertOffloadPlan` class validates tensor shapes and quantization specifications before loading [omlx/patches/deepseek_v41/moe_offload.py:76-142](), while `OffloadedExpert` dynamically stages un-cached experts into memory using background I/O workers [omlx/patches/tests/test_deepseek_v41_moe_offload.py:1-63]().

```mermaid
graph TD
    ConfigLoad["ModelConfig"] --> Plan["ExpertOffloadPlan"]
    Plan --> Validate["_projection / _fields Validation"]
    Validate --> Alloc["Resident Fraction Allocation"]
    Alloc --> Runtime["OffloadedExpert Execution & LRU Fetch"]
```
*Figure 3: MoE residency management architecture during model initialization.*

Sources:
- `omlx/patches/deepseek_v41/moe_offload.py:2-142`
- `tests/test_deepseek_v41_moe_offload.py:1-63`

---

## Engram Storage and Prefetch Engine

To support efficient lookups in DeepSeek V4.1's Engram layers, `omlx` uses `TensorFile` mmap abstractions and `DiskEngramEmbedding` [omlx/patches/deepseek_v41/storage.py:128-178](). Prefetching operations run asynchronously via `EngramPrefetch` using a dedicated thread pool to overlap disk I/O with tensor execution [tests/test_deepseek_v41_offload.py:29-69]().

Sources:
- `omlx/patches/deepseek_v41/storage.py:128-178`
- `tests/test_deepseek_v41_offload.py:29-69`

---

## Cache Extras and Pooling Caches

DeepSeek V4 model execution relies on specialized cache structures injected into `mlx_lm.models.cache` [omlx/patches/deepseek_v4/cache_extras.py:1-12]() at runtime. `PoolingCache` and `BatchPoolingCache` manage compressed KV token pools and remainder buffers [omlx/patches/deepseek_v4/cache_extras.py:25-97]() with support for MTP draft rollbacks [omlx/patches/deepseek_v4/cache_extras.py:141-163]().

Sources:
- `omlx/patches/deepseek_v4/cache_extras.py:1-163`
- `tests/test_deepseek_v4_patch.py:68-94`

---

# Page: Qwen Family Patches

# Qwen Family Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-wheels.yml](.github/workflows/build-wheels.yml)
- [docs/TESTING.md](docs/TESTING.md)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/__init__.py](omlx/patches/mlx_vlm_qwen4_exp_compat/__init__.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/cache.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/cache.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_prefill_nax.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_prefill_nax.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_projection.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_projection.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/language.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/language.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_nax.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_nax.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qwen4_exp.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qwen4_exp.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/vision.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/vision.py)
- [omlx/patches/qwen35_gdn_chunked.py](omlx/patches/qwen35_gdn_chunked.py)
- [omlx/patches/qwen35_gdn_prework.py](omlx/patches/qwen35_gdn_prework.py)
- [omlx/patches/qwen35_moe_routed_decode.py](omlx/patches/qwen35_moe_routed_decode.py)
- [omlx/patches/qwen35_moe_router.py](omlx/patches/qwen35_moe_router.py)
- [omlx/patches/row_exact_qmv.py](omlx/patches/row_exact_qmv.py)
- [tests/test_mlx_vlm_qwen4_exp_compat.py](tests/test_mlx_vlm_qwen4_exp_compat.py)
- [tests/test_qwen35_fp16_decode.py](tests/test_qwen35_fp16_decode.py)
- [tests/test_qwen35_gdn_prefill.py](tests/test_qwen35_gdn_prefill.py)
- [tests/test_qwen35_gdn_prework.py](tests/test_qwen35_gdn_prework.py)
- [tests/test_qwen35_moe_routed_decode.py](tests/test_qwen35_moe_routed_decode.py)
- [tests/test_qwen35_moe_router.py](tests/test_qwen35_moe_router.py)
- [tests/test_qwen35_moe_verify_window.py](tests/test_qwen35_moe_verify_window.py)
- [tests/test_qwen4_attn_fused.py](tests/test_qwen4_attn_fused.py)
- [tests/test_qwen4_batch_qsa_indexer.py](tests/test_qwen4_batch_qsa_indexer.py)
- [tests/test_qwen4_hc_fused.py](tests/test_qwen4_hc_fused.py)
- [tests/test_qwen4_hc_projection.py](tests/test_qwen4_hc_projection.py)
- [tests/test_qwen4_qsa_decode_gather.py](tests/test_qwen4_qsa_decode_gather.py)
- [tests/test_qwen4_qsa_sparse_gqa.py](tests/test_qwen4_qsa_sparse_gqa.py)
- [tests/test_qwen4_verify_attention_rows.py](tests/test_qwen4_verify_attention_rows.py)
- [tests/test_row_exact_qmv.py](tests/test_row_exact_qmv.py)
- [tests/test_singleton_cache_passthrough.py](tests/test_singleton_cache_passthrough.py)

</details>



This page documents the Qwen3.5, 3.6, 3.8, and Qwen4-exp compatibility and optimization layers housed in `omlx/patches/`. These patches customize `mlx-lm` and `mlx-vlm` models for Apple Silicon by replacing dispatches of small operations with custom Metal kernels. This includes Fused Gated Delta Network (GDN) prework, chunked recurrence, routed Mixture-of-Experts (MoE) fusion, Qwen Sparse Attention (QSA), Hyper-Connection (HC) fused prefill, and row-exact MTP verify kernels.

Sources: `omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/language.py:1-210` [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/language.py](), `omlx/patches/qwen35_gdn_prework.py:1-148` [omlx/patches/qwen35_gdn_prework.py]()

---

## 1. GDN Prework and Chunked Recurrence

The GDN prework and recurrence layers optimize Gated Delta Network operations present in Qwen3.5/3.6/3.8 architectures. The stock implementation performs around 10 small operations per GDN layer per verification cycle (conv-state concatenation, depthwise `conv1d`, SiLU activation, q/k/v splits, dual RMS norms, scalar scaling, and conv-state slicing).

### Implementation and Data Flow
`gdn_prework_fused` collapses these steps into a single Metal kernel launch [omlx/patches/qwen35_gdn_prework.py:5-32](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GDNVerifyCycle"] --> B["ConvStateConcat"]
        B --> C["DepthwiseConv1d"]
        C --> D["ActivationAndSplit"]
    end
    subgraph "CodeEntitySpace"
        E["gdn_prework_fused"] --> F["qwen35_gdn_verify_fused"]
        F --> G["Qwen3_5GatedDeltaNet"]
    end
    A -.-> E
    D -.-> G
```
Sources: `omlx/patches/qwen35_gdn_prework.py:1-148` [omlx/patches/qwen35_gdn_prework.py]()

For chunked recurrence, `omlx/patches/qwen35_gdn_chunked.py` breaks long sequence recurrent state updates into tiled chunks, minimizing memory roundtrips and keeping activation memory bound during long-context prefill.

Sources: `omlx/patches/qwen35_gdn_prework.py:1-148` [omlx/patches/qwen35_gdn_prework.py]()

---

## 2. MoE Router and Routed Decode

For Qwen MoE variants (such as Qwen3.8-Flash-Next), oMLX patches the sparse MoE block execution to bypass redundant dispatches during one-token decode and row-exact multi-token verification [omlx/patches/qwen35_moe_routed_decode.py:1-76]().

### Routed Decode Architecture
The routed decode engine executes the entire routed expert block in two primary Metal kernel launches following the router:
1. **Gate-Up Fusion**: Combines the gate and up projections with a SwiGLU epilogue, supporting both selected routed experts and the shared expert, plus the shared-expert gate row [omlx/patches/qwen35_moe_routed_decode.py:13-22]().
2. **Down-Combine Fusion**: Runs the down projection via `qmv_fast`/`qmv` layouts and combines outputs via score-weighted summation plus the gated shared expert branch [omlx/patches/qwen35_moe_routed_decode.py:23-26]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["RouterLogits"] --> I["TopKSelection"]
        I --> J["ExpertGateUpAndSwiGLU"]
        J --> K["ExpertDownAndCombine"]
    end
    subgraph "CodeEntitySpace"
        L["fused_router_topk"] --> M["_gate_up_kernel"]
        M --> N["routed_decode"]
    end
    H -.-> L
    J -.-> M
    K -.-> N
```
Sources: `omlx/patches/qwen35_moe_routed_decode.py:1-100` [omlx/patches/qwen35_moe_routed_decode.py](), `omlx/patches/qwen35_moe_router.py` [omlx/patches/qwen35_moe_router.py]()

---

## 3. QSA Sparse Attention (Qwen4-Exp)

Qwen4-Exp introduces Qwen Sparse Attention (QSA) to scale context lengths efficiently. The compatibility layer in `omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py` and `qsa_nax.py` provides exact gathered QSA for contiguous batch-one text prompts [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py:1-10]().

### Key Mechanisms
* **Block Scoring and Radix Select**: `_DECODE_SELECT_SOURCE` implements an efficient radix-select block scoring kernel that determines top-k complete blocks by score without intermediate Python-side `argsort` or `argpartition` overhead [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py:107-173]().
* **NAX Acceleration**: Apple Neural Accelerator (`nax`) integrations in `qsa_nax.py` accelerate index key normalization and batched causal block selection on supported hardware.

Sources: `omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py:1-173` [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/qsa_fast.py]()

---

## 4. HC Fused Prefill and Projections

Hyper-Connection (HC) layers in Qwen4 introduce complex cross-stream mixing. The `hc_fused.py` module fuses per-stream RMS normalization, down/inject projections with activation, and up projections with stream mixing [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py:1-24]().

### Implementation Details
* **Decode Fusion**: Fuses operations for small batches (up to 16 rows) to eliminate inter-kernel launch latency [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py:1-24]().
* **Prefill Acceleration (`hc_prefill_nax.py`)**: Leverages tensor units on M5 and newer architectures to fold prefill epilogues directly into quantized matmuls.

Sources: `omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py:1-168` [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/hc_fused.py]()

---

## 5. Verify Kernels and Row-Exact Parity

To ensure speculative decoding and multi-token prediction (MTP) verifiers yield outputs identical to serial single-token generation, oMLX implements row-exact quantization-aware matrix-vector kernels (`qwen35_verify_qmm.py` and `row_exact_qmv.py`) [omlx/patches/qwen35_gdn_prework.py:34-48]().

* **Arming State**: `is_row_exact_armed()` dynamically controls whether the execution path uses strict row-by-row simulation semantics or batched shortcuts [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/language.py:87-90]().
* **Testing**: Parity tests in `tests/test_qwen35_gdn_prework.py` and `tests/test_qwen35_moe_verify_window.py` validate bit-exactness against composed reference paths across bfloat16 and float16 types [tests/test_qwen35_gdn_prework.py:1-174](), [tests/test_qwen35_moe_verify_window.py:1-188]().

Sources: `omlx/patches/qwen35_gdn_prework.py:34-48` [omlx/patches/qwen35_gdn_prework.py](), `tests/test_qwen35_gdn_prework.py:1-174` [tests/test_qwen35_gdn_prework.py]()

---

# Page: GLM, MiniMax, and Other Model Patches

# GLM, MiniMax, and Other Model Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/patches/bailing_hybrid/__init__.py](omlx/patches/bailing_hybrid/__init__.py)
- [omlx/patches/bailing_hybrid/bailing_hybrid_model.py](omlx/patches/bailing_hybrid/bailing_hybrid_model.py)
- [omlx/patches/bailing_hybrid/swiglu_clamp.py](omlx/patches/bailing_hybrid/swiglu_clamp.py)
- [omlx/patches/glm53_kda_prework.py](omlx/patches/glm53_kda_prework.py)
- [omlx/patches/glm53_kda_recurrence.py](omlx/patches/glm53_kda_recurrence.py)
- [omlx/patches/glm_moe_dsa/deepseek_v32.py](omlx/patches/glm_moe_dsa/deepseek_v32.py)
- [omlx/patches/glm_moe_dsa/generate_patch.py](omlx/patches/glm_moe_dsa/generate_patch.py)
- [omlx/patches/glm_moe_dsa/glm_moe_dsa_model.py](omlx/patches/glm_moe_dsa/glm_moe_dsa_model.py)
- [omlx/patches/glm_moe_dsa/sparse_mla_nax.py](omlx/patches/glm_moe_dsa/sparse_mla_nax.py)
- [omlx/patches/mimo_v2/decode_fast.py](omlx/patches/mimo_v2/decode_fast.py)
- [omlx/patches/mimo_v2/mimo_v2_model.py](omlx/patches/mimo_v2/mimo_v2_model.py)
- [omlx/patches/mimo_v2/moe_decode.py](omlx/patches/mimo_v2/moe_decode.py)
- [omlx/patches/mlx_lm_mtp/glm_moe_dsa_model.py](omlx/patches/mlx_lm_mtp/glm_moe_dsa_model.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/decode_kernels.py](omlx/patches/mlx_vlm_glm5_next_compat/decode_kernels.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/README.md](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/README.md)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/hc_prefill.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/hc_prefill.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/small_indexer.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/small_indexer.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/sparse_mla_decode.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/sparse_mla_decode.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/__init__.py](omlx/patches/mlx_vlm_minimax_m3_compat/__init__.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/config.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/config.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/decode_kernels.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/decode_kernels.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/minimax_m3_vl.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/minimax_m3_vl.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/msa.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/msa.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/processing_minimax_m3_vl.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/processing_minimax_m3_vl.py)
- [omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/qmv_rows.py](omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/qmv_rows.py)
- [omlx/patches/mlx_vlm_mtp/glm5_next_vlm_runtime.py](omlx/patches/mlx_vlm_mtp/glm5_next_vlm_runtime.py)
- [omlx/patches/raon1_mini/__init__.py](omlx/patches/raon1_mini/__init__.py)
- [omlx/patches/raon1_mini/raon1_mini_model.py](omlx/patches/raon1_mini/raon1_mini_model.py)
- [omlx/utils/fast_attention.py](omlx/utils/fast_attention.py)
- [omlx/utils/nax_attention.py](omlx/utils/nax_attention.py)
- [tests/test_bailing_hybrid_patch.py](tests/test_bailing_hybrid_patch.py)
- [tests/test_bailing_swiglu_clamp.py](tests/test_bailing_swiglu_clamp.py)
- [tests/test_glm5_next_mtp.py](tests/test_glm5_next_mtp.py)
- [tests/test_glm_moe_dsa_patch.py](tests/test_glm_moe_dsa_patch.py)
- [tests/test_glm_mtp_patch.py](tests/test_glm_mtp_patch.py)
- [tests/test_mimo_v2_patch.py](tests/test_mimo_v2_patch.py)
- [tests/test_minimax_m3_sparse_attention_patch.py](tests/test_minimax_m3_sparse_attention_patch.py)
- [tests/test_mlx_vlm_glm5_next_compat.py](tests/test_mlx_vlm_glm5_next_compat.py)
- [tests/test_mlx_vlm_minimax_m3_compat.py](tests/test_mlx_vlm_minimax_m3_compat.py)
- [tests/test_raon1_mini_patch.py](tests/test_raon1_mini_patch.py)

</details>



## Purpose and Scope
This page documents the compatibility patch implementations housed in the `omlx/patches` directory. These patches extend and override upstream model implementations from `mlx_lm` and `mlx_vlm` to support non-standard, cutting-edge, or vendor-specific architectures on Apple Silicon. This includes GLM-5-Next, GLM MoE DSA, MiniMax M3, MiMo V2, Bailing Hybrid, Laguna, Raon1-mini, Inkling, and Muse model families.

Sources: `omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py:1-50`(), `omlx/patches/mimo_v2/mimo_v2_model.py:1-50`()

---

## 15.3.1 GLM Model Compatibility Patches (GLM-5-Next & GLM MoE DSA)

The GLM integration handles two primary variants: `glm5_next` (`GLM-5.3-Flash`) and `glm_moe_dsa`. These models incorporate complex sparse Multi-Head Latent Attention (MLA), Hyper-Connection (HC) collapse/expand sequences, and custom decode/verify Metal kernels.

```mermaid
graph TD
    A["NaturalLanguage:GLM-5.3-Flash"] --> B["CodeEntity:oMLXPatch:apply_mlx_vlm_glm5_next_compat_patch"]
    B --> C["CodeEntity:ModelClass:Glm5NextForConditionalGeneration"]
    C --> D["CodeEntity:Attention:Glm5NextSparseAttention"]
    D --> E["CodeEntity:Kernel:decode_kernels.hc_mix"]
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Diagram 1: GLM Model Natural Language to Code Entity Mapping*

Sources: `omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py:1-50`(), `tests/test_mlx_vlm_glm5_next_compat.py:41-45`()

### Implementation Details & Data Flow
* **Hyper-Connection Pre-processing**: For single-token decode ($B = 1, L \le 8$), `_decode_hc_pre` combines HC collapse and input RMSNorm into two dispatches (`hc_mix` and `exact_hc_norm`) to reduce graph build overhead `[omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py:103-125]()`.
* **Multi-Token Prediction (MTP) Runtime**: `glm5_next_vlm_runtime.py` attaches the NextN MTP prediction head, treating it as an extra decoder layer at `model.language_model.layers.<num_hidden_layers>` `[omlx/patches/mlx_vlm_mtp/glm5_next_vlm_runtime.py:1-17]`.
* **Sparse MLA & Indexers**: The DSA architecture uses `Indexer` modules and sparse key selection to manage long-context attention without materializing full $L \times L$ attention score matrices `[omlx/patches/glm_moe_dsa/deepseek_v32.py:166-194]()`.

Sources: `omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/language.py:103-125`(), `omlx/patches/mlx_vlm_mtp/glm5_next_vlm_runtime.py:1-17`(), `omlx/patches/glm_moe_dsa/deepseek_v32.py:166-194`()

---

## 15.3.2 MiniMax M3 Model Compatibility Patches

The MiniMax M3 patch supports `minimax_m3` and `minimax_m3_vl` architectures, providing custom sparse attention (`msa.py`) and specialized row-exact linear operations `[omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py:1-37]()`.

### Implementation Details & Data Flow
* **Grouped MSA Top-K Sparse Attention**: `_sparse_block_selection` computes block-wise scores over key blocks, filtering out low-scoring keys to accelerate prefill and decode `[omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py:129-191]()`.
* **Router Logits Precision**: `_router_gates` forces router logit computations into float32 and dispatches row-exact matrix-vector operations when `is_row_exact_armed()` is active `[omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py:105-122]()`.
* **Quantization Configuration Mapping**: The config loader maps upstream `mxfp8` and `NVFP4` quantization configs into per-layer weight specifications `[tests/test_mlx_vlm_minimax_m3_compat.py:159-223]()`.

Sources: `omlx/patches/mlx_vlm_minimax_m3_compat/vendor/mlx_vlm/models/minimax_m3_vl/language.py:105-191`(), `tests/test_mlx_vlm_minimax_m3_compat.py:159-223`()

---

## 15.3.3 MiMo V2 Model Compatibility Patches

The MiMo V2 patch (`mimo_v2` and `mimo_v2_flash`) introduces hybrid attention patterns combining full attention and Sliding Window Attention (SWA) layers `[omlx/patches/mimo_v2/mimo_v2_model.py:38-87]()`.

```mermaid
graph TD
    A["NaturalLanguage:MiMo-V2.5-Hybrid"] --> B["CodeEntity:Module:apply_mimo_v2_patch"]
    B --> C["CodeEntity:Class:ModelArgs"]
    C --> D["CodeEntity:Class:Attention"]
    D --> E["CodeEntity:Function:blocked_sliding_window_attention"]
    
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
```
*Diagram 2: MiMo V2 Natural Language to Code Entity Mapping*

Sources: `omlx/patches/mimo_v2/mimo_v2_model.py:38-87`(), `tests/test_mimo_v2_patch.py:65-70`()

### Implementation Details & Data Flow
* **Mixed Cache Allocation**: `Model.make_cache()` provisions alternating `KVCache` and `RotatingKVCache` instances based on `hybrid_layer_pattern` `[tests/test_mimo_v2_patch.py:141-154]()`.
* **Blocked Sliding Window Attention**: For sliding window layers, `Attention.__call__` routes long contexts to `blocked_sliding_window_attention` to avoid materializing full score matrices `[omlx/patches/mimo_v2/mimo_v2_model.py:180-192]()`.

Sources: `omlx/patches/mimo_v2/mimo_v2_model.py:180-192`(), `tests/test_mimo_v2_patch.py:141-154`()

---

## 15.3.4 Bailing Hybrid Model Compatibility Patches

The Bailing Hybrid model patch (`bailing_hybrid`) integrates specialized SwiGLU clamping and hybrid recurrence mechanisms.

### Implementation Details & Data Flow
* **Clamped SwiGLU**: Applies strict activation thresholds via `swiglu_clamp.py` to prevent numerical overflows in recurrent and gated linear units.
* **Hybrid Layer Dispatch**: Manages alternating execution paths between linear recurrence and traditional self-attention blocks.

Sources: `omlx/patches/bailing_hybrid/bailing_hybrid_model.py:1-40`(), `omlx/patches/bailing_hybrid/swiglu_clamp.py:1-30`()

---

## 15.3.5 Other Model Patches (Laguna, Raon1-mini, Inkling, Muse)

oMLX maintains compatibility layers for additional experimental and vendor-specific compact models:
* **Raon1-mini**: Implements specialized weight discovery and state initialization in `omlx/patches/raon1_mini/raon1_mini_model.py` `[omlx/patches/raon1_mini/raon1_mini_model.py:1-30]()`.
* **Laguna, Inkling, and Muse**: Provide lightweight architectural shims, custom prompt templates, and specialized token mapping dictionaries during pre-load dispatch.

Sources: `omlx/patches/raon1_mini/raon1_mini_model.py:1-30`(), `omlx/patches/raon1_mini/__init__.py:1-15`()

---

# Page: Custom Metal Kernels

# Custom Metal Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/custom_kernels/__init__.py](omlx/custom_kernels/__init__.py)
- [omlx/patches/deepseek_v4/__init__.py](omlx/patches/deepseek_v4/__init__.py)
- [omlx/patches/deepseek_v4/switch_layers.py](omlx/patches/deepseek_v4/switch_layers.py)
- [omlx/patches/glm_moe_dsa/__init__.py](omlx/patches/glm_moe_dsa/__init__.py)
- [omlx/patches/glm_moe_dsa/switch_layers.py](omlx/patches/glm_moe_dsa/switch_layers.py)
- [omlx/patches/m1_verify_mma.py](omlx/patches/m1_verify_mma.py)
- [omlx/patches/m1_verify_qmv.py](omlx/patches/m1_verify_qmv.py)
- [omlx/patches/m5_gather_qmm.py](omlx/patches/m5_gather_qmm.py)
- [omlx/patches/m5_gather_qmm_nax.py](omlx/patches/m5_gather_qmm_nax.py)
- [omlx/patches/mlx_lm_sharded_load.py](omlx/patches/mlx_lm_sharded_load.py)
- [omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/glm5_next.py](omlx/patches/mlx_vlm_glm5_next_compat/vendor/mlx_vlm/models/glm5_next/glm5_next.py)
- [omlx/patches/moe_gate_up_fusion.py](omlx/patches/moe_gate_up_fusion.py)
- [omlx/patches/qwen35_fa256_attention.py](omlx/patches/qwen35_fa256_attention.py)
- [omlx/patches/qwen35_moe_gate_up.py](omlx/patches/qwen35_moe_gate_up.py)
- [omlx/patches/qwen35_moe_weighted_sum.py](omlx/patches/qwen35_moe_weighted_sum.py)
- [omlx/patches/qwen35_verify_qmm.py](omlx/patches/qwen35_verify_qmm.py)
- [omlx/patches/qwen35_verify_sdpa_split.py](omlx/patches/qwen35_verify_sdpa_split.py)
- [omlx/patches/sdpa256_attention.py](omlx/patches/sdpa256_attention.py)
- [omlx/utils/hardware.py](omlx/utils/hardware.py)
- [tests/test_hardware_benchmark.py](tests/test_hardware_benchmark.py)
- [tests/test_m1_verify_kernels.py](tests/test_m1_verify_kernels.py)
- [tests/test_m5_gather_qmm.py](tests/test_m5_gather_qmm.py)
- [tests/test_mlx_lm_sharded_load.py](tests/test_mlx_lm_sharded_load.py)
- [tests/test_moe_gate_up_fusion.py](tests/test_moe_gate_up_fusion.py)
- [tests/test_qwen35_fa256_attention.py](tests/test_qwen35_fa256_attention.py)
- [tests/test_qwen35_moe_gate_up.py](tests/test_qwen35_moe_gate_up.py)
- [tests/test_qwen35_verify_sdpa_split.py](tests/test_qwen35_verify_sdpa_split.py)
- [tests/test_qwen4_qsa_prefill_memory.py](tests/test_qwen4_qsa_prefill_memory.py)
- [tests/test_sdpa256_attention.py](tests/test_sdpa256_attention.py)
- [tests/test_sdpa256_bounded_route.py](tests/test_sdpa256_bounded_route.py)
- [tests/test_status_endpoint.py](tests/test_status_endpoint.py)

</details>



## Purpose and Scope
This document details the architecture, implementation, and integration mechanics of the `omlx/custom_kernels` native extension tree within oMLX. It covers custom Metal performance shaders and compiled kernels—including optimized attention (`attention`), quantized matrix multiplication (`quant_matmul`), low-precision arithmetic (`lowbit`), sparse indexing (`sparse_index`), and mixture-of-experts staging (`moe_staging`)—along with NAX tiling helpers, kernel loaders, and runtime ABI-checking routines that bypass stock MLX limitations on Apple Silicon [omlx/patches/sdpa256_attention.py:1-25](), [omlx/patches/qwen35_fa256_attention.py:1-16]().

---

## 1. Native Extension Tree (`omlx/custom_kernels`)
The `omlx/custom_kernels` package provides specialized Metal compute shaders and helper utilities compiled or bound dynamically for high-performance inference on Apple Silicon. The module hierarchy maps to core performance bottlenecks in LLM and VLM execution pipelines:

* `attention`: Houses steel-template attention kernels (`fa256_attention`) optimized for head-dimension 256 long-context prefills [omlx/patches/qwen35_fa256_attention.py:1-15]().
* `quant_matmul`: Provides high-throughput quantized matrix multiplication primitives (`fast`) used by routed Mixture-of-Experts (MoE) layers [omlx/patches/deepseek_v4/switch_layers.py:1-16]().
* `lowbit`: Implements custom packing and unpacking routines for sub-4-bit formats.
* `sparse_index`: Manages sparse routing indices and token re-ordering metadata for Dynamic Sparse Attention (DSA) and Sparse Mixture of Experts.
* `moe_staging`: Orchestrates expert weight layouts and tile building buffers for parallel expert execution.

```mermaid
graph TD
    subgraph Natural Language Space
        A["Long Context Prefill"]
        B["MoE Routed GEMM"]
        C["Sparse Attention"]
    end
    subgraph Code Entity Space
        D["omlx/patches/qwen35_fa256_attention.py"]
        E["omlx/custom_kernels/attention.py"]
        F["omlx/patches/deepseek_v4/switch_layers.py"]
        G["omlx/custom_kernels/quant_matmul.py"]
        H["omlx/patches/sdpa256_attention.py"]
    end
    A --> D
    D --> E
    B --> F
    F --> G
    C --> H
```

Sources: [omlx/patches/sdpa256_attention.py:1-25](), [omlx/patches/qwen35_fa256_attention.py:1-16](), [omlx/patches/deepseek_v4/switch_layers.py:1-16]()

---

## 2. NAX Tiling Helpers and Hardware Abstraction
To support next-generation Apple Silicon (such as the M5 family and NAX-enabled hardware), oMLX includes hardware detection and tile-scheduling helpers [omlx/utils/hardware.py:1-25](), [omlx/patches/m5_gather_qmm.py:1-42](). 

The `is_nax_available()` helper queries underlying Metal device features to determine whether tensor-unit accelerated kernels (such as `*_gather_qmm_rhs_nax`) can be safely dispatched [omlx/patches/m5_gather_qmm.py:26-35]().

| Hardware Feature | Detection Mechanism | Target Kernels | Fallback Path |
| :--- | :--- | :--- | :--- |
| **NAX Tensor Units** | `is_nax_available()` [omlx/patches/m5_gather_qmm.py:142-150]() | `gather_qmm_rhs_nax`, segmented tile scheduling | Stock MLX steel/unfused kernels |
| **M1/M2 Vector Limits** | `get_apple_gpu_generation()` [omlx/utils/hardware.py:125-132]() | Split query-row half dispatches [omlx/patches/sdpa256_attention.py:19-21]() | Standard 1-pass execution |
| **Head Dim 256 Support**| `_native_kernel()` check [omlx/patches/qwen35_fa256_attention.py:104-112]() | `fa256_attention` [omlx/patches/qwen35_fa256_attention.py:109-111]() | `_flash_sdpa256` fallback [omlx/patches/sdpa256_attention.py:101-165]() |

Sources: [omlx/patches/sdpa256_attention.py:19-25](), [omlx/patches/qwen35_fa256_attention.py:104-112](), [omlx/utils/hardware.py:125-132](), [omlx/patches/m5_gather_qmm.py:26-53]()

---

## 3. Attention and Quantized Matmul Kernels
Standard MLX implementations of scaled dot-product attention (SDPA) for head dimension 256 can trigger memory-guard ceilings during chunked prefill due to O($L^2$) intermediate score matrix materialization [omlx/patches/sdpa256_attention.py:1-9](). oMLX routes these qualifying calls through custom kernels [omlx/patches/qwen35_fa256_attention.py:1-15]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Attention Query Input"] --> B{"Check Head Dim & Mask"}
        B -- "head_dim=256 & Causal" --> C["fa256_attention Kernel"]
        B -- "Array Mask or Pre-NAX" --> D["_array_tiled_sdpa256 Fallback"]
        B -- "Default / Other" --> E["mx.fast.scaled_dot_product_attention"]
    end
    subgraph Code Entity Space
        C --> F["omlx/custom_kernels/attention.py"]
        D --> G["omlx/patches/sdpa256_attention.py"]
        E --> H["mlx.core.fast"]
    end
```

Similarly, MoE routed gate/up projections are fused to eliminate redundant `gather_qmm` launches [omlx/patches/qwen35_moe_gate_up.py:1-22](). The fusion mechanism concatenates gate and up weights along the output axis, executing a single `gather_qmm` over `[E, 2*inter, hidden]` [omlx/patches/qwen35_moe_gate_up.py:113-125]().

Sources: [omlx/patches/sdpa256_attention.py:1-165](), [omlx/patches/qwen35_fa256_attention.py:1-15](), [omlx/patches/qwen35_moe_gate_up.py:1-125]()

---

## 4. Kernel Build, Loader, and ABI-Check Mechanics
Runtime-compiled Metal shaders (such as the block builder in DeepSeek V4 switch layers) are compiled via `mx.fast.metal_kernel()` with custom template parameters [omlx/patches/deepseek_v4/switch_layers.py:84-147]().

```python
# Example of runtime Metal kernel compilation pattern
builder = _mxfp4_block_builder(num_experts, bm)
return builder(
    inputs=[indices],
    template=[
        ("NUM_EXPERTS", num_experts),
        ("BM", bm),
        ("M", indices.size),
        ("MAX_BLOCKS", max_blocks),
    ],
    grid=(num_experts, 1, 1),
    threadgroup=(num_experts, 1, 1),
    output_shapes=[(max_blocks, 3), (1,)],
    output_dtypes=[mx.int32, mx.int32],
)
```

To prevent hardware regression and handle defective drivers (e.g., M5 NAX tail over-reads on `gather_qmm`), oMLX kernels self-arm via canary test executions [omlx/patches/m5_gather_qmm.py:20-35](). The canary runs a synthetic workload with poisoned memory boundaries to verify numerical correctness before routing high-throughput production workloads into the native extension tree [omlx/patches/m5_gather_qmm.py:80-118]().

Sources: [omlx/patches/deepseek_v4/switch_layers.py:84-166](), [omlx/patches/m5_gather_qmm.py:20-118]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/triage.js](.github/scripts/triage.js)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/TESTING.md](docs/TESTING.md)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py)
- [omlx/patches/qwen35_gdn_prework.py](omlx/patches/qwen35_gdn_prework.py)
- [omlx/patches/qwen35_moe_routed_decode.py](omlx/patches/qwen35_moe_routed_decode.py)
- [omlx/patches/qwen35_moe_router.py](omlx/patches/qwen35_moe_router.py)
- [omlx/patches/row_exact_qmv.py](omlx/patches/row_exact_qmv.py)
- [tests/test_qwen35_fp16_decode.py](tests/test_qwen35_fp16_decode.py)
- [tests/test_qwen35_gdn_prework.py](tests/test_qwen35_gdn_prework.py)
- [tests/test_qwen35_moe_routed_decode.py](tests/test_qwen35_moe_routed_decode.py)
- [tests/test_qwen35_moe_router.py](tests/test_qwen35_moe_router.py)
- [tests/test_qwen35_moe_verify_window.py](tests/test_qwen35_moe_verify_window.py)
- [tests/test_qwen4_attn_fused.py](tests/test_qwen4_attn_fused.py)
- [tests/test_qwen4_verify_attention_rows.py](tests/test_qwen4_verify_attention_rows.py)
- [tests/test_row_exact_qmv.py](tests/test_row_exact_qmv.py)

</details>



This page provides a high-level overview of the `omlx` development and contribution workflow, covering repository layout, developer setup, testing organization, and CI/CD pipelines. As a parent page, it introduces core concepts and links to detailed child pages for execution specifics.

## Repository Layout and Contribution Workflow

The development workflow starts with a local fork and clone of the repository. Setting up a development environment involves installing dependencies and building native custom Metal kernels [docs/CONTRIBUTING.md:11-25](). Contributors must keep changes focused, provide regression tests for bug fixes, adhere to the existing code style, and follow the pull request lifecycle [docs/CONTRIBUTING.md:26-90]().

```mermaid
graph TD
    ForkRepo["Fork and Clone omlx"] --> DevSetup["make dev target"]
    DevSetup --> NativeKernels["Build Custom Metal Kernels omlx/custom_kernels"]
    NativeKernels --> FeatureBranch["Create Branch fix/describe-the-change"]
    FeatureBranch --> SubmitPR["Submit PR and Run CI"]
```
Sources: `docs/CONTRIBUTING.md:11-91]()`

---

## 16.1 Testing Strategy

The test suite spans hundreds of files in `tests/`, covering unit tests, integration paths, web UI tests [apps/omlx-web/tests/](), macOS Python tests [apps/omlx-mac/Tests/python/](), and specialized kernel parity checks like Qwen3.5 GDN prework verification [tests/test_qwen35_gdn_prework.py:1-48]() and MoE router validation [tests/test_qwen35_moe_router.py:1-44](). For detailed guidance on running specific subsets, fixtures, and timing configurations, see [Testing Strategy](#16.1) and `docs/TESTING.md` [docs/TESTING.md:1-78]().

```mermaid
graph TD
    PytestRun["pytest execution"] --> ServerTests["Server Tests tests/"]
    PytestRun --> WebUITests["Web UI Tests apps/omlx-web/tests/"]
    PytestRun --> MacTests["macOS Tests apps/omlx-mac/Tests/python/"]
    ServerTests --> KernelParity["Kernel Parity tests/test_qwen35_gdn_prework.py"]
```
Sources: `docs/TESTING.md:1-78()`, `tests/test_qwen35_gdn_prework.py:1-48]()`

---

## 16.2 CI/CD and Release Automation

Automated pipelines handle continuous integration, wheel building, formula updates, issue triage, and stale issue management via GitHub Actions workflows and scripts [docs/CONTRIBUTING.md:80-90](). Issue and pull request templates enforce structured reporting for bug tracking and review [docs/CONTRIBUTING.md:5-10](). For comprehensive documentation on workflow definitions and helper scripts, see [CI/CD and Release Automation](#16.2).

```mermaid
graph TD
    EventTrigger["GitHub Event Push/PR/Schedule"] --> WorkflowCI["CI Validation ci.yml"]
    EventTrigger --> TriageWorkflow["Triage Automation triage.yml"]
    EventTrigger --> StaleWorkflow["Stale Cleanup stale.yml"]
    IssueCreation["New Issue / PR"] --> Templates["Templates bug_report.yml"]
```
Sources: `.github/workflows/triage.yml()`, `.github/workflows/stale.yml()`, `.github/ISSUE_TEMPLATE/bug_report.yml()`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TESTING.md](docs/TESTING.md)
- [omlx/cluster/launch.py](omlx/cluster/launch.py)
- [omlx/cluster/liveness.py](omlx/cluster/liveness.py)
- [omlx/cluster/node_role.py](omlx/cluster/node_role.py)
- [omlx/cluster/routes.py](omlx/cluster/routes.py)
- [omlx/cluster/runtime.py](omlx/cluster/runtime.py)
- [omlx/cluster/ssh_keys.py](omlx/cluster/ssh_keys.py)
- [omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py](omlx/patches/mlx_vlm_qwen4_exp_compat/vendor/mlx_vlm/models/qwen4_exp/attn_fused.py)
- [omlx/patches/qwen35_gdn_prework.py](omlx/patches/qwen35_gdn_prework.py)
- [omlx/patches/qwen35_moe_routed_decode.py](omlx/patches/qwen35_moe_routed_decode.py)
- [omlx/patches/qwen35_moe_router.py](omlx/patches/qwen35_moe_router.py)
- [omlx/patches/row_exact_qmv.py](omlx/patches/row_exact_qmv.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_cluster_discovery.py](tests/test_cluster_discovery.py)
- [tests/test_cluster_interpreter_parity.py](tests/test_cluster_interpreter_parity.py)
- [tests/test_cluster_launch.py](tests/test_cluster_launch.py)
- [tests/test_cluster_liveness.py](tests/test_cluster_liveness.py)
- [tests/test_cluster_routes.py](tests/test_cluster_routes.py)
- [tests/test_cluster_runtime_version_source.py](tests/test_cluster_runtime_version_source.py)
- [tests/test_cluster_ssh_keys.py](tests/test_cluster_ssh_keys.py)
- [tests/test_qwen35_fp16_decode.py](tests/test_qwen35_fp16_decode.py)
- [tests/test_qwen35_gdn_prework.py](tests/test_qwen35_gdn_prework.py)
- [tests/test_qwen35_moe_routed_decode.py](tests/test_qwen35_moe_routed_decode.py)
- [tests/test_qwen35_moe_router.py](tests/test_qwen35_moe_router.py)
- [tests/test_qwen35_moe_verify_window.py](tests/test_qwen35_moe_verify_window.py)
- [tests/test_qwen4_attn_fused.py](tests/test_qwen4_attn_fused.py)
- [tests/test_qwen4_verify_attention_rows.py](tests/test_qwen4_verify_attention_rows.py)
- [tests/test_row_exact_qmv.py](tests/test_row_exact_qmv.py)
- [tests/test_server_prefill_memory_handler.py](tests/test_server_prefill_memory_handler.py)

</details>



## Purpose and Scope
This page details the testing strategy for `omlx`, covering the ~486-file `pytest` suite, global and local fixtures defined in `tests/conftest.py`, the architectural distinction between unit and integration tests, specialized kernel parity tests for cutting-edge model architectures, cluster test isolation, and the official testing guidelines maintained in `docs/TESTING.md`.

---

## Test Suite Layout and Isolation
The test suite is partitioned into distinct directories based on component boundaries. Server tests reside in `tests/`, while web dashboard tests are housed in `apps/omlx-web/tests/`, and macOS-specific Python tests are located in `apps/omlx-mac/Tests/python/` [docs/TESTING.md:1-3]().

To ensure that the FastAPI server functions correctly without depending on frontend applications, the Continuous Integration (CI) pipeline removes the `apps/` directory after running the core server test suite, re-collects server tests, and executes `omlx serve` to verify the API-only fallback [docs/TESTING.md:1-3]().

```mermaid
graph TD
    A["Pytest Runner"] --> B["tests/ (Server Tests)"]
    A --> C["apps/omlx-web/tests/ (Web UI Tests)"]
    A --> D["apps/omlx-mac/Tests/python/ (macOS Python Tests)"]
    B --> E["API-Only Fallback Verification"]
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Test Suite Partitioning and Execution Pipeline*

Sources: `docs/TESTING.md:1-3()`

---

## Pytest Configuration and Global Fixtures
The test session initializes in `tests/conftest.py`, which configures environment settings, installs necessary stubs, and establishes concurrency guards for Metal GPU operations [tests/conftest.py:8-70]().

### Environment and Stubs
* **TF32 Precision Control**: MLX floating-point precision is set to standard FP32 by default during testing to ensure deterministic parity checks: `os.environ.setdefault("MLX_ENABLE_TF32", "0")` [tests/conftest.py:8-10]().
* **Torch Stub Integration**: The torch stub (`omlx._torch_stub`) is installed immediately upon collection to satisfy `xgrammar` and compilation dependencies when running in environments without a full PyTorch installation [tests/conftest.py:25-30]().
* **M5 Hardware Workarounds**: M5 gather-qmm workarounds are applied automatically at session startup to support tensor unit gather operations [tests/conftest.py:32-37]().

### Serialized GPU Execution via Xdist
Because model and kernel numerics tests place heavy demands on the Metal GPU, `pytest-collection-modifyitems` dynamically assigns specific test categories (such as DeepSeek, Qwen3.5/4, GLM-5, and MoE offload tests) to a shared `gpu` xdist group [tests/conftest.py:44-70](). This prevents concurrent command buffer submissions from tripping Metal GPU timeouts [tests/conftest.py:41-43]().

```mermaid
graph TD
    subgraph "Pytest Collection Phase"
    X["pytest_collection_modifyitems"] --> Y{{"Matches _GPU_SERIAL_TEST_FILES?"}}
    Y -- "Yes" --> Z1["Assign xdist_group='gpu'"]
    Y -- "No" --> Z2["Assign xdist_group=item.nodeid"]
    end
    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:1px
    style Z1 fill:none,stroke:#000,stroke-width:1px
    style Z2 fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Dynamic Xdist Group Assignment for GPU Tests*

Sources: `tests/conftest.py:8-70()`

---

## Kernel Parity and Specialized Model Tests
A core pillar of `omlx`'s testing strategy is ensuring bit-exact parity between high-performance custom Metal kernels and their uncompiled reference implementations.

### Qwen3.5/3.6 GDN Prework Parity
The fused Gated Delta Network (GDN) prework kernel merges multiple small tensor dispatches (conv-state concatenation, depthwise conv1d, SiLU, q/k/v splits, RMS norms, and scalar scales) into a single Metal launch [omlx/patches/qwen35_gdn_prework.py:5-13](). Parity tests in `tests/test_qwen35_gdn_prework.py` assert bit-exactness against the composed reference chain (`_composed`) across various sequence lengths and batch sizes [tests/test_qwen35_gdn_prework.py:53-86]().

```mermaid
graph TD
    A["_composed(qkv, conv_state, conv1d)"] --> B["Concatenate & Conv1D"]
    B --> C["SiLU & Split (q, k, v)"]
    C --> D["Normalize QK & Scale"]
    
    E["gdn_prework_fused(...)"] --> F["Single Metal Kernel Launch"]
    
    D -.->|"Bit-Exact Assertion"| F
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: GDN Prework Parity Verification Flow*

Sources: `omlx/patches/qwen35_gdn_prework.py:5-13()`, `tests/test_qwen35_gdn_prework.py:53-86()`

### MoE Routed Decode and Verify Windows
Mixture-of-Experts (MoE) optimizations (such as Qwen3.5-MoE and Qwen4-exp routed decodes) are validated for numerical equivalence through specialized tests like `tests/test_qwen35_moe_routed_decode.py` and `tests/test_qwen35_moe_verify_window.py` [tests/test_qwen35_moe_routed_decode.py:1-3](), [tests/test_qwen35_moe_verify_window.py:1-6](). These tests compare single-token fused decode outputs against sequential un-fused executions across quantized formats (4-bit, 5-bit, 6-bit, and 8-bit groups) [tests/test_qwen35_moe_routed_decode.py:114-139]().

Sources: `tests/test_qwen35_moe_routed_decode.py:1-140()`, `tests/test_qwen35_moe_verify_window.py:1-150()`

---

## Cluster and Infrastructure Testing
Distributed cluster operations, SSH key management, and remote worker bootstrapping are rigorously tested with dedicated fixtures and mocked transports.

### Filesystem Isolation (`cluster_home`)
The autouse `cluster_home` fixture in `tests/conftest.py` isolates each test inside a temporary directory for cluster interpreter shims and SSH credentials, preventing interference with default local paths (`~/.ssh` and `HOME`) [tests/conftest.py:124-142]().

### Cluster Launch and Route Validation
* **Process Teardown & Survivors**: Tests in `tests/test_cluster_launch.py` verify that `stop_deployment_processes` correctly sweeps rank processes and identifies lingering survivors or unkillable Metal driver wedges (`DistributedTeardownError`) [tests/test_cluster_launch.py:59-96]().
* **Admin API Routes**: `tests/test_cluster_routes.py` exercises FastAPI endpoints under `omlx.cluster.routes`, validating SSH key generation policies, worker claims, and cluster plan execution [tests/test_cluster_routes.py:1-88]().

Sources: `tests/conftest.py:124-142()`, `tests/test_cluster_launch.py:59-96()`, `tests/test_cluster_routes.py:1-88()`

---

## Server Error Handling and Prefill Memory Guards
Error propagation from inference engines to HTTP client responses is validated via integration tests. For instance, `tests/test_server_prefill_memory_handler.py` ensures that `PrefillMemoryExceededError` and `PrefillMemoryAbortedError` are correctly mapped to HTTP status code `400` with standardized OpenAI-compatible error payloads and actionable CLI diagnostic suggestions [tests/test_server_prefill_memory_handler.py:1-114]().

Sources: `tests/test_server_prefill_memory_handler.py:1-114()`

---

## CI Timing, Durations, and Guidance
Per `docs/TESTING.md`, CI pipelines execute all default tests on Python 3.11 on pull requests and pushes to `main`, while daily scheduled workflows cover Python 3.11, 3.12, and 3.13 [docs/TESTING.md:32-35](). 

Local test execution can be profiled using pytest duration reporting to isolate slow test phases:
```bash
python -m pytest --durations=50 --junitxml=test-results.xml
```
[docs/TESTING.md:32-35]()

Sources: `docs/TESTING.md:32-35()`

---

# Page: CI/CD and Release Automation

# CI/CD and Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/triage.js](.github/scripts/triage.js)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.github/workflows/update-formula.yml](.github/workflows/update-formula.yml)
- [.gitignore](.gitignore)
- [apps/omlx-web/tests/hf_repo_id_ui.test.cjs](apps/omlx-web/tests/hf_repo_id_ui.test.cjs)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [omlx/admin/benchmark.py](omlx/admin/benchmark.py)
- [omlx/utils/proc_memory.py](omlx/utils/proc_memory.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)
- [tests/test_proc_memory.py](tests/test_proc_memory.py)

</details>



## Purpose and Scope

This page documents the continuous integration, release automation, issue/PR governance, and triage infrastructure for oMLX. The codebase relies on GitHub Actions workflows, issue/PR templates, and custom JavaScript helper scripts to maintain code quality, automate macOS testing across multiple Python versions, distribute Homebrew updates, and enforce contributor workflows.

Sources: `[.github/workflows/ci.yml:1-30]`, `[.github/workflows/update-formula.yml:1-20]()`

---

## 1. GitHub Actions Workflows

The oMLX project maintains several primary GitHub Actions workflows to govern pull requests, pushes, scheduled test suites, Homebrew formula releases, and issue management.

### Continuous Integration (`ci.yml`)

The main CI workflow executes on pushes and pull requests to `main`, daily schedules, and manual dispatches. It runs on `macos-15` runners to ensure native Apple Silicon compilation and MLX integration paths are valid.

```
+-----------------------------------------------------------------+
|                       ci.yml Workflow                           |
|                                                                 |
|  [push/pr/schedule] ---> [test Job (macos-15)]                  |
|                               |                                 |
|         +---------------------+---------------------+           |
|         |                     |                     |           |
|         v                     v                     v           |
|  [setup-python]      [Install Dependencies]  [Run Unit Tests]   |
|  (Matrix: 3.11-3.13) (pip install -e ".[mcp]")  (pytest xdist)   |
|                                                             |
|         +-------------------------------------------+           |
|         |                                           |           |
|         v                                           v           |
|  [Run Web UI Tests]                    [Check API-only Server]  |
|  (node --test cjs)                     (omlx serve smoke test)  |
+-----------------------------------------------------------------+
```
Sources: `[.github/workflows/ci.yml:1-89]()`

The `test` job utilizes a dynamic Python version matrix: PRs and pushes run on Python `3.11`, whereas scheduled and manual workflow runs cover Python `3.11`, `3.12`, and `3.13` `[.github/workflows/ci.yml:20-30]()`. 

Key steps executed within `ci.yml`:
1. **Checkout & Setup**: Uses `actions/checkout` and `actions/setup-python` with pip caching `[.github/workflows/ci.yml:32-39]()`.
2. **Dependency Installation**: Installs the package in editable mode with MCP extras (`python -m pip install -e ".[mcp]"`) along with `pytest`, `pytest-asyncio`, and `pytest-xdist` `[.github/workflows/ci.yml:40-45]()`.
3. **Unit Testing**: Executes `pytest` across core test directories, excluding slow and integration tests, distributed via `pytest-xdist` (`-n 3 --dist loadgroup`) `[.github/workflows/ci.yml:46-52]()`.
4. **Web UI Script Tests**: Executes Node.js test scripts for the web frontend components (`apps/omlx-web/tests/*.test.cjs`) `[.github/workflows/ci.yml:53-61]()`.
5. **API-Only Smoke Test**: Removes the `apps/` directory to verify that the core server imports and runs without the web bundle. It boots `omlx serve` in the background, hits `/health` and `/v1/models` using `curl`, verifies authentication, asserts that `/admin` returns `404` when the web bundle is absent, and validates log output `[.github/workflows/ci.yml:62-83]()`.

Sources: `[.github/workflows/ci.yml:1-89]()`

### Homebrew Formula Updates (`update-formula.yml`)

When a new official release is published (`release: [published]`), the `update-formula.yml` workflow automatically bumps the Homebrew formula (`Formula/omlx.rb`) to point to the new tag and updates its SHA-256 checksum.

```
+-----------------------------------------------------------------+
|                    update-formula.yml                           |
|                                                                 |
|  [release published] ---> [Extract Version from Tag]            |
|                               |                                 |
|                               v                                 |
|                     [Calculate Tarball SHA256]                  |
|                               |                                 |
|                               v                                 |
|                     [Update Formula/omlx.rb]                    |
|                     (sed URL & sha256 fields)                   |
|                               |                                 |
|                               v                                 |
|                     [Commit & Push to main]                     |
+-----------------------------------------------------------------+
```
Sources: `[.github/workflows/update-formula.yml:1-50]()`

The workflow skips prereleases unless an RC tag is present and serializes runs using concurrency limits (`group: update-formula`, `cancel-in-progress: false`) to prevent race conditions during back-to-back releases `[.github/workflows/update-formula.yml:10-20]()`.

Sources: `[.github/workflows/update-formula.yml:1-50]()`

### Triage Automation (`triage.yml` & `stale.yml`)

Triage workflows run daily via cron (`0 19 * * *`) or upon issue comments (`issue_comment: [created]`) to manage issue and pull request aging `[.github/workflows/triage.yml:1-10]()`.

- **`triage.yml`**: Uses `actions/github-script` to execute `.github/scripts/triage.js`, checking open issues and pull requests against repository policies (e.g., converting large PRs from first-time contributors to draft status) `[.github/workflows/triage.yml:20-45]()`.
- **`stale.yml`**: Automatically flags and closes inactive issues and pull requests lacking activity for specified retention thresholds.

Sources: `[.github/workflows/triage.yml:1-46]`, `[.github/workflows/stale.yml:1-1]()`

---

## 2. Issue and PR Governance Templates

To maintain code quality and ensure structured reporting, oMLX enforces templates for bugs and pull requests.

### Bug Report Template (`bug_report.yml`)
Located in `.github/ISSUE_TEMPLATE/bug_report.yml`, this structured form captures:
- oMLX version and installation method (Source, Homebrew, macOS App).
- Hardware specifications (Mac chip, RAM).
- Model identifier and quantization format.
- Clear reproduction steps and relevant server logs.

### Pull Request Template (`pull_request_template.md`)
Contributors are required to fill out `.github/pull_request_template.md` upon opening a PR:

| Section | Requirement |
| :--- | :--- |
| **Summary** | Description of changes and link to related issue or idea. |
| **Validation** | Hardware specs (chip/RAM), model tested, and before/after benchmark numbers for performance patches. |
| **Checklist** | Confirmation that `CONTRIBUTING.md` was read, changes are fully understood, and UI changes include screenshots. |

Sources: `[.github/pull_request_template.md:1-13]()`, `[docs/CONTRIBUTING.md:1-90]()`

---

## 3. Helper Scripts and Automation Logic

The `.github/scripts/triage.js` script enforces repository lifecycle policies defined in discussion `#4256` and `docs/CONTRIBUTING.md`.

```
+-----------------------------------------------------------------+
|                        triage.js Logic                          |
|                                                                 |
|  [GitHub GraphQL API] ---> [Fetch Open PRs & Issues]            |
|                               |                                 |
|         +---------------------+---------------------+           |
|         |                                           |           |
|         v                                           v           |
|  [Draft Large PR Check]                     [Idle / Stale Checks] |
|  - Author association != trusted            - Draft PRs > 30 days |
|  - Additions + deletions > 1000             - Conflicts > 30 days |
|  - Action: Convert to draft & comment       - PRs idle > 60 days  |
+-----------------------------------------------------------------+
```
Sources: `[.github/scripts/triage.js:1-163]()`

### Key Policies Enforced by `triage.js`:
- **Large PR Protection**: If a pull request is opened by a first-time or untrusted contributor (`authorAssociation` not in `OWNER`, `MEMBER`, `COLLABORATOR`, `CONTRIBUTOR`) and total line changes (`additions + deletions`) exceed `1000` lines (for PRs created after `2026-10-05`), the script automatically converts the pull request to a draft and posts a explanatory comment linking to `CONTRIBUTING.md` `[.github/scripts/triage.js:7-141]()`.
- **Idle PR Closure**: Automatically closes draft PRs idle for over `30` days, conflicting PRs idle for over `30` days, and standard PRs idle for over `60` days, unless labeled `planned` `[.github/scripts/triage.js:12-163]()`.
- **`needs-info` Handling**: When an issue author replies to a `needs-info` labeled issue, the comment event listener automatically removes the `needs-info` label `[.github/workflows/triage.yml:20-26]`, `[.github/scripts/triage.js:143-147]()`.

Sources: `[.github/scripts/triage.js:1-163]`, `[.github/workflows/triage.yml:1-45]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/settings.py](omlx/settings.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the oMLX project. It serves as a technical reference for onboarding engineers to understand the internal language, data structures, and implementation details of the system.

## Core System Concepts

### Continuous Batching
The process of adding new requests to an inference batch as soon as others finish or as soon as capacity becomes available, rather than waiting for an entire batch to complete.
*   **Implementation**: Managed by the `Scheduler` class [omlx/scheduler.py:3-12]() using `mlx_lm.generate.BatchGenerator` [omlx/scheduler.py:33-38]() for efficient token generation.
*   **Data Flow**: Incoming requests are placed in a waiting queue and promoted to the running set when the scheduler verifies sufficient KV cache capacity [omlx/scheduler.py:8-12]().

### Tiered KV Cache
A multi-level storage architecture for Key-Value (KV) tensors designed to maximize context lengths and optimize memory bandwidth on Apple Silicon.
*   **Tier 1 (GPU/Hot)**: Active blocks in Metal memory managed by `PagedCacheManager` [omlx/scheduler.py:56-56]().
*   **Tier 2 (RAM)**: Inactive but frequently referenced blocks stored in host system memory.
*   **Tier 3 (SSD/Cold)**: Persisted blocks stored on disk in `.safetensors` format, managed by `PagedSSDCacheManager` [omlx/cache/paged_ssd_cache.py:3-15]().

### Prefix Caching
A mechanism that identifies common instruction prefixes (e.g., system prompts) and reuses their computed KV cache blocks across different requests to eliminate redundant prefill computation.
*   **Implementation**: `BlockAwarePrefixCache` [omlx/scheduler.py:58-58]() uses a hash-based index to map token sequences to block IDs stored via `PagedCacheManager`.

Sources: [omlx/scheduler.py:3-58](), [omlx/cache/paged_ssd_cache.py:3-15]()

## Code Entity Mapping: Inference & Scheduling

The following diagram bridges the natural language concept of request processing to the specific classes and files that implement them.

**Request Processing Flow**
```mermaid
graph TD
    subgraph "API_Space [omlx/api/]"
        A["OpenAI/Anthropic Request"] -- "Converted to" --> B["omlx.request.Request"]
    end

    subgraph "Engine_Space [omlx/engine/]"
        B -- "add_request()" --> C["omlx.engine.batched.BatchedEngine"]
        C -- "manages" --> D["omlx.scheduler.Scheduler"]
    end

    subgraph "Cache_Space [omlx/cache/]"
        D -- "lookup" --> E["BlockAwarePrefixCache"]
        E -- "manages" --> F["PagedCacheManager"]
        F -- "offloads to" --> G["PagedSSDCacheManager"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: [omlx/scheduler.py:3-58](), [omlx/request.py:1-83](), [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/engine/batched.py:62-98]()

## Quantization (oQ) Terminology

### oQ (oMLX Universal Dynamic Quantization)
The proprietary mixed-precision quantization system used in oMLX, combining GGUF-style layer strategies with dynamic non-quantization for sensitive tensors [omlx/oq.py:2-10]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **oQ Level** | Target bit-width tier (e.g., oQ4 for 4-bit base). | `OQ_LEVELS` [omlx/oq.py:66-66]() |
| **BPW** | Bits Per Weight. The actual average precision achieved after mixed-precision layout adjustment. | `estimate_bpw_and_size` [omlx/oq.py:81-81]() |
| **Quant Predicate** | A logic function that decides whether to quantize a specific tensor based on its path and sensitivity [omlx/oq.py:2-10](). | `universal_quant_predicate` [omlx/oq.py:86-86]() |
| **QuantPlan** | A byte-budgeted mixed-precision plan for a single quantization run [omlx/oq.py:2-10](). | `_build_quant_plan` [omlx/oq.py:36-36]() |

**Quantization Task Management**
```mermaid
graph LR
    subgraph "UI_Space [omlx/admin/]"
        UI["routes.py"] -- "API POST" --> Mgr["OQManager"]
    end

    subgraph "Task_Space [omlx/admin/oq_manager.py]"
        Mgr -- "spawns" --> Task["QuantTask"]
        Task -- "calls" --> OQ["omlx.oq.quantize_oq_streaming"]
    end

    subgraph "Execution [mlx/core]"
        OQ -- "uses" --> MLX["mlx.core"]
        Task -- "reports" --> Status["QuantStatus"]
    end

    style UI fill:none
    style Mgr fill:none
    style Task fill:none
    style OQ fill:none
    style MLX fill:none
    style Status fill:none
```
Sources: [omlx/oq.py:2-86](), [omlx/admin/routes.py:1-100](), [omlx/admin/oq_manager.py:1-20]()

## Specialized Engine Terms

### VLM (Vision-Language Model)
Engines capable of processing both text and image inputs.
*   **VLMBatchedEngine**: Specialized engine for vision-language models, handling image preprocessing, OCR support, and multi-image context integration [omlx/engine/vlm.py:3-24]().
*   **OCR Support**: Automatically adjusts prompts for document parsing models like `deepseekocr` or `glm_ocr` [omlx/engine/vlm.py:90-110]().
*   **VLM MTP (Multi-Token Prediction)**: Speculative decoding for vision models using a drafter to predict multiple tokens per step [omlx/scheduler.py:89-93]().

### DFlash
A block-diffusion speculative decoding engine that uses a draft model to accelerate generation [omlx/engine/batched.py:25-25]().

### IndexCache
A specialized optimization for DeepSeek and GLM-5 models using DSA (Dense-Sparse-Attention) layers to skip redundant indexer computation.

Sources: [omlx/engine/vlm.py:3-110](), [omlx/engine/batched.py:25-25](), [omlx/scheduler.py:89-93]()

## Administrative & Deployment Terms

### MCP (Model Context Protocol)
An open standard for connecting AI models to external tools and data sources, exposed through dedicated endpoints like `/v1/mcp/tools` and `/v1/mcp/execute`.

### Admin Dashboard
The web-based management interface for monitoring and controlling the oMLX server.
*   **I18n**: Supports dynamic locale switching for multiple languages (English, Chinese, Japanese, Korean, Spanish, Russian, Czech, Portuguese, and French).

### Sub-Keys
API keys derived from the master admin key, used for limited API access without administrative privileges [omlx/admin/routes.py:82-86]().

Sources: [omlx/admin/routes.py:82-120]()