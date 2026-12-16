<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 10 Development Workflows · fetched 2026-11-25 -->

# Development Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.vscode/settings.json](.vscode/settings.json)
- [Taskfile.yml](Taskfile.yml)
- [build/ten_common/rust/cargo_build_tests.py](build/ten_common/rust/cargo_build_tests.py)
- [build/ten_common/rust/cargo_clean.py](build/ten_common/rust/cargo_clean.py)
- [build/ten_common/rust/rust_gen_cargo_config.py](build/ten_common/rust/rust_gen_cargo_config.py)
- [core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py](core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py)
- [pyrightconfig.json](pyrightconfig.json)

</details>



## Purpose and Scope

This page documents the common development workflows, tooling configurations, and automation systems used when developing with or contributing to the TEN Framework. It covers the end-to-end developer experience from environment setup through build, test, and debug cycles.

For detailed information on specific topics, see:
- Development container configuration details: [Development Container Setup](#10.1)
- IDE-specific settings and extensions: [IDE Configuration](#10.2)
- Debugging techniques and tools: [Debugging Tools](#10.3)
- Build system internals: [Build System](#7)
- CI/CD pipeline details: [CI/CD and Testing](#8)

---

## Development Environment Overview

The TEN Framework provides a standardized, Docker-based development environment that ensures consistency across developer machines and CI systems. The workflow centers around the `tman` CLI tool, task automation via `Taskfile.yml`, and multi-language build orchestration through `tgn`.

### Developer Workflow Architecture

```mermaid
flowchart TB
    DEV["Developer<br/>Local Machine"]
    
    subgraph DEVENV["Development Environment"]
        DOCKER["ghcr.io/ten-framework/ten_agent_build:0.7.14<br/>Docker Container"]
        VSCODE["VS Code<br/>with Remote Containers"]
        WORKSPACE["/workspaces/ten-framework<br/>Mounted Volume"]
    end
    
    subgraph TOOLS["Development Tools"]
        TMAN["tman CLI<br/>install, create, run, publish"]
        TGN["tgn<br/>gen, build"]
        TASK["task<br/>Taskfile.yml executor"]
    end
    
    subgraph BUILD["Build System"]
        CARGO["cargo<br/>Rust compilation"]
        GN["gn/ninja<br/>C++ compilation"]
        GOBUILD["go build<br/>Go compilation"]
        PIP["pip/Cython<br/>Python compilation"]
        NPM["npm/bun<br/>Node.js compilation"]
    end
    
    subgraph OUTPUTS["Development Outputs"]
        OUT["out/ directory<br/>Build artifacts"]
        TESTS["Test binaries"]
        LOGS["Build logs"]
    end
    
    DEV --> DOCKER
    DEV --> VSCODE
    VSCODE --> DOCKER
    DOCKER --> WORKSPACE
    
    WORKSPACE --> TMAN
    WORKSPACE --> TGN
    WORKSPACE --> TASK
    
    TMAN --> BUILD
    TGN --> BUILD
    TASK --> TGN
    
    CARGO --> OUT
    GN --> OUT
    GOBUILD --> OUT
    PIP --> OUT
    NPM --> OUT
    
    OUT --> TESTS
    BUILD --> LOGS
```

**Sources:** [.devcontainer/devcontainer.json:1-38](), [Taskfile.yml:1-40](), Diagram 3 from context

---

## Container-Based Development

The framework uses a pre-built Docker image that includes all necessary build tools, compilers, and dependencies. This eliminates environment setup issues and ensures reproducible builds.

### Container Configuration

The `devcontainer.json` file defines the development container:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Image** | `ghcr.io/ten-framework/ten_agent_build:0.7.14` | Pre-built container with all tools |
| **Workspace Folder** | `/workspaces/ten-framework/ai_agents` | Default working directory |
| **VS Code Extensions** | `golang.go`, `ms-vscode.cpptools` | Language support |
| **Container Features** | `git`, `python`, `node` | Additional tooling |

### Port Forwarding

The development container forwards critical ports for local testing and debugging:

| Port | Label | Purpose |
|------|-------|---------|
| **3000** | Agent Example UI | Web interface for agent demos |
| **49483** | TMAN Designer | Visual graph editor |
| **8080** | TEN API Server | Backend API endpoint |
| **49484** | TEN Service Hub | Service communication |

**Sources:** [.devcontainer/devcontainer.json:1-38]()

---

## Task Automation System

The `Taskfile.yml` provides high-level commands for common development operations. This sits above the lower-level `tgn` build tool and orchestrates complex multi-step workflows.

### Task Workflow Diagram

```mermaid
flowchart LR
    subgraph TASKS["Taskfile.yml Tasks"]
        GENTMAN["task gen-tman<br/>Generate manager only"]
        BUILDTMAN["task build-tman<br/>Build manager only"]
        GEN["task gen<br/>Generate all"]
        BUILD["task build<br/>Build all"]
        CLEAN["task clean<br/>Remove out/"]
        AIAGENTS["task ai_agents:*<br/>Delegate to ai_agents/"]
    end
    
    subgraph TGN["tgn Commands"]
        TGNGEN["tgn gen OS ARCH TYPE"]
        TGNBUILD["tgn build OS ARCH TYPE"]
        TGNBUILDTARGET["tgn build:TARGET OS ARCH TYPE"]
    end
    
    subgraph PARAMS["Build Parameters"]
        OS["OS<br/>linux, mac, win"]
        ARCH["ARCH<br/>x64, arm64"]
        TYPE["TYPE<br/>debug, release"]
    end
    
    GENTMAN --> TGNGEN
    BUILDTMAN --> TGNBUILDTARGET
    GEN --> TGNGEN
    BUILD --> TGNBUILD
    
    TGNGEN --> OS
    TGNGEN --> ARCH
    TGNGEN --> TYPE
    
    TGNBUILD --> OS
    TGNBUILD --> ARCH
    TGNBUILD --> TYPE
```

### Common Task Commands

| Command | Description | Internal Action |
|---------|-------------|-----------------|
| `task gen-tman` | Generate build files for `ten_manager` only | Runs `tgn gen` with restricted feature flags |
| `task build-tman` | Build `ten_manager` and tests | Runs `tgn build:"ten_manager_package tests/ten_manager"` |
| `task gen` | Generate all build files | Runs `tgn gen` with default configuration |
| `task build` | Build entire framework | Runs `tgn build` for all targets |
| `task clean` | Remove build directory | Executes `rm -rf out` |

### Task Variables

The `Taskfile.yml` defines default build variables that can be overridden:

```yaml
vars:
  OS: "linux"
  ARCH: "x64"
  BUILD_TYPE: "debug"
```

To override these, pass CLI arguments:
```bash
task gen -- OS=mac ARCH=arm64 BUILD_TYPE=release
```

**Sources:** [Taskfile.yml:1-40]()

---

## IDE Configuration

The framework includes comprehensive VS Code configuration for all supported languages: C++, Rust, Go, Python, and TypeScript/JavaScript.

### Language Server Configuration

```mermaid
graph TB
    subgraph VSCODE[".vscode/settings.json"]
        CLANGD["clangd<br/>C++ language server"]
        RUSTANA["rust-analyzer<br/>Rust language server"]
        GOPLS["gopls<br/>Go language server"]
        PYRIGHT["cursorpyright<br/>Python type checker"]
    end
    
    subgraph FORMATTERS["Code Formatters"]
        BLACK["black-formatter<br/>Python: line-length=80"]
        BIOME["biome<br/>JS/TS formatting"]
    end
    
    subgraph LINTERS["Linters"]
        CLANGDTIDY["clangd --clang-tidy<br/>C++ static analysis"]
        CLIPPY["rust-analyzer check=clippy<br/>Rust linting"]
        FLAKE8["flake8<br/>Python linting"]
        PYLINT["pylint<br/>Python linting"]
    end
    
    VSCODE --> CLANGD
    VSCODE --> RUSTANA
    VSCODE --> GOPLS
    VSCODE --> PYRIGHT
    
    VSCODE --> BLACK
    VSCODE --> BIOME
    
    CLANGD --> CLANGDTIDY
    RUSTANA --> CLIPPY
    PYRIGHT --> FLAKE8
    PYRIGHT --> PYLINT
```

### Key IDE Settings

#### C++ Configuration

The C++ IntelliSense engine is disabled in favor of `clangd`:

- `C_Cpp.intelliSenseEngine`: `"disabled"`
- `C_Cpp.errorSquiggles`: `"disabled"`
- `clangd.arguments`: Includes `--background-index`, `--clang-tidy`, `--header-insertion=never`

#### Rust Configuration

`rust-analyzer` is configured with custom cargo settings to avoid polluting the main `out/` directory:

- `rust-analyzer.cargo.targetDir`: `"out/rust-analyzer"`
- `rust-analyzer.check.command`: `"clippy"`
- `rust-analyzer.linkedProjects`: Points to specific `Cargo.toml` files in `ten_manager` and `ten_rust`

#### Python Configuration

Python analysis includes framework-specific paths:

```json
"python.analysis.extraPaths": [
  "./core/src/ten_runtime/binding/python/interface",
  "./tests/ten_runtime/integration",
  "./core/ten_gn/.gnfiles",
  "./packages/core_systems/pytest_ten"
]
```

This allows IDE autocomplete and type checking to find the Python binding interfaces.

#### Go Configuration

Go language server features:

- `go.useLanguageServer`: `true`
- `gopls.completeUnimported`: `true` (auto-import suggestions)
- `gopls.deepCompletion`: `true` (enhanced completions)
- `gopls.ui.semanticTokens`: `true` (syntax highlighting)

### Formatter Configuration

The repository enforces consistent formatting on save:

| Language | Formatter | Configuration |
|----------|-----------|---------------|
| **Python** | `black-formatter` | `--line-length 80`, excludes `third_party/` |
| **JavaScript/TypeScript** | `biome` | Configured via `biome.json` |
| **Dockerfile** | `ms-azuretools.vscode-containers` | Default settings |
| **JSON/JSONC** | `vscode.json-language-features` | Default settings |

Code actions on save are configured to auto-fix issues:

```json
"editor.codeActionsOnSave": {
  "source.fixAll": "explicit",
  "source.fixAll.biome": "explicit",
  "source.organizeImports.biome": "explicit"
}
```

**Sources:** [.vscode/settings.json:1-125](), [pyrightconfig.json:1-20]()

---

## Multi-Language Build Workflow

The framework supports developing extensions in C++, Rust, Go, Python, and Node.js. Each language has a specific build workflow integrated into the unified `tgn` tool.

### Build Pipeline by Language

```mermaid
flowchart TB
    subgraph SOURCE["Source Files"]
        CPP["*.cc, *.h<br/>C++ sources"]
        RS["*.rs<br/>Rust sources"]
        GO["*.go<br/>Go sources"]
        PY["*.py, *.pyx<br/>Python sources"]
        TS["*.ts, *.js<br/>TypeScript sources"]
    end
    
    subgraph BUILDTOOLS["Build Tools"]
        GN["gn + ninja<br/>C++ build system"]
        CARGO["cargo build<br/>Rust compilation"]
        GOBUILD["go build -buildmode=c-shared<br/>CGO compilation"]
        CYTHON["cython + gcc<br/>Optional Cython"]
        TSC["tsc / bun build<br/>TypeScript compilation"]
    end
    
    subgraph CONFIG["Build Configuration"]
        BUILDGN["BUILD.gn files<br/>GN build rules"]
        CARGOTOML["Cargo.toml<br/>Rust dependencies"]
        GOMOD["go.mod<br/>Go dependencies"]
        SETUPPY["setup.py<br/>Python build config"]
        PACKAGEJSON["package.json<br/>Node.js config"]
    end
    
    subgraph ARTIFACTS["Build Artifacts"]
        SO["*.so / *.dll<br/>Shared libraries"]
        A["*.a<br/>Static libraries"]
        EXE["Executables<br/>tman, tests"]
        WHEEL["*.whl<br/>Python wheels"]
        NPM_PKG["node_modules/<br/>JS packages"]
    end
    
    CPP --> GN
    RS --> CARGO
    GO --> GOBUILD
    PY --> CYTHON
    TS --> TSC
    
    GN --> BUILDGN
    CARGO --> CARGOTOML
    GOBUILD --> GOMOD
    CYTHON --> SETUPPY
    TSC --> PACKAGEJSON
    
    GN --> SO
    GN --> A
    CARGO --> EXE
    CARGO --> A
    GOBUILD --> SO
    CYTHON --> SO
    TSC --> NPM_PKG
```

### Cargo Build Configuration

For Rust projects, the build system generates dynamic `.cargo/config.toml` files to handle platform-specific configuration, especially for AddressSanitizer (ASan) support.

#### ASan Configuration Generation

The `rust_gen_cargo_config.py` script generates appropriate rustflags based on compiler and platform:

**For GCC:**
```toml
[target.x86_64-unknown-linux-gnu]
rustflags = ["-C", "linker=gcc", "-Z", "external-clangrt", 
             "-Z", "sanitizer=address", "-l", "asan"]
```

**For Clang:**
```toml
[target.x86_64-unknown-linux-gnu]
rustflags = ["-C", "linker=clang", "-Z", "external-clangrt",
             "-Z", "sanitizer=address", "-C", 
             "link-args=-fsanitize=address"]
```

**For macOS (Clang only):**
The script uses `special_link_args_on_mac()` to detect and link the ASan dynamic library:
```python
def special_link_args_on_mac(arch: str) -> str:
    asan_lib = package_asan_lib.detect_mac_asan_lib(arch)
    return f"link-arg=-Wl,{asan_lib}"
```

**Sources:** [build/ten_common/rust/rust_gen_cargo_config.py:1-229]()

### Rust Test Compilation

The `cargo_build_tests.py` script compiles test binaries without running them:

```python
if args.no_run:
    cmd = [
        "cargo",
        "build",
        "--target-dir",
        args.target_path,
        "--target",
        args.target,
        "--tests",
    ]
```

It then copies test binaries from the `deps/` subdirectory to a predictable location, stripping the hash suffix that Cargo adds:

```python
# The file name generated by `cargo build` always has a hash suffix, ex:
# <library_name>-<hash>.<extension>. We need to remove the hash suffix.
```

The script identifies two types of test binaries:
- **Unit tests**: Named after the crate, retrieved via `cargo metadata --no-deps`
- **Integration tests**: Specified via `--integration-test-output-name` argument

**Sources:** [build/ten_common/rust/cargo_build_tests.py:1-245]()

---

## Extension Development Workflow

When developing a new extension, the typical workflow involves the `tman` CLI:

### Extension Creation Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant TMAN as tman CLI
    participant FS as Filesystem
    participant Build as Build System
    participant Runtime as ten_runtime
    
    Dev->>TMAN: tman create extension<br/>--template=python
    TMAN->>FS: Create extension directory<br/>manifest.json, property.json
    TMAN->>FS: Create extension.py<br/>from template
    
    Dev->>FS: Edit extension.py<br/>Implement logic
    Dev->>FS: Update manifest.json<br/>Dependencies, API
    
    Dev->>TMAN: tman install
    TMAN->>Build: Resolve dependencies
    Build->>FS: Install packages<br/>to ten_packages/
    
    Dev->>TMAN: tman run build
    TMAN->>Build: Compile extension
    Build->>FS: Generate artifacts<br/>in out/
    
    Dev->>TMAN: tman run start
    TMAN->>Runtime: Load extensions
    Runtime->>Runtime: Execute agent graph
```

### Local Development vs. Published Extensions

| Development Mode | Command | Purpose |
|-----------------|---------|---------|
| **Standalone Local** | `tman install --standalone` | Install dependencies locally without cloud |
| **Cloud Install** | `tman install` | Fetch dependencies from TEN Cloud Store |
| **Local Build** | `tman run build` | Compile extension in development |
| **Local Test** | `tman run test` | Execute extension unit tests |
| **Cloud Publish** | `tman publish` | Upload extension to Cloud Store |

**Sources:** Context from Diagram 3, Diagram 6

---

## Debugging and Analysis

### AddressSanitizer Integration

The build system supports AddressSanitizer (ASan) for memory error detection. ASan configuration is automatically managed for all languages:

#### C++ ASan

Enabled via GN build arguments. The sanitizer runtime is linked automatically.

#### Rust ASan

Configured via generated `.cargo/config.toml`. The `rust_gen_cargo_config.py` script handles:
- Compiler-specific flags (GCC vs. Clang)
- Platform-specific linking (especially macOS)
- External clangrt usage with `-Z external-clangrt`

#### Go ASan

Go extensions compiled with CGO can use ASan through the C runtime.

### Cargo Clean Automation

The `cargo_clean.py` script provides automated cleanup:

```python
cmd = [
    "cargo",
    "clean",
    "--target-dir",
    args.target_path,
    "--target",
    args.target,
]
```

This is integrated into the build system to ensure clean builds when needed.

**Sources:** [build/ten_common/rust/rust_gen_cargo_config.py:1-229](), [build/ten_common/rust/cargo_clean.py:1-75]()

---

## Python Type Checking Configuration

The framework uses Pyright for Python type checking with specific configuration to handle the Python binding interfaces.

### Pyright Configuration

The `pyrightconfig.json` defines:

```json
{
  "exclude": ["./ai_agents/**/*"],
  "include": ["."],
  "executionEnvironments": [
    {
      "root": ".",
      "extraPaths": [
        "./core/src/ten_runtime/binding/python/interface",
        "./core/ten_gn/.gnfiles",
        "./packages/core_systems/pytest_ten"
      ]
    }
  ],
  "typeCheckingMode": "recommended"
}
```

**Key Configuration Points:**

| Setting | Value | Purpose |
|---------|-------|---------|
| **extraPaths** | Python binding interface directory | Allows type checking of `ten_runtime` Python API |
| **exclude** | `ai_agents/**/*` | Avoids checking generated agent code |
| **typeCheckingMode** | `"recommended"` | Balanced strictness level |
| **reportUnusedCallResult** | `false` | Allows ignoring return values (common in async patterns) |

The VS Code settings mirror this configuration for the `cursorpyright` extension, ensuring consistency between IDE and CI type checking.

**Sources:** [pyrightconfig.json:1-20](), [.vscode/settings.json:36-41]()

---

## Python Addon Loading

Extensions written in Python use a special addon loading mechanism. The `Addon` base class wraps the internal C++ addon loader:

```python
class Addon(_Addon):
    def on_create_instance(
        self, ten_env: TenEnv, name: str, context: object
    ) -> None:
        return _Addon.on_create_instance_internal(
            self, ten_env._internal, name, context
        )
```

This provides the Python-facing API while delegating to the native implementation (`_Addon` from `libten_runtime_python`). The addon loader is responsible for:
- Instantiating extension classes
- Passing the `TenEnv` environment object
- Providing lifecycle context

**Sources:** [core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py:1-21]()

---

## Summary

The TEN Framework development workflow is built around:

1. **Containerized Development**: Docker-based environment (`ghcr.io/ten-framework/ten_agent_build:0.7.14`) with all tools pre-installed
2. **Task Automation**: `Taskfile.yml` provides high-level commands wrapping `tgn` build tool
3. **IDE Integration**: Comprehensive VS Code configuration with language servers for C++, Rust, Go, Python, and TypeScript
4. **Multi-Language Builds**: Unified build orchestration through `tgn`, with language-specific tool integration (GN, Cargo, go build, pip, npm)
5. **Debugging Support**: Built-in ASan configuration, automated test compilation, and comprehensive logging
6. **Python Tooling**: Pyright type checking with framework-specific path configuration

This workflow ensures developers can work efficiently whether contributing to the core framework, developing new extensions, or building agent applications.

---

