<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · page 5 Deployment and Operations · fetched 2026-11-12 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/mac_build.yml](.github/workflows/mac_build.yml)
- [.github/workflows/win_build.yml](.github/workflows/win_build.yml)
- [frontend/bun.lock](frontend/bun.lock)
- [frontend/package.json](frontend/package.json)
- [frontend/src-tauri/Cargo.lock](frontend/src-tauri/Cargo.lock)
- [frontend/src-tauri/Cargo.toml](frontend/src-tauri/Cargo.toml)
- [frontend/src-tauri/capabilities/default.json](frontend/src-tauri/capabilities/default.json)
- [frontend/src-tauri/capabilities/desktop.json](frontend/src-tauri/capabilities/desktop.json)
- [frontend/src-tauri/hooks.nsh](frontend/src-tauri/hooks.nsh)
- [frontend/src-tauri/src/backend.rs](frontend/src-tauri/src/backend.rs)
- [frontend/src-tauri/src/lib.rs](frontend/src-tauri/src/lib.rs)
- [frontend/src-tauri/src/system.rs](frontend/src-tauri/src/system.rs)
- [frontend/src/app/agent/components/agent-view/common-agent-area.tsx](frontend/src/app/agent/components/agent-view/common-agent-area.tsx)
- [frontend/src/assets/png/model-providers/dashscope.png](frontend/src/assets/png/model-providers/dashscope.png)
- [frontend/src/root.tsx](frontend/src/root.tsx)
- [python/configs/config.yaml](python/configs/config.yaml)
- [python/configs/providers/dashscope.yaml](python/configs/providers/dashscope.yaml)
- [python/valuecell/__init__.py](python/valuecell/__init__.py)
- [python/valuecell/adapters/models/__init__.py](python/valuecell/adapters/models/__init__.py)
- [python/valuecell/adapters/models/factory.py](python/valuecell/adapters/models/factory.py)
- [python/valuecell/config/manager.py](python/valuecell/config/manager.py)
- [python/valuecell/core/constants.py](python/valuecell/core/constants.py)
- [python/valuecell/server/api/routers/models.py](python/valuecell/server/api/routers/models.py)
- [python/valuecell/server/main.py](python/valuecell/server/main.py)
- [python/valuecell/utils/model.py](python/valuecell/utils/model.py)

</details>



This document covers the deployment, configuration, and operational aspects of ValueCell. It explains how to configure environment variables, run the application in development and production, manage dependencies across the multi-language stack, and build platform-specific releases.

**Scope**: This page focuses on the operational lifecycle of ValueCell - from initial setup through deployment and updates. For development workflows like creating custom agents, see [Creating Custom Agents](#3.2.3). For system architecture details, see [System Architecture](#1.2).

---

## Overview

ValueCell uses a **desktop application architecture** with integrated backend management. The Tauri-based frontend automatically spawns and manages a Python FastAPI backend process, creating a seamless single-application experience. Key operational characteristics:

- **Multi-tier Configuration**: Environment variables > `.env` file > YAML defaults
- **Automatic Dependency Installation**: Backend dependencies installed on first run via `uv`
- **Lifecycle Management**: Frontend manages backend process lifecycle with graceful shutdown
- **Platform-specific Builds**: Native installers for macOS (.dmg), Windows (.msi/.exe), and Linux

```mermaid
graph TB
    subgraph "Desktop Application"
        Tauri["Tauri Runtime<br/>(Rust)"]
        Frontend["React Frontend<br/>(Bun + TypeScript)"]
        BackendMgr["BackendManager<br/>backend.rs"]
    end
    
    subgraph "Backend Process"
        UVManager["uv Package Manager"]
        FastAPI["FastAPI Server<br/>main.py"]
        Dependencies[".venv<br/>(Virtual Environment)"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables<br/>(Highest Priority)"]
        EnvFile[".env File<br/>(System App Dir)"]
        YAML["YAML Configs<br/>(Bundled Defaults)"]
    end
    
    Tauri --> BackendMgr
    Tauri --> Frontend
    BackendMgr -->|"Spawns Process"| UVManager
    UVManager -->|"Manages Dependencies"| Dependencies
    UVManager -->|"Runs Module"| FastAPI
    
    FastAPI --> EnvVars
    FastAPI --> EnvFile
    FastAPI --> YAML
    
    BackendMgr -.->|"Graceful Shutdown"| FastAPI
```

**Application Lifecycle Overview**

Sources: [frontend/src-tauri/src/backend.rs:17-257](), [python/valuecell/server/main.py:1-99](), [frontend/src-tauri/src/lib.rs:1-72]()

---

## 5.1 Environment Configuration

ValueCell implements a **three-tier configuration hierarchy** with environment variables taking highest precedence, followed by `.env` file, then YAML defaults. This allows deployment-specific overrides without code changes.

### Configuration Priority

| Priority | Source | Location | Use Case |
|----------|--------|----------|----------|
| **1** (Highest) | Environment Variables | System/Shell | Runtime overrides, CI/CD |
| **2** | `.env` File | System App Directory | User-specific settings |
| **3** (Lowest) | YAML Files | `python/configs/` | Developer defaults |

### System Environment File Path

The `.env` file is stored in a **platform-specific system directory** (not the project root):

| Platform | Path |
|----------|------|
| macOS | `~/Library/Application Support/ValueCell/.env` |
| Windows | `%APPDATA%\ValueCell\.env` |
| Linux | `~/.config/ValueCell/.env` |

The application automatically creates this file from `.env.example` on first run if it doesn't exist.

**Sources**: [python/valuecell/__init__.py:24-117](), [python/valuecell/utils/env.py]()

### Configuration Loading Sequence

```mermaid
sequenceDiagram
    participant Init as valuecell.__init__
    participant EnvLoader as load_env_file_early()
    participant SysPath as get_system_env_path()
    participant ConfigMgr as ConfigManager
    participant YAML as YAML Configs
    
    Note over Init: Package Import
    Init->>EnvLoader: Load environment early
    EnvLoader->>SysPath: Resolve system .env path
    SysPath-->>EnvLoader: ~/Library/.../ValueCell/.env
    
    alt .env exists
        EnvLoader->>EnvLoader: Parse .env with override=True
        EnvLoader->>Init: Environment variables set
    else .env missing
        EnvLoader->>EnvLoader: Copy from .env.example
        EnvLoader->>Init: Default environment set
    end
    
    Note over ConfigMgr: Runtime Configuration
    ConfigMgr->>YAML: Load configs/config.yaml
    YAML->>ConfigMgr: Load provider YAMLs
    ConfigMgr->>ConfigMgr: Resolve ${ENV_VAR} placeholders
    ConfigMgr->>ConfigMgr: Apply environment overrides
```

**Configuration Resolution Example**

Sources: [python/valuecell/__init__.py:24-76](), [python/valuecell/config/loader.py](), [python/valuecell/config/manager.py:78-160]()

### Essential Environment Variables

The following variables must be configured for core functionality:

#### Application Settings

```bash
# Application identification
APP_NAME=ValueCell
APP_VERSION=0.1.0
APP_ENVIRONMENT=development  # or production

# API server configuration
API_ENABLED=true
API_HOST=localhost
API_PORT=8000
API_DEBUG=true

# Internationalization
LANG=en-US                   # Supported: en_US, zh-Hans, zh-Hant
TIMEZONE=America/New_York
```

#### LLM Provider API Keys

At least one provider must be configured. For full functionality, configure a provider that supports embeddings:

```bash
# OpenRouter (recommended primary provider, no embeddings)
OPENROUTER_API_KEY=sk-or-v1-...

# Google Gemini (supports embeddings)
GOOGLE_API_KEY=...

# SiliconFlow (supports embeddings)
SILICONFLOW_API_KEY=sk-...

# Azure OpenAI (supports embeddings)
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com
AZURE_OPENAI_API_VERSION=2024-10-21

# OpenAI (supports embeddings)
OPENAI_API_KEY=sk-...

# DeepSeek
DEEPSEEK_API_KEY=sk-...

# DashScope (Alibaba Cloud)
DASHSCOPE_API_KEY=sk-...
```

#### Provider Selection

```bash
# Explicitly set primary provider (optional, auto-detected if not set)
PRIMARY_PROVIDER=openrouter

# Disable auto-detection (optional)
AUTO_DETECT_PROVIDER=false

# Configure fallback chain (optional, auto-detected if not set)
FALLBACK_PROVIDERS=siliconflow,google,openai
```

**Sources**: [.env.example:1-68](), [python/valuecell/config/manager.py:104-180]()

### Environment Variable Resolution in YAML

YAML configuration files support **environment variable substitution** using `${VAR_NAME}` syntax:

```yaml
# python/configs/providers/openrouter.yaml
connection:
  base_url: https://openrouter.ai/api/v1
  api_key_env: OPENROUTER_API_KEY  # Resolves to ${OPENROUTER_API_KEY}
```

The `ConfigLoader` automatically resolves these placeholders during config loading:

```python
# python/valuecell/config/loader.py
def _resolve_env_vars(self, value: str) -> str:
    """Resolve ${ENV_VAR} placeholders in configuration values"""
    pattern = r'\$\{([^}]+)\}'
    return re.sub(pattern, lambda m: os.getenv(m.group(1), ''), value)
```

**Sources**: [python/configs/config.yaml:1-65](), [python/valuecell/config/loader.py]()

### Runtime Configuration Updates

The Models API provides endpoints for updating configuration at runtime:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/models/providers/{provider}/config` | PUT | Update provider API key and endpoint |
| `/models/providers/default` | PUT | Change default provider |
| `/models/providers/{provider}/default-model` | PUT | Change provider's default model |

These endpoints update both the in-memory configuration and persist changes to the system `.env` file.

**Sources**: [python/valuecell/server/api/routers/models.py:207-240]()

---

## 5.2 Running the Application

ValueCell can be run in two modes: **development mode** (separate frontend/backend processes) and **production mode** (packaged desktop application with integrated backend management).

### Development Mode

#### Starting the Backend

The backend must be started first in development:

```bash
cd python
uv run -m valuecell.server.main
```

The server starts on `http://localhost:8000` by default. The startup sequence:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as main()
    participant Settings as get_settings()
    participant Uvicorn as Uvicorn Server
    participant Control as control_loop()
    
    CLI->>Main: python -m valuecell.server.main
    Main->>Settings: Load configuration
    Settings-->>Main: API_HOST, API_PORT
    
    Main->>Uvicorn: Create Config(app, host, port)
    Main->>Control: Start stdin control thread
    
    par Server and Control
        Uvicorn->>Uvicorn: Run FastAPI app
        Control->>Control: Listen for __EXIT__ command
    end
    
    Note over Control: On __EXIT__ or stdin close
    Control->>Uvicorn: Set should_exit = True
    Uvicorn->>Main: Graceful shutdown
```

**Graceful Shutdown via Control Channel**

The backend listens for the `__EXIT__` command on stdin, allowing graceful shutdown:

```python
# python/valuecell/server/main.py:17-43
EXIT_COMMAND: str = "__EXIT__"

def control_loop(request_stop: Callable[[], None], 
                 command_stream: Optional[TextIO] = None) -> None:
    """Listen for control commands on stdin and request shutdown when needed."""
    stream = command_stream if command_stream is not None else sys.stdin
    for raw_line in stream:
        command = raw_line.strip()
        if command == EXIT_COMMAND:
            logger.info("Received shutdown request via control channel")
            request_stop()
            return
```

This mechanism is used by the Tauri frontend to gracefully shut down the backend process.

**Sources**: [python/valuecell/server/main.py:1-99]()

#### Starting the Frontend

With the backend running, start the frontend in a separate terminal:

```bash
cd frontend
bun install  # First time only
bun run dev
```

The frontend development server starts on `http://localhost:3000` and proxies API requests to the backend.

**Sources**: [frontend/package.json:6-11]()

#### Development with IDE Debugging

For IDE debugging (e.g., PyCharm), set the `ENV=local_dev` environment variable to disable the stdin control thread, which can interfere with IDE debuggers:

```bash
ENV=local_dev python -m valuecell.server.main
```

**Sources**: [python/valuecell/server/main.py:74-77]()

### Production Mode (Packaged Application)

In production, the Tauri application automatically manages the backend lifecycle:

```mermaid
graph TB
    subgraph "Application Startup"
        TauriStart["Tauri Build Process"]
        SetupHook["setup() Hook"]
        BackendMgr["BackendManager::new()"]
        ResolvePaths["Resolve Resource Paths"]
    end
    
    subgraph "Dependency Installation"
        CheckDeps["Check Dependencies"]
        UVSync["uv sync --frozen"]
        InstallDeps["Install Python Packages"]
    end
    
    subgraph "Backend Lifecycle"
        SpawnBackend["Spawn uv run -m valuecell.server.main"]
        StreamLogs["Stream logs to backend.log"]
        MonitorProcess["Monitor process events"]
    end
    
    subgraph "Shutdown Sequence"
        WindowClose["Window Close Event"]
        SendExit["Write __EXIT__ to stdin"]
        WaitGraceful["Wait 3 seconds"]
        ForceKill["Kill process tree"]
    end
    
    TauriStart --> SetupHook
    SetupHook --> BackendMgr
    BackendMgr --> ResolvePaths
    ResolvePaths --> CheckDeps
    CheckDeps --> UVSync
    UVSync --> InstallDeps
    InstallDeps --> SpawnBackend
    SpawnBackend --> StreamLogs
    SpawnBackend --> MonitorProcess
    
    MonitorProcess -.->|"On window close"| WindowClose
    WindowClose --> SendExit
    SendExit --> WaitGraceful
    WaitGraceful --> ForceKill
```

**Backend Manager Implementation**

The `BackendManager` struct handles all backend lifecycle operations:

```rust
// frontend/src-tauri/src/backend.rs:17-23
pub struct BackendManager {
    processes: Mutex<Vec<CommandChild>>,
    backend_path: PathBuf,
    log_dir: PathBuf,
    app: AppHandle,
}
```

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `new()` | Initialize manager, resolve resource paths |
| `install_dependencies()` | Run `uv sync --frozen` to install Python dependencies |
| `start_all()` | Install dependencies and spawn backend process |
| `spawn_backend_process()` | Execute `uv run -m valuecell.server.main` |
| `stop_all()` | Gracefully shutdown all backend processes |

**Sources**: [frontend/src-tauri/src/backend.rs:16-303](), [frontend/src-tauri/src/lib.rs:8-71]()

### Backend Resource Location

The backend code is bundled with the Tauri application in a platform-specific resource directory:

| Platform | Backend Path |
|----------|--------------|
| macOS | `ValueCell.app/Contents/Resources/backend/` |
| Windows | `C:\Program Files\ValueCell\resources\backend\` |
| Linux | `/opt/valuecell/resources/backend/` |

The `BackendManager` resolves this path at runtime:

```rust
// frontend/src-tauri/src/backend.rs:139-148
pub fn new(app: AppHandle) -> Result<Self> {
    let resource_root = app
        .path()
        .resolve(".", BaseDirectory::Resource)
        .context("Failed to resolve resource root")?;
    
    let backend_path = resource_root.join("backend");
    if !backend_path.exists() {
        return Err(anyhow!("Backend directory not found at {:?}", backend_path));
    }
```

**Sources**: [frontend/src-tauri/src/backend.rs:139-167]()

### Log File Locations

Application logs are stored in platform-specific directories:

| Platform | Log Directory |
|----------|---------------|
| macOS | `~/Library/Logs/ValueCell/` |
| Windows | `%APPDATA%\ValueCell\logs\` |
| Linux | `~/.local/share/ValueCell/logs/` |

Backend logs are written to `backend.log` in this directory:

```rust
// frontend/src-tauri/src/backend.rs:258-296
fn stream_to_file(mut rx: Receiver<CommandEvent>, log_path: PathBuf) {
    let mut file = match OpenOptions::new().create(true).append(true).open(&log_path) {
        Ok(file) => file,
        Err(err) => {
            log::error!("Failed to open backend log file {:?}: {}", log_path, err);
            return;
        }
    };
    
    while let Some(event) = rx.blocking_recv() {
        match event {
            CommandEvent::Stdout(line) | CommandEvent::Stderr(line) => {
                let text = String::from_utf8_lossy(&line);
                writeln!(file, "{}", text.trim_end_matches('\n'));
            }
            // ...
        }
    }
}
```

**Sources**: [frontend/src-tauri/src/backend.rs:258-296]()

### Backend Shutdown Behavior

The `BackendManager` implements a **graceful shutdown sequence** with fallback to force kill:

1. **Write `__EXIT__` command** to backend process stdin
2. **Wait 3 seconds** for graceful shutdown
3. **Kill process tree** using platform-specific commands:
   - **Windows**: `taskkill /F /T /PID <pid>`
   - **macOS/Linux**: `pkill -INT -P <pid>` then escalate to `pkill -KILL -P <pid>`

```rust
// frontend/src-tauri/src/backend.rs:113-137
fn request_graceful_then_kill(&self, mut process: CommandChild) {
    let pid = process.pid();
    log::info!("Requesting graceful shutdown for process {}", pid);
    
    if let Err(err) = process.write(EXIT_COMMAND) {
        log::warn!("Failed to send shutdown command to process {}: {}", pid, err);
    } else {
        log::info!("Exit command written to process {}", pid);
    }
    
    std::thread::sleep(Duration::from_secs(GRACEFUL_TIMEOUT_SECS));
    
    log::info!("Sending forceful shutdown to process {}", pid);
    self.kill_descendants_best_effort(pid);
    
    if let Err(err) = process.kill() {
        log::error!("Failed to kill process {}: {}", pid, err);
    }
}
```

**Sources**: [frontend/src-tauri/src/backend.rs:113-137]()

---

## 5.3 Dependency Management

ValueCell uses three package managers across its technology stack:

| Stack Component | Package Manager | Manifest File | Lock File |
|----------------|-----------------|---------------|-----------|
| Python Backend | **uv** | `pyproject.toml` | `uv.lock` |
| Frontend (JS/TS) | **Bun** | `package.json` | `bun.lock` |
| Tauri (Rust) | **Cargo** | `Cargo.toml` | `Cargo.lock` |

### Python Dependencies (uv)

ValueCell uses **uv** as its Python package manager for fast, reliable dependency resolution. The backend is structured as a Python package with dependencies declared in `pyproject.toml`.

#### Installing Dependencies

```bash
cd python
uv sync --frozen  # Install exact versions from uv.lock
```

The `--frozen` flag ensures reproducible builds by installing exact versions from the lock file without updating dependencies.

#### Automatic Installation in Production

The `BackendManager` automatically installs dependencies on first run:

```rust
// frontend/src-tauri/src/backend.rs:205-231
fn install_dependencies(&self) -> Result<()> {
    let should_specify_index_url = Self::decide_index_url();
    
    let mut args = vec!["sync", "--frozen"];
    let index_url: String;
    if should_specify_index_url {
        index_url = "https://mirrors.aliyun.com/pypi/simple/".to_string();
        args.push("--index-url");
        args.push(&index_url);
    }
    
    log::info!("Running: uv {}", args.join(" "));
    
    let sidecar_command = self
        .app
        .shell()
        .sidecar("uv")
        .context("Failed to create uv sidecar command")?
        .args(&args)
        .current_dir(&self.backend_path);
    
    let (rx, _child) = sidecar_command.spawn().context("Failed to spawn uv sync")?;
    Self::wait_until_terminated(rx);
    
    log::info!("✓ Dependencies installed/verified");
    Ok(())
}
```

**China Region Optimization**: The system detects if the user is in China (via IP geolocation) and automatically uses Aliyun PyPI mirror for faster downloads.

**Sources**: [frontend/src-tauri/src/backend.rs:169-231](), [python/pyproject.toml]()

#### Adding Dependencies

```bash
# Add a new dependency
cd python
uv add <package-name>

# Add development dependency
uv add --dev <package-name>

# Update lock file
uv lock
```

**Sources**: [frontend/src-tauri/src/backend.rs:205-231]()

### Frontend Dependencies (Bun)

The frontend uses **Bun** for JavaScript/TypeScript package management, offering faster installation and execution than npm/yarn.

#### Installing Dependencies

```bash
cd frontend
bun install  # Install from package.json
```

#### Key Dependencies

| Category | Packages |
|----------|----------|
| **Framework** | `react@19.2.0`, `react-dom@19.2.0`, `@react-router/*` |
| **UI Components** | `@radix-ui/*` (20+ components), `lucide-react`, `tailwindcss` |
| **State Management** | `zustand`, `mutative`, `@tanstack/react-query` |
| **Tauri Integration** | `@tauri-apps/api`, `@tauri-apps/plugin-*` (8 plugins) |

**Lock File**: Dependencies are locked in `bun.lock` (17,000+ lines) ensuring reproducible builds.

**Sources**: [frontend/package.json:1-97](), [frontend/bun.lock:1-80]()

#### Package Manager Version

The frontend enforces Bun version via `packageManager` field:

```json
// frontend/package.json:96
"packageManager": "bun@1.3.3"
```

**Sources**: [frontend/package.json:96]()

### Rust Dependencies (Cargo)

The Tauri frontend uses **Cargo** to manage Rust dependencies.

#### Installing Dependencies

```bash
cd frontend/src-tauri
cargo build --release
```

#### Key Dependencies

| Category | Crates |
|----------|--------|
| **Tauri Core** | `tauri@2`, `tauri-build@2` |
| **Plugins** | `tauri-plugin-shell`, `tauri-plugin-store`, `tauri-plugin-updater`, etc. |
| **Utilities** | `serde`, `serde_json`, `anyhow`, `reqwest`, `uuid` |

**Lock File**: Dependencies are locked in `Cargo.lock` (8,900+ lines) with exact version hashes.

**Sources**: [frontend/src-tauri/Cargo.toml:1-41](), [frontend/src-tauri/Cargo.lock:1-80]()

### Bundled Binary: uv

The `uv` binary is bundled with the Tauri application as a **sidecar binary** to enable Python dependency management without requiring users to install uv manually.

#### Platform-specific Binaries

| Platform | Binary Name | Architecture |
|----------|-------------|--------------|
| macOS (Apple Silicon) | `uv-aarch64-apple-darwin` | ARM64 |
| macOS (Intel) | `uv-x86_64-apple-darwin` | x86_64 |
| Windows | `uv-x86_64-pc-windows-msvc.exe` | x86_64 |
| Linux | `uv-x86_64-unknown-linux-gnu` | x86_64 |

**Location**: Sidecar binaries are placed in `frontend/src-tauri/binaries/` during the build process.

**Sources**: [.github/workflows/mac_build.yml:30-66](), [.github/workflows/win_build.yml:24-67]()

---

## 5.4 Build and Release Process

ValueCell uses **GitHub Actions** for automated CI/CD, producing platform-specific installers for macOS, Windows, and Linux.

### Build Pipeline Overview

```mermaid
graph TB
    subgraph "Trigger"
        PushTag["Push Tag (v*)"]
        ManualTrigger["Workflow Dispatch"]
    end
    
    subgraph "Build Stage"
        Checkout["Checkout Code"]
        DownloadUV["Download UV Binary"]
        SetupBun["Setup Bun"]
        SetupRust["Setup Rust Toolchain"]
        InstallDeps["Install Frontend Dependencies"]
    end
    
    subgraph "Bundle Stage"
        TauriAction["tauri-action@v0"]
        BundleBackend["Bundle Python Backend"]
        BundleUV["Bundle UV Binary"]
        CreateInstaller["Create Platform Installer"]
    end
    
    subgraph "Sign & Release"
        CodeSign["Code Sign (macOS)"]
        Notarize["Notarize (macOS)"]
        CreateDraft["Create Draft Release"]
        UploadArtifacts["Upload Artifacts"]
    end
    
    PushTag --> Checkout
    ManualTrigger --> Checkout
    Checkout --> DownloadUV
    DownloadUV --> SetupBun
    SetupBun --> SetupRust
    SetupRust --> InstallDeps
    
    InstallDeps --> TauriAction
    TauriAction --> BundleBackend
    TauriAction --> BundleUV
    BundleBackend --> CreateInstaller
    BundleUV --> CreateInstaller
    
    CreateInstaller --> CodeSign
    CodeSign --> Notarize
    Notarize --> CreateDraft
    CreateDraft --> UploadArtifacts
```

**CI/CD Pipeline Architecture**

Sources: [.github/workflows/mac_build.yml:1-144](), [.github/workflows/win_build.yml:1-109]()

### macOS Build Pipeline

The macOS build produces **universal DMG installers** for both Apple Silicon (ARM64) and Intel (x86_64) architectures.

#### Build Matrix

```yaml
# .github/workflows/mac_build.yml:14-20
strategy:
  matrix:
    include:
      - args: --target aarch64-apple-darwin
        target: 'aarch64-apple-darwin'
      - args: --target x86_64-apple-darwin
        target: 'x86_64-apple-darwin'
```

#### UV Binary Download

The pipeline downloads architecture-specific UV binaries for bundling:

```yaml
# .github/workflows/mac_build.yml:38-59
- name: Add UV Package Manager To Tauri Project
  run: |
    cd frontend/src-tauri
    mkdir -p binaries
    
    # Download both architectures
    for UV_ARCH in aarch64-apple-darwin x86_64-apple-darwin; do
      echo "Downloading uv for $UV_ARCH..."
      curl -L -f -o uv-${UV_ARCH}.tar.gz \
        "https://github.com/astral-sh/uv/releases/download/0.9.9/uv-${UV_ARCH}.tar.gz"
      
      # Extract and move to binaries directory
      mkdir -p temp_${UV_ARCH}
      tar -xzf uv-${UV_ARCH}.tar.gz -C temp_${UV_ARCH}
      UV_PATH=$(find temp_${UV_ARCH} -name "uv" -type f | head -1)
      mv "$UV_PATH" "binaries/uv-${UV_ARCH}"
      chmod +x "binaries/uv-${UV_ARCH}"
    done
```

#### Code Signing and Notarization

macOS builds require Apple Developer certificate signing and notarization:

```yaml
# .github/workflows/mac_build.yml:67-84
- name: Import Apple Developer Certificate
  env:
    APPLE_CERTIFICATE: ${{ secrets.APPLE_CERTIFICATE }}
    APPLE_CERTIFICATE_PASSWORD: ${{ secrets.APPLE_CERTIFICATE_PASSWORD }}
    KEYCHAIN_PASSWORD: ${{ secrets.KEYCHAIN_PASSWORD }}
  run: |
    echo $APPLE_CERTIFICATE | base64 --decode > certificate.p12
    security create-keychain -p "$KEYCHAIN_PASSWORD" build.keychain
    security default-keychain -s build.keychain
    security unlock-keychain -p "$KEYCHAIN_PASSWORD" build.keychain
    security import certificate.p12 -k build.keychain \
      -P "$APPLE_CERTIFICATE_PASSWORD" -T /usr/bin/codesign
    security set-key-partition-list -S apple-tool:,apple:,codesign: \
      -s -k "$KEYCHAIN_PASSWORD" build.keychain
```

**Required Secrets**:
- `APPLE_CERTIFICATE`: Base64-encoded .p12 certificate
- `APPLE_CERTIFICATE_PASSWORD`: Certificate password
- `APPLE_ID`: Apple ID email for notarization
- `APPLE_PASSWORD`: App-specific password
- `APPLE_TEAM_ID`: Developer Team ID

**Sources**: [.github/workflows/mac_build.yml:67-98]()

#### Tauri Build Action

```yaml
# .github/workflows/mac_build.yml:120-136
- uses: tauri-apps/tauri-action@v0
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
    APPLE_SIGNING_IDENTITY: ${{ env.CERT_ID }}
    TAURI_SIGNING_PRIVATE_KEY: ${{ secrets.TAURI_SIGNING_PRIVATE_KEY }}
  with:
    tagName: v__VERSION__
    releaseName: ValueCell-__VERSION__-beta
    releaseDraft: true
    prerelease: false
    assetNamePattern: ValueCell-[version]-beta-[platform]-[arch][ext]
    args: ${{ matrix.args }}
```

**Outputs**:
- `ValueCell-<version>-beta-macos-aarch64.dmg`
- `ValueCell-<version>-beta-macos-x86_64.dmg`

**Sources**: [.github/workflows/mac_build.yml:120-144]()

### Windows Build Pipeline

The Windows build produces **MSI and NSIS installers** for x86_64 architecture.

#### UV Binary Download (PowerShell)

```powershell
# .github/workflows/win_build.yml:24-67
- name: Add UV Package Manager To Tauri Project
  shell: pwsh
  run: |
    cd frontend/src-tauri
    New-Item -ItemType Directory -Force -Path binaries
    
    $UV_VERSION = "0.9.9"
    $UV_ARCH = "x86_64-pc-windows-msvc"
    $UV_URL = "https://github.com/astral-sh/uv/releases/download/${UV_VERSION}/uv-${UV_ARCH}.zip"
    
    Invoke-WebRequest -Uri $UV_URL -OutFile "uv-${UV_ARCH}.zip"
    Expand-Archive -Path "uv-${UV_ARCH}.zip" -DestinationPath "temp_${UV_ARCH}"
    
    $UV_PATH = Get-ChildItem -Path "temp_${UV_ARCH}" -Filter "uv.exe" -Recurse
    Copy-Item $UV_PATH.FullName "binaries/uv-${UV_ARCH}.exe"
```

#### Uninstall Hook

Windows builds include a custom NSIS hook to clean up the backend directory (including `.venv`) during uninstall:

```nsis
# frontend/src-tauri/hooks.nsh:1-5
!macro NSIS_HOOK_PREUNINSTALL
  ; Force remove the backend directory (contains .venv and other runtime files)
  RMDir /r "$INSTDIR\backend"
!macroend
```

**Outputs**:
- `ValueCell-<version>-beta-windows-x86_64.msi`
- `ValueCell-<version>-beta-windows-x86_64.exe` (NSIS installer)

**Sources**: [.github/workflows/win_build.yml:1-109](), [frontend/src-tauri/hooks.nsh:1-5]()

### Release Artifacts

Build artifacts are conditionally published based on the trigger:

| Trigger | Behavior |
|---------|----------|
| **Tag push (`v*`)** | Create draft GitHub release with installers |
| **Manual workflow_dispatch** | Upload artifacts with 3-day retention |

#### Artifact Naming Pattern

```
ValueCell-[version]-beta-[platform]-[arch][ext]

Examples:
- ValueCell-0.1.0-beta-macos-aarch64.dmg
- ValueCell-0.1.0-beta-windows-x86_64.msi
```

**Sources**: [.github/workflows/mac_build.yml:131-143](), [.github/workflows/win_build.yml:93-108]()

### Local Build

To build locally for development:

```bash
# macOS/Linux
cd frontend
bun install
bun run tauri build --target $(rustc -vV | sed -n 's|host: ||p')

# Windows (PowerShell)
cd frontend
bun install
bun run tauri build
```

**Build Outputs**:
- macOS: `frontend/src-tauri/target/{arch}/release/bundle/dmg/*.dmg`
- Windows: `frontend/src-tauri/target/release/bundle/msi/*.msi`
- Linux: `frontend/src-tauri/target/release/bundle/deb/*.deb`

**Sources**: [frontend/package.json:18](), [frontend/src-tauri/Cargo.toml:1-41]()

### Updater Configuration

ValueCell includes **tauri-plugin-updater** for automatic update checks:

```rust
// frontend/src-tauri/src/lib.rs:23
.plugin(tauri_plugin_updater::Builder::new().build())
```

The frontend checks for updates on startup via `AutoUpdateCheck` component:

**Sources**: [frontend/src-tauri/src/lib.rs:23](), [frontend/src/root.tsx:43-66](), [frontend/src-tauri/capabilities/desktop.json:1-15]()

---

**Page Summary**: This page covered the complete operational lifecycle of ValueCell - from environment configuration and local development through production deployment and automated releases. Key technical entities include `BackendManager` for process management, the three-tier configuration system (`ConfigManager`, `ConfigLoader`), three package managers (`uv`, `Bun`, `Cargo`), and GitHub Actions workflows for platform-specific builds.

---

