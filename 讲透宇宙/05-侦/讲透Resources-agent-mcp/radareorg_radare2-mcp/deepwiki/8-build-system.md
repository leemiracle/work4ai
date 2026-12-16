<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 8 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)
- [meson.build](meson.build)
- [src/config.h.acr](src/config.h.acr)
- [test.sh](test.sh)
- [test2.sh](test2.sh)

</details>



This page provides a high-level overview of the `r2mcp` build infrastructure. The project uses a dual-build system approach: a primary **Meson** configuration for cross-platform support (Linux, Windows, macOS) and a legacy **Makefile** wrapper for developer convenience and `r2pm` integration.

## Build Architecture Overview

The build system is designed to produce three distinct artifacts from a shared core of logic. It manages dependencies on `radare2` libraries (`r_core`, `r_util`, `r_cons`, etc.) across different operating systems and installation prefixes.

```mermaid
graph TD
    subgraph "Build Systems"
        M[Meson / Ninja]
        MK[Make / Autotools]
    end

    subgraph "Source Components"
        Core["Shared Core (r2mcp.c, tools.c, etc.)"]
        Main["main.c (CLI Entry)"]
        Plug["plugin.c (R2 Plugin)"]
        Svc["r2mcp-svc.c (Supervisor)"]
    end

    subgraph "Artifacts"
        EXE["r2mcp (Executable)"]
        SO["core_r2mcp (Shared Library)"]
        SVC_EXE["r2mcp-svc (Service)"]
    end

    M --> EXE
    M --> SO
    M --> SVC_EXE
    MK --> EXE
    
    Core --> EXE
    Main --> EXE
    Core --> SO
    Plug --> SO
    Svc --> SVC_EXE
```
Sources: [meson.build:114-185](), [Makefile:1-6]()

## Build Configuration (Meson)

Meson is the preferred build system for `r2mcp`, especially for Windows and CI/CD environments. It handles complex dependency resolution for `radare2` by searching via `pkg-config` or falling back to manual path lookups in common installation directories like `C:/radare2/lib` or `/usr/lib`.

Key features of the Meson configuration:
- **Dependency Tracking**: Automatically locates `r_core`, `r_util`, `r_cons`, and `r_config` [meson.build:88-111]().
- **Prefix Management**: Allows specifying a custom radare2 path via the `-Dr2_prefix` option [meson.build:20-24]().
- **Compiler Abstraction**: Handles MSVC/Clang-cl specific flags for Windows [meson.build:145-147]().

For details, see [Build Configuration (Meson)](#8.1).

Sources: [meson.build:1-111]()

## Makefiles and Build Targets

The project includes a top-level `Makefile` that delegates work to `src/Makefile` and `svc/Makefile`. This setup is primarily used for quick local development and by the `r2pm` (Radare2 Package Manager) ecosystem.

Common targets include:
- `all`: Builds the main `r2mcp` executable [Makefile:3-5]().
- `install` / `user-install`: Deploys the binary to system or user directories [Makefile:1]().
- `test`: Executes the test suite via `test.sh` and `test2.sh` [Makefile:7-9]().
- `format`: Applies `clang-format-radare2` style to the source code [Makefile:11-13]().

For details, see [Makefiles and Build Targets](#8.2).

Sources: [Makefile:1-21]()

## Build Artifacts

The build system generates three primary outputs:

| Artifact | Type | Purpose |
| :--- | :--- | :--- |
| `r2mcp` | Executable | The standalone MCP server used by AI clients [meson.build:160-167](). |
| `core_r2mcp` | Shared Library | A radare2 plugin that allows running the MCP server inside an r2 session [meson.build:169-176](). |
| `r2mcp-svc` | Executable | A supervisor service for mediating and filtering tool calls [meson.build:178-185](). |

For details, see [Build Artifacts](#8.3).

Sources: [meson.build:114-185]()

## CI/CD Pipeline

The project utilizes GitHub Actions for automated testing and release generation across Linux, macOS, and Windows.

The pipeline performs:
- **Multi-platform Compilation**: Tests builds on `ubuntu-22.04`, `macos-latest`, and `windows-latest` [.github/workflows/ci.yml:19,96,136]().
- **Testing**: Runs the dynamic test suite (`make test`) on Linux runners [.github/workflows/ci.yml:61-62]().
- **Packaging**: Generates `.zip` archives for binaries and `.deb` packages for Debian-based systems upon tag creation [.github/workflows/ci.yml:33-45,63-75]().

For details, see [CI/CD Pipeline](#8.4).

Sources: [.github/workflows/ci.yml:1-135]()

## Cross-Platform Builds

`r2mcp` is designed to be portable, with specific logic to handle platform differences:

- **Windows**: Uses `config.h.w64` and links against `setupapi.lib`. It searches for radare2 in `C:/radare2` by default [meson.build:136-147,24]().
- **Linux/macOS**: Uses `config.h.acr` (generated via Meson or Autotools) and defines `_GNU_SOURCE` and `_POSIX_C_SOURCE` [meson.build:148-158]().
- **macOS**: Supports universal builds (x86_64 and arm64) in the CI environment [.github/workflows/ci.yml:100-103]().

For details, see [Cross-Platform Builds](#8.5).

Sources: [meson.build:136-158](), [.github/workflows/ci.yml:96-135]()

---

