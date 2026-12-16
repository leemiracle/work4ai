<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/ghidrasql · page 6 Build System & CI · fetched 2026-11-16 -->

# Build System & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/lib/CMakeLists.txt](src/lib/CMakeLists.txt)

</details>



The GhidraSQL build system is centered around **CMake**, providing a cross-platform configuration that manages complex dependencies and platform-specific compiler requirements. The Continuous Integration (CI) pipeline automates the validation and packaging of these builds across Linux, macOS, and Windows.

## Build Architecture Overview

GhidraSQL utilizes CMake (minimum version 3.20) to manage its build process [CMakeLists.txt:1-2](). The system is designed to handle three primary external dependencies: `libxsql` (the SQLite virtual table engine), `libghidra` (the C++ client SDK for Ghidra), and `cpp-httplib` (for networking).

### Dependency Resolution
The build system employs a tiered discovery strategy for its dependencies:
1.  **cpp-httplib**: Explicitly fetched at version `v0.16.3` to ensure compatibility and fix specific Windows threading issues [CMakeLists.txt:44-53]().
2.  **libxsql**: Can be provided via a local path (`GHIDRASQL_LIBXSQL_DIR`), an external subdirectory, or automatically fetched via `FetchContent` from GitHub [CMakeLists.txt:57-72]().
3.  **libghidra**: Discovered via `find_package` or integrated as a subdirectory if the source path is provided via `GHIDRASQL_LIBGHIDRA_DIR` [CMakeLists.txt:79-110]().

### Build Configuration Logic

GhidraSQL Build Flow
```mermaid
graph TD
    subgraph "External Dependencies"
        A["cpp-httplib (v0.16.3)"]
        B["libxsql (SQLite Engine)"]
        C["libghidra (Client SDK)"]
    end

    subgraph "CMake Configuration"
        D["CMakeLists.txt (Root)"]
        E["GHIDRASQL_WITH_LIBGHIDRA"]
        F["GHIDRASQL_STATIC_MSVC_RUNTIME"]
    end

    subgraph "Targets"
        G["ghidrasql (Static Lib)"]
        H["ghidrasql-cli (Binary)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    G --> H
```
**Sources:** [CMakeLists.txt:1-118](), [src/lib/CMakeLists.txt:1-13]()

---

## CMake Configuration

The build system exposes several critical options to control the compilation environment and feature set. A primary requirement is `GHIDRASQL_WITH_LIBGHIDRA`, which must be enabled as the project currently operates as an API-host for Ghidra [CMakeLists.txt:74-77]().

### Key Build Options
| Option | Default | Description |
| :--- | :--- | :--- |
| `GHIDRASQL_WITH_LIBGHIDRA` | `ON` | Enables libghidra C++ source adapters [CMakeLists.txt:14](). |
| `GHIDRASQL_STATIC_MSVC_RUNTIME` | `${MSVC}` | Forces static linking of the MSVC runtime library (`/MT`) [CMakeLists.txt:15-17](). |
| `GHIDRASQL_LIBGHIDRA_DIR` | `""` | Path to the libghidra C++ SDK tree [CMakeLists.txt:18-19](). |
| `XSQL_WITH_THINCLIENT` | `ON` | Forced ON to ensure libxsql includes networking support [CMakeLists.txt:40](). |

For a deep dive into variable priorities and compiler-specific flags like `/bigobj` [src/lib/CMakeLists.txt:20](), see **[CMake Configuration](#6.1)**.

**Sources:** [CMakeLists.txt:14-40](), [src/lib/CMakeLists.txt:19-21]()

---

## CI/CD Pipeline

The GhidraSQL project uses **GitHub Actions** to maintain high code quality and facilitate rapid releases. The pipeline is defined in `.github/workflows/ci.yml` and triggers on pushes to any branch, pull requests, and version tags [ci.yml:3-9]().

### Matrix Build Strategy
The CI utilizes a build matrix to ensure compatibility across three major platforms:
*   **Linux**: `ubuntu-latest`
*   **macOS**: `macos-latest`
*   **Windows**: `windows-latest`

Each environment performs a full checkout of both `ghidrasql` and `libghidra`, configures the Release build, and executes a "Smoke Test" by running `ghidrasql --version` to verify the binary's basic integrity [ci.yml:24-60]().

### Release Automation
When a version tag (e.g., `v0.0.2`) is pushed, the pipeline automatically:
1.  Collects artifacts from all matrix jobs [ci.yml:77-93]().
2.  Packages them into platform-specific ZIP archives containing the binary and documentation [ci.yml:95-117]().
3.  Creates a **Draft Release** on GitHub with generated release notes [ci.yml:120-131]().

For details on secret management (e.g., `LIBGHIDRA_REPO_TOKEN`) and artifact naming conventions, see **[CI/CD Pipeline](#6.2)**.

**Sources:** [.github/workflows/ci.yml:1-132]()

---

## Build Targets & Artifacts

The build produces two primary outputs:
1.  **ghidrasql (Static Library)**: The core engine containing the SQL virtual table implementations and Ghidra source adapters [src/lib/CMakeLists.txt:1-12]().
2.  **ghidrasql (CLI Binary)**: The executable interface for end-users [src/CMakeLists.txt:2]().

The versioning of these artifacts is controlled by the `VERSION` file at the repository root, which is currently at `0.0.2` [VERSION:1]().

**Sources:** [src/lib/CMakeLists.txt:1-13](), [VERSION:1]()

---

