<!-- source: DeepWiki mcp.deepwiki.com · repo tklengyel/drakvuf · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/container-compile.yml](.github/workflows/container-compile.yml)
- [.github/workflows/coverity.yml](.github/workflows/coverity.yml)
- [.github/workflows/deb.yml](.github/workflows/deb.yml)
- [Makefile.am](Makefile.am)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/complexity.sh](scripts/complexity.sh)
- [src/librepl/Makefile.am](src/librepl/Makefile.am)
- [src/librepl/librepl.h](src/librepl/librepl.h)
- [src/librepl/repl.cpp](src/librepl/repl.cpp)
- [src/plugins/meson.build](src/plugins/meson.build)

</details>



This page provides comprehensive resources and guidelines for developers who want to contribute to or extend DRAKVUF's functionality. It covers development environment setup, build configurations, CI/CD pipeline, code quality tools, interactive debugging, and plugin creation.

## Development Environment Setup

DRAKVUF's development environment relies on several key tools and dependencies. The project uses both meson/ninja and autotools build systems, with meson being the recommended modern approach.

### Required Dependencies

To start developing for DRAKVUF, you'll need the following dependencies:

```
build-essential clang llvm lld
flex bison
libjson-c-dev liblzo2-dev libglib2.0-dev
meson ninja-build
```

For REPL debugging support, additional dependencies are required:

```
python3-dev python3-ipython ctypesgen
```

### Setting Up the Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/tklengyel/drakvuf.git
   cd drakvuf
   git submodule update --init
   ```

2. Install build dependencies (example on Debian/Ubuntu):
   ```bash
   sudo apt-get install build-essential clang llvm lld flex bison \
       libjson-c-dev liblzo2-dev libglib2.0-dev meson ninja-build
   ```

3. Build Xen and LibVMI from submodules (or install from packages)

Sources: [.github/workflows/ci.yml:24-92](), [.github/workflows/container-compile.yml:23-82]()

## Build System Configuration

DRAKVUF supports two build systems: meson (recommended) and autotools. The meson build system offers more flexibility and better integration with modern development tools.

### Meson Build System

The meson build system provides numerous configuration options for customizing DRAKVUF builds.

#### Basic Build Commands

```bash
# Configure with defaults
meson setup build --native-file llvm.ini

# Build
ninja -C build

# Install
sudo ninja -C build install
```

#### Common Build Options

```bash
# Debug build with sanitizers
meson setup build --native-file llvm.ini -Dbuildtype=debug -Db_sanitize=address,undefined

# Enable REPL for interactive debugging
meson setup build --native-file llvm.ini -Drepl=true

# Thread safety build
meson setup build --native-file llvm.ini -Dthreadsafety=true

# Disable specific plugins
meson setup build --native-file llvm.ini -Dplugin-syscalls=false
```

#### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `buildtype` | Build type (debug, release, etc.) | release |
| `hardening` | Enable security hardening options | true |
| `repl` | Enable Python REPL interface | false |
| `threadsafety` | Enable thread safety | false |
| `plugin-*` | Enable/disable specific plugins | varies |
| `coverage` | Enable code coverage instrumentation | false |

Sources: [meson.build:1-219](), [meson_options.txt:1-59]()

### Plugin Configuration

DRAKVUF's plugin system is highly configurable at build time. Plugins can be selectively enabled or disabled:

```bash
# Disable specific plugins
meson setup build -Dplugin-syscalls=false -Dplugin-filetracer=false

# Minimal build with only core plugins
meson setup build -Dplugin-syscalls=true -Dplugin-procmon=true -Dplugin-filetracer=true
```

Here's a diagram of the plugin configuration system:

```mermaid
flowchart TD
    subgraph "Build Configuration"
        config["Meson Configuration"]
        options["Plugin Options"]
        build["Build Process"]
    end
    
    subgraph "Plugin System"
        plugin_base["Plugin Base Class"]
        plugin_registry["Plugin Registry"]
        enabled_plugins["Enabled Plugins"]
    end
    
    config -->|"Defines options"| options
    options -->|"Sets ENABLE_PLUGIN_X macros"| build
    build -->|"Compiles enabled plugins"| enabled_plugins
    plugin_base -->|"Inherited by"| enabled_plugins
    enabled_plugins -->|"Registered in"| plugin_registry
```

Sources: [src/plugins/meson.build:1-418](), [meson_options.txt:11-58]()

## CI/CD Pipeline

DRAKVUF employs a comprehensive CI/CD pipeline using GitHub Actions to ensure code quality and compatibility across different environments.

### CI Workflow

The CI pipeline performs these key operations:

1. Building and testing on multiple Ubuntu versions
2. Various compilation modes (debug, release, sanitizers) 
3. Code quality analysis
4. Package generation
5. Docker image creation

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> Init["Initialize Environment"]
    Init --> Matrix["Matrix Builds"]
    Init --> CodeQuality["Code Quality Checks"]
    Init --> PackageBuild["Package Building"]
    
    subgraph "Matrix Builds"
        Compile["Compile with various flags"]
        TarBuild["Build from tarball"]
        Compile --> Test["Run tests"]
    end
    
    subgraph "Code Quality Checks"
        CodeQL["CodeQL Analysis"]
        ScanBuild["Clang Scan-build"]
        Complexity["Cognitive Complexity"]
    end
    
    subgraph "Package Building"
        DebPkg["Build .deb packages"]
        InstallTest["Test package installation"]
        Registry["Push to Docker registry"]
    end
    
    Matrix --> MergeCheck["Merge Decision"]
    CodeQuality --> MergeCheck
    PackageBuild --> Release["Release Artifacts"]
```

Sources: [.github/workflows/ci.yml:1-418](), [.github/workflows/deb.yml:1-156](), [.github/workflows/container-compile.yml:1-88]()

### Key CI Jobs

| Job | Purpose |
|-----|---------|
| `compile` | Builds DRAKVUF with different compiler flags and configurations |
| `tarbuild` | Tests building from the distributed tarball |
| `codeql-analyze` | Runs CodeQL security scanning |
| `scan-build` | Performs static analysis with Clang's scan-build |
| `cognitive-complexity` | Analyzes and limits code complexity |
| `deb` | Builds Debian/Ubuntu packages for multiple distributions |
| `install` | Verifies package installation |
| `registry` | Publishes Docker images to Docker Hub |

Sources: [.github/workflows/ci.yml:98-291](), [.github/workflows/deb.yml:13-156]()

## Code Quality Tools

DRAKVUF maintains code quality through various automated tools and processes.

### Cognitive Complexity Analysis

The project enforces cognitive complexity limits to keep functions readable and maintainable. The script `scripts/complexity.sh` identifies complex functions and prevents PRs from increasing overall complexity.

```bash
# Run complexity analysis
./scripts/complexity.sh
```

The tool reports functions with a complexity score over 25 and measures the total complexity across the project.

Sources: [scripts/complexity.sh:1-31](), [.github/workflows/ci.yml:339-417]()

### Static Analysis

DRAKVUF employs multiple static analysis tools:

1. **Clang Static Analyzer** (scan-build): For general static analysis
2. **CodeQL**: For security vulnerability detection
3. **Coverity Scan**: For comprehensive static analysis (on main branch)

```mermaid
flowchart LR
    subgraph "Static Analysis"
        scan["Clang Scan-build"]
        codeql["GitHub CodeQL"]
        coverity["Coverity Scan"]
    end
    
    code["Source Code"] --> scan
    code --> codeql
    code --> coverity
    
    scan -->|"Reports issues"| pr["Pull Request"]
    codeql -->|"Security alerts"| pr
    coverity -->|"Defect reports"| devs["Developers"]
```

Sources: [.github/workflows/ci.yml:292-338](), [.github/workflows/ci.yml:231-291](), [.github/workflows/coverity.yml:1-111]()

## Interactive Debugging with REPL

DRAKVUF provides a powerful interactive debugging interface through REPL (Read-Eval-Print Loop), which allows developers to interact with DRAKVUF internals at runtime using Python.

### Enabling REPL

To use REPL:

1. Build DRAKVUF with REPL support:
   ```bash
   meson setup build --native-file llvm.ini -Drepl=true
   ninja -C build
   ```

2. Install required Python dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install ctypesgen ipython
   ```

### Using REPL for Debugging

The REPL interface provides direct access to DRAKVUF's internal structures and functions through Python bindings, allowing for interactive exploration and modification of the system's state.

```mermaid
sequenceDiagram
    participant User
    participant REPL as "REPL Interface"
    participant PyDrakvuf as "Python Bindings"
    participant DRAKVUF as "DRAKVUF Core"
    
    User->>REPL: Start repl executable
    REPL->>PyDrakvuf: Initialize Python environment
    PyDrakvuf->>DRAKVUF: Interface with drakvuf_t handle
    DRAKVUF->>PyDrakvuf: Expose internal structures
    PyDrakvuf->>REPL: Provide IPython shell
    REPL->>User: Interactive prompt
    
    User->>REPL: Execute Python commands
    REPL->>PyDrakvuf: Call DRAKVUF API
    PyDrakvuf->>DRAKVUF: Perform operations
    DRAKVUF->>PyDrakvuf: Return results
    PyDrakvuf->>REPL: Format output
    REPL->>User: Display results
```

### Key REPL Features

In the REPL environment, you can:

- Access trap information via `trap_info` variable
- Manipulate DRAKVUF internals using Python
- Inspect memory and registers of guest VMs
- Test and develop new analysis techniques interactively
- Set the return value with `retval` to control event responses

Sources: [src/librepl/repl.cpp:1-214](), [src/librepl/librepl.h:1-121](), [src/librepl/Makefile.am:149-156]()

## Creating Custom Plugins

DRAKVUF's plugin architecture allows developers to extend its functionality by creating custom plugins.

### Plugin Architecture Overview

Plugins in DRAKVUF are C++ classes that inherit from the plugin base class and register callback functions for specific events.

```mermaid
classDiagram
    class plugin {
        +plugin(drakvuf_t drakvuf, output_format_t output)
        +~plugin()
        +start()
        +stop()
    }
    
    class custom_plugin {
        -drakvuf_t drakvuf
        -event_response_t event_callback(drakvuf_t, drakvuf_trap_info_t*)
        -register_traps()
        +custom_plugin(drakvuf_t drakvuf, const plugin_config_t*)
        +~custom_plugin()
    }
    
    plugin <|-- custom_plugin
```

### Plugin Development Process

1. **Create plugin files**: Create your plugin source files in the `src/plugins/` directory
2. **Implement the plugin class**: Inherit from the `plugin` base class
3. **Register event callbacks**: Use `drakvuf_register_trap()` for the events you want to monitor
4. **Add plugin to build system**: Update `src/plugins/meson.build` and `meson_options.txt`
5. **Enable the plugin**: Build with `-Dplugin-yourplugin=true`

### Plugin Integration

To integrate your plugin into the DRAKVUF build system:

1. Add your plugin option to `meson_options.txt`:
   ```
   option('plugin-yourplugin', type : 'boolean', value : true)
   ```

2. Add your plugin source files to `src/plugins/meson.build`:
   ```
   if get_option('plugin-yourplugin')
       plugin_sources += 'yourplugin/yourplugin.cpp'
       config_h.set('ENABLE_PLUGIN_YOURPLUGIN', 1)
   endif
   ```

3. Update the `drakvuf_plugins` class in `src/plugins/plugins.cpp` to register your plugin

Sources: [src/plugins/meson.build:1-418](), [meson_options.txt:11-58]()

## Packaging and Distribution

DRAKVUF supports building Debian/Ubuntu packages for easy distribution and installation.

### Building Packages

DRAKVUF's CI pipeline automatically builds packages for multiple distributions:

- Debian Bookworm
- Ubuntu Jammy (22.04)
- Ubuntu Noble (24.04)

You can manually build packages using:

```bash
# Build packages for your current distribution
./package/build.sh
```

### Docker Images

Official DRAKVUF Docker images are published to Docker Hub as `tklengyel/drakvuf:latest`. These images contain pre-built DRAKVUF with all dependencies.

```bash
# Pull the latest Docker image
docker pull tklengyel/drakvuf:latest

# Run DRAKVUF in a container
docker run -it --privileged tklengyel/drakvuf:latest
```

Sources: [.github/workflows/deb.yml:13-156]()

---

