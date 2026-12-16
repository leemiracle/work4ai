<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 9 Development and Build · fetched 2026-11-17 -->

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/Manually_build_executable_programs.yml](.github/workflows/Manually_build_executable_programs.yml)
- [.github/workflows/Release_build_executable_program.yml](.github/workflows/Release_build_executable_program.yml)
- [Dockerfile](Dockerfile)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This page documents the development environment setup, dependency management, build processes for creating standalone executables and containers, and the CI/CD automation workflows that power releases. For information about deployment options and installation methods, see [Deployment Options](#1.2).

---

## Development Environment Setup

The project requires **Python 3.12** (specifically `>=3.12,<3.13`) and uses the `uv` package manager for dependency management. The project configuration is defined in [pyproject.toml:1-116](), which specifies all metadata, dependencies, and tooling configuration.

**Key Requirements:**

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.12.x | Runtime environment |
| uv | Latest | Fast Python package manager |
| PyInstaller | Latest | Executable bundling (build only) |
| Docker | Latest | Container builds (optional) |

### Project Structure

```
TikTokDownloader/
├── main.py              # Application entry point
├── pyproject.toml       # Project configuration
├── requirements.txt     # Pinned dependencies (auto-generated)
├── uv.lock             # Dependency lock file
├── Dockerfile          # Multi-stage container build
├── src/                # Source code modules
├── static/             # Static assets (images, icons)
├── locale/             # Internationalization files
└── .github/workflows/  # CI/CD automation
```

**Sources:** [pyproject.toml:1-116](), [Dockerfile:1-48]()

---

## Dependency Management

### Dependency Specification

The project uses [pyproject.toml:11-25]() to declare dependencies with minimum version constraints:

```toml
dependencies = [
    "aiofiles>=24.1.0",
    "aiosqlite>=0.21.0",
    "emoji>=2.14.1",
    "fastapi>=0.120.3",
    "gmssl>=3.2.2",
    "httpx[socks]>=0.28.1",
    "lxml>=5.3.1",
    "openpyxl>=3.1.5",
    "pydantic>=2.10.6",
    "pyperclip>=1.9.0",
    "rich>=13.9.4",
    "rookiepy>=0.5.6",
    "uvicorn>=0.34.0",
]
```

Development dependencies are specified in [pyproject.toml:112-115]():

```toml
[dependency-groups]
dev = [
    "pytest>=8.3.5",
]
```

### Dependency Resolution

The `uv` package manager resolves dependencies and generates [requirements.txt:1-31](), which pins exact versions for reproducible builds:

```mermaid
graph LR
    pyproject["pyproject.toml<br/>Dependency Specs"]
    uv["uv Package Manager<br/>Resolver"]
    lock["uv.lock<br/>Lock File"]
    req["requirements.txt<br/>Pinned Versions"]
    
    pyproject --> uv
    uv --> lock
    uv --> req
    
    lock --> install["pip install -r requirements.txt"]
    req --> install
```

**Title:** Dependency Resolution Flow

The lock file [uv.lock:1-496]() contains full transitive dependency trees with hashes and source URLs, ensuring reproducibility across environments.

**Sources:** [pyproject.toml:11-25](), [requirements.txt:1-31](), [uv.lock:1-496]()

### Core Dependencies by Category

```mermaid
graph TB
    subgraph "Async I/O"
        aiofiles["aiofiles 24.1.0<br/>Async File Operations"]
        aiosqlite["aiosqlite 0.21.0<br/>Async SQLite"]
    end
    
    subgraph "HTTP & Networking"
        httpx["httpx[socks] 0.28.1<br/>HTTP Client + SOCKS Proxy"]
        certifi["certifi 2025.7.14<br/>SSL Certificates"]
        anyio["anyio 4.9.0<br/>Async Compatibility"]
    end
    
    subgraph "Web Framework"
        fastapi["fastapi 0.120.3<br/>API Server"]
        uvicorn["uvicorn 0.35.0<br/>ASGI Server"]
        starlette["starlette 0.49.1<br/>Web Framework Core"]
        pydantic["pydantic 2.11.7<br/>Data Validation"]
    end
    
    subgraph "Data Processing"
        lxml["lxml 6.0.0<br/>XML/HTML Parsing"]
        openpyxl["openpyxl 3.1.5<br/>Excel Export"]
        emoji["emoji 2.14.1<br/>Emoji Handling"]
    end
    
    subgraph "Security & Encryption"
        gmssl["gmssl 3.2.2<br/>SM2/SM3/SM4 Crypto"]
        rookiepy["rookiepy 0.5.6<br/>Browser Cookie Extraction"]
    end
    
    subgraph "UI & Output"
        rich["rich 14.1.0<br/>Terminal UI"]
        pyperclip["pyperclip 1.9.0<br/>Clipboard Access"]
        qrcode["qrcode 8.2<br/>QR Code Generation"]
    end
    
    fastapi --> starlette
    fastapi --> pydantic
    uvicorn --> starlette
    httpx --> certifi
    httpx --> anyio
    starlette --> anyio
```

**Title:** Core Dependency Architecture

**Sources:** [pyproject.toml:11-25](), [requirements.txt:3-30](), [uv.lock:1-496]()

---

## Build Processes

### Executable Builds with PyInstaller

The project uses **PyInstaller** to create standalone executables for Windows and macOS. The build command bundles the Python interpreter, all dependencies, and static assets into a single distributable package.

#### Build Command Structure

**Windows:**
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.ico \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**macOS:**
```bash
pyinstaller \
  --icon=./static/images/DouK-Downloader.icns \
  --add-data "static:static" \
  --add-data "locale:locale" \
  --collect-all emoji \
  main.py
```

**Sources:** [.github/workflows/Release_build_executable_program.yml:34-43](), [.github/workflows/Manually_build_executable_programs.yml:29-40]()

#### PyInstaller Configuration

| Option | Purpose |
|--------|---------|
| `--icon` | Application icon (`.ico` for Windows, `.icns` for macOS) |
| `--add-data "static:static"` | Bundle static assets (images, templates) |
| `--add-data "locale:locale"` | Bundle internationalization files |
| `--collect-all emoji` | Include all emoji package data files |
| `main.py` | Entry point script |

The build outputs to `dist/main/` directory, containing all executable files and bundled resources.

**Sources:** [.github/workflows/Release_build_executable_program.yml:34-43]()

---

### Container Builds with Docker

The [Dockerfile:1-48]() implements a **multi-stage build** to minimize final image size while supporting compiled dependencies.

```mermaid
graph TB
    subgraph "Stage 1: Builder"
        base1["python:3.12-bullseye<br/>Full Build Environment"]
        deps1["apt-get install<br/>build-essential"]
        copy1["COPY requirements.txt"]
        install1["pip install --prefix=/install"]
        
        base1 --> deps1
        deps1 --> copy1
        copy1 --> install1
    end
    
    subgraph "Stage 2: Final"
        base2["python:3.12-slim<br/>Minimal Runtime"]
        copy2["COPY --from=builder /install"]
        copy3["COPY src/, locale/, static/"]
        copy4["COPY main.py"]
        expose["EXPOSE 5555"]
        volume["VOLUME /app/Volume"]
        cmd["CMD python main.py"]
        
        base2 --> copy2
        copy2 --> copy3
        copy3 --> copy4
        copy4 --> expose
        expose --> volume
        volume --> cmd
    end
    
    install1 -.->|"Copy compiled packages"| copy2
```

**Title:** Multi-Stage Docker Build Pipeline

#### Stage 1: Builder ([Dockerfile:3-18]())

- **Base:** `python:3.12-bullseye` - full Debian environment with build tools
- **Dependencies:** Installs `build-essential` for compiling native extensions
- **Installation:** Compiles all Python packages to `/install` prefix
- **Purpose:** Isolated build environment with C compilers for native dependencies

#### Stage 2: Final ([Dockerfile:22-47]())

- **Base:** `python:3.12-slim` - minimal Python runtime (~150MB vs ~900MB)
- **Copy Artifacts:** Transfers compiled packages from builder stage
- **Application:** Copies source code, assets, and internationalization files
- **Networking:** Exposes port `5555` for Web API mode
- **Persistence:** Creates volume mount point at `/app/Volume` for data storage

**Sources:** [Dockerfile:1-48]()

#### Container Build and Run Commands

```bash
# Build image
docker build -t douk-downloader .

# Run container with volume mount
docker run -d \
  -p 5555:5555 \
  -v ./output:/app/Volume \
  douk-downloader

# Interactive mode
docker run -it \
  -v ./output:/app/Volume \
  douk-downloader
```

The volume mount at `/app/Volume` persists downloaded files, configuration, and database records outside the container.

**Sources:** [Dockerfile:44-47]()

---

## CI/CD Workflows

### Release Build Workflow

The [.github/workflows/Release_build_executable_program.yml:1-59]() workflow automatically builds and publishes executables when a release is published on GitHub.

```mermaid
graph TB
    trigger["GitHub Release<br/>Published Event"]
    
    subgraph "Matrix Strategy"
        win_x64["Windows x64<br/>windows-latest"]
        win_arm["Windows ARM64<br/>windows-11-arm"]
        mac_intel["macOS Intel<br/>macos-15-intel"]
        mac_arm["macOS ARM64<br/>macos-latest"]
    end
    
    subgraph "Build Steps"
        checkout["actions/checkout@v4<br/>Clone Repository"]
        setup["actions/setup-python@v5<br/>Python 3.12"]
        deps["pip install<br/>requirements.txt + pyinstaller"]
        build["pyinstaller main.py<br/>Platform-specific flags"]
        zip["7z archive<br/>DouK-Downloader_V{tag}_{os}_{arch}.zip"]
        upload["softprops/action-gh-release@v2<br/>Upload to Release"]
    end
    
    trigger --> win_x64
    trigger --> win_arm
    trigger --> mac_intel
    trigger --> mac_arm
    
    win_x64 --> checkout
    win_arm --> checkout
    mac_intel --> checkout
    mac_arm --> checkout
    
    checkout --> setup
    setup --> deps
    deps --> build
    build --> zip
    zip --> upload
```

**Title:** Release Build Workflow Architecture

#### Workflow Configuration

**Trigger:** [.github/workflows/Release_build_executable_program.yml:3-5]()
```yaml
on:
  release:
    types: [ published ]
```

**Matrix Strategy:** [.github/workflows/Release_build_executable_program.yml:14-17]()
```yaml
strategy:
  matrix:
    os: [ windows-latest, windows-11-arm, macos-15-intel, macos-latest ]
```

This builds executables for:
- **Windows x64** (`windows-latest`)
- **Windows ARM64** (`windows-11-arm`)
- **macOS Intel** (`macos-15-intel`)
- **macOS ARM64** (`macos-latest` / Apple Silicon)

**Sources:** [.github/workflows/Release_build_executable_program.yml:1-59]()

#### Build Process Steps

1. **Repository Checkout** ([.github/workflows/Release_build_executable_program.yml:20-21]())
   ```yaml
   - uses: actions/checkout@v4
   ```

2. **Python Setup** ([.github/workflows/Release_build_executable_program.yml:23-26]())
   ```yaml
   - uses: actions/setup-python@v5
     with:
       python-version: "3.12"
   ```

3. **Dependency Installation** ([.github/workflows/Release_build_executable_program.yml:28-32]())
   ```yaml
   - run: |
       python -m pip install --upgrade pip
       pip install -r requirements.txt
       pip install pyinstaller
   ```

4. **Platform-Specific Build** ([.github/workflows/Release_build_executable_program.yml:34-43]())
   - Windows: PowerShell with `.ico` icon
   - macOS: Bash with `.icns` icon

5. **Archive Creation** ([.github/workflows/Release_build_executable_program.yml:45-48]())
   ```yaml
   - run: |
       7z a "DouK-Downloader_V${{ github.event.release.tag_name }}_${{ runner.os }}_${{ runner.arch }}.zip" ./dist/main/*
   ```

6. **Release Upload** ([.github/workflows/Release_build_executable_program.yml:50-58]())
   ```yaml
   - uses: softprops/action-gh-release@v2
     with:
       files: ./DouK-Downloader_V*.zip
       name: DouK-Downloader V${{ github.event.release.tag_name }}
       body_path: ./docs/Release_Notes.md
   ```

**Sources:** [.github/workflows/Release_build_executable_program.yml:19-58]()

---

### Manual Build Workflow

The [.github/workflows/Manually_build_executable_programs.yml:1-47]() workflow enables on-demand executable builds without creating a release, useful for testing and development.

**Trigger:** [.github/workflows/Manually_build_executable_programs.yml:3-4]()
```yaml
on:
  workflow_dispatch:  # Manual trigger from GitHub UI
```

#### Key Differences from Release Workflow

| Aspect | Release Workflow | Manual Workflow |
|--------|------------------|-----------------|
| Trigger | Release published | Manual dispatch |
| Output | Attached to release | GitHub Actions artifacts |
| Naming | `DouK-Downloader_V{tag}_{os}_{arch}.zip` | `DouK-Downloader_{os}_{arch}_{date}` |
| Retention | Permanent (with release) | 90 days (default artifact retention) |
| Purpose | Public distribution | Development testing |

#### Artifact Upload

[.github/workflows/Manually_build_executable_programs.yml:42-46]()
```yaml
- uses: actions/upload-artifact@v4
  with:
    name: DouK-Downloader_${{ runner.os }}_${{ runner.arch }}_${{ env.DATE }}
    path: dist/main/
```

Artifacts are available in the GitHub Actions run summary and can be downloaded directly from the UI.

**Sources:** [.github/workflows/Manually_build_executable_programs.yml:1-47]()

---

## Code Quality and Tooling

### Ruff Configuration

The project uses **Ruff** for linting and formatting, configured in [pyproject.toml:33-110]().

**Linting Rules:** [pyproject.toml:71-83]()
```toml
[tool.ruff.lint]
select = ["E4", "E7", "E9", "F"]  # Pyflakes + pycodestyle errors
fixable = ["ALL"]
dummy-variable-rgx = "^(_+|(_+[a-zA-Z0-9_]*[a-zA-Z0-9]+?))$"
```

**Formatting:** [pyproject.toml:85-110]()
```toml
[tool.ruff.format]
quote-style = "double"
indent-style = "space"
line-ending = "auto"
line-length = 88  # Black-compatible
```

**Sources:** [pyproject.toml:33-110]()

---

## Build Output Structure

### Executable Output

```
dist/main/
├── main.exe / main              # Executable entry point
├── _internal/                   # PyInstaller runtime files
│   ├── Python libraries
│   ├── Compiled C extensions
│   └── Dynamic libraries
├── static/                      # Static assets
│   └── images/
└── locale/                      # Internationalization files
    ├── en_US/
    └── zh_CN/
```

### Container Image Layers

```mermaid
graph TB
    layer1["python:3.12-slim base<br/>~150MB"]
    layer2["Compiled dependencies<br/>~80MB"]
    layer3["Application code<br/>~10MB"]
    layer4["Static assets + locale<br/>~5MB"]
    
    layer1 --> layer2
    layer2 --> layer3
    layer3 --> layer4
    
    total["Total Image Size<br/>~245MB"]
    
    layer4 --> total
```

**Title:** Container Image Layer Structure

**Sources:** [Dockerfile:22-38]()

---

## Development Workflow Summary

```mermaid
graph LR
    dev["Local Development<br/>Python 3.12 + uv"]
    test["Testing<br/>pytest"]
    commit["Git Commit"]
    pr["Pull Request"]
    merge["Merge to Main"]
    
    release_tag["Create Release Tag"]
    release_pub["Publish Release"]
    
    manual["Manual Build Trigger"]
    
    dev --> test
    test --> commit
    commit --> pr
    pr --> merge
    
    merge --> release_tag
    release_tag --> release_pub
    
    merge --> manual
    
    subgraph "Automated Builds"
        release_pub --> auto_build["4x Platform Matrix Build"]
        manual --> manual_build["4x Platform Matrix Build"]
        
        auto_build --> release_upload["Upload to Release"]
        manual_build --> artifact_upload["Upload as Artifact"]
    end
```

**Title:** Complete Development and Release Workflow

**Sources:** [.github/workflows/Release_build_executable_program.yml:1-59](), [.github/workflows/Manually_build_executable_programs.yml:1-47]()

---

