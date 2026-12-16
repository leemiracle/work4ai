<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 2 Workshop Environment & Container · fetched 2026-11-16 -->

# Workshop Environment & Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [course/2-chapter-2/arguments.md](course/2-chapter-2/arguments.md)
- [docker.sh](docker.sh)

</details>



The workshop environment encapsulates all required binary compilation tools, Frida instrumentation suites, debugging utilities, and course documentation into a containerized setup. It relies on Docker to deliver a predictable workspace equipped with binary instrumentation primitives and debugging extensions.

For details on individual child components, refer to the respective sections:
- [Docker Image Build](#2.1)
- [Container Runtime & Dotfiles](#2.2)
- [Docsify Documentation Site](#2.3)

---

## 2.1 Docker Image Build

The container image is built on top of a minimal Debian base image `debian:bullseye-slim` [`Dockerfile:1-1`]() and provisions compilation toolchains (`build-essential`, `python3-pip`) [`Dockerfile:18-19`()`, debugging tools (`gdb`, `GEF`, `ltrace`, `patchelf`) [`Dockerfile:20-21`(), and `frida-tools` [`Dockerfile:38-38`() via Python package management. It downloads and configures specific component versions such as `frida-server` [`Dockerfile:44-48`]() and `frida-gadget` [`Dockerfile:50-52`]() to match target instrumentation requirements.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Base Environment"] -->|Installs Package| B["ToolchainAndFrida"]
        B -->|Configures Server| C["FridaServerAndGadget"]
    end
    subgraph "Code Entity Space"
        D["debian:bullseye-slim"] -->|Configured By| E["Dockerfile:1-28"]
        E -->|Installs| F["frida-tools:38"]
        E -->|Downloads| G["frida-server:44-48"]
    end
    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: `[Dockerfile:1-53]()`

For a complete breakdown of image layers, package installations, and asset locations, see [Docker Image Build](#2.1).

---

## 2.2 Container Runtime & Dotfiles

Lifecycle management and container invocation are automated through the `docker.sh` wrapper script [`docker.sh:1-47`(). This script exposes actions (`pull`, `build`, `run`, `run-dev`, `shell`) [`docker.sh:13-17`() that configure container security options such as `--cap-add SYS_PTRACE` [`docker.sh:32-32`() required for process inspection and hook injection. Volume mounts link local development directories [`docker.sh:33-33`() into the container workspace, while `docker-entrypoint.sh` initializes background services upon container startup [`Dockerfile:74-79`().

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Script Wrapper"] -->|Executes Action| I["Container Execution"]
        I -->|Enables Capability| J["Debugger Support"]
    end
    subgraph "Code EntitySpace"
        K["docker.sh:29-45"] -->|Invokes| L["docker run"]
        L -->|Sets Flag| M["SYS_PTRACE"]
        L -->|Triggers Entrypoint| N["docker-entrypoint.sh:74-79"]
    end
    H -.-> K
    I -.-> L
    J -.-> M
```
Sources: `[docker.sh:1-47]`, `[Dockerfile:71-79]()`

For detailed parameters on runtime flags, volume mapping, and shell configuration dotfiles (`.bashrc`, `.vimrc`), see [Container Runtime & Dotfiles](#2.2).

---

## 2.3 Docsify Documentation Site

Course content and workshop instructions are authored as Markdown files within the `course/` directory and rendered locally via `nginx-light` [Docsify Documentation Site](#2.3).

Sources: `[Dockerfile:17-17]`, `[Dockerfile:61-62]()`

---

