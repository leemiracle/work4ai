<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 2 Getting Started · fetched 2026-11-25 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/from_scratch.yml](.github/workflows/from_scratch.yml)
- [README.md](README.md)
- [ai_agents/agents/examples/websocket-example/Taskfile.yml](ai_agents/agents/examples/websocket-example/Taskfile.yml)
- [ai_agents/agents/examples/websocket-example/tenapp/manifest.json](ai_agents/agents/examples/websocket-example/tenapp/manifest.json)
- [ai_agents/agents/examples/websocket-example/tenapp/scripts/install_python_deps.py](ai_agents/agents/examples/websocket-example/tenapp/scripts/install_python_deps.py)
- [core/src/ten_manager/src/check_env/check_cpp.rs](core/src/ten_manager/src/check_env/check_cpp.rs)
- [core/src/ten_manager/src/check_env/check_go.rs](core/src/ten_manager/src/check_env/check_go.rs)
- [core/src/ten_manager/src/check_env/check_nodejs.rs](core/src/ten_manager/src/check_env/check_nodejs.rs)
- [core/src/ten_manager/src/check_env/check_os.rs](core/src/ten_manager/src/check_env/check_os.rs)
- [core/src/ten_manager/src/check_env/check_python.rs](core/src/ten_manager/src/check_env/check_python.rs)
- [core/src/ten_manager/src/check_env/formatter.rs](core/src/ten_manager/src/check_env/formatter.rs)
- [docs/README-CN.md](docs/README-CN.md)
- [docs/README-ES.md](docs/README-ES.md)
- [docs/README-FR.md](docs/README-FR.md)
- [docs/README-IT.md](docs/README-IT.md)
- [docs/README-JP.md](docs/README-JP.md)
- [docs/README-KR.md](docs/README-KR.md)
- [docs/getting-started/quick-start.cn.md](docs/getting-started/quick-start.cn.md)
- [docs/getting-started/quick-start.md](docs/getting-started/quick-start.md)
- [docs/getting-started/websocket-voice-assistant-quick-start.cn.md](docs/getting-started/websocket-voice-assistant-quick-start.cn.md)
- [docs/getting-started/websocket-voice-assistant-quick-start.md](docs/getting-started/websocket-voice-assistant-quick-start.md)
- [packages/core_extensions/default_async_extension_python/manifest.json](packages/core_extensions/default_async_extension_python/manifest.json)
- [packages/core_extensions/default_extension_cpp/tools/run_script.py](packages/core_extensions/default_extension_cpp/tools/run_script.py)
- [packages/core_extensions/default_extension_go/manifest.json](packages/core_extensions/default_extension_go/manifest.json)
- [packages/core_extensions/default_extension_nodejs/manifest.json](packages/core_extensions/default_extension_nodejs/manifest.json)
- [packages/example_apps/transcriber_demo/manifest.json](packages/example_apps/transcriber_demo/manifest.json)
- [packages/example_apps/transcriber_demo/scripts/build.py](packages/example_apps/transcriber_demo/scripts/build.py)
- [packages/example_apps/transcriber_demo/scripts/install_deps.py](packages/example_apps/transcriber_demo/scripts/install_deps.py)

</details>



This page provides an overview of how to get started with the TEN Framework. It covers system requirements, the installation workflow, and your first steps to creating and running a TEN application. 

For detailed installation instructions across different platforms, see [Installation and Setup](#2.1). For a complete walkthrough of building your first voice assistant, see [Quick Start Guide](#2.2). For information about setting up a development environment with containers and VS Code, see [Development Environment](#2.3).

## Purpose and Scope

This section introduces the essential steps to begin developing with TEN Framework:
- Installing required tools (`tman`, `tgn`, and language runtimes)
- Creating and running your first TEN application
- Understanding different development workflow options
- Verifying your environment setup

## System Requirements

TEN Framework supports multiple platforms and requires specific language runtimes for its multi-language architecture.

### Supported Platforms

| Platform | Architectures | Status |
|----------|---------------|--------|
| Linux | x64, arm64 | Fully supported |
| macOS | x64 (Intel), arm64 (Apple Silicon) | Fully supported |
| Windows | x64 | Fully supported |

### Required Language Runtimes

| Runtime | Minimum Version | Purpose |
|---------|----------------|---------|
| Python | 3.10 (only) | Python extensions and `tman` |
| Go | 1.20+ | Go extensions and applications |
| Node.js | LTS (v18+) | Frontend and Node.js extensions |
| C++ Compiler | gcc/clang/msvc | C++ extensions (optional) |

**Important**: TEN Framework currently supports only Python 3.10. Other Python versions are not compatible.

Sources: [docs/getting-started/quick-start.md:10-25](), [.github/workflows/from_scratch.yml:22-50](), [core/src/ten_manager/src/check_env/check_python.rs:1-100]()

## Core Tools Overview

```mermaid
graph TB
    subgraph "Development Tools"
        TMAN["tman<br/>(TEN Manager)<br/>Rust binary"]
        TGN["tgn<br/>(TEN GN)<br/>C++ build system"]
        TASK["task<br/>(Task runner)<br/>Build orchestration"]
    end
    
    subgraph "Language Runtimes"
        PYTHON["Python 3.10<br/>Extensions & scripts"]
        GO["Go 1.20+<br/>Applications & extensions"]
        NODE["Node.js<br/>Frontend & extensions"]
        CPP["C++ Compiler<br/>Native extensions"]
    end
    
    subgraph "Package Managers"
        UV["uv<br/>Python package manager"]
        BUN["bun<br/>JavaScript package manager"]
        GOPKG["go modules<br/>Go package manager"]
    end
    
    TMAN --> PYTHON
    TMAN --> UV
    TGN --> CPP
    TASK --> TMAN
    TASK --> TGN
    TASK --> BUN
    TASK --> GO
    
    PYTHON --> UV
    NODE --> BUN
    GO --> GOPKG
```

**Diagram: TEN Framework Development Stack**

### tman (TEN Manager)

The primary command-line tool for TEN Framework development. Written in Rust, it provides:

- **Package management**: `tman install` downloads extensions and dependencies from the TEN cloud store
- **Project creation**: `tman install app <name>` creates new applications from templates
- **Environment validation**: `tman check env` verifies all required tools are present
- **Build orchestration**: `tman run build` triggers multi-language builds
- **Designer server**: `tman designer` launches the visual graph editor

The `tman` binary is distributed via platform-specific package managers (apt, brew, winget) or installation scripts.

### tgn (TEN GN)

The C/C++ build system for TEN Framework, based on Google's GN. Required only if you develop or use C++ extensions.

- Compiles C++ extensions to native libraries (`.so`, `.dylib`, `.dll`)
- Manages C++ dependencies and build configurations
- Invoked automatically by `tman run build` when C++ extensions are present

### Task Runner

Build orchestration tool that provides high-level commands defined in `Taskfile.yml`:

- `task install`: Install all dependencies (TEN packages, Python, Node.js)
- `task build`: Build all components (Go apps, C++ extensions, Node.js extensions)
- `task run`: Start the application services

Sources: [core/src/ten_manager/src/check_env/check_cpp.rs:1-100](), [packages/example_apps/transcriber_demo/scripts/build.py:1-50](), [ai_agents/agents/examples/websocket-example/Taskfile.yml:1-30]()

## Installation Workflow

```mermaid
graph LR
    subgraph "Phase 1: System Setup"
        CHECK_OS["Verify OS<br/>check_os.rs"]
        INSTALL_PYTHON["Install Python 3.10<br/>python.org"]
        INSTALL_GO["Install Go 1.20+<br/>go.dev"]
        INSTALL_NODE["Install Node.js<br/>nodejs.org"]
    end
    
    subgraph "Phase 2: TEN Tools"
        INSTALL_TMAN["Install tman<br/>apt/brew/winget"]
        VERIFY_TMAN["tman --version<br/>tman check env"]
        INSTALL_TGN["Install tgn<br/>(optional)<br/>install_tgn.sh"]
    end
    
    subgraph "Phase 3: Package Managers"
        INSTALL_TASK["Install task<br/>go install"]
        INSTALL_UV["Install uv<br/>(optional)<br/>Python pkgs"]
        INSTALL_BUN["Install bun<br/>(optional)<br/>JS pkgs"]
    end
    
    CHECK_OS --> INSTALL_PYTHON
    CHECK_OS --> INSTALL_GO
    CHECK_OS --> INSTALL_NODE
    
    INSTALL_PYTHON --> INSTALL_TMAN
    INSTALL_GO --> INSTALL_TMAN
    INSTALL_NODE --> INSTALL_TMAN
    
    INSTALL_TMAN --> VERIFY_TMAN
    VERIFY_TMAN --> INSTALL_TGN
    VERIFY_TMAN --> INSTALL_TASK
    
    INSTALL_TASK --> INSTALL_UV
    INSTALL_TASK --> INSTALL_BUN
```

**Diagram: Installation Workflow Phases**

### Phase 1: System Prerequisites

Install the required language runtimes for your platform. The exact installation method depends on your operating system:

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install python3.10 golang-go nodejs npm
```

**macOS**:
```bash
brew install python@3.10 go node
```

**Windows**:
- Python 3.10: Download from python.org
- Go: Download from go.dev
- Node.js: Download from nodejs.org

### Phase 2: Installing tman

The recommended method is using platform package managers:

**Linux (Ubuntu/Debian)**:
```bash
sudo add-apt-repository ppa:ten-framework/ten-framework
sudo apt update
sudo apt install tman
```

**macOS**:
```bash
brew install TEN-framework/ten-framework/tman
```

**Windows**:
```powershell
winget install TEN-framework.tman
```

Alternative installation via script:
```bash
# Linux/macOS
bash <(curl -fsSL https://raw.githubusercontent.com/TEN-framework/ten-framework/main/tools/tman/install_tman.sh)

# Windows
irm https://raw.githubusercontent.com/TEN-framework/ten-framework/main/tools/tman/install_tman.ps1 | iex
```

After installation, verify with:
```bash
tman --version
tman check env
```

The `tman check env` command validates your entire development environment by checking for required tools and versions.

### Phase 3: Optional Tools

For advanced workflows, install additional package managers:

```bash
# Task runner (recommended)
go install github.com/go-task/task/v3/cmd/task@latest

# uv (fast Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# bun (fast JavaScript package manager)
curl -fsSL https://bun.sh/install | bash
```

Sources: [docs/getting-started/quick-start.md:85-213](), [.github/workflows/from_scratch.yml:178-213](), [core/src/ten_manager/src/check_env/check_os.rs:1-50](), [core/src/ten_manager/src/check_env/check_python.rs:1-100](), [core/src/ten_manager/src/check_env/check_nodejs.rs:1-100]()

## Creating Your First Application

The TEN Framework provides example applications that demonstrate core functionality. The `transcriber_demo` is a minimal application suitable for learning the framework.

```mermaid
graph TD
    subgraph "Create Application"
        CREATE["tman install app<br/>transcriber_demo"]
        CD["cd transcriber_demo"]
    end
    
    subgraph "Install Dependencies"
        TMAN_INSTALL["tman install<br/>Download TEN packages<br/>from cloud store"]
        DEPS_INSTALL["tman run install_deps<br/>or task install<br/>Python & npm packages"]
    end
    
    subgraph "Package Structure"
        MANIFEST["manifest.json<br/>App metadata"]
        PROPERTY["property.json<br/>Configuration"]
        TEN_PACKAGES["ten_packages/<br/>Extensions"]
        SCRIPTS["scripts/<br/>build.py<br/>install_deps.py"]
    end
    
    subgraph "Build & Run"
        BUILD["tman run build<br/>or task build<br/>Compile Go/C++/TS"]
        RUN["tman run start<br/>or task run<br/>Start services"]
    end
    
    CREATE --> CD
    CD --> TMAN_INSTALL
    TMAN_INSTALL --> TEN_PACKAGES
    TMAN_INSTALL --> DEPS_INSTALL
    DEPS_INSTALL --> BUILD
    BUILD --> RUN
    
    CD --> MANIFEST
    CD --> PROPERTY
    CD --> SCRIPTS
```

**Diagram: First Application Workflow**

### Step-by-Step: transcriber_demo

**1. Create the application:**
```bash
tman install app transcriber_demo
cd transcriber_demo
```

This command:
- Downloads the `transcriber_demo` template from the TEN cloud store
- Creates project structure with `manifest.json` and `property.json`
- Initializes the `ten_packages/` directory

**2. Install TEN packages:**
```bash
tman install
```

This command:
- Reads dependencies from [manifest.json]()
- Downloads extension packages (ASR, TTS, control extensions)
- Installs system packages like `ten_runtime_python` and `ten_runtime_go`
- Places all packages in `ten_packages/` directory structure

The package structure after installation:
```
ten_packages/
├── system/
│   ├── ten_runtime_python/
│   │   └── lib/libten_runtime_python.so
│   └── ten_runtime_go/
│       └── tools/build/main.go
├── extension/
│   ├── azure_asr_python/
│   ├── web_audio_control_go/
│   └── vtt_nodejs/
└── addon_loader/
    └── nodejs_addon_loader/
```

**3. Install language-specific dependencies:**
```bash
tman run install_deps
# Or with task:
task install
```

This executes [scripts/install_deps.py]() which:
- Finds all `requirements.txt` files in extensions and installs Python packages
- Finds all `package.json` files and installs Node.js dependencies
- Uses `pip` or `uv` for Python, `npm` or `bun` for Node.js

**4. Configure API keys:**

Create `.env` file with service credentials:
```bash
AZURE_STT_KEY=your_azure_speech_api_key
AZURE_STT_REGION=eastus
AZURE_STT_LANGUAGE=en-US
```

**5. Build the application:**
```bash
tman run build
# Or with task:
task build
```

This executes [scripts/build.py]() which:
- Builds the Go application using [ten_runtime_go/tools/build/main.go]()
- Compiles C++ extensions using `tgn` (if present)
- Transpiles TypeScript extensions using `tsc` (if present)
- Outputs compiled binaries to `bin/main` (or `bin/main.exe` on Windows)

**6. Run the application:**
```bash
tman run start
# Or with task:
task run
```

Expected output:
```
[web_audio_control_go] Web server started on port 8001
[azure_asr_python] Azure ASR extension initialized
[audio_file_player_python] AudioFilePlayerExtension on_start
```

Access the web UI at `http://localhost:8001`

Sources: [docs/getting-started/quick-start.md:214-305](), [packages/example_apps/transcriber_demo/scripts/build.py:1-100](), [packages/example_apps/transcriber_demo/scripts/install_deps.py:1-100](), [.github/workflows/from_scratch.yml:307-501]()

## Development Workflow Options

TEN Framework supports multiple development workflows depending on your needs and environment.

```mermaid
graph TB
    subgraph "Local Development"
        LOCAL_NATIVE["Native Installation<br/>Direct on host OS"]
        LOCAL_DOCKER["Docker Compose<br/>Containerized services"]
    end
    
    subgraph "Cloud Development"
        CODESPACES["GitHub Codespaces<br/>Browser-based IDE"]
    end
    
    subgraph "Services"
        BACKEND["Backend Services<br/>Port 8080"]
        FRONTEND["Frontend UI<br/>Port 3000"]
        DESIGNER["TMAN Designer<br/>Port 49483"]
    end
    
    LOCAL_NATIVE --> BACKEND
    LOCAL_NATIVE --> FRONTEND
    LOCAL_NATIVE --> DESIGNER
    
    LOCAL_DOCKER --> BACKEND
    LOCAL_DOCKER --> FRONTEND
    LOCAL_DOCKER --> DESIGNER
    
    CODESPACES --> BACKEND
    CODESPACES --> FRONTEND
    CODESPACES --> DESIGNER
```

**Diagram: Development Environment Options**

### Option 1: Native Local Development

Install all tools directly on your host machine. This approach provides:
- **Fastest build times** (no container overhead)
- **Direct access** to all tools and debugging
- **Full control** over versions and configuration

Suitable for:
- Active development with frequent rebuilds
- Debugging C++ extensions with native debuggers
- Working with custom tool versions

Setup process is described in detail in [Installation and Setup](#2.1).

### Option 2: Docker Compose

Use the provided Docker Compose configuration in [ai_agents/]() to run services in containers. This approach provides:
- **Consistent environment** across team members
- **Isolated dependencies** (no conflicts with host system)
- **Pre-configured services** (frontend, backend, designer)

Workflow:
```bash
cd ai_agents
cp .env.example .env
# Edit .env with API keys

docker compose up -d
docker exec -it ten_agent_dev bash

# Inside container:
cd agents/examples/voice-assistant
task install
task run
```

Access services:
- TMAN Designer: `http://localhost:49483`
- Agent UI: `http://localhost:3000`

### Option 3: GitHub Codespaces

GitHub provides free Codespaces for development without local installation. This approach provides:
- **Zero local setup** (browser-based)
- **Fast startup** (pre-built container images)
- **Cloud resources** (free compute hours)

Create a Codespace from the repository and follow the same workflow as Docker Compose.

Sources: [README.md:173-309](), [docs/README-CN.md:178-366](), [ai_agents/agents/examples/websocket-example/Taskfile.yml:1-50]()

## Environment Verification

The `tman check env` command validates your development environment:

```bash
tman check env
```

Expected output:
```
Checking TEN development environment...

✅ Operating System: Supported
   - Platform: linux (x64)
   
✅ Python:   Ready
   - Version: Python 3.10.12
   - Location: /usr/bin/python3
   
✅ Go:       Ready
   - Version: go1.22.0 linux/amd64
   - Location: /usr/local/go/bin/go
   
✅ Node.js:  Ready
   - Version: v20.11.0
   - npm version: 10.2.4
   - Location: /usr/bin/node

⚠️  C++:      Not installed (optional)
   - Required for: C++ extension development
   - Installation: sudo apt-get install clang libc++-dev
```

The check validates:
- Operating system and architecture (via [check_os.rs]())
- Python 3.10 availability (via [check_python.rs]())
- Go 1.20+ availability (via [check_go.rs]())
- Node.js and npm availability (via [check_nodejs.rs]())
- C++ compiler (optional, via [check_cpp.rs]())

C++ tools are only required if you plan to develop or build C++ extensions. For Python/Go/Node.js development, they are not needed.

Sources: [core/src/ten_manager/src/check_env/check_os.rs:1-50](), [core/src/ten_manager/src/check_env/check_python.rs:1-100](), [core/src/ten_manager/src/check_env/check_nodejs.rs:1-100](), [core/src/ten_manager/src/check_env/check_cpp.rs:1-200]()

## Understanding TEN Packages

TEN applications are composed of packages installed in the `ten_packages/` directory. The package system organizes code by type and language.

### Package Directory Structure

```
ten_packages/
├── system/                    # Core runtime packages
│   ├── ten_runtime_python/    # Python bindings
│   │   └── lib/libten_runtime_python.so
│   ├── ten_runtime_go/        # Go bindings
│   │   └── tools/build/main.go
│   └── ten_ai_base/           # AI extension base classes
├── extension/                 # Extension packages
│   ├── azure_asr_python/      # Python ASR extension
│   ├── deepgram_asr_python/   # Python ASR extension
│   ├── openai_chatgpt_python/ # Python LLM extension
│   ├── elevenlabs_tts_python/ # Python TTS extension
│   ├── web_audio_control_go/  # Go WebSocket extension
│   └── vtt_nodejs/            # Node.js subtitle extension
└── addon_loader/              # Language addon loaders
    ├── python_addon_loader/
    ├── go_addon_loader/
    └── nodejs_addon_loader/
```

### Package Types

| Type | Purpose | Examples |
|------|---------|----------|
| `system` | Core runtime and base classes | `ten_runtime_python`, `ten_ai_base` |
| `extension` | Functional extensions | ASR, LLM, TTS, tools |
| `addon_loader` | Language runtime loaders | Python, Go, Node.js loaders |

Each package contains:
- `manifest.json`: Package metadata and API contract
- `property.json`: Default configuration values (optional)
- Source code in the package's language

### Package Installation Flow

```mermaid
graph LR
    MANIFEST["Application<br/>manifest.json<br/>dependencies[]"]
    
    subgraph "tman install"
        RESOLVE["Resolve<br/>dependencies"]
        DOWNLOAD["Download from<br/>TEN cloud store"]
        EXTRACT["Extract to<br/>ten_packages/"]
    end
    
    VERIFY["Verify<br/>manifest.json<br/>in each package"]
    
    MANIFEST --> RESOLVE
    RESOLVE --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> VERIFY
```

**Diagram: Package Installation Process**

The `tman install` command:
1. Reads dependencies from application [manifest.json]()
2. Resolves version constraints and transitive dependencies
3. Downloads packages from TEN cloud store or local paths
4. Extracts packages to `ten_packages/` with correct directory structure
5. Verifies each package has valid `manifest.json`

Sources: [ai_agents/agents/examples/websocket-example/tenapp/manifest.json:1-100](), [packages/core_extensions/default_extension_python/manifest.json:1-50](), [packages/core_extensions/default_extension_go/manifest.json:1-50](), [packages/core_extensions/default_extension_nodejs/manifest.json:1-50](), [.github/workflows/from_scratch.yml:369-422]()

## Build Process Overview

The build process compiles code in multiple languages into executable artifacts.

```mermaid
graph TD
    subgraph "Build Inputs"
        GO_SRC["Go source<br/>*.go files"]
        PY_SRC["Python source<br/>*.py files"]
        TS_SRC["TypeScript source<br/>*.ts files"]
        CPP_SRC["C++ source<br/>*.cc, BUILD.gn"]
    end
    
    subgraph "Build Tools"
        GO_BUILD["go build<br/>ten_runtime_go/tools/build/main.go"]
        TSC["tsc<br/>TypeScript compiler"]
        TGN_BUILD["tgn gen + tgn build<br/>GN build system"]
    end
    
    subgraph "Build Outputs"
        GO_BIN["bin/main<br/>Go application"]
        JS_OUT["build/*.js<br/>Compiled JS"]
        CPP_LIB["*.so / *.dll / *.dylib<br/>Native libraries"]
    end
    
    GO_SRC --> GO_BUILD
    TS_SRC --> TSC
    CPP_SRC --> TGN_BUILD
    
    GO_BUILD --> GO_BIN
    TSC --> JS_OUT
    TGN_BUILD --> CPP_LIB
    
    PY_SRC -.->|No compilation| PY_SRC
```

**Diagram: Multi-Language Build Flow**

### Build Phases

**1. Go Application Build:**

The main application binary is built using the Go compiler with the TEN runtime build tool:
```bash
go run ten_packages/system/ten_runtime_go/tools/build/main.go
```

This tool:
- Scans `ten_packages/` for Go extensions
- Generates import statements and registration code
- Compiles the unified Go binary with all extensions embedded
- Outputs to `bin/main` or `bin/main.exe`

**2. C++ Extension Build:**

C++ extensions are compiled using `tgn`:
```bash
tgn gen ten_packages/extension/webrtc_vad_cpp
tgn build ten_packages/extension/webrtc_vad_cpp
```

This produces native shared libraries (`.so`, `.dylib`, `.dll`) that are loaded at runtime.

**3. TypeScript Extension Build:**

Node.js extensions written in TypeScript are transpiled:
```bash
cd ten_packages/extension/vtt_nodejs
tsc
```

This generates `.js` files in the `build/` directory.

**4. Python Extensions:**

Python extensions require no compilation - the `.py` files are loaded directly at runtime.

### Build Scripts

Applications typically include build scripts for convenience:

- [scripts/build.py](): Python script that orchestrates all build phases
- [Taskfile.yml](): Task runner configuration with `task build` command

Both execute the same build phases in the correct order.

Sources: [packages/example_apps/transcriber_demo/scripts/build.py:1-300](), [ai_agents/agents/examples/websocket-example/tenapp/scripts/install_python_deps.py:60-81](), [.github/workflows/from_scratch.yml:456-501]()

## Next Steps

After completing the basic setup:

1. **Explore Extension Ecosystem**: Browse available extensions in the TEN cloud store via `tman designer`
2. **Learn Graph Configuration**: Understand how to connect extensions via [Graph System](#3.2)
3. **Develop Custom Extensions**: Create your own extensions in Python, Go, C++, or TypeScript - see [Extension Development](#6)
4. **Deploy Your Agent**: Package and deploy your application - see [Agent Deployment](#4.4)

For hands-on tutorials:
- [Quick Start Guide](#2.2) for a complete walkthrough of the transcriber demo
- [Voice Assistant Examples](#4.1) for more advanced multi-modal agents
- [WebSocket Voice Assistant Quick Start](docs/getting-started/websocket-voice-assistant-quick-start.md) for real-time voice interactions

Sources: [README.md:173-309](), [docs/getting-started/quick-start.md:1-590](), [docs/getting-started/websocket-voice-assistant-quick-start.md:1-200]()

---

