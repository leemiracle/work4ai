<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 13 Development Environment · fetched 2026-11-22 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/post-create.sh](.devcontainer/post-create.sh)
- [docker-compose.yml](docker-compose.yml)

</details>



The Ramulator2 development environment is designed to be portable and reproducible, leveraging containerization to provide a consistent toolchain across different host systems. The environment integrates a modern C++20 toolchain, Python 3.12+ for the DSL and bindings, and a Node.js environment for the trace visualizer.

### Environment Overview

The environment is primarily managed through **VS Code Dev Containers** and **Docker Compose**. This setup ensures that all developers use the same versions of `clang`, `cmake`, and Python dependencies, minimizing "it works on my machine" issues.

#### Core Toolchain Components
| Category | Tool / Version | Purpose |
| :--- | :--- | :--- |
| **Compiler** | `gcc`/`g++` (default), `clang` | C++20 compilation and linting |
| **Build System** | `cmake` | Project configuration and build orchestration |
| **Debugger** | `gdb`, `lldb` | C++ debugging (requires `SYS_PTRACE`) |
| **Python** | `python3`, `venv` | DSL execution, code generation, and bindings |
| **Frontend** | `nodejs` (v22) | Powering the Nuxt.js-based visualizer |

**Toolchain Relationships**
The following diagram illustrates how the container environment bridges the gap between the host filesystem and the internal build tools.

```mermaid
graph TD
    subgraph "Host_System"
        [".devcontainer/"] --> [".devcontainer/Dockerfile"]
        [".devcontainer/"] --> ["docker-compose.yml"]
    end

    subgraph "Container_Environment"
        direction TB
        ["OS_Base: Ubuntu 24.04"] --> ["LLVM_Toolchain: clang/lldb"]
        ["OS_Base: Ubuntu 24.04"] --> ["Python_Runtime: 3.12+"]
        ["OS_Base: Ubuntu 24.04"] --> ["Node_Runtime: v22"]
        
        subgraph "Python_Isolation"
            ["ramulator2-venv"] --> ["pip_install -r requirements-dev.txt"]
            ["ramulator2-venv"] --> ["pip_install -e ."]
        end
    end

    ["Host_System"] -- "Volume Mount" --> ["Container_Environment"]
```
Sources: [.devcontainer/Dockerfile:1-36](), [.devcontainer/devcontainer.json:1-21](), [docker-compose.yml:1-24]()

---

## Dev Container Setup

The primary way to develop Ramulator2 is via the **VS Code Dev Container**. This configuration automates the setup of the C++ build environment and the Python virtual environment.

### Initialization Sequence
When the container is first created, it executes `post-create.sh` [.devcontainer/devcontainer.json:22-22](). This script performs the following critical steps:
1.  **Virtual Environment Creation**: Creates a Python virtual environment named `ramulator2-venv` in the workspace root [.devcontainer/post-create.sh:13-15]().
2.  **Dependency Installation**: Upgrades `pip` and installs development requirements from `requirements-dev.txt` [.devcontainer/post-create.sh:18-19]().
3.  **Editable Install**: Installs the `ramulator` package in editable mode (`pip install -e .`), allowing changes to the Python DSL to take effect immediately [.devcontainer/post-create.sh:20-20]().

For details on the specific toolchain versions and VS Code extension settings, see **[Dev Container Setup](#13.1)**.

Sources: [.devcontainer/Dockerfile:10-31](), [.devcontainer/devcontainer.json:23-43](), [.devcontainer/post-create.sh:1-21]()

---

## Docker Compose Services

Ramulator2 provides a `docker-compose.yml` file to manage multiple services, including the simulator itself and the visualizer components. This is particularly useful for running the visualizer in production or development modes without manually managing Node.js environments.

### Service Definitions
The configuration defines three primary services:
*   **`ramulator2`**: The main development service, mirroring the Dev Container configuration. It includes `SYS_PTRACE` capabilities for debugging [.docker-compose.yml:2-23]().
*   **`visualizer`**: A production-ready profile for the Nuxt.js visualizer [.docker-compose.yml:25-36]().
*   **`visualizer-dev`**: A development profile for the visualizer that enables hot-reloading by mounting the source code as a volume and using a dedicated volume for `node_modules` [.docker-compose.yml:38-51]().

**Service Orchestration**
```mermaid
graph LR
    subgraph "Docker_Compose_Stack"
        ["ramulator2_service"] -- "produces .ram2bin" --> ["Volume: /workspace"]
        ["visualizer-dev_service"] -- "reads/streams" --> ["Volume: /workspace"]
        ["visualizer-dev_service"] -- "hot-reload" --> ["Source: ./visualizer"]
    end

    ["ramulator2_service"] -- "Capabilities" --> ["cap_add: SYS_PTRACE"]
    ["visualizer-dev_service"] -- "Port Map" --> ["Host: 3000"]
```

For details on service profiles, volume strategies, and port mappings, see **[Docker Compose Services](#13.2)**.

Sources: [docker-compose.yml:1-55]()

---

