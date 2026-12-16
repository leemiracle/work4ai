<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-framework · page 7 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/from_scratch.yml](.github/workflows/from_scratch.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [Taskfile.yml](Taskfile.yml)
- [ai_agents/agents/examples/websocket-example/Taskfile.yml](ai_agents/agents/examples/websocket-example/Taskfile.yml)
- [ai_agents/agents/examples/websocket-example/tenapp/manifest.json](ai_agents/agents/examples/websocket-example/tenapp/manifest.json)
- [ai_agents/agents/examples/websocket-example/tenapp/scripts/install_python_deps.py](ai_agents/agents/examples/websocket-example/tenapp/scripts/install_python_deps.py)
- [build/ten_common/rust/cargo_build_tests.py](build/ten_common/rust/cargo_build_tests.py)
- [build/ten_common/rust/cargo_clean.py](build/ten_common/rust/cargo_clean.py)
- [build/ten_common/rust/rust_gen_cargo_config.py](build/ten_common/rust/rust_gen_cargo_config.py)
- [core/src/ten_manager/src/check_env/check_cpp.rs](core/src/ten_manager/src/check_env/check_cpp.rs)
- [core/src/ten_manager/src/check_env/check_go.rs](core/src/ten_manager/src/check_env/check_go.rs)
- [core/src/ten_manager/src/check_env/check_nodejs.rs](core/src/ten_manager/src/check_env/check_nodejs.rs)
- [core/src/ten_manager/src/check_env/check_os.rs](core/src/ten_manager/src/check_env/check_os.rs)
- [core/src/ten_manager/src/check_env/check_python.rs](core/src/ten_manager/src/check_env/check_python.rs)
- [core/src/ten_manager/src/check_env/formatter.rs](core/src/ten_manager/src/check_env/formatter.rs)
- [core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py](core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py)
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
- [pyrightconfig.json](pyrightconfig.json)

</details>



## Purpose and Scope

The Build System coordinates the compilation, linking, and packaging of the TEN Framework's multi-language components across C++, Rust, Go, Python, and Node.js. This page describes the build architecture, tooling, and configuration mechanisms used to produce framework libraries, language bindings, extensions, and executables.

For details on specific build tool commands, see [TGN Build Tool](#7.1). For task automation workflows, see [Task Automation](#7.2). For language-specific build details, see [Multi-Language Build Support](#7.3). For internal build system mechanics, see [Build System Internals](#7.4).

---

## Build System Overview

The TEN Framework employs a hierarchical build system with three primary layers:

1. **Task Orchestration Layer**: `Taskfile.yml` defines high-level build tasks and coordinates application-level builds
2. **Build Tool Layer**: `tgn` coordinates C++ builds; Python scripts (`build.py`, `install_deps.py`) handle multi-language builds
3. **Language Build Layer**: Native tools (GN+ninja, cargo, go build, pip/uv, npm/bun) compile individual components

```mermaid
graph TB
    DEV["Developer Commands<br/>task install / task build / tman run build"]
    
    subgraph "Task Layer"
        TASKFILE["Taskfile.yml<br/>gen-tman, build-tman, gen, build, clean"]
        APP_SCRIPTS["scripts/build.py<br/>scripts/install_deps.py"]
    end
    
    subgraph "Build Tool Layer"
        TGN["tgn gen/build<br/>C++ compilation"]
        BUILD_PY["build.py functions:<br/>build_go_project()<br/>build_nodejs_project()<br/>build_cxx_extensions()"]
        INSTALL_PY["install_deps.py functions:<br/>install_python_requirements()<br/>install_nodejs_dependencies()"]
    end
    
    subgraph "Language Tools"
        GN_NINJA["gn gen + ninja<br/>BUILD.gn files"]
        CARGO["cargo build<br/>Cargo.toml"]
        GO_CMD["go run ten_runtime_go/tools/build/main.go"]
        PIP_UV["pip/uv pip install<br/>requirements.txt"]
        NPM_BUN["npm/bun install + build<br/>package.json"]
    end
    
    subgraph "Build Artifacts"
        RUNTIME["libten_runtime.so<br/>core/src/ten_runtime/"]
        MANAGER["tman binary<br/>core/src/ten_manager/"]
        BINDINGS["Language Bindings:<br/>ten_runtime_python<br/>ten_runtime_go<br/>ten_runtime_nodejs"]
        EXTENSIONS["Extension Libraries:<br/>extension.so/.dll/.dylib"]
    end
    
    DEV --> TASKFILE
    DEV --> APP_SCRIPTS
    
    TASKFILE --> TGN
    APP_SCRIPTS --> BUILD_PY
    APP_SCRIPTS --> INSTALL_PY
    
    TGN --> GN_NINJA
    TGN --> CARGO
    BUILD_PY --> GO_CMD
    BUILD_PY --> TGN
    BUILD_PY --> NPM_BUN
    INSTALL_PY --> PIP_UV
    INSTALL_PY --> NPM_BUN
    
    GN_NINJA --> RUNTIME
    CARGO --> MANAGER
    GN_NINJA --> BINDINGS
    GO_CMD --> BINDINGS
    TGN --> EXTENSIONS
    NPM_BUN --> EXTENSIONS
    PIP_UV --> BINDINGS
```

**Diagram: Build System Architecture - Files and Tools**
</old_str>

<new_str>
## Build System Overview

The TEN Framework employs a hierarchical build system with three primary layers:

1. **Task Orchestration Layer**: `Taskfile.yml` defines high-level build tasks and coordinates application-level builds
2. **Build Script Layer**: `tgn` coordinates C++ builds; Python scripts (`build.py`, `install_deps.py`) handle multi-language application builds
3. **Language Build Layer**: Native tools (GN+ninja, cargo, go build, pip/uv, npm/bun) compile individual components

```mermaid
graph TB
    DEV["Developer Commands<br/>task install / task build / tman run build"]
    
    subgraph "Orchestration Scripts"
        TASKFILE["Taskfile.yml<br/>gen-tman, build-tman, gen, build, clean"]
        APP_SCRIPTS["scripts/build.py<br/>scripts/install_deps.py<br/>scripts/install_python_deps.py"]
    end
    
    subgraph "Build Coordination"
        TGN["tgn gen/build<br/>C++ compilation coordinator"]
        BUILD_PY["build.py functions:<br/>build_go_project()<br/>build_nodejs_project()<br/>build_cxx_extensions()"]
        INSTALL_PY["install_deps.py functions:<br/>install_python_requirements()<br/>install_nodejs_dependencies()"]
    end
    
    subgraph "Native Build Tools"
        GN_NINJA["gn gen + ninja<br/>Reads BUILD.gn files"]
        CARGO["cargo build<br/>Reads Cargo.toml"]
        GO_CMD["go run ten_runtime_go/tools/build/main.go<br/>Compiles Go apps & extensions"]
        PIP_UV["pip/uv pip install<br/>Reads requirements.txt"]
        NPM_BUN["npm/bun install + build<br/>Reads package.json"]
    end
    
    subgraph "Build Artifacts"
        RUNTIME["libten_runtime.so<br/>core/src/ten_runtime/"]
        MANAGER["tman binary<br/>core/src/ten_manager/"]
        BINDINGS["Language Bindings:<br/>ten_runtime_python<br/>ten_runtime_go<br/>ten_runtime_nodejs"]
        EXTENSIONS["Extension Libraries:<br/>extension.so/.dll/.dylib"]
    end
    
    DEV --> TASKFILE
    DEV --> APP_SCRIPTS
    
    TASKFILE --> TGN
    APP_SCRIPTS --> BUILD_PY
    APP_SCRIPTS --> INSTALL_PY
    
    TGN --> GN_NINJA
    TGN --> CARGO
    BUILD_PY --> GO_CMD
    BUILD_PY --> TGN
    BUILD_PY --> NPM_BUN
    INSTALL_PY --> PIP_UV
    INSTALL_PY --> NPM_BUN
    
    GN_NINJA --> RUNTIME
    CARGO --> MANAGER
    GN_NINJA --> BINDINGS
    GO_CMD --> BINDINGS
    TGN --> EXTENSIONS
    NPM_BUN --> EXTENSIONS
    PIP_UV --> BINDINGS
```

**Diagram: Build System Architecture - Scripts, Tools, and Artifacts**

The build system produces the following primary artifacts:

| Artifact Type | Output Location | Build Tool |
|--------------|----------------|------------|
| C++ Runtime | `out/<os>/<arch>/<type>/ten_runtime/` | GN + ninja |
| Rust Components | `out/<os>/<arch>/<type>/ten_manager/` | Cargo |
| Python Binding | `out/<os>/<arch>/<type>/ten_runtime_python/` | GN + pip |
| Go Binding | `out/<os>/<arch>/<type>/ten_runtime_go/` | GN + go build |
| Node.js Binding | `out/<os>/<arch>/<type>/ten_runtime_nodejs/` | GN + npm/bun |
| Test Executables | `out/<os>/<arch>/<type>/tests/` | GN + Cargo |

**Sources:** [Taskfile.yml:1-40](), [Diagram 3: Development Workflow and Build Pipeline]

---

## Build Architecture Components

### Taskfile Task Definitions

The root `Taskfile.yml` defines reusable build tasks that wrap `tgn` commands with default parameters:

```yaml
tasks:
  gen-tman:
    desc: generate tman for local development
    vars:
      GEN_EXTRA_ARGS: "log_level=1 ten_enable_ten_rust=true ten_enable_ten_manager=true..."
    cmds:
      - tgn gen {{ .OS }} {{ .ARCH }} {{ .BUILD_TYPE }} -- {{ .GEN_EXTRA_ARGS }}
```

Key tasks include:

| Task | Command | Purpose |
|------|---------|---------|
| `gen-tman` | `tgn gen` with manager flags | Generate build files for tman only |
| `build-tman` | `tgn build:"ten_manager_package tests/ten_manager"` | Build tman executable |
| `gen` | `tgn gen` | Generate all build files |
| `build` | `tgn build` | Build all components |
| `clean` | `rm -rf out` | Remove all build artifacts |

Default build variables are defined at [Taskfile.yml:8-11]():

- `OS`: "linux" (also supports mac, windows)
- `ARCH`: "x64" (also supports arm64)
- `BUILD_TYPE`: "debug" (also supports release)

**Sources:** [Taskfile.yml:1-40]()

### TGN Coordination Layer

The `tgn` tool serves as the build coordinator, accepting high-level commands and dispatching to language-specific build systems. The tool is invoked with the pattern:

```
tgn <command> <os> <arch> <build_type> [-- <gn_args>]
```

Where:
- `<command>`: `gen` (generate build files) or `build` (compile)
- `<os>`: `linux`, `mac`, or `windows`
- `<arch>`: `x64` or `arm64`
- `<build_type>`: `debug` or `release`
- `<gn_args>`: Optional GN arguments like `ten_enable_python_binding=true`

The `gen` command generates build system files (GN `.ninja` files, Cargo config), while `build` invokes the actual compilation.

**Sources:** [Taskfile.yml:19-34](), [Diagram 3: Development Workflow and Build Pipeline]

---

## Multi-Language Build Pipeline

```mermaid
graph LR
    TGN["tgn gen/build"]
    
    subgraph CPP["C++ Pipeline"]
        GN_GEN["gn gen out/..."]
        NINJA["ninja -C out/..."]
    end
    
    subgraph RUST["Rust Pipeline"]
        CARGO_CFG["Generate .cargo/config.toml"]
        CARGO_BUILD["cargo build --target-dir out/..."]
    end
    
    subgraph GO["Go Pipeline"]
        CGO["CGO_ENABLED=1<br/>CGO_CFLAGS/CGO_LDFLAGS"]
        GO_BUILD["go build -o out/..."]
    end
    
    subgraph PYTHON["Python Pipeline"]
        CYTHON["Cython compilation (optional)"]
        PIP["pip install -e ."]
    end
    
    subgraph NODE["Node.js Pipeline"]
        TSC["TypeScript compilation"]
        BUN["bun build"]
    end
    
    TGN --> GN_GEN
    GN_GEN --> NINJA
    
    TGN --> CARGO_CFG
    CARGO_CFG --> CARGO_BUILD
    
    TGN --> CGO
    CGO --> GO_BUILD
    
    TGN --> CYTHON
    CYTHON --> PIP
    
    TGN --> TSC
    TSC --> BUN
```

**Diagram: Multi-Language Build Pipeline - tgn to Native Tools**

### C++ Build Process

C++ components use the GN meta-build system, which generates Ninja build files. The process:

1. `tgn gen` invokes `gn gen out/<os>/<arch>/<type>` with appropriate args
2. GN reads `BUILD.gn` files and generates `.ninja` files
3. `tgn build` invokes `ninja -C out/<os>/<arch>/<type>`
4. Ninja compiles C++ sources to `.so`/`.dll`/`.dylib` libraries

Key C++ components built:
- `libten_runtime.so` - Core runtime library
- `libten_utils.so` - Utility library
- Python/Go/Node.js binding native components

**Sources:** [Taskfile.yml:19-34](), [Diagram 3: Development Workflow and Build Pipeline]

### Rust Build Process

Rust components use Cargo with special configuration for ASan support:

1. `tgn gen` invokes [build/ten_common/rust/rust_gen_cargo_config.py:103-140]() to generate `.cargo/config.toml`
2. Generated config includes target-specific `rustflags` for ASan when enabled
3. `cargo build` compiles with specified target directory: `--target-dir out/<os>/<arch>/<type>/rust`
4. Outputs include `tman` executable and `libten_rust.a` library

The Cargo config generation handles platform-specific ASan flags:

- **GCC ASan**: Uses `-l asan` flag [build/ten_common/rust/rust_gen_cargo_config.py:42-51]()
- **Clang ASan**: Uses `-C link-args=-fsanitize=address` [build/ten_common/rust/rust_gen_cargo_config.py:57-66]()
- **macOS Special**: Directly links ASan dylib via `-Wl,<path>` [build/ten_common/rust/rust_gen_cargo_config.py:98-100]()

**Sources:** [build/ten_common/rust/rust_gen_cargo_config.py:1-229](), [Taskfile.yml:21-24]()

### Go Build Process

Go extensions are built using standard `go build` with CGO enabled to link against the C++ runtime:

1. Environment variables set: `CGO_ENABLED=1`, `CGO_CFLAGS`, `CGO_LDFLAGS`
2. `go build` compiles Go sources with CGO bridge code
3. Output is native extension `.so`/`.dll` that can be loaded by runtime

**Sources:** [Diagram 3: Development Workflow and Build Pipeline], [Diagram 6: Multi-Language Extension Development Flow]

### Python Build Process

Python components are built in two stages:

1. **Native Extension**: GN builds C++ binding code (`libten_runtime_python.so`)
2. **Python Package**: `pip install -e .` installs the Python interface package
3. Optional Cython compilation for performance-critical paths

The Python binding interface is located at [core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py:1-21](), which wraps the native `libten_runtime_python` module.

**Sources:** [core/src/ten_runtime/binding/python/interface/ten_runtime/addon.py:1-21](), [Diagram 6: Multi-Language Extension Development Flow]

### Node.js Build Process

Node.js components use TypeScript compilation followed by bundling:

1. TypeScript sources compiled to JavaScript
2. `bun build` bundles the output
3. Native N-API bindings compiled via GN

**Sources:** [Diagram 6: Multi-Language Extension Development Flow]

---

## Build Configuration

### Build Variables

The build system accepts configuration through GN arguments passed via `tgn gen`:

| GN Argument | Type | Purpose |
|------------|------|---------|
| `log_level` | int | Build verbosity (0=quiet, 1=normal, 2=verbose) |
| `ten_enable_ten_rust` | bool | Include Rust components |
| `ten_enable_ten_manager` | bool | Build tman package manager |
| `ten_enable_tests_cleanup` | bool | Clean tests after build |
| `ten_enable_python_binding` | bool | Build Python language binding |
| `ten_enable_go_binding` | bool | Build Go language binding |
| `ten_enable_nodejs_binding` | bool | Build Node.js language binding |

Example from [Taskfile.yml:16-17]():
```
GEN_EXTRA_ARGS: "log_level=1 ten_enable_ten_rust=true ten_enable_ten_manager=true 
                 ten_enable_tests_cleanup=false ten_enable_nodejs_binding=false 
                 ten_enable_python_binding=false ten_enable_go_binding=false"
```

### Target Configuration

Build targets are specified using the triple: `<os>/<arch>/<type>`

Supported configurations:

| OS | Architectures | Build Types |
|----|--------------|-------------|
| linux | x64, arm64 | debug, release |
| mac | x64, arm64 | debug, release |
| windows | x64 | debug, release |

The target triple determines:
- Output directory: `out/<os>/<arch>/<type>/`
- Compiler toolchain selection
- Platform-specific compilation flags
- Link-time optimization settings (release only)

**Sources:** [Taskfile.yml:8-11](), [Diagram 4: CI/CD Pipeline and Distribution Architecture]

### Rust Cargo Configuration

For Rust builds, the system dynamically generates `.cargo/config.toml` with target-specific settings. The configuration template at [build/ten_common/rust/rust_gen_cargo_config.py:68-74]():

```toml
[target.{build_target}]
rustflags = {asan_flags}

[build]
target = "{build_target}"
{incremental_setting}
```

Where `{build_target}` is the Rust target triple (e.g., `x86_64-unknown-linux-gnu`), and `{asan_flags}` varies by compiler. The incremental setting can be disabled via `--disable-incremental` argument.

**Sources:** [build/ten_common/rust/rust_gen_cargo_config.py:68-140]()

---

## Test Compilation

The build system includes specialized handling for test executables.

### Rust Test Compilation

Rust tests are compiled using [build/ten_common/rust/cargo_build_tests.py:1-245](). The script:

1. Runs `cargo build --tests` or `cargo test` depending on `--no-run` flag [build/ten_common/rust/cargo_build_tests.py:166-188]()
2. Extracts test binary names from cargo metadata [build/ten_common/rust/cargo_build_tests.py:29-43]()
3. Copies test executables from `<target_path>/<target>/<build_type>/deps/` to output directory
4. Removes hash suffixes from binary names [build/ten_common/rust/cargo_build_tests.py:46-85]()

Test binaries produced:
- `unit_test` - Unit test executable from crate's `#[cfg(test)]` modules
- `integration_test` - Integration test executable from `tests/` directory

**Sources:** [build/ten_common/rust/cargo_build_tests.py:1-245]()

### Test Build Commands

```mermaid
graph TB
    BUILD_CMD["tgn build:<target>"]
    
    subgraph "C++ Tests"
        GN_TEST["GN test() targets"]
        NINJA_TEST["ninja ten_utils_unit_test"]
    end
    
    subgraph "Rust Tests"
        CARGO_TEST["cargo build --tests"]
        COPY_TEST["Copy from deps/ to tests/"]
    end
    
    subgraph "Integration Tests"
        PYTEST["pytest orchestration"]
        TEST_RUN["Run executables"]
    end
    
    BUILD_CMD --> GN_TEST
    GN_TEST --> NINJA_TEST
    
    BUILD_CMD --> CARGO_TEST
    CARGO_TEST --> COPY_TEST
    
    NINJA_TEST --> PYTEST
    COPY_TEST --> PYTEST
    PYTEST --> TEST_RUN
```

**Diagram: Test Compilation and Execution Pipeline**

**Sources:** [build/ten_common/rust/cargo_build_tests.py:114-245](), [Diagram 3: Development Workflow and Build Pipeline]

---

## Build Cleaning

### Clean Operations

The build system provides multiple clean operations:

1. **Full Clean**: `task clean` removes entire `out/` directory [Taskfile.yml:36-39]()
2. **Rust-specific Clean**: Uses [build/ten_common/rust/cargo_clean.py:1-75]() to run `cargo clean`
3. **Cargo Config Cleanup**: Removes `.cargo/` directory via [build/ten_common/rust/rust_gen_cargo_config.py:142-145]()

The Rust clean script executes:
```bash
cargo clean --target-dir <target_path> --target <target>
```

**Sources:** [Taskfile.yml:36-39](), [build/ten_common/rust/cargo_clean.py:24-74](), [build/ten_common/rust/rust_gen_cargo_config.py:142-145]()

---

## Build Environment Configuration

### VS Code Integration

The development environment configures build tool integration via [.vscode/settings.json:1-125]():

| Tool | Configuration | Purpose |
|------|--------------|---------|
| clangd | `--background-index`, `--clang-tidy` | C++ intellisense and linting |
| rust-analyzer | Custom `CARGO_TARGET_DIR` | Rust IDE support without conflicting with tgn |
| gopls | `completeUnimported`, `deepCompletion` | Go intellisense |
| black-formatter | `--line-length 80` | Python formatting |
| biome | `biome.json` config | JavaScript/TypeScript formatting |

Critical rust-analyzer settings prevent conflicts with the build system:
- `cargo.extraEnv`: Sets `CARGO_TARGET_DIR=out/rust-analyzer` [.vscode/settings.json:102-104]()
- `cargo.targetDir`: Separate directory for IDE builds [.vscode/settings.json:105]()
- `linkedProjects`: Only analyze specific Cargo projects [.vscode/settings.json:107-110]()

**Sources:** [.vscode/settings.json:1-125]()

### Python Path Configuration

Python tooling requires additional path configuration to find the framework interfaces. Settings at [pyrightconfig.json:1-20]() and [.vscode/settings.json:36-40]() specify:

```json
"extraPaths": [
    "./core/src/ten_runtime/binding/python/interface",
    "./core/ten_gn/.gnfiles",
    "./packages/core_systems/pytest_ten"
]
```

These paths enable:
- Import resolution for `ten_runtime` Python package
- Access to test utilities from `pytest_ten`
- GN-generated Python files in `.gnfiles/`

**Sources:** [pyrightconfig.json:8-17](), [.vscode/settings.json:36-40]()

### Line Ending Configuration

Build scripts require consistent line endings. The [.gitattributes:1-11]() file enforces:

- Shell scripts (`.sh`): LF line endings on all platforms [.gitattributes:3]()
- Executable scripts in `bin/` and `scripts/`: LF enforced [.gitattributes:4-6]()
- `.dockerignore` and `.tenignore`: LF enforced [.gitattributes:9-10]()

This prevents build failures on Windows where scripts might be checked out with CRLF.

**Sources:** [.gitattributes:1-11]()

---

## Build Output Structure

The `out/` directory contains all build artifacts organized by target configuration:

```
out/
├── linux/x64/debug/
│   ├── ten_runtime/
│   │   ├── libten_runtime.so
│   │   └── libten_utils.so
│   ├── ten_manager/
│   │   └── tman
│   ├── ten_runtime_python/
│   │   └── libten_runtime_python.so
│   ├── tests/
│   │   ├── ten_utils_unit_test
│   │   └── ten_manager_unit_test
│   └── rust/
│       └── <target>/debug/
├── linux/x64/release/
│   └── (same structure)
└── rust-analyzer/
    └── (IDE-specific builds)
```

**Sources:** [Taskfile.yml:39](), [.vscode/settings.json:102-105]()

---

## Build System Invocation Examples

### Building the Full Framework

```bash
# Generate build files for Linux x64 debug build with all bindings
tgn gen linux x64 debug -- \
  log_level=1 \
  ten_enable_ten_rust=true \
  ten_enable_ten_manager=true \
  ten_enable_python_binding=true \
  ten_enable_go_binding=true \
  ten_enable_nodejs_binding=true

# Build everything
tgn build linux x64 debug

# Or use task shortcuts
task gen
task build
```

### Building Only tman

```bash
# Generate with minimal components
task gen-tman

# Build only tman package
task build-tman
```

### Building for Release

```bash
# Override BUILD_TYPE variable
task gen BUILD_TYPE=release
task build BUILD_TYPE=release
```

### Cross-Compilation

```bash
# Build for ARM64
tgn gen linux arm64 release
tgn build linux arm64 release

# Build for macOS on x64
tgn gen mac x64 debug
tgn build mac x64 debug
```

**Sources:** [Taskfile.yml:14-34]()

---

## Timestamp and Dependency Tracking

The build system uses timestamp proxy files to track build success and manage dependencies. Scripts like [build/ten_common/rust/cargo_build_tests.py:233]() and [build/ten_common/rust/rust_gen_cargo_config.py:181-183]() call:

```python
timestamp_proxy.touch_timestamp_proxy_file(args.tg_timestamp_proxy_file)
```

On build failure, the timestamp file is removed at [build/ten_common/rust/cargo_build_tests.py:237-239]():

```python
timestamp_proxy.remove_timestamp_proxy_file(args.tg_timestamp_proxy_file)
```

This enables incremental builds where GN/Ninja can determine if a build step needs re-execution based on timestamp comparisons.

**Sources:** [build/ten_common/rust/cargo_build_tests.py:233-239](), [build/ten_common/rust/rust_gen_cargo_config.py:181-189]()

---

