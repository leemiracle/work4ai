# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [course/1-chapter-1/hooking.md](course/1-chapter-1/hooking.md)
- [course/README.md](course/README.md)
- [course/_sidebar.md](course/_sidebar.md)
- [course/credits.md](course/credits.md)
- [images/frida-boot-web.png](images/frida-boot-web.png)
- [slides/frida-boot 👢.pdf](slides/frida-boot 👢.pdf)

</details>



The purpose of this wiki page is to provide a high-level introduction to `frida-boot`, a containerized beginner workshop focused on binary instrumentation using Frida [README.md:9-10](). This document outlines the repository layout, the learning path, and links to detailed child pages. For deeper technical guides, refer to the child sections [Getting Started](#1.1) and [Curriculum Map](#1.2).

Sources: [README.md:9-10]()

## Repository Layout & Core Components

`frida-boot` is structured to provide a self-contained lab environment complete with documentation, sample binaries, source code, and container configuration files. The repository is organized into distinct directories:
- `course/`: Contains the Docsify-based documentation markdown files and assets defining the workshop curriculum [course/_sidebar.md:1-29]().
- `software/`: Houses the target C applications, Makefiles, and sample instrumentation scripts used across the chapters.
- `docker.d/`: Contains container initialization scripts, dotfiles, and entrypoint configurations.
- `slides/`: Stores presentation materials and PDF copies of the workshop slides [README.md:32-33]().

### Repository Architecture

```mermaid
graph TD
    Root["frida-boot Repository"] --> Course[course/]
    Root --> Software[software/]
    Root --> DockerD[docker.d/]
    Root --> Slides[slides/]

    Course --> Sidebar["_sidebar.md"]
    Course --> Docs["Markdown Pages"]
    
    Software --> CFiles["C Target Sources"]
    Software --> Make["Makefile"]
    Software --> Scripts["Frida/Python Scripts"]

    DockerD --> Entrypoint["docker-entrypoint.sh"]
    DockerD --> Dotfiles[Dotfiles]
```
Sources: [README.md:32-33](), [course/_sidebar.md:1-29]()

## Getting Started

The workshop environment is designed to run inside a pre-configured Docker container. Users can spin up the environment locally using the provided helper script `./docker.sh` and access both an interactive shell and a local documentation server [README.md:24-27](). 

For detailed instructions on pulling the image, executing container runtime commands, touring the code directory, and utilizing tmux or interactive shells, see [Getting Started](#1.1).

Sources: [README.md:24-27]()

## Curriculum Map

The `frida-boot` curriculum follows a structured learning path defined in `course/_sidebar.md` [course/_sidebar.md:1-29](). It transitions learners from traditional native code hooking concepts (such as `LD_PRELOAD` and PLT/GOT resolution) into dynamic instrumentation using Frida's JavaScript API, concluding with advanced Python tool development, RPC exports, and custom operating modes.

### Curriculum Progression

```mermaid
graph LR
    GS["0-Getting-Started"] --> C1["1-Chapter-1: Native Code & LD_PRELOAD"]
    C1 --> C2["2-Chapter-2: Frida & JavaScript API"]
    C2 --> C3["3-Chapter-3: Tooling, RPC & Operating Modes"]

    subgraph "Learning Path"
        GS
        C1
        C2
        C3
    end
```
Sources: [course/_sidebar.md:1-29]()

For a comprehensive chapter-by-chapter breakdown of the syllabus, see [Curriculum Map](#1.2).

Sources: [course/_sidebar.md:1-29]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [course/0-getting-started/code.md](course/0-getting-started/code.md)
- [course/0-getting-started/environment.md](course/0-getting-started/environment.md)
- [course/0-getting-started/shells.md](course/0-getting-started/shells.md)
- [course/1-chapter-1/sample-app.md](course/1-chapter-1/sample-app.md)
- [course/_media/docker-exec-bash.png](course/_media/docker-exec-bash.png)
- [course/_media/docker-tmux.png](course/_media/docker-tmux.png)
- [docker.sh](docker.sh)

</details>



## Purpose and Scope
This page covers the operational workflow for launching and navigating the `frida-boot` workshop container. It details the container lifecycle wrapper `docker.sh`, container security options (`SYS_PTRACE`), port mappings (`9999:80`), volume mounts for the `code/` directory, the pre-installed tooling environment (`gdb`, `gef`, `frida-tools`), and multi-terminal access via `tmux` or `docker exec`.

Sources: `docker.sh:1-46`, `course/0-getting-started/environment.md:1-16`, `course/0-getting-started/code.md:1-20`, `course/0-getting-started/shells.md:1-24`

---

## Container Lifecycle and `docker.sh`
The repository provides a bash automation script `docker.sh` that abstracts Docker commands for pulling, building, and executing the workshop container [docker.sh:1-46](). 

The script validates the existence of the `docker` binary [docker.sh:8-11]() and checks that the passed action matches one of five permitted targets: `pull`, `build`, `run`, `run-dev`, or `shell` [docker.sh:13-17]().

### Action Breakdown
* `pull`: Executes `docker pull leonjza/frida-boot` to fetch the pre-built official image from Docker Hub [docker.sh:21-24]().
* `build`: Builds a local image tagged `frida-boot:local` using the root `Dockerfile` [docker.sh:25-28]().
* `run`: Starts a container instance with `--cap-add SYS_PTRACE` (mandatory for debugging and Frida instrumentation), removes the container upon exit (`--rm`), allocates a pseudo-TTY (`-it`), maps host port `9999` to container port `80`, and mounts `./code` to `/root/code` [docker.sh:29-34]().
* `run-dev`: Extends `run` by additionally mounting `./course` to `/var/www/html` for live documentation development [docker.sh:35-41]().
* `shell`: Spawns a secondary `bash` session inside an already running `frida-boot` container using `docker exec` [docker.sh:42-45]().

Title: "Docker Script Action Flow to Container Runtime"
```mermaid
graph TD
    CLI["User Command: ./docker.sh [action]"] --> Check{Action Validation}
    
    Check -->|"pull"| Pull["docker pull leonjza/frida-boot"]
    Check -->|"build"| Build["docker build -t frida-boot:local ."]
    Check -->|"run"| Run["docker run --cap-add SYS_PTRACE --rm -it -p9999:80 -v $(pwd)/code:/root/code"]
    Check -->|"run-dev"| RunDev["docker run ... -v $(pwd)/course:/var/www/html"]
    Check -->|"shell"| Shell["docker exec -it frida-boot /bin/bash"]

    Run --> Container["Container Instance: frida-boot"]
    RunDev --> Container
    Shell --> Container
```
Sources: `docker.sh:1-47`

---

## Accessing the Documentation & Environment Tour
Once the container is running via `./docker.sh run`, an internal Nginx web server starts and exposes the Docsify documentation site on host port `9999`. Access `http://localhost:9999` in a browser to view the workshop curriculum.

Inside the container, the environment is pre-configured with binary analysis and instrumentation utilities [course/0-getting-started/environment.md:3-9]():
* **GNU Debugger (`gdb`)**: Augmented with GDB Enhanced Features (`gef`) for exploitation and debugging assistance [course/0-getting-started/environment.md:7]().
* **Frida CLI Tools (`frida-tools`)**: Includes the `frida` CLI utility and python bindings for scripting and injection [course/0-getting-started/environment.md:8]().
* **Text Editors & Multiplexers**: `vim` and `tmux` are available for code editing and session management [course/0-getting-started/environment.md:12-13]().

Title: "Workshop Architecture and Port Mapping"
```mermaid
graph LR
    HostBrowser["Host Browser: http://localhost:9999"] -->|"Port Map 9999:80"| Nginx["Nginx Server (Port 80)"]
    Nginx --> Docsify["Docsify Documentation (/var/www/html)"]
    
    HostDev["Host Code Editor (VSCode/Vim)"] -->|"Volume Mount (-v)"| CodeDir["Container /root/code"]
    
    ContainerShell["Container Shell"] --> GDB["gdb + gef"]
    ContainerShell --> Frida["frida-tools / frida"]
```
Sources: `course/0-getting-started/environment.md:1-16`, `docker.sh:32-33`

---

## Code Directory Workflow
Workshop exercises require writing and modifying C targets, JavaScript agents, and Python automation scripts. Code isolation is managed via a host-mounted volume [course/0-getting-started/code.md:3-13]().

* **In-Container Editing**: Edits can be performed directly inside the container using `vim` [course/0-getting-started/code.md:5-7]().
* **Mounted Workflow (Recommended)**: Developers can use host-side editors (such as VS Code or Vim) by maintaining source files in a local `code/` directory, which is ignored by git (`.gitignore`) and mapped into the container at `/root/code` via `-v $(pwd)/code:/root/code` [course/0-getting-started/code.md:9-17](), [.gitignore:1-2]().

Sources: `.gitignore:1-3`, `course/0-getting-started/code.md:1-20`

---

## Shells and `tmux` Usage
Interacting with the container requires active terminal sessions. Two primary approaches are supported:

1. **`tmux`**: Running `tmux` inside the primary container shell provides session multiplexing using the default `ctrl+b` keybinding [course/0-getting-started/shells.md:7-10]().
2. **`docker exec`**: Additional independent `bash` shells can be spawned from the host into the running container by executing [course/0-getting-started/shells.md:13-19]():
   ```bash
   docker exec -it frida-boot /bin/bash
   ```

Sources: `course/0-getting-started/shells.md:1-24`

---

# Page: Curriculum Map

# Curriculum Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/README.md](course/README.md)
- [course/_coverpage.md](course/_coverpage.md)
- [course/_media/frida-boot-prompt.png](course/_media/frida-boot-prompt.png)
- [course/_navbar.md](course/_navbar.md)
- [course/_sidebar.md](course/_sidebar.md)

</details>



## Purpose and Scope

The Curriculum Map defines the structural and pedagogical progression of the `frida-boot` binary instrumentation workshop. Designed for developers and security engineers transitioning into binary analysis, the curriculum moves systematically from foundational operating system concepts and classical C hooking techniques (`LD_PRELOAD`) to advanced in-process dynamic instrumentation using Frida, JavaScript agents, Python RPC tooling, and embedded deployment operating modes.

The course layout is governed by the sidebar configuration [course/_sidebar.md:1-29](), establishing four major phases (Getting Started, Chapter One, Chapter Two, and Chapter Three).

Sources: [course/_sidebar.md:1-29](), [course/README.md:1-23]()

---

## High-Level Curriculum Architecture

The following diagram maps the logical curriculum phases from natural language learning objectives to the underlying code entities and instrumentation techniques examined throughout the workshop.

```mermaid
graph TD
    subgraph GettingStarted["Chapter 0: Getting Started"]
        A1["Environment Setup"] --> A2["Terminal & Shells"]
    end

    subgraph Chapter1["Chapter 1: Native Code & Classic Hooking"]
        B1["Sample Binaries"] --> B2["pew.c & crypt.c"]
        B1 --> B3["Compilation & Hardening"]
        B4["Classic Hooking"] --> B5["fake_sleep.c"]
        B5 --> B6["LD_PRELOAD & PLT/GOT"]
    end

    subgraph Chapter2["Chapter 2: Frida & JavaScript API"]
        C1["Frida Core & REPL"] --> C2["JavaScript Runtime"]
        C3["Interceptor API"] --> C4["onEnter & onLeave hooks"]
        C5["Memory & Arguments"] --> C6["NativeFunction & NativePointer"]
    end

    subgraph Chapter3["Chapter 3: Tooling, RPC & Operating Modes"]
        D1["Python Hosts"] --> D2["tool.py & Messaging"]
        D3["RPC Exports"] --> D4["rpc.exports & api.check_value"]
        D5["TypeScript Agents"] --> D6["frida-agent-example"]
        D7["Advanced Modes"] --> D8["frida-trace & Gadgets"]
    end

    GettingStarted --> Chapter1
    Chapter1 --> Chapter2
    Chapter2 --> Chapter3
```

Sources: [course/_sidebar.md:1-29]()

---

## Chapter Breakdown and Pedagogical Progression

Each chapter builds directly upon the primitives established in the preceding section, transitioning the student from static and OS-level interposition to runtime dynamic instrumentation.

### 1. Chapter 0: Getting Started & Environment
* **Sidebar Topics**: Starting, Environment, Code, Shells [course/_sidebar.md:2-5]()
* **Objective**: Establish a containerized Linux environment where students interact with a standardized terminal workspace, verify prompt readiness, and access the Docsify-rendered documentation server [course/README.md:11-23]().
* **Core Concepts**: Container runtime binding, `frida-boot` prompt identification, workspace layout [course/README.md:17-23]().

Sources: [course/_sidebar.md:1-6](), [course/README.md:1-23]()

### 2. Chapter 1: Native Code & Classic Hooking
* **Sidebar Topics**: Sample Program, Compiling, Hooking 101, LD_PRELOAD, Hook Internals [course/_sidebar.md:8-12]()
* **Objective**: Understand pre-Frida instrumentation mechanisms by writing shared library interposition wrappers in C, examining ELF dynamic linking structures, and observing Procedure Linkage Table (PLT) / Global Offset Table (GOT) resolution.
* **Core Concepts**: 
  * Compiling target binaries with compiler hardening flags (Stack Canaries, PIE, RELRO).
  * Writing `LD_PRELOAD` interceptors (`fake_sleep.c`) utilizing `dlsym` and `RTLD_NEXT`.
  * Debugger inspection of function prologues and trampoline patching using GDB.

Sources: [course/_sidebar.md:7-13]()

### 3. Chapter 2: Frida & the JavaScript API
* **Sidebar Topics**: Frida, JavaScript API, Sleep Hook v2, Interceptor Arguments, Interceptor Return Values, Repurposing Code [course/_sidebar.md:15-20]()
* **Objective**: Transition from static C interposition to in-process dynamic instrumentation via Frida's V8/Duktape JavaScript engine bindings.
* **Core Concepts**:
  * Frida core architecture (`frida-core`, `frida-tools`, `frida-server`, `frida-gadget`).
  * JavaScript API primitives (`Process`, `Module`, `Memory`, `NativePointer`, `NativeFunction`).
  * Using `Interceptor.attach` with `onEnter` and `onLeave` callbacks to inspect and modify arguments (`Memory.allocUtf8String`, `this.context`) and return values (`retval.replace()`).
  * Repurposing application logic, such as brute-forcing cryptographic checks in `crypt.c`.

Sources: [course/_sidebar.md:14-21]()

### 4. Chapter 3: Tooling, RPC & Operating Modes
* **Sidebar Topics**: Building Python Tools, Channels, Script Lifecycle, Frida RPC, TypeScript, Frida Tools, Other Operating Modes [course/_sidebar.md:23-29]()
* **Objective**: Scale instrumentation scripts into robust automation tools and deploy Frida across diverse execution topologies.
* **Core Concepts**:
  * Python host integration (`frida.attach`, `frida.create_script`, asynchronous `send`/`recv` messaging channels).
  * Remote Procedure Calls (`rpc.exports` in the JavaScript agent exposed as callable methods on Python `script.exports`).
  * TypeScript-based agent development with typed definitions and `npm` build workflows.
  * Leveraging `frida-tools` CLI utilities (`frida-ps`, `frida-trace`, `frida-discover`) and configuring `frida-gadget` for injected, embedded, and preload operating modes.

Sources: [course/_sidebar.md:22-29]()

---

## Technical Hooking Evolution Flow

The workshop curriculum is structured around the evolution of function interception techniques, scaling from OS linker mechanisms to scriptable dynamic engines and automated Python/RPC hosts.

```mermaid
graph LR
    subgraph Phase1["Chapter 1: Linker Interposition"]
        E1["C Binary (pew.c)"] -->|LD_PRELOAD| E2["Shared Library (fake_sleep.c)"]
        E2 -->|dlsym & RTLD_NEXT| E3["Original Symbol"]
    end

    subgraph Phase2["Chapter 2: Runtime Instrumentation"]
        F1["Target Process"] -->|Frida Agent Injection| F2["JavaScript API (Interceptor)"]
        F2 -->|onEnter/onLeave| F3["Argument/Return Manipulation"]
    end

    subgraph Phase3["Chapter 3: Automation & RPC"]
        G1["Python Host (tool.py)"] -->|RPC Channel| G2["Agent rpc.exports"]
        G2 -->|Automated Brute-Force| G3["Target Binary Logic"]
    end

    Phase1 ==> Phase2
    Phase2 ==> Phase3
```

Sources: [course/_sidebar.md:7-29]()

---

# Page: Workshop Environment & Container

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

# Page: Docker Image Build

# Docker Image Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [course/2-chapter-2/arguments.md](course/2-chapter-2/arguments.md)

</details>



## Purpose and Scope

This section details the implementation of the `frida-boot` container image as defined in the `Dockerfile`. The container is engineered to provide a self-contained, reproducible Linux environment pre-configured with a complete C compilation toolchain, advanced binary debugging aids, Frida instrumentation binaries and libraries, a local Docsify documentation server via `nginx`, and pre-built course sample assets.

---

## Base Debian Environment & Locale Configuration

The build process starts from a minimal Debian release and configures package manager settings to retain documentation required by introspection tools, followed by setting up full UTF-8 locale support.

To ensure that `frida-trace` can successfully parse argument specifications and display man pages, dpkg path exclusions for manual pages and groff files are explicitly removed [Dockerfile:8-11](). The base layer uses `debian:bullseye-slim` [Dockerfile:1-1](). Locale environment variables (`LANG`, `LANGUAGE`, `LC_ALL`) are forced to `en_US.UTF-8` after generating the locale via `/etc/locale.gen` [Dockerfile:30-35]().

```mermaid
graph TD
    A["debian:bullseye-slim"] --> B["DpkgConfigModification"]
    B --> C["AptUpdateAndInstall"]
    C --> D["LocaleGeneration"]
    D --> E["BaseEnvironmentReady"]

    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style C fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
    style E fill:#none,stroke:#000,stroke-width:2px
```
*Figure 1: Base Environment Build Flow*

Sources: [Dockerfile:1-35]()

---

## Development Toolchain & Debugging Utilities

The container installs a comprehensive set of compilation, tracking, and debugging utilities via `apt-get` in non-interactive mode [Dockerfile:13-28](). This includes core build tools (`build-essential`), dynamic tracing (`ltrace`), process inspection (`procps`, `file`, `gdb`), binary patching (`patchelf`), version control (`git`), text editors (`vim`, `tmux`), and network utilities (`curl`, `nginx-light`) [Dockerfile:17-27]().

For low-level analysis, GDB is enhanced with GDB Enhanced Features (GEF). The setup script fetches `gef.py` from the upstream repository and appends it to `~/.gdbinit` [Dockerfile:40-42]().

```mermaid
graph TD
    sub-node1["apt-get install"] --> sub-node2["build-essential"]
    sub-node1 --> sub-node3["gdb + gef.py"]
    sub-node1 --> sub-node4["ltrace & patchelf"]
    sub-node1 --> sub-node5["nginx-light"]
    sub-node1 --> sub-node6["npm & python3-pip"]

    style sub-node1 fill:#none,stroke:#000,stroke-width:2px
    style sub-node2 fill:#none,stroke:#000,stroke-width:2px
    style sub-node3 fill:#none,stroke:#000,stroke-width:2px
    style sub-node4 fill:#none,stroke:#000,stroke-width:2px
    style sub-node5 fill:#none,stroke:#000,stroke-width:2px
    style sub-node6 fill:#none,stroke:#000,stroke-width:2px
```
*Figure 2: Toolchain Component Mapping to Package Dependencies*

Sources: [Dockerfile:13-43]()

---

## Frida Core Components & Tooling

The image embeds fixed versions of Frida components corresponding to version `12.9.4` [Dockerfile:6]() to ensure strict API compatibility across course exercises.

1. **Python Tooling**: `frida-tools` is installed globally via `pip3` [Dockerfile:38-38]().
2. **Frida Server**: `frida-server` for `linux-x86_64` is downloaded from GitHub releases, uncompressed, placed into `/usr/local/bin/frida-server`, and granted executable permissions [Dockerfile:44-48]().
3. **Frida Gadget**: The shared library variant `frida-gadget-${FRIDA_VERSION}-linux-x86_64.so.xz` is downloaded to `/root/frida-gadget.so` for embedding exercises [Dockerfile:50-52]().
4. **Frida Agent Example**: Oleavr's TypeScript agent template is cloned into `/root/frida-agent-example` and initialized via `npm install` [Dockerfile:54-58]().

```mermaid
graph TD
    frida-tools["frida-tools CLI (pip3)"] --> containerRuntime["Container Environment"]
    frida-server["frida-server-12.9.4 (/usr/local/bin)"] --> containerRuntime
    frida-gadget["frida-gadget-12.9.4.so (/root)"] --> containerRuntime
    frida-agent-example["frida-agent-example (/root/frida-agent-example)"] --> containerRuntime

    style frida-tools fill:#none,stroke:#000,stroke-width:2px
    style frida-server fill:#none,stroke:#000,stroke-width:2px
    style frida-gadget fill:#none,stroke:#000,stroke-width:2px
    style frida-agent-example fill:#none,stroke:#000,stroke-width:2px
    style containerRuntime fill:#none,stroke:#000,stroke-width:2px
```
*Figure 3: Frida Instrumentation Asset Distribution*

Sources: [Dockerfile:6-59]()

---

## Course Documentation & Software Assets

To support the integrated Docsify learning interface and practical exercises, the image embeds static assets directly into target filesystem locations:

- **Documentation Server**: The default `/var/www/html` directory is removed and replaced by the local `course/` tree [Dockerfile:60-62](), which is served on port `80` by `nginx` [Dockerfile:77-77]().
- **Software Assets**: Course C source codes, makefiles, and script snippets from the local `software/` directory are copied to `/root/software` [Dockerfile:64-65]().
- **Working Directory & Volumes**: The default working directory is set to `/root`, and `/root/code` is declared as a Docker `VOLUME` for host-container code sharing [Dockerfile:68-69]().

Sources: [Dockerfile:60-69]()

---

## Runtime Configuration & Entrypoint

Initialization dotfiles (`.bashrc`, `.motd`, `.vimrc`) are injected into `/root` from the `docker.d/` directory [Dockerfile:71-73](). Finally, `docker-entrypoint.sh` is copied to the root filesystem [Dockerfile:74-74](), set as the container `ENTRYPOINT`, and configured to spawn the background `nginx` documentation server before dropping into an interactive shell [Dockerfile:79-79]().

Sources: [Dockerfile:71-79]()

---

# Page: Container Runtime & Dotfiles

# Container Runtime & Dotfiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker.d/.bashrc](docker.d/.bashrc)
- [docker.d/.motd](docker.d/.motd)
- [docker.d/.vimrc](docker.d/.vimrc)
- [docker.d/docker-entrypoint.sh](docker.d/docker-entrypoint.sh)
- [docker.sh](docker.sh)

</details>



This page details the container orchestration and user environment configuration for `frida-boot`. It examines the `docker.sh` lifecycle management script, the container runtime flags required for binary instrumentation (specifically `SYS_PTRACE`), volume mount strategies for development, and the configuration assets located in `docker.d/`.

---

## The `docker.sh` Lifecycle Script

The `docker.sh` script provides a wrapper around standard Docker commands to manage the workshop container lifecycle [docker.sh:1-46](). It validates the presence of the Docker binary [docker.sh:8-11]() and expects a single action argument from a predefined set: `pull`, `build`, `run`, `run-dev`, or `shell` [docker.sh:13-17]().

### Supported Actions

*   `pull`: Pulls the pre-built workshop image from Docker Hub (`leonjza/frida-boot`) [docker.sh:21-24]().
*   `build`: Builds a local image tagged `frida-boot:local` using the current directory's `Dockerfile` [docker.sh:25-28]().
*   `run`: Starts a container instance with standard production volume mapping [docker.sh:29-34]().
*   `run-dev`: Starts a container instance with live-reload volume mappings for course content development [docker.sh:35-41]().
*   `shell`: Spawns an interactive `/bin/bash` shell inside a running `frida-boot` container via `docker exec` [docker.sh:42-45]().

### Runtime Flags & Capabilities

The `run` and `run-dev` actions pass crucial runtime flags to the Docker engine:

*   `--cap-add SYS_PTRACE`: Essential for Frida. This capability grants the container permission to use the Linux `ptrace` system call, allowing processes to attach to, inspect, and modify other running processes (required for debugger integration and Frida's gum-based process injection).
*   `-p9999:80`: Exposes the container's internal Nginx web server (serving the Docsify course materials) on host port `9999`.
*   `-v $(pwd)/code:/root/code`: Mounts the host's `code/` workspace directory into `/root/code` inside the container, persisting target binaries and instrumentation scripts outside the container lifecycle.
*   `-v $(pwd)/course:/var/www/html`: (In `run-dev` mode only) Mounts the host's course documentation directory directly over the web server root, allowing real-time editing of course materials [docker.sh:35-41]().

```mermaid
graph TD
    User["User Input"] -->|"[action]"| Script["docker.sh"]
    
    Script -->|"pull"| ActionPull["docker pull leonjza/frida-boot"]
    Script -->|"build"| ActionBuild["docker build -t frida-boot:local ."]
    Script -->|"run"| ActionRun["docker run --cap-add SYS_PTRACE"]
    Script -->|"run-dev"| ActionDev["docker run -v course:/var/www/html"]
    Script -->|"shell"| ActionShell["docker exec -it frida-boot /bin/bash"]

    ActionRun --> Container["Container Runtime"]
    ActionDev --> Container
    ActionShell --> Container

    Container --> PTrace["SYS_PTRACE Capability"]
    Container --> VolCode["Volume: /root/code"]
    Container --> VolCourse["Volume: /var/www/html"]

    sub: "Sources: [docker.sh:1-46]()"
```

Sources: [docker.sh:1-46]()

---

## Container Initialization & Entrypoint

When the container starts, execution is handed over to `docker.d/docker-entrypoint.sh`. This script handles background service initialization before dropping the user into an interactive shell.

```mermaid
graph TD
    Start["Container Startup"] --> Entry["docker-entrypoint.sh"]
    Entry --> CheckNginx{"/var/run/nginx.pid exists?"}
    CheckNginx -->|Yes| Skip["echo nginx is already running"]
    CheckNginx -->|No| StartNginx["nginx (Start Web Server)"]
    Skip --> Bash["/bin/bash (Interactive Shell)"]
    StartNginx --> Bash

    sub: "Sources: [docker.d/docker-entrypoint.sh:1-4]()"
```

The script verifies if the Nginx process identifier file exists. If Nginx is not already running, it launches the `nginx` daemon to serve the workshop documentation on port 80 [docker.d/docker-entrypoint.sh:1-3](). Immediately after, it invokes `/bin/bash` to provide the primary user interface [docker.d/docker-entrypoint.sh:4]().

Sources: [docker.d/docker-entrypoint.sh:1-4]()

---

## Workshop Environment Dotfiles (`docker.d/`)

To ensure a consistent, developer-friendly terminal experience inside the container, several configuration assets are pre-installed from the `docker.d/` directory.

| Asset Path | Target Location | Primary Role |
| :--- | :--- | :--- |
| `docker.d/.bashrc` | `~/.bashrc` | Customizes the shell prompt (`PS1`) with a distinct green `frida-boot` badge and triggers the MOTD [docker.d/.bashrc:1-2]() |
| `docker.d/.vimrc` | `~/.vimrc` | Configures 4-space indentation, expansion of tabs, and syntax highlighting for C and JavaScript editing [docker.d/.vimric:1-5]() |
| `docker.d/.motd` | `/etc/motd` (via `.bashrc`) | Displays the workshop ASCII banner and repository references upon session start [docker.d/.motd:1-10]() |
| `docker.d/docker-entrypoint.sh` | `/usr/local/bin/docker-entrypoint.sh` | Orchestrates Nginx startup and spawns the interactive bash shell [docker.d/docker-entrypoint.sh:1-4]() |

### Shell Prompt and MOTD Configuration

The custom `.bashrc` sets a high-visibility terminal prompt featuring a green background label, followed by the current working directory, and outputs the ASCII art message of the day [docker.d/.bashrc:1-2](), [docker.d/.motd:1-10]().

```bash
export PS1="\[\033[30;42m\]frida-boot\[\033[m\]:\w\$ "
cat ~/.motd
```

Sources: [docker.d/.bashrc:1-2](), [docker.d/.vimrc:1-4](), [docker.d/.motd:1-10](), [docker.d/docker-entrypoint.sh:1-4]()

---

# Page: Docsify Documentation Site

# Docsify Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/course.js](course/course.js)
- [course/index.html](course/index.html)
- [course/web/docsify-copy-code.js](course/web/docsify-copy-code.js)
- [course/web/docsify-pagination.min.js](course/web/docsify-pagination.min.js)
- [course/web/docsify-themeable.js](course/web/docsify-themeable.js)
- [course/web/docsify.min.js](course/web/docsify.min.js)
- [course/web/prism-bash.min.js](course/web/prism-bash.min.js)
- [course/web/prism-c.min.js](course/web/prism-c.min.js)
- [course/web/prism-python.min.js](course/web/prism-python.min.js)
- [course/web/prism-typescript.min.js](course/web/prism-typescript.min.js)
- [course/web/theme-simple-dark.css](course/web/theme-simple-dark.css)
- [course/web/vue.css](course/web/vue.css)

</details>



This page documents the technical implementation and rendering pipeline of the Docsify documentation site used for the `frida-boot` workshop. The documentation is served directly from the container via Nginx, utilizing a custom Docsify configuration, themeable assets, Prism language grammars, and pagination plugins to provide an interactive reading and learning experience.

---

## Architecture and Layout

The documentation layout relies on static files housed within the `course/` directory. When a user navigates to `http://localhost:9999`, Nginx serves `course/index.html` [course/index.html:1-22] as the entry point, which initializes the Docsify runtime engine (`web/docsify.min.js`) [course/index.html:12] alongside theme extensions, syntax highlighters, and navigation plugins.

```mermaid
graph TD
    Client["Browser / User"] -->|HTTP GET :9999| Nginx["Nginx Server"]
    Nginx -->|Serves| Index["course/index.html"]
    
    subgraph Docsify Runtime ["Docsify Engine (course/index.html)"]
        Index --> Core["web/docsify.min.js"]
        Index --> Theme["web/docsify-themeable.js"]
        Index --> Config["course/course.js"]
        Index --> Highlighters["Prism Grammars (Bash, C, Python, TS)"]
        Index --> Plugins["Plugins (Pagination & Copy-Code)"]
    end

    Config -->|Configures App| Core
    Core -->|Renders Markdown| Markdown["Course Markdown Files (_sidebar.md, Chapters)"]

    style Client fill:none,stroke:#000,stroke-width:2px
    style Nginx fill:none,stroke:#000,stroke-width:2px
    style Index fill:none,stroke:#000,stroke-width:2px
    style Core fill:none,stroke:#000,stroke-width:2px
    style Theme fill:none,stroke:#000,stroke-width:2px
    style Config fill:none,stroke:#000,stroke-width:2px
    style Highlighters fill:none,stroke:#000,stroke-width:2px
    style Plugins fill:none,stroke:#000,stroke-width:2px
    style Markdown fill:none,stroke:#000,stroke-width:2px
```

Sources: `course/index.html`, `course/course.js`, `course/web/docsify.min.js`

---

## Entrypoint & Configuration

The main application shell is defined in `course/index.html`, which imports stylesheet assets (`web/theme-simple-dark.css`), core JavaScript bundles, and configuration properties [course/index.html:1-22]. 

The behavior and UI properties of the documentation viewer are declared globally through `window.$docsify` inside `course/course.js`:

```javascript
window.$docsify = {
  el: '#main',
  repo: 'leonjza/frida-boot',
  auto2top: true,
  name: 'Frida Boot 👢',
  loadSidebar: true,
  loadNavbar: true,
  coverpage: true,
  onlyCover: false,
  maxLevel: 0,
  subMaxLevel: 5,
  pagination: {
    previousText: 'Previous',
    nextText: 'Next',
    crossChapter: true,
    crossChapterText: true,
  },
  copyCode: {
    buttonText: 'Copy to clipboard',
    errorText: 'Error',
    successText: 'Copied'
  }
}
```
[course/course.js:1-23]

```mermaid
classDiagram
    class DocsifyConfig {
        +string el
        +string repo
        +boolean auto2top
        +string name
        +boolean loadSidebar
        +boolean loadNavbar
        +boolean coverpage
        +int maxLevel
        +int subMaxLevel
        +Object pagination
        +Object copyCode
    }

    class IndexHTML {
        +load theme-simple-dark.css
        +load docsify.min.js
        +load docsify-themeable.js
        +load course.js
    }

    IndexHTML --> DocsifyConfig : "Initializes window.$docsify"

    style DocsifyConfig fill:none,stroke:#000,stroke-width:2px
    style IndexHTML fill:none,stroke:#000,stroke-width:2px
```

Sources: `course/index.html`, `course/course.js`

---

## Themes & Styling Assets

The documentation viewer uses `web/theme-simple-dark.css` [course/index.html:8] to supply a dark-themed user interface suited for technical workshops. The theme defines CSS custom properties for code blocks, token highlighting, blockquotes, and scrollbars.

Features supported by the themeable layout engine include:
* **Custom Code Block Styling**: Automatically formats code blocks with header badges containing the target language name (`data-lang`) [course/web/theme-simple-dark.css:1].
* **Responsive Layouts**: Adjusts sidebar docking, mobile padding, and content sizing based on window width (`.markdown-section`) [course/web/theme-simple-dark.css:1].
* **Transition Spinners**: Implements asynchronous loading states and page-transition animations via body classes (`body.ready-transition`) [course/web/theme-simple-dark.css:1].

Sources: `course/index.html`, `course/web/theme-simple-dark.css`

---

## Prism Language Grammars

To ensure code snippets across the course modules are highlighted correctly, Docsify integrates custom PrismJS language bundles directly into `course/index.html`:

| Language Asset | File Path | Scope & Role |
| :--- | :--- | :--- |
| **Bash / Shell** | `course/web/prism-bash.min.js` | Highlights shell commands, environment variables [course/web/prism-bash.min.js:1], operators, and built-ins. |
| **C** | `course/web/prism-c.min.js` | Highlights C keywords, preprocessor macros (`#include`, `#define`), and standard types [course/web/prism-c.min.js:1]. |
| **Python** | `course/web/prism-python.min.js` | Highlights Python decorators, string interpolation rules, keywords, and built-ins [course/web/prism-python.min.js:1]. |
| **TypeScript** | `course/web/prism-typescript.min.js` | Extends JavaScript grammar with type annotations, interfaces, and keywords [course/web/prism-typescript.min.js:1]. |

Sources: `course/index.html`, `course/web/prism-bash.min.js`, `course/web/prism-c.min.js`, `course/web/prism-python.min.js`, `course/web/prism-typescript.min.js`

---

## Docsify Plugins

The documentation framework is enhanced via two primary plugins that inject interactivity into rendered pages:

### 1. Pagination Plugin (`docsify-pagination.min.js`)
Calculates chapter sequencing across sections using the sidebar navigation tree. It automatically appends a bottom navigation bar containing previous and next links, supporting cross-chapter navigation if configured [course/web/docsify-pagination.min.js:1].

### 2. Copy Code Plugin (`docsify-copy-code.js`)
Scans all code blocks (`pre[data-lang]`) on page load and injects a "Copy to clipboard" button element [course/web/docsify-copy-code.js:8]. When clicked, it uses the Selection and Range APIs to copy the inner code text to the clipboard and temporarily toggles success feedback states [course/web/docsify-copy-code.js:8].

Sources: `course/web/docsify-pagination.min.js`, `course/web/docsify-copy-code.js`

---

# Page: Chapter 1 — Native Code & Classic Hooking

# Chapter 1 — Native Code & Classic Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/code.md](course/0-getting-started/code.md)
- [course/1-chapter-1/compiling.md](course/1-chapter-1/compiling.md)
- [course/1-chapter-1/hooking.md](course/1-chapter-1/hooking.md)
- [course/1-chapter-1/sample-app.md](course/1-chapter-1/sample-app.md)
- [course/credits.md](course/credits.md)

</details>



## Purpose & Scope

Before diving into dynamic instrumentation with Frida, it is essential to understand the underlying mechanics of native binaries, function calls, and classic interception techniques on Unix-like operating systems. This chapter covers the pre-Frida foundations: compiling C target applications with various compiler hardening flags, understanding classic hooking theory using `LD_PRELOAD`, and exploring the low-level ELF dynamic linking mechanisms (PLT and GOT) that make runtime symbol redirection possible [course/1-chapter-1/sample-app.md:1-6, course/1-chapter-1/hooking.md:1-20]().

---

## 3.1. Sample Applications & Compiling

To practice binary instrumentation and hooking, the workshop utilizes custom C sample applications located in the `software/` directory. The primary targets include `pew.c`, which demonstrates continuous execution and library calls like `sleep()`, and `crypt.c`, which implements pin-checking and cryptographic routines [course/1-chapter-1/sample-app.md:1-31](). 

These programs are built using a `Makefile` containing targets for compilation, hardening configurations (`all`, `secure`, `objects`, `fakesleep`, `crypt`, `clean`), and shared library generation. Understanding compiler flags—such as Position Independent Execution (PIE), Read-Only Relocation (RELRO), and stack canaries—is vital because they directly impact how binaries load into memory and how instrumentation tools interact with function prologues.

For details, see [Sample Applications & Compiling](#3.1).

```mermaid
graph TD
    sub5["software/Makefile"] -->|compiles| bin1["pew.c"]
    sub5 -->|compiles| bin2["crypt.c"]
    bin1 -->|calls| fn1["sleep"]
    bin2 -->|implements| fn2["encrypt"]
    bin2 -->|implements| fn3["getKey"]
```

Sources: [course/1-chapter-1/sample-app.md:1-31](), [course/1-chapter-1/compiling.md:1-25]()

---

## 3.2. Hooking 101 and LD_PRELOAD

Hooking function calls allows developers and security analysts to observe or alter program behavior at runtime without modifying the original binary on disk. By intercepting calls—such as redirecting `encrypt()` or inspecting arguments passed to sensitive routines—analysts gain deep visibility into internal program logic [course/1-chapter-1/hooking.md:1-22]().

Classic Linux hooking relies on the dynamic linker's `LD_PRELOAD` environment variable. By writing a custom shared library (such as `fake_sleep.c`) that overrides standard library symbols, and utilizing `dlsym()` combined with `RTLD_NEXT` to invoke the original implementation, developers can intercept calls transparently [course/credits.md:7](). These libraries must be compiled with specific flags like `-fPIC`, `-shared`, and linked against `-ldl`.

For details, see [Hooking 101 and LD_PRELOAD](#3.2).

```mermaid
graph TD
    app["pew"] -->|calls| hook["fake_sleep.c"]
    hook -->|dlsym_RTLD_NEXT| libc["libc.so"]
    libc -->|original_call| target["sleep"]
```

Sources: [course/1-chapter-1/hooking.md:1-35](), [course/credits.md:5-14]()

---

## 3.3. Dynamic Linking Internals (PLT/GOT)

The mechanics of `LD_PRELOAD` and runtime function redirection are governed by ELF (Executable and Linkable Format) dynamic linking internals. When a binary calls an external function, it does not jump directly to the target address in memory; instead, it resolves symbols lazily or eagerly via the Procedure Linkage Table (PLT) and the Global Offset Table (GOT).

By understanding how the dynamic linker populates the GOT and how `LD_PRELOAD` takes precedence during symbol lookup, analysts can visualize how function calls are hijacked. Debugging utilities like `gdb` are instrumental in inspecting these table entries, tracing jump slots, and observing memory modifications in real time.

For details, see [Dynamic Linking Internals (PLT/GOT)](#3.3).

```mermaid
graph TD
    main["main"] -->|calls| plt["ProcedureLinkageTable_plt"]
    plt -->|dereferences| got["GlobalOffsetTable_got"]
    got -->|resolved_to| symbol["DynamicLinker"]
    symbol -->|overridden_by| preload["LD_PRELOAD"]
```

Sources: [course/credits.md:5-14]()

---

# Page: Sample Applications & Compiling

# Sample Applications & Compiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/code.md](course/0-getting-started/code.md)
- [course/1-chapter-1/compiling.md](course/1-chapter-1/compiling.md)
- [course/1-chapter-1/sample-app.md](course/1-chapter-1/sample-app.md)
- [course/_media/binja-1.png](course/_media/binja-1.png)
- [course/_media/binja-2.jpg](course/_media/binja-2.jpg)
- [course/_media/binja-3.png](course/_media/binja-3.png)
- [software/Makefile](software/Makefile)
- [software/crypt.c](software/crypt.c)
- [software/pew.c](software/pew.c)

</details>



This page covers the native C applications used as foundational targets throughout the `frida-boot` curriculum: `pew.c` and `crypt.c`. It details their source implementations, build automation via `software/Makefile`, and the security hardening flags used during compilation and their direct implications for dynamic binary instrumentation with Frida.

---

## 1. Sample Source Applications

The workshop utilizes two primary C applications to demonstrate function hooking, symbol resolution, argument manipulation, and RPC/brute-forcing techniques: `pew` and `crypt`.

### `pew.c` Implementation
The `pew` application is a continuous-loop utility designed to test basic function interception (such as intercepting `sleep`) [course/1-chapter-1/sample-app.md:1-31](). It defines a random range helper function `rand_range` [software/pew.c:6-8]() and enters an infinite `main` loop that calls `sleep` with a randomized delay [software/pew.c:10-23]().

```c
int rand_range(int min, int max) {
    return min + rand() % (max+1 - min);
}

int main() {
    printf("[+] Starting up!\n");
    int d;
    srand(time(NULL));
    while(1) {
        d = rand_range(1, 5);
        printf("[+] Sleeping for %d seconds\n", d);
        sleep(d);
    }
}
```
*Sources: [software/pew.c:1-23](), [course/1-chapter-1/sample-app.md:1-31]()*

### `crypt.c` Implementation
The `crypt` application implements a PIN verification routine [software/crypt.c:1-32](). It computes an expected target integer using a bitwise XOR operation (`1111 ^ 2355`) [software/crypt.c:5-5](), reads standard input via `fgets` [software/crypt.c:24-24](), parses it via `atoi` inside `test_pin()` [software/crypt.c:7-15](), and loops until the correct value is provided, printing `Pwnd!!` [software/crypt.c:17-32]().

```c
const int open = 1111 ^ 2355;

int test_pin(char *p) {
    int p_int = atoi(p);
    if (p_int == open) {
        return 1;
    }
    return 0;
}

int main(int argc, char **argv) {
    int access = 0;
    char pin[10];
    while (access == 0) {
        printf("Pin: ");
        fgets(pin, sizeof(pin) - 1, stdin);
        if (test_pin(pin) == 1)
            access = 1;
    }
    printf("Pwnd!!\n");
    return 0;
}
```
*Sources: [software/crypt.c:1-32]()*

---

## 2. Build Automation via `software/Makefile`

The `software/Makefile` defines targets for compiling standard binaries, hardened binaries, shared libraries, and cleaning up build artifacts [software/Makefile:1-23]().

### Makefile Target Reference

| Target | Command | Description |
| :--- | :--- | :--- |
| `all` | `gcc $(TARGET).c -o $(TARGET)` | Builds the default unhardened `pew` executable. |
| `secure` | `gcc -g -O2 -Wl,-z,relro,-z,now -fPIE -fstack-protector-all -D_FORTIFY_SOURCE=2 $(TARGET).c -o $(TARGET)` | Builds `pew` with full modern binary hardening flags. |
| `objects` | `gcc -c *.c` | Compiles all C source files into individual object (`.o`) files. |
| `fakesleep` | `gcc -fPIC -shared $(SHAREDLIB).c -o $(SHAREDLIB).so -ldl` | Compiles `fake_sleep.c` into a dynamic shared library (`fake_sleep.so`) for `LD_PRELOAD` exercises. |
| `crypt` | `gcc $(CRYPT).c -o $(CRYPT)` | Compiles the PIN verification binary `crypt`. |
| `clean` | `rm -f $(TARGET) *.o $(SHAREDLIB).so $(CRYPT)` | Removes all compiled binaries, shared libraries, and object files. |

*Sources: [software/Makefile:1-23]()*

---

## 3. Compiler Hardening Flags & Instrumentation Implications

Comparing the standard `all` target with the `secure` target highlights how compiler mitigations impact reverse engineering and dynamic instrumentation with Frida [software/Makefile:7-12]().

```mermaid
graph TD
    subgraph "Compilation Pipeline"
        Makefile[software/Makefile] -->|Target: all| StandardGCC[gcc pew.c -o pew]
        Makefile -->|Target: secure| SecureGCC[gcc -g -O2 -Wl,-z,relro,-z,now -fPIE -fstack-protector-all -D_FORTIFY_SOURCE=2]
    end

    subgraph "Binary Outputs"
        StandardGCC --> PewStandard[Standard ELF pew]
        SecureGCC --> PewSecure[Hardened ELF pew]
    end

    subgraph "Instrumentation Impact"
        PewStandard --> NoASLR[Fixed Base / No RELRO / Easy PLT Hooking]
        PewSecure --> HardenedImpact[PIE: ASLR Required <br/> RELRO/NOW: Read-only GOT <br/> Stack Canaries: Protect Frame]
    end
```
*Sources: [software/Makefile:7-12]*

### Detailed Flag Breakdown

- **`-g`**: Generates debugging symbols. While stripped binaries require symbol resolution via export tables or heuristics, `-g` embeds DWARF debug info, making function and variable lookup straightforward for tools like GDB and Frida's `DebugSymbol`.
- **`-O2`**: Applies compiler optimizations. Functions may be inlined or tail-call optimized, altering expected function prologues and stack frames, which can complicate simple instruction-patching or `Interceptor` hooks if targeting inlined routines.
- **`-fPIE` (Position Independent Executable) & `-pie`**: Generates position-independent code for the main executable. This enables Address Space Layout Randomization (ASLR). For instrumentation, absolute address assumptions fail; agents must compute runtime base offsets using APIs like `Module.findBaseAddress()`.
- **`-Wl,-z,relro,-z,now` (Full RELRO)**: Relocation Read-Only resolves all dynamic symbols at startup and marks the Global Offset Table (GOT) as read-only. This prevents runtime GOT-overwrite hooking techniques, forcing instrumentation frameworks to rely on inline instruction patching (trampolines) via Frida's `Interceptor`.
- **`-fstack-protector-all`**: Inserts canary values on the stack before return addresses to detect stack overflows. While primarily an exploitation mitigation, it alters stack frame layouts, requiring instrumentation code that inspects stack arguments to account for offset shifts.
- **`-D_FORTIFY_SOURCE=2`**: Enables buffer overflow checks for standard library functions (e.g., `fgets`, `memcpy`), replacing unsafe calls with checked variants (`fgets_chk`), which modifies the underlying symbol calls intercepted during runtime analysis.

*Sources: [software/Makefile:10-11]()*

---

## 4. Architectural Data Flow & Code Entities

The relationship between the build definitions, source files, and runtime execution flow is mapped out below.

### Build Target to Code Entity Mapping
```mermaid
graph LR
    subgraph "Source Files"
        PewSrc[software/pew.c]
        CryptSrc[software/crypt.c]
        SleepSrc[software/fake_sleep.c]
    end

    subgraph "Makefile Targets"
        TargetAll[all]
        TargetCrypt[crypt]
        TargetFake[fakesleep]
    end

    subgraph "Generated Binaries"
        BinPew[pew]
        BinCrypt[crypt]
        LibSleep[fake_sleep.so]
    end

    PewSrc --> TargetAll --> BinPew
    CryptSrc --> TargetCrypt --> BinCrypt
    SleepSrc --> TargetFake --> LibSleep
```
*Sources: [software/Makefile:1-23](), [software/crypt.c:1-32](), [software/pew.c:1-24]*

### Runtime Execution & Interception Target Flow
```mermaid
graph TD
    subgraph "pew.c Execution"
        PewMain[main] --> PewRand[rand_range]
        PewMain --> PewSleep[sleep]
    end

    subgraph "crypt.c Execution"
        CryptMain[main] --> CryptFgets[fgets]
        CryptMain --> CryptTest[test_pin]
        CryptTest --> CryptAtoi[atoi]
    end

    subgraph "Frida Instrumentation Layer"
        InterceptorAttach[Interceptor.attach] -->|Hooks| PewSleep
        InterceptorAttach -->|Hooks| CryptTest
        NativeFunc[NativeFunction] -->|Invokes| CryptTest
    end

    PewSleep -.->|Intercepted by| InterceptorAttach
    CryptTest -.->|Brute-forced by| NativeFunc
```
*Sources: [software/crypt.c:1-32](), [software/pew.c:1-24]*

---

# Page: Hooking 101 and LD_PRELOAD

# Hooking 101 and LD_PRELOAD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/1-chapter-1/ld_preload.md](course/1-chapter-1/ld_preload.md)
- [course/_media/function-call-hooked.excalidraw](course/_media/function-call-hooked.excalidraw)
- [course/_media/function-call-hooked.png](course/_media/function-call-hooked.png)
- [course/_media/function-call.excalidraw](course/_media/function-call.excalidraw)
- [course/_media/function-call.png](course/_media/function-call.png)
- [course/_media/sleep-proxy.excalidraw](course/_media/sleep-proxy.excalidraw)
- [course/_media/sleep-proxy.png](course/_media/sleep-proxy.png)
- [software/fake_sleep.c](software/fake_sleep.c)
- [software/fake_sleep.c.1](software/fake_sleep.c.1)
- [software/fake_sleep.c.2](software/fake_sleep.c.2)
- [software/interceptor-attach.js.5](software/interceptor-attach.js.5)

</details>



## Purpose and Scope
This page covers pre-Frida function-call interception techniques on Linux using the `LD_PRELOAD` environment variable. It details how dynamic linking lookup rules can be subverted to override standard library calls, how to write replacement shared libraries such as `fake_sleep.c`, how to implement function detours using `dlsym` and `RTLD_NEXT`, and how to compile shared objects using `-fPIC`, `-shared`, and `-ldl`.

Sources: [course/1-chapter-1/ld_preload.md:1-146](), [software/fake_sleep.c:1-13](), [software/fake_sleep.c.2:1-20]()

---

## Function-Call Interception & Linker Mechanics
When a dynamic executable runs on Linux, symbols like `printf` or `sleep` are dynamically resolved by the runtime linker (`ld.so`) when encountered for the first time [course/1-chapter-1/ld_preload.md:14-30]. Tools like `ldd` list the shared libraries an executable depends on [course/1-chapter-1/ld_preload.md:14-28].

By setting the `LD_PRELOAD` environment variable, users can instruct the dynamic loader to load specified user-provided ELF shared objects before all others, giving them preference during symbol resolution [course/1-chapter-1/ld_preload.md:6-12].

Title: LD_PRELOAD Symbol Resolution Flow
```mermaid
flowchart TD
    subgraph "Execution"
        main["main"] --> sleep_ref["sleep()"]
    end
    subgraph "Dynamic Loader ld.so"
        sleep_ref --> preload["LD_PRELOAD=fake_sleep.so"]
        preload --> libc["libc.so.6"]
    end
    preload --> fake_lib["fake_sleep.so"]

    classDef default stroke:#000,fill:none;
```
Sources: [course/1-chapter-1/ld_preload.md:6-30]()

---

## Implementing a Full Replacement (`fake_sleep.c`)
To intercept and completely replace the behavior of `sleep()`, a shared library must implement the exact function signature defined in the system headers (`man 3 sleep`) [course/1-chapter-1/ld_preload.md:80-95].

The basic implementation in `software/fake_sleep.c` overrides `sleep` to intercept calls and return immediately without sleeping [software/fake_sleep.c:8-13]:

```c
unsigned int sleep(unsigned int seconds) {
    printf("[-] sleep goes brrr\n");
    return 0;
}
```[software/fake_sleep.c:8-13]

Sources: [course/1-chapter-1/ld_preload.md:80-126](), [software/fake_sleep.c:1-13]()

---

## Writing a Detour with `dlsym` and `RTLD_NEXT`
Rather than entirely replacing a function, binary instrumentation often requires executing a detour: logging parameters or modifying arguments before delegating control to the original implementation [course/1-chapter-1/ld_preload.md:127-136].

Using `dlsym` with the `RTLD_NEXT` pseudo-handle allows a shared library to locate and invoke the real target function in subsequent shared objects [course/1-chapter-1/ld_preload.md:135-146, software/fake_sleep.c.2:15-19].

Title: Detour and RTLD_NEXT Call Flow
```mermaid
flowchart TD
    subgraph "Detour Execution"
        main_call["main"] --> hook_sleep["sleep() in fake_sleep.so"]
        hook_sleep --> lookup["dlsym(RTLD_NEXT, sleep)"]
        lookup --> orig_sleep["Original sleep() in libc.so.6"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: [course/1-chapter-1/ld_preload.md:127-146](), [software/fake_sleep.c.2:1-20]()

The advanced implementation in `software/fake_sleep.c.2` demonstrates modifying arguments and forwarding execution to the original symbol [software/fake_sleep.c.2:8-19]:

```c
unsigned int sleep(unsigned int seconds) {
    printf("[-] sleep goes brrr\n");
    seconds = 1;
    unsigned int (*original_sleep)(unsigned int);
    original_sleep = dlsym(RTLD_NEXT, "sleep");
    return (original_sleep)(seconds);
}
```[software/fake_sleep.c.2:8-19]

Sources: [course/1-chapter-1/ld_preload.md:127-146](), [software/fake_sleep.c.2:1-20]()

---

## Building with `-fPIC`, `-shared`, and `-ldl`
Compiling shared libraries for `LD_PRELOAD` requires specific compiler flags:
- `-fPIC`: Generates Position Independent Code, required for shared libraries loaded at arbitrary memory addresses.
- `-shared`: Instructs the linker to build a shared object (`.so`) rather than an executable.
- `-ldl`: Links against the dynamic linking library (`libdl`), providing access to `dlsym` and `dlopen`.

```bash
gcc -fPIC -shared fake_sleep.c -o fake_sleep.so -ldl
```[course/1-chapter-1/ld_preload.md:99-103, software/fake_sleep.c.2:1-4]

Sources: [course/1-chapter-1/ld_preload.md:99-110](), [software/fake_sleep.c.2:1-4]()

---

# Page: Dynamic Linking Internals (PLT/GOT)

# Dynamic Linking Internals (PLT/GOT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/1-chapter-1/internals.md](course/1-chapter-1/internals.md)
- [course/_media/breakpoint-1.png](course/_media/breakpoint-1.png)
- [course/_media/code-stack.png](course/_media/code-stack.png)
- [course/_media/enter-puts.png](course/_media/enter-puts.png)
- [course/_media/gdb-start.png](course/_media/gdb-start.png)
- [course/_media/got.png](course/_media/got.png)
- [course/_media/plt-got-ld_preload.excalidraw](course/_media/plt-got-ld_preload.excalidraw)
- [course/_media/plt-got-ld_preload.png](course/_media/plt-got-ld_preload.png)
- [course/_media/plt-got.excalidraw](course/_media/plt-got.excalidraw)
- [course/_media/plt-got.png](course/_media/plt-got.png)

</details>



## Purpose and Scope

This page covers the technical mechanics of ELF dynamic linking, lazy symbol resolution using the Procedure Linkage Table (PLT) and Global Offset Table (GOT), how the `LD_PRELOAD` environment variable subverts this resolution mechanism, and how GNU Debugger (`gdb`) inspection is used to analyze binary internals. 

Sources: `[course/1-chapter-1/internals.md:1-155]()`

---

## ELF Symbol Table and Dynamic Linking

When compiling a C program like `pew` that depends on external shared libraries (`libc.so.6`), functions such as `printf`, `puts`, and `sleep` are not embedded directly into the final executable text segment. Instead, they are marked as undefined symbols (`U`) in the dynamic symbol table.

Using `nm -D pew`, we can inspect these unresolved dynamic symbols:

```bash
$ nm -D pew
   w __cxa_finalize
   w __gmon_start__
   U __libc_start_main
   U printf
   U puts
   U rand
   U sleep
   U srand
   U time
```

When opened in `gdb`, the GNU Debugger queries the binary's symbol mapping and resolves these stubs with the `@plt` suffix [course/1-chapter-1/internals.md:71-100]:

```text
gef➤  info functions
All defined functions:
Non-debugging symbols:
0x0000000000001030  puts@plt
0x0000000000001040  printf@plt
0x0000000000001050  srand@plt
0x0000000000001060  time@plt
0x0000000000001070  sleep@plt
0x0000000000001080  rand@plt
```

Sources: `[course/1-chapter-1/internals.md:25-101]()`

---

## PLT and GOT Resolution Mechanics

The Procedure Linkage Table (PLT) and Global Offset Table (GOT) work together to implement lazy symbol resolution. 

1. **First Call**: When `main()` executes a `call` instruction to a function stub like `sleep@plt`, control transfers to the PLT. The PLT stub checks the GOT entry for the function's runtime address. Initially, this points back to the dynamic linker's resolver routine (`_dl_runtime_resolve`). The linker locates the symbol in loaded shared objects (such as `libc.so.6`), updates the GOT entry with the absolute runtime address, and executes the target function.
2. **Subsequent Calls**: Later invocations of `sleep@plt` jump directly through the PLT to the updated GOT entry, bypassing the dynamic linker resolver for performance optimization.

Title: ELF PLT and GOT Resolution Flow

```mermaid
graph TD
    subgraph Binary [pew Executable]
        A["main()"] -->|call 0x1070| B["sleep@plt"]
        B --> C["GOT Entry for sleep"]
    end
    subgraph Resolver [Dynamic Linker]
        C -.->|"First time: unresolved"| D["_dl_runtime_resolve"]
        D --> E["Search libc.so.6"]
        E -->|Update| C
    end
    subgraph Library [libc.so.6]
        C ==>|"Subsequent calls: direct jump"| F["sleep() implementation"]
    end
```

Sources: `[course/1-chapter-1/internals.md:100-101](), [course/_media/plt-got.excalidraw]()`

---

## Subverting Dynamic Linking via LD_PRELOAD

The dynamic linker (`ld.so`) loads shared libraries specified in the `LD_PRELOAD` environment variable *before* any other libraries (including `libc.so.6`). 

When an application attempts to resolve a symbol (e.g., `sleep`), the dynamic linker searches the preloaded shared library first. If a function matching that symbol name is found in the preloaded library, it is bound instead of the standard library implementation. This mechanism allows developers to intercept and replace arbitrary C runtime functions without modifying the target binary.

Title: LD_PRELOAD Symbol Interception Flow

```mermaid
graph TD
    subgraph Target [pew Process]
        A["sleep@plt call"] --> B["GOT Table Lookup"]
    end
    subgraph Linker [Dynamic Linker ld.so]
        B --> C{"LD_PRELOAD set?"}
    end
    subgraph Preload [fake_sleep.so]
        C -->|Yes| D["Custom sleep() implementation"]
    end
    subgraph Libc [libc.so.6]
        C -->|No| E["Standard sleep() in libc"]
    end
```

Sources: `[course/1-chapter-1/internals.md:1-4](), [course/_media/plt-got-ld_preload.excalidraw]()`

---

## GDB-Based Inspection and Disassembly

To verify these concepts in practice, we disassemble the `main` function of `pew` inside `gdb` [course/1-chapter-1/internals.md:120-148]:

```text
gef➤  disas main
Dump of assembler code for function main:
   0x00000000000011ad <+0>: push   rbp
   0x00000000000011ae <+1>: mov    rbp,rsp
   0x00000000000011b1 <+4>: sub    rsp,0x10
   ...
   0x00000000000011bc <+15>: call   0x1030 <puts@plt>
   ...
   0x00000000000011f5 <+72>: call   0x1040 <printf@plt>
   0x00000000000011fa <+77>: mov    eax,DWORD PTR [rbp-0x4]
   0x00000000000011fd <+80>: mov    edi,eax
   0x00000000000011ff <+82>: call   0x1070 <sleep@plt>
   0x0000000000001204 <+87>: jmp    0x11d2 <main+37>
End of assembler dump.
```

By placing breakpoints on these `@plt` symbols, we can inspect how instruction execution flows through the procedure linkage table stubs into external libraries.

Sources: `[course/1-chapter-1/internals.md:106-155]()`

---

# Page: Chapter 2 — Frida & the JavaScript API

# Chapter 2 — Frida & the JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/starting.md](course/0-getting-started/starting.md)
- [course/2-chapter-2/frida.md](course/2-chapter-2/frida.md)
- [course/2-chapter-2/javascript.md](course/2-chapter-2/javascript.md)
- [course/_media/edit-frida-index.png](course/_media/edit-frida-index.png)
- [course/_media/frida-arch.excalidraw](course/_media/frida-arch.excalidraw)
- [course/_media/frida-arch.png](course/_media/frida-arch.png)
- [course/_media/frida-jmp-patch.excalidraw](course/_media/frida-jmp-patch.excalidraw)

</details>



## Purpose and Scope

This page serves as the parent overview for Chapter 2, introducing dynamic binary instrumentation using Frida and its in-process JavaScript API. Moving beyond static C-based interposition (`LD_PRELOAD`), Frida injects a fully-featured scripting runtime directly into target processes, enabling rapid interactive prototyping and modification of native execution flow.

For comprehensive technical depth, consult the child pages:
- [Frida Architecture & REPL](#4.1)
- [JavaScript API Primitives](#4.2)
- [Interceptor: Attaching to sleep](#4.3)
- [Arguments, Return Values & Repurposing](#4.4)

---

## 4.1 Frida Architecture & REPL

Frida is structured around a robust C core (`frida-core`) that injects and hosts a JavaScript execution engine (V8 or Duktape) inside target memory spaces [course/2-chapter-2/frida.md:29-34](). Communication between host-side client applications and the target agent occurs via a local DBUS session channel [course/_media/frida-arch.excalidraw:46-66](). Client bindings are available across multiple languages, with Python serving as the primary interface in this workshop [course/2-chapter-2/frida.md:35-36]().

Command-line utilities such as `frida`, `frida-ps`, `frida-trace`, and `frida-discover` provide immediate interactive access [course/2-chapter-2/frida.md:39-40](). Frida supports three operation modes (Injected, Embedded, and Preload) [course/2-chapter-2/frida.md:43-48](), operating via process spawning (`frida ./pew` requiring `%resume`) or runtime attachment (`frida pew`) [course/2-chapter-2/frida.md:72-132]().

Diagram: Frida Core and Injected Agent Architecture
```mermaid
graph TD
    subgraph Host["Host Environment"]
        repl["frida-tools REPL / Python Bindings"]
    end
    subgraph Target["Target Process"]
        core["frida-core"]
        agent["frida-agent session"]
        api["Module.findExportByName"]
    end
    repl -->|"DBUS Session"| core
    core -->|"Injects Engine"| agent
    agent --> api
```
Sources: `course/2-chapter-2/frida.md:29-57`, `course/2-chapter-2/frida.md:74-132`, `course/_media/frida-arch.excalidraw:46-66`

For detailed breakdowns of `frida-core`, language bindings, Gum bridges, spawn vs. attach lifecycles, and session management, see [Frida Architecture & REPL](#4.1).

---

## 4.2 JavaScript API Primitives

Once injected, scripts interact with target binaries using a rich object-oriented JavaScript API [course/2-chapter-2/javascript.md:1-11](). Runtimes vary between Google's V8 (supporting modern ES6 features) and Duktape (lightweight, restricted to older syntax standards) [course/2-chapter-2/javascript.md:1-4](). 

The API exposes upper-case primary modules such as `Process`, `Module`, `Memory`, and `NativeFunction`, alongside global utility functions including `hexdump`, `ptr`, `send`, and `recv` [course/2-chapter-2/javascript.md:10-12](). These primitives allow developers to query process memory layouts, resolve module base addresses, and interact with raw pointers directly from the interactive REPL [course/2-chapter-2/javascript.md:13-35]().

Sources: `course/2-chapter-2/javascript.md:1-35`

For details on runtime engines, memory pointer manipulation, and inter-thread messaging, see [JavaScript API Primitives](#4.2).

---

## 4.3 Interceptor: Attaching to sleep

Function interception in Frida is managed via the `Interceptor` API, which bypasses ASLR by resolving symbol addresses dynamically and patching function prologues with jump instructions [course/_media/frida-jmp-patch.excalidraw:181-200](). 

By defining `onEnter` and `onLeave` callbacks, scripts can inspect or alter execution state synchronously when target functions are called and returned from [course/_media/frida-jmp-patch.excalidraw:114-158](). Under the hood, Frida constructs trampolines to preserve original instruction flow while routing execution through the instrumentation agent.

Diagram: Interceptor Hook and Trampoline Flow
```mermaid
graph TD
    subgraph TargetFunction["sleep@G_LIBC"]
        prologue["Original Function Prologue"]
        patch["jmp to frida-agent stub"]
    end
    subgraph FridaInterceptor["Interceptor.attach"]
        onEnter["onEnter callback"]
        onLeave["onLeave callback"]
    end
    prologue --> patch
    patch --> onEnter
    onEnter --> onLeave
```
Sources: `course/_media/frida-jmp-patch.excalidraw:114-200`

For symbol resolution mechanics, prologue patching verification via GDB, and `Interceptor.attach` examples, see [Interceptor: Attaching to sleep](#4.3).

---

## 4.4 Arguments, Return Values & Repurposing

Frida's JavaScript API provides deep control over function execution contexts. Developers can read, write, or replace function arguments via `args[n]`, inspect CPU registers using `this.context`, allocate memory strings with `Memory.allocUtf8String()`, and modify return values via `retval.replace()` [course/2-chapter-2/frida.md:1-57](). 

Furthermore, functions can be invoked directly from JavaScript using `NativeFunction`, enabling advanced use cases such as fuzzing, programmatic brute-forcing, and binary repurposing.

Sources: `course/2-chapter-2/frida.md:1-57`

For implementation patterns regarding argument modification, context registers, return value overrides, and direct function invocation, see [Arguments, Return Values & Repurposing](#4.4).

---

# Page: Frida Architecture & REPL

# Frida Architecture & REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/starting.md](course/0-getting-started/starting.md)
- [course/2-chapter-2/frida.md](course/2-chapter-2/frida.md)
- [course/_media/edit-frida-index.png](course/_media/edit-frida-index.png)
- [course/_media/frida-arch.excalidraw](course/_media/frida-arch.excalidraw)
- [course/_media/frida-arch.png](course/_media/frida-arch.png)
- [course/_media/frida-jmp-patch.excalidraw](course/_media/frida-jmp-patch.excalidraw)
- [course/_media/frida-new.png](course/_media/frida-new.png)

</details>



## Purpose and Scope
This page details the internal architecture and operational semantics of Frida as applied within the workshop environment. It covers the core structural layers (`frida-core`, language bindings, Gum runtime bridges, and `frida-tools`), the three primary operating modes (Injected, Embedded, Preload), the lifecycle difference between spawning and attaching, the function of `%resume`, and the underlying DBUS session channel used for host-to-agent communication.

Sources: `course/2-chapter-2/frida.md:29-48`

---

## 1. Frida Component Architecture

Frida is structured as a multi-tier dynamic instrumentation framework. At its foundation lies a core engine written in C, which injects and hosts language runtimes inside target processes.

```mermaid
graph TD
    subgraph Host["Host Environment"]
      FT["frida-tools CLI (frida, frida-ps, frida-trace)"] --> PB["Python Bindings (frida module)"]
    end

    subgraph Communication["Inter-Process Communication"]
      PB --> DBUS["DBUS Session Channel"]
    end

    subgraph Target["Target Process Space"]
      DBUS --> FC["frida-core (C Runtime)"]
      FC --> GUM["Gum (Runtime & Interception Engine)"]
      FC --> V8["V8 / Duktape JS Engine"]
      V8 --> FA["frida-agent (JavaScript Instrumentation Script)"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 1: Frida Component Architecture mapping host tooling down to the in-process JS runtime via DBUS and frida-core.*

The component breakdown consists of the following layers:
- **`frida-core`**: The primary C-based core responsible for process injection, memory management, and hosting the JavaScript engine inside the target process [course/2-chapter-2/frida.md:33-33]().
- **Language Bindings**: APIs enabling programmatic interaction with `frida-core` via Python, C, Node.js, Swift, and .NET. The workshop primarily utilizes the Python bindings [course/2-chapter-2/frida.md:35-35]().
- **Gum Bridges**: Metadata-rich runtime bridges (`gum`) that abstract native structures and high-level runtimes (such as Objective-C and Java on mobile devices) without requiring deep native architecture knowledge [course/2-chapter-2/frida.md:37-37]().
- **`frida-tools`**: A collection of command-line utilities built on top of the Python bindings, providing the interactive REPL (`frida`), `frida-ps`, `frida-trace`, and `frida-discover` [course/2-chapter-2/frida.md:39-40]().

Sources: `course/2-chapter-2/frida.md:29-40`

---

## 2. Operating Modes

Frida operates in three distinct packaging and deployment modes depending on how the instrumentation agent is loaded into the target software:

| Operating Mode | Implementation Characteristics | Workshop Usage |
| -------------- | ------------------------------ | -------------- |
| **Injected** | A host process or CLI tool (`frida`) dynamically injects `frida-core` and the V8/Duktape engine into a running or newly spawned target process via OS debugging primitives (`SYS_PTRACE`). | Primary mode used throughout the workshop [course/2-chapter-2/frida.md:45-45]() |
| **Embedded** | `frida-gadget` (a shared library) is compiled directly into or linked with the target application project, initializing an embedded agent upon load. | Used for modified binaries and containerized standalone exercises [course/2-chapter-2/frida.md:46-46]() |
| **Preload** | An extension of embedded mode where pre-written JavaScript instrumentation is bundled alongside the gadget for autonomous, zero-interaction execution. | Advanced deployments [course/2-chapter-2/frida.md:47-48]() |

Sources: `course/2-chapter-2/frida.md:41-48`

---

## 3. Data Flow and DBUS Session Channel

Communication between the host controller (such as the `frida` REPL or a Python script) and the target application is mediated by a local IPC mechanism utilizing a DBUS session channel.

```mermaid
sequenceDiagram
    participant Host as "Host CLI / Python"
    participant DBUS as "DBUS Session Channel"
    participant Core as "frida-core / frida-agent"
    participant Target as "Target Process (e.g., ./pew)"

    Host->>DBUS: "Attach or Spawn Request (e.g., frida ./pew)"
    DBUS->>Core: "Inject frida-agent into target memory space"
    Note over Core,Target: "Process is paused (if spawned) or running (if attached)"
    Host->>DBUS: "Send JS Snippet / Command (%resume)"
    DBUS->>Core: "Evaluate via V8 / Duktape Runtime"
    Core->>Target: "Intercept Native Calls / Modify Memory"
    Core-->>DBUS: "Send console.log / send() data"
    DBUS-->>Host: "Display output in REPL terminal"
```
*Figure 2: Data flow between host tooling and `frida-agent` over the DBUS session channel.*

Sources: `course/2-chapter-2/frida.md:55-57`, `course/_media/frida-arch.excalidraw`

---

## 4. Lifecycle Management: Spawn vs. Attach & `%resume`

When instrumenting binaries, Frida provides two primary entry mechanisms: **Spawn** and **Attach**.

### Spawning a Target (`frida spawn`)
When executing `frida ./pew`, Frida creates the target process in a suspended state, injects `frida-core` and the JavaScript runtime, and opens an interactive REPL session before main execution begins [course/2-chapter-2/frida.md:74-93]().

```text
~/code$ frida ./pew
     ____
    / _  |   Frida 12.8.20 - A world-class dynamic instrumentation toolkit
   | (_| |
    > _  |   Commands:
   /_/ |_|       help      -> Displays the help system
   . . . .       object?   -> Display information about 'object'
   . . . .       exit/quit -> Exit
   . . . .
   . . . .   More info at https://www.frida.re/docs/home/
Spawned `./pew`. Use %resume to let the main thread start executing!
[Local::pew]->
```

Because the initial thread is suspended, the instrumentation agent can be fully loaded and hooks can be placed at the very entry point of execution without racing against program initialization. To release the process execution lock, the `%resume` command is entered into the REPL [course/2-chapter-2/frida.md:89-93]().

### Attaching to a Running Target (`frida attach`)
When targeting an already executing process (e.g., `frida pew` against a sleeping program), Frida injects the agent into the live process space asynchronously without pausing execution [course/2-chapter-2/frida.md:99-132](). Hooks take effect immediately upon script compilation within the agent.

Sources: `course/2-chapter-2/frida.md:72-132`

---

## 5. The Frida REPL (`frida-tools`)

The interactive Read-Evaluate-Print Loop provided by `frida-tools` allows rapid prototyping of JavaScript instrumentation snippets [course/2-chapter-2/frida.md:39-40]().

- **Code Evaluation**: Any valid JavaScript executed in the REPL (e.g., `console.log("poo");`) is transmitted across the DBUS session channel to the `frida-agent` thread running inside the target process [course/2-chapter-2/frida.md:95-95]().
- **Detaching vs. Killing**: Quitting the REPL via `ctrl + d` cleanly unbinds Frida and detaches the instrumentation agent from the target process [course/2-chapter-2/frida.md:96-97](). The target process remains running independently unless explicitly terminated (e.g., via `kill -9 $(pidof pew)`) [course/2-chapter-2/frida.md:96-97]().

Sources: `course/2-chapter-2/frida.md:39-40, 95-97`

---

# Page: JavaScript API Primitives

# JavaScript API Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/2-chapter-2/javascript.md](course/2-chapter-2/javascript.md)

</details>



## Purpose and Scope
This page details the core JavaScript API primitives provided by Frida's in-process instrumentation engine. It covers the architectural differences between the V8 and Duktape JavaScript runtimes, core global and module-level namespaces (`Process`, `Module`, `Memory`, `NativeFunction`, `NativePointer`), utility functions (`ptr`, `hexdump`, `send`, `recv`), and how these primitives are accessed interactively via the Frida REPL.

Sources: `[course/2-chapter-2/javascript.md:1-35]()`

---

## V8 vs. Duktape Runtimes

Frida injects an embedded JavaScript runtime directly into the target process's memory space. Depending on target platform resource constraints and configuration, Frida can utilize one of two JavaScript engines:

1. **Chrome's V8 Engine**: A heavy, high-performance engine supporting modern ECMAScript (ES6+) syntax, asynchronous operations, and advanced debugging features. Ideal for modern environments where memory and CPU overhead are acceptable.
2. **Duktape Engine**: A lightweight, embeddable ES5-compliant JavaScript engine designed for resource-constrained environments (e.g., small embedded systems or restricted mobile processes). Duktape does not support modern ES6 features (such as `const`/`let`, arrow functions, or classes), which must be considered when authoring cross-compatible scripts.

```mermaid
graph TD
    FridaCore["frida-core"] --> EngineChoice{"Runtime Selection"}
    EngineChoice -->|Resource Rich| V8["V8 Engine (ES6+ Support)"]
    EngineChoice -->|Resource Constrained| Duktape["Duktape Engine (ES5 Compliant)"]
    
    V8 --> JSAPI["Frida JavaScript API"]
    Duktape --> JSAPI

    sub: "Runtime Architecture"
    style EngineChoice fill:none
    style V8 fill:none
    style Duktape fill:none
    style JSAPI fill:none
```

Sources: `[course/2-chapter-2/javascript.md:1-4]()`

---

## Core Modules and Globals

The Frida JavaScript API is organized into upper-case capitalized modules and lower-case global utility functions. These namespaces abstract away low-level memory operations, symbol resolution, and inter-process messaging.

| Category | Symbol / Module | Role / Description |
| :--- | :--- | :--- |
| **Module** | `Process` | Provides process-level metadata and control (e.g., `Process.id`, `Process.getModuleByName()`) `[course/2-chapter-2/javascript.md:11-31]()`. |
| **Module** | `Module` | Resolves loaded libraries, exported symbols, and base addresses. |
| **Module** | `Memory` | Handles raw memory reads, writes, allocations, and string operations. |
| **Class** | `NativePointer` | Represents a raw memory address, supporting pointer arithmetic. |
| **Class** | `NativeFunction` | Wraps a native memory address into a callable JavaScript function with specified calling conventions. |
| **Global** | `ptr()` | Shorthand constructor for `NativePointer` instances. |
| **Global** | `hexdump()` | Dumps a formatted memory region for debugging. |
| **Global** | `send()` | Transmits JSON-serializable messages from the injected agent to the host controller. |
| **Global** | `recv()` | Registers callbacks to receive asynchronous messages from the host controller. |

Sources: `[course/2-chapter-2/javascript.md:11-12]()`

---

## Interactive REPL and API Exploration

Frida's REPL provides dynamic auto-completion (`TAB`), allowing instrumentation scripts to be prototyped directly against a running process without restarts.

```mermaid
graph TD
    REPL["Frida REPL Session"] -->|Evaluates| ProcessAPI["Process.id"]
    REPL -->|Evaluates| ModuleAPI["Process.getModuleByName()"]
    ModuleAPI -->|Returns Object| ModMeta["{base, name, path, size}"]

    sub: "REPL Interaction Flow"
    style REPL fill:none
    style ProcessAPI fill:none
    style ModuleAPI fill:none
    style ModMeta fill:none
```

For instance, querying runtime process details and loaded libraries can be executed interactively while the target binary (`pew`) continues execution:

```text
[Local::pew]-> Process.id;
31

[Local::pew]-> Process.getModuleByName("libc-2.30.so");
{
    "base": "0x7fe5d9644000",
    "name": "libc-2.30.so",
    "path": "/lib/x86_64-linux-gnu/libc-2.30.so",
    "size": 1830912
}
[Local::pew]->
```

Sources: `[course/2-chapter-2/javascript.md:13-35]()`

---

## Summary of Primitives Usage

Frida agents combine these primitives to inspect, intercept, and modify process execution:
- Use `ptr()` to wrap addresses returned by `Module.findExportByName()`.
- Use `Memory` operations or `NativePointer` offset methods to read structures.
- Use `NativeFunction` to invoke target functions directly from JavaScript.
- Use `send()` and `recv()` to bridge agent data back to Python tooling hosts.

Sources: `[course/2-chapter-2/javascript.md:1-35]()`

---

# Page: Interceptor: Attaching to sleep

# Interceptor: Attaching to sleep

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/2-chapter-2/sleep.md](course/2-chapter-2/sleep.md)
- [course/_media/frida-jmp-patch.png](course/_media/frida-jmp-patch.png)
- [software/interceptor-attach.js.1](software/interceptor-attach.js.1)
- [software/interceptor-attach.js.2](software/interceptor-attach.js.2)
- [software/interceptor-attach.js.3](software/interceptor-attach.js.3)
- [software/interceptor-attach.js.4](software/interceptor-attach.js.4)

</details>



## Purpose and Scope

This page details runtime function interception using Frida's `Interceptor` API. It covers overcoming Address Space Layout Randomization (ASLR) via symbol resolution functions (`Module.getExportByName` and `DebugSymbol.getFunctionByName`), constructing interception callbacks with `onEnter` and `onLeave`, and understanding the underlying architecture of prologue patching and trampoline generation verified through debugging utilities.

Sources: [`course/2-chapter-2/sleep.md:1-50`]()

---

## Resolving Symbols Past ASLR

Because Address Space Layout Randomization (ASLR) randomizes the base addresses of binaries and shared libraries (`libc.so.6`) upon execution, static offsets obtained via tools like `nm` or `readelf` cannot be used directly as absolute addresses `[course/2-chapter-2/sleep.md:100-103]()`. 

Frida provides runtime symbol resolution helpers that query dynamic symbol tables and export directories after libraries are mapped into memory:
- `Module.getExportByName(moduleName, exportName)`: Locates exported symbols across modules. Passing `null` as the module name searches all loaded modules (e.g., `sleep` in `libc`) [software/interceptor-attach.js.1:1-1]().
- `DebugSymbol.getFunctionByName(name)`: Resolves function names using available debugging information or symbol tables [software/interceptor-attach.js.4:1-1]().

```mermaid
graph TD
    sub5[""Symbol Resolution Flow""]
    sub5 --> A[""Runtime Execution & ASLR Setup""]
    A --> B[""Module.getExportByName(null, sleep)""]
    A --> C[""DebugSymbol.getFunctionByName(rand_range)""]
    B --> D[""NativePointer to sleep in libc""]
    C --> G[""NativePointer to rand_range in pew""]
    D --> E[""Interceptor.attach(target, callbacks)""]
    G --> E

    sub5 -.- software/interceptor-attach.js.1
    sub5 -.- software/interceptor-attach.js.4
```
Sources: [`course/2-chapter-2/sleep.md:47-100`](), [`software/interceptor-attach.js.1:1-1`](), [`software/interceptor-attach.js.4:1-1`]()

---

## Interceptor.attach Architecture

Once a target `NativePointer` is resolved, `Interceptor.attach()` patches the target function's prologue to redirect execution flow into the Gum instrumentation engine. 

The API accepts a target pointer and a callback object defining `onEnter` and `onLeave` handlers:
- `onEnter(args)`: Executed when entering the function. Receives an array of `NativePointer` arguments (`args[0]`, `args[1]`, etc.).
- `onLeave(retval)`: Executed before returning from the function. Receives a `NativePointer` representing the return value (`retval`).

```mermaid
graph LR
    sub2[""Interceptor Execution Lifecycle""]
    sub2 --> A[""Original Function Entry""]
    A --> B[""Prologue Jump / Trampoline""]
    B --> C[""onEnter(args) Callback""]
    C --> D[""Original Function Body Execution""]
    D --> E[""onLeave(retval) Callback""]
    E --> F[""Return to Caller""]

    sub2 -.- course/2-chapter-2/sleep.md
```
Sources: [`course/2-chapter-2/sleep.md:27-45`]()

---

## Trampoline and Prologue Patching Mechanics

Under the hood, Frida's Gum instrumentation engine dynamically modifies target binary instructions in memory. When `Interceptor.attach()` is invoked:
1. Frida disassembles instructions at the target function prologue.
2. It allocates a code cave (trampoline buffer) containing the stolen instructions followed by a jump back to the original function body past the patch point.
3. It overwrites the function prologue with a direct jump (`jmp`) instruction pointing to Frida's detour handler.

This mechanism can be verified using interactive debuggers like `gdb` paired with GEF by inspecting memory permissions and instruction bytes before and after injection.

```mermaid
graph TD
    sub3[""Prologue Patching & Trampoline""]
    sub3 --> A[""Target Function Prologue""]
    A --> B[""Overwrite with jmp FridaDetour""]
    B --> C[""FridaDetour Handler""]
    C --> D[""Execute onEnter Hooks""]
    D --> E[""Execute Stolen Instructions in Trampoline""]
    E --> F[""Jump back to Original Function + Offset""]
    F --> G[""Execute onLeave Hooks & Return""]

    sub3 -.- course/_media/frida-jmp-patch.png
```
Sources: [`course/_media/frida-jmp-patch.png:1-10`]()

---

## Interceptor Examples

The following scripts demonstrate various use cases of `Interceptor.attach` across workshop examples.

### Basic Interceptor Hook
Attaching to `sleep` and logging entry and exit events:
```javascript
var sleep = Module.getExportByName(null, "sleep");

Interceptor.attach(sleep, {
    onEnter: function(args) {
        console.log("[*] Sleep from Frida!");
    },
    onLeave: function(retval) {
        console.log("[*] Done sleeping from Frida!");
    }
});
```
Sources: [`software/interceptor-attach.js.1:1-10`]()

### Inspecting Arguments
Reading function arguments during `onEnter`:
```javascript
var sleep = Module.getExportByName(null, "sleep");

Interceptor.attach(sleep, {
    onEnter: function(args) {
        console.log("[*] Argument for sleep() => " + parseInt(args[0]));
        console.log("[*] Sleep from Frida!");
    },
    onLeave: function(retval) {
        console.log("[*] Done sleeping from Frida!");
    }
});
```
Sources: [`software/interceptor-attach.js.2:1-11`]()

### Modifying Arguments and Memory Allocation
Allocating a new string in memory using `Memory.allocUtf8String` and replacing function arguments:
```javascript
var printf = Module.getExportByName(null, "printf");

var buf = Memory.allocUtf8String("Frida sleep! :D\n");

Interceptor.attach(printf, {
    onEnter: function(args) {
        args[0] = buf;  // update the argument to printf
    }
});
```
Sources: [`software/interceptor-attach.js.3:1-11`]()

### Intercepting Internal Binary Functions
Using `DebugSymbol.getFunctionByName` to hook internal non-exported functions such as `rand_range`:
```javascript
var rand_range = DebugSymbol.getFunctionByName("rand_range");

Interceptor.attach(rand_range, {
    onLeave: function(retval) {
        console.log(retval);
    }
});
```
Sources: [`software/interceptor-attach.js.4:1-9`]()

---

# Page: Arguments, Return Values & Repurposing

# Arguments, Return Values & Repurposing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [course/2-chapter-2/arguments.md](course/2-chapter-2/arguments.md)
- [course/2-chapter-2/repurposing.md](course/2-chapter-2/repurposing.md)
- [course/2-chapter-2/return.md](course/2-chapter-2/return.md)
- [course/_media/printf-args.png](course/_media/printf-args.png)
- [course/_media/real-puts.png](course/_media/real-puts.png)
- [software/crypt.js.1](software/crypt.js.1)
- [software/crypt.js.2](software/crypt.js.2)
- [software/crypt.js.3](software/crypt.js.3)
- [software/crypt.js.4](software/crypt.js.4)

</details>



This page covers advanced instrumentation techniques using Frida's `Interceptor` and `NativeFunction` APIs. Topics include reading and mutating function arguments, allocating process memory for string injection, handling return values via `retval.replace()`, maintaining state across callbacks using the `this` execution context, inspecting CPU registers, and calling unexported native functions directly from JavaScript to automate tasks like brute-forcing.

---

## 1. Inspecting and Overriding Function Arguments

When attaching to a function via `Interceptor.attach()`, the `onEnter` callback receives an `args` parameter [course/2-chapter-2/arguments.md:7-9](). The `args` variable represents an array of `NativePointer` objects corresponding to the arguments passed to the target function according to the calling convention [course/2-chapter-2/arguments.md:9-13]().

### Argument Array Mechanics
- `args[0]` accesses the first argument, `args[1]` the second, and so on [course/2-chapter-2/arguments.md:9-10]().
- The `args` array does not expose a valid `.length` property because the underlying Gum interceptor runtime does not track argument counts for arbitrary native functions [course/2-chapter-2/arguments.md:10-11]().
- Values returned by index lookups are `NativePointer` instances, meaning methods like `.readCString()`, `.toInt32()`, or pointer arithmetic (`.add()`) can be called directly [course/2-chapter-2/arguments.md:12-13]().

```javascript
var sleep = Module.getExportByName(null, "sleep");

Interceptor.attach(sleep, {
    onEnter: function(args) {
        console.log("[*] Argument for sleep() => " + parseInt(args[0]));
        // Overriding the first argument to 1 second
        args[0] = ptr("0x1");
    },
    onLeave: function(retval) {
        console.log("[*] Done sleeping from Frida!");
    }
});
```

Sources: [course/2-chapter-2/arguments.md:1-53]()

---

## 2. Managing Memory and String Arguments

To modify string pointers passed to functions like `printf()`, a new memory region must be allocated inside the target process space using `Memory.allocUtf8String()` [course/2-chapter-2/arguments.md:54-62]().

```mermaid
graph TD
    subgraph "Process Memory Space"
        A["Original String Buffer"] -->|Replaced By| B["Memory.allocUtf8String()"]
    end
    subgraph "Frida Script Context"
        C["printf Hook"] -->|args[0] = buf| B
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Injecting custom strings into target functions via `Memory.allocUtf8String`.*

Sources: [course/2-chapter-2/arguments.md:54-70]()

---

## 3. Return Values and Inter-Callback Data Binding

The optional `onLeave` callback receives a `retval` parameter representing the return value of the hooked function after execution [course/2-chapter-2/return.md:80-82](). 

### Modifying Return Values
Return values can be inspected or overridden using `retval.replace()` [course/2-chapter-2/return.md:103-114]().

```javascript
var rand_range = DebugSymbol.getFunctionByName("rand_range");

Interceptor.attach(rand_range, {
    onLeave: function(retval) {
        console.log("Original retval: " + retval);
        retval.replace(ptr("0x1"));
    }
});
```

### Context Persistence (`this`)
To pass data collected in `onEnter` to `onLeave`, properties can be attached to the `this` execution context object [course/2-chapter-2/return.md:118-122]().

```mermaid
graph TD
    subgraph "Interceptor.attach Lifecycle"
        E["onEnter(args)"] -->|"this.arg1 = args[0]"| F["Target Function Execution"]
        F --> G["onLeave(retval)"]
        G -->|"retval.replace(ptr(this.arg1))"| H["Modified Return Value"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Data flow between `onEnter` and `onLeave` using the `this` context binding.*

Sources: [course/2-chapter-2/return.md:78-136]()

---

## 4. CPU Register Access and Context Inspection

The `this.context` object provides access to CPU registers, return addresses, and thread metadata during interception [course/2-chapter-2/arguments.md:72-74](). Registers can be read or modified by assigning new `NativePointer` values [course/2-chapter-2/arguments.md:72-74]().

```javascript
var printf = Module.getExportByName(null, "printf");

Interceptor.attach(printf, {
    onEnter: function(args) {
        console.log('Context : ' + JSON.stringify(this.context, null, 4));
        console.log('Return  : ' + this.returnAddress);
        console.log('ThreadId: ' + this.threadId);
        // Example register modification:
        // this.context.eax = ptr("0x0");
    }
});
```

Sources: [course/2-chapter-2/arguments.md:72-88]()

---

## 5. Code Repurposing with `NativeFunction`

Rather than intercepting control flow reactively, unexported functions discovered via `DebugSymbol.getFunctionByName()` can be invoked directly from JavaScript using `NativeFunction` [course/2-chapter-2/repurposing.md:53-63](), [software/crypt.js.3:1-8]().

### Brute-Forcing PINs with `NativeFunction`
By wrapping `test_pin` in a `NativeFunction`, a script can iteratively invoke the function inside the target process without manual user input [software/crypt.js.4:1-14]().

```javascript
var testPinPtr = DebugSymbol.getFunctionByName("test_pin");
var testPin = new NativeFunction(testPinPtr, "int", ["pointer"]);

for (var i = 0; i < 9999; i++) {
    var pinStr = i.toString().padStart(4, '0');
    var pin = Memory.allocUtf8String(pinStr);
    var r = testPin(pin);

    if (r == 1) {
        console.log("Pin found: " + pinStr);
        break;
    }
}
```

Sources: [course/2-chapter-2/repurposing.md:1-150](), [software/crypt.js.4:1-14]()

---

# Page: Chapter 3 — Tooling, RPC & Operating Modes

# Chapter 3 — Tooling, RPC & Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/operating-modes.md](course/3-chapter-3/operating-modes.md)
- [course/3-chapter-3/tools.md](course/3-chapter-3/tools.md)

</details>



## 1. Purpose and Scope

This chapter transitions from basic interactive JavaScript snippets and command-line REPL usage to building robust, production-grade instrumentation tooling. While interactive Frida sessions are ideal for discovery and prototyping, real-world reversing and engineering tasks require automation, bidirectional communication channels, typed agent development, and alternative deployment topologies. 

This page serves as a high-level overview of Python-driven hosts, remote procedure calls (RPC), TypeScript integration, CLI utilities, and operating modes such as `frida-server` and `frida-gadget`. For deep technical details, implementations, and comprehensive examples, refer to the child pages linked below.

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51](), `course/3-chapter-3/operating-modes.md:1-153` [course/3-chapter-3/operating-modes.md:1-153]()

---

## 2. Python Tooling & Messaging Channels (#5.1)

Writing standalone automation scripts relies on embedding Frida inside a host language runtime, most commonly Python. Using the `frida` Python module, operators can programmatically attach to running processes or spawn new binaries, inject JavaScript payloads, and establish asynchronous messaging channels via `send()` and `recv()` [course/3-chapter-3/tools.md:18-29]().

For details, see [Python Tooling & Messaging Channels](#5.1).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 3. RPC Exports (#5.2)

When Python scripts need to synchronously invoke functions inside the instrumented target process or retrieve computed data, messaging primitives can become cumbersome. Frida simplifies this by enabling Remote Procedure Calls (RPC) through `rpc.exports` defined within the JavaScript agent, which are automatically exposed as callable methods on the Python script side (`script.exports`) [course/3-chapter-3/tools.md:1-51]().

For details, see [RPC Exports](#5.2).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 4. TypeScript Agents (#5.3)

As instrumentation scripts grow in complexity, maintaining raw JavaScript strings inside Python files or single-file scripts becomes difficult. Modern Frida tool development incorporates TypeScript alongside bundlers like `frida-agent-example` and `npm`, providing strict typing, autocompletion, and modular project structures [course/3-chapter-3/tools.md:1-51]().

For details, see [TypeScript Agents](#5.3).

Sources: `course/3-chapter-3/tools.md:1-52` [course/3-chapter-3/tools.md:1-51]()

---

## 5. frida-tools CLI & Gadget Operating Modes (#5.4)

Frida is not limited to local process injection. By deploying `frida-server` on a remote system or container, or embedding `frida-gadget.so` directly into a target binary via `LD_PRELOAD` or binary patching (`patchelf`), operators can instrument applications across diverse environments and architectures [course/3-chapter-3/operating-modes.md:1-153]().

```mermaid
graph TD
    A["frida-server"] -->|Listens on TCP 27042| B["frida-ps -R"]
    C["frida-gadget.so"] -->|LD_PRELOAD or patched| D["Gadget Process"]
    B --> E["frida REPL client"]
    D --> E
```
*Figure 5.1: Operating modes connecting remote servers and gadgets to Frida client tools [course/3-chapter-3/operating-modes.md:7-153]().*

For details, see [frida-tools CLI & Gadget Operating Modes](#5.4).

Sources: `course/3-chapter-3/operating-modes.md:1-153` [course/3-chapter-3/operating-modes.md:1-153]()

---

# Page: Python Tooling & Messaging Channels

# Python Tooling & Messaging Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/lifecycle.md](course/3-chapter-3/lifecycle.md)
- [course/3-chapter-3/tools.md](course/3-chapter-3/tools.md)
- [course/_media/script-load-time.excalidraw](course/_media/script-load-time.excalidraw)
- [software/index.js.1](software/index.js.1)
- [software/index.js.3](software/index.js.3)
- [software/tool.py.1](software/tool.py.1)
- [software/tool.py.4](software/tool.py.4)
- [software/tool.py.8](software/tool.py.8)

</details>



This page covers the architecture of Python-based Frida tooling, focusing on process attachment, script lifecycle management, initialization timeouts, and bidirectional messaging channels (`send`/`recv`) implemented via Python bindings and JavaScript agents.

---

## Python Host Architecture & Script Lifecycle

Building robust instrumentation tools often requires moving beyond the Frida CLI (`frida` or `frida-trace`) into programmatic control using the Python bindings (`frida-python`). The host script establishes a connection to a target process via `frida.attach()`, compiles or reads a JavaScript agent, injects it using `session.create_script()`, and evaluates it via `script.load()` [course/3-chapter-3/tools.md:18-25](), [software/tool.py.4:4-13]().

During `script.load()`, Frida allocates approximately 30 seconds for the initial script evaluation phase [course/3-chapter-3/lifecycle.md:7](). If the script evaluation exceeds this threshold (e.g., executing heavy synchronous loops or blocking operations), Frida raises a timeout exception [course/3-chapter-3/lifecycle.md:7](). Furthermore, because `script.load()` injects and runs the script asynchronously relative to the host lifecycle, the Python program must implement a blocking mechanism (such as `sys.stdin.read()`) [course/3-chapter-3/lifecycle.md:13-39](). Without it, the Python script terminates immediately after loading, causing Frida to tear down the session and undo all asynchronous hooks like `Interceptor.attach()` [course/3-chapter-3/lifecycle.md:13-27]().

### Diagram: Python Host Lifecycle & Execution Flow

```mermaid
graph TD
    subgraph "Python Host Process"
    A["frida.attach()"] --> B["session.create_script()"]
    B --> C["script.load()"]
    C --> D["script.on('message', incoming)"]
    D --> E["sys.stdin.read()"]
    end

    subgraph "Target Process"
    C --> F["Agent Evaluation (~30s limit)"]
    F --> G["Interceptor.attach()"]
    F --> H["NativeFunction Invocation"]
    end
```

Sources: `course/3-chapter-3/tools.md:18-29`, `course/3-chapter-3/lifecycle.md:7-39`, `software/tool.py.4:10-13`

---

## Messaging Channels (`send` and `recv`)

Communication between the injected JavaScript agent and the Python host occurs asynchronously through JSON-serializable messaging channels. 

1. **Agent-to-Python (`send`)**: Within the agent, the global `send()` function transmits data or notifications back to the host [software/index.js.3:4]().
2. **Python Event Handler (`script.on`)**: The Python host registers a callback function using `script.on("message", incoming)` to intercept incoming messages emitted by the agent [software/tool.py.4:12]().
3. **Python-to-Agent (`recv`)**: The agent can block execution or register a callback using `recv()` to wait for payloads sent from the host side [software/index.js.3:6]().

### Diagram: Bidirectional Messaging Architecture

```mermaid
sequenceDiagram
    participant Python as "tool.py.4 (incoming)"
    participant Core as "frida-core Session"
    participant Agent as "index.js.3 (Agent)"

    Agent->>Core: send("Starting brute forcer")
    Core->>Python: incoming(message, data)
    Note over Python,Agent: Python processes message payload
    Python->>Core: script.post({"type": "command", "payload": ...})
    Core->>Agent: recv(function(m) { ... })
    Agent->>Core: send("Done brute forcing")
    Core->>Python: incoming(message, data)
```

Sources: `software/index.js.3:4-18`, `software/tool.py.4:7-13`

---

## Tooling Implementation Iterations

The codebase demonstrates an evolutionary path from simple inline scripts to structured tooling with external agents and RPC exports:

* **Basic Inline Script (`software/tool.py.1`)**: Attaches to the `crypt` process and executes a minimal one-line JavaScript snippet printing `Frida.version` [software/tool.py.1:4-8]().
* **Native Function Brute Forcer (`software/index.js.1`)**: Resolves `test_pin` using `DebugSymbol.getFunctionByName()`, wraps it with `NativeFunction`, and iterates through possible PIN combinations [software/index.js.1:1-13]().
* **Messaging Integration (`software/index.js.3` & `software/tool.py.4`)**: Introduces `send()` within the brute-force loop to notify the Python host of progress, while Python handles messages asynchronously via `incoming()` [software/index.js.3:4-18](), [software/tool.py.4:7-13]().
* **RPC and Server Wrappers (`software/tool.py.8`)**: Externalizes the agent source, loads it into the target session, and accesses exported RPC functions via `script.exports` to run long-lived services like HTTP servers [software/tool.py.8:4-16]().

Sources: `software/tool.py.1:1-10`, `software/index.js.1:1-13`, `software/index.js.3:1-20`, `software/tool.py.4:1-14`, `software/tool.py.8:1-17`

---

# Page: RPC Exports

# RPC Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/rpc.md](course/3-chapter-3/rpc.md)
- [software/index.js.5](software/index.js.5)
- [software/index.js.6](software/index.js.6)
- [software/tool.py.6](software/tool.py.6)
- [software/tool.py.9](software/tool.py.9)

</details>



## Purpose and Scope
This section details the Remote Procedure Call (RPC) interface in Frida, bridging JavaScript agents running inside target processes with external host controllers (such as Python scripts). By leveraging `rpc.exports` on the agent side and `script.exports` (accessed via `script.exports` or `api`) on the host side, developers can bypass the asynchronous complexities and timeout limitations of traditional `send()` and `recv()` messaging channels [course/3-chapter-3/rpc.md:1-3](). We examine concrete implementations using sample files like `software/index.js.6` and `software/tool.py.9` to perform high-performance PIN brute-forcing via `api.check_value`.

Sources: [course/3-chapter-3/rpc.md:1-3](), [software/index.js.6:1-29](), [software/tool.py.9:1-19]()

---

## 1. The RPC Architecture: `rpc.exports` vs Messaging

Traditional Frida inter-process communication relies on asynchronous message passing (`send()` and `recv()`), which can introduce race conditions, payload parsing overhead, and script load timeouts [course/3-chapter-3/rpc.md:1-3](). The RPC mechanism abstracts these primitives into direct function calls.

| Component | Target Environment | Role / Description |
| :--- | :--- | :--- |
| `rpc.exports` | JavaScript Agent (`index.js`) | Object container whose properties are exposed as callable methods to external host bindings [course/3-chapter-3/rpc.md:7-13]() |
| `script.exports` | Python Host (`tool.py`) | Proxy object returned by `script.exports` (aliased as `api`) allowing direct synchronous invocation of agent functions [software/tool.py.9:11-14](), [course/3-chapter-3/rpc.md:7-11]() |

Sources: [course/3-chapter-3/rpc.md:1-29](), [software/tool.py.9:11-14]()

---

## 2. Agent-Side Export Implementation

In the Frida JavaScript agent, exports are established by assigning an object to the global `rpc.exports` property [course/3-chapter-3/rpc.md:16-21](). Advanced implementations can integrate `DebugSymbol`, `Memory`, `CModule`, and `NativeFunction` bindings directly inside these exported functions [software/index.js.6:1-28]().

```javascript
const testPinPtr = DebugSymbol.getFunctionByName("test_pin");
const p = Memory.alloc(Process.pointerSize);
p.writePointer(testPinPtr);

const cm = new CModule(`
#include <stdio.h>
#include <glib.h>

extern volatile gpointer p;

void init() {
    printf("CModule up\\n");
}

int check(char * pin) {
    int (*f)(char *);
    f = p;
    return f(pin);
}
`, { p });
const check = new NativeFunction(cm.check, 'int', ['pointer']);

rpc.exports = {
    checkValue: function(pin) {
        const v = Memory.allocUtf8String(pin);
        return check(v);
    }
}
```

Sources: [software/index.js.6:1-28](), [software/index.js.5:1-9]()

---

## 3. Python Host Implementation & Execution

On the host side, the Python controller loads the agent script, accesses `script.exports`, and invokes the exposed agent functions as if they were local Python methods [software/tool.py.9:8-14](), [course/3-chapter-3/rpc.md:23-27]().

```python
import frida
import sys

with open("index.js", "r") as f:
    agent = f.read()

session = frida.attach("crypt")
script = session.create_script(agent, runtime='v8')
script.load()

api = script.exports

for x in range(0, 9999):
    res = api.check_value(str(x))
    if res == 0:
        continue

    print(f"Pin: {x}")
    break
```

Sources: [software/tool.py.9:1-19](), [course/3-chapter-3/rpc.md:57-75]()

---

## 4. Case Study: PIN Brute-Forcing via `api.check_value`

The integration between Python and the Frida agent creates a clean execution boundary. The diagram below maps natural language components to code entities within `software/tool.py.9` and `software/index.js.6`.

### Diagram: RPC Brute-Force Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PythonHost["Python Controller"] -->|Invokes Method| AgentExport["Frida Agent Export"]
        AgentExport -->|Calls Wrapper| NativeTarget["Target Function test_pin"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ToolPy["software/tool.py.9: script.exports"] -->|api.check_value(str(x))| IndexJs["software/index.js.6: rpc.exports.checkValue"]
        IndexJs -->|check(v)| CMod["CModule cm.check"]
        CMod -->|Function Pointer| TestPin["DebugSymbol test_pin"]
    end

    PythonHost -.-> ToolPy
    AgentExport -.-> IndexJs
    NativeTarget -.-> TestPin
```
Sources: [software/tool.py.9:1-19](), [software/index.js.6:1-28](), [course/3-chapter-3/rpc.md:79-124]()

### Data Flow Sequence

```mermaid
sequenceDiagram
    participant Python as tool.py.9 (script.exports)
    participant Agent as index.js.6 (rpc.exports)
    participant Target as crypt (test_pin)

    Python->>Agent: api.check_value("1234")
    Note over Agent: Memory.allocUtf8String("1234")
    Agent->>Target: check(v) via NativeFunction
    Target-->>Agent: return status (0 or 1)
    Agent-->>Python: return integer result
    Note over Python: Evaluate res == 0 / break on success
```
Sources: [software/tool.py.9:11-19](), [software/index.js.6:23-28]()

---

# Page: TypeScript Agents

# TypeScript Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/typescript.md](course/3-chapter-3/typescript.md)
- [course/_media/script-load-time.png](course/_media/script-load-time.png)
- [course/_media/vscode-autocompelte.png](course/_media/vscode-autocompelte.png)
- [course/_media/vscode-index.jpg](course/_media/vscode-index.jpg)
- [course/_media/vscode-project.jpg](course/_media/vscode-project.jpg)
- [software/index.ts.1](software/index.ts.1)
- [software/index.ts.2](software/index.ts.2)

</details>



This page details the integration of TypeScript with Frida agents using the `frida-agent-example` repository structure. It covers environment configuration, VSCode autocomplete workflows, type definitions from `frida-gum`, compilation via `frida-compile`, and leveraging the Node.js ecosystem for advanced instrumentation tasks like embedding an HTTP server.

Sources: `course/3-chapter-3/typescript.md:1-6`

---

## Environment Setup & Transpilation Workflow

Writing Frida agents in TypeScript eliminates runtime type errors by leveraging official type definitions (`@types/frida-gum`). The development lifecycle requires setting up an external workspace (typically outside the container for optimal VSCode performance), running package installations, and transpiling source files into a target bundle (`_agent.js`).

```mermaid
graph TD
    A["TypeScriptSource (agent/index.ts)"] -->|"npm run build / frida-compile"| B["JavaScriptBundle (_agent.js)"]
    B -->|"Injected via Python/CLI"| C["TargetProcess"]
    D["npm run watch"] -->|"File Change Detected"| A
```

Sources: `course/3-chapter-3/typescript.md:7-31`, `course/3-chapter-3/typescript.md:72-84`

### Workflow Steps
1. Clone the skeleton repository: `git clone https://github.com/oleavr/frida-agent-example.git` [course/3-chapter-3/typescript.md:22]
2. Install dependencies: `npm install` inside the project directory [course/3-chapter-3/typescript.md:30]
3. Open the workspace in VSCode via **File -> Add folder to workspace** [course/3-chapter-3/typescript.md:36]
4. Compile sources using `npm run build`, which executes `frida-compile agent/index.ts -o _agent.js` [course/3-chapter-3/typescript.md:72-80]
5. Alternatively, run `npm run watch` for automatic incremental compilation on file modifications [course/3-chapter-3/typescript.md:74]

Sources: `course/3-chapter-3/typescript.md:24-37`, `course/3-chapter-3/typescript.md:72-86`

---

## Typed Frida APIs and Code Entity Mapping

When developing inside `agent/index.ts`, IDE autocomplete provides immediate visibility into core Frida modules such as `DebugSymbol`, `NativeFunction`, `Memory`, and `rpc`. 

```mermaid
graph TD
    subgraph "Code Entity Space"
        DS["DebugSymbol.getFunctionByName('test_pin')"] -->|"Returns NativePointer"| NF["NativeFunction(testPinPtr, 'int', ['pointer'])"]
        NF -->|"Invoked by"| RE["rpc.exports.testPin(p: string)"]
        RE -->|"Allocates Memory"| MA["Memory.allocUtf8String(p)"]
    end
```

Sources: `software/index.ts.1:1-13`, `course/3-chapter-3/typescript.md:40-65`

### Sample Implementation (`index.ts.1`)
The initial TypeScript agent structure resolves native symbols, defines typed native function signatures, and exposes methods via `rpc.exports`:

- `DebugSymbol.getFunctionByName()` [software/index.ts.1:5] — Resolves address of `test_pin` across ASLR.
- `NativeFunction` [software/index.ts.1:6] — Binds the pointer with signature definitions (`int`, `["pointer"]`).
- `rpc.exports` [software/index.ts.1:8-13] — Exposes callable methods to the Python host wrapper.

Sources: `software/index.ts.1:1-13`, `course/3-chapter-3/typescript.md:40-66`

---

## Node.js Ecosystem Integration (`httpServer`)

A major advantage of the TypeScript/Node workflow is the ability to bundle external NPM modules into the agent. For example, an HTTP server can be embedded directly into the target process memory space using Node's built-in `http` module.

```mermaid
graph TD
    subgraph "Node.js Ecosystem"
        HTTP["http.createServer()"] -->|"Receives Request"| REQ["req.url parsing"]
        REQ -->|"Calls"| EXP["this.testPin(pin)"]
        EXP -->|"Writes Response"| RES["res.writeHead / res.write"]
    end
```

Sources: `software/index.ts.2:1-30`, `course/3-chapter-3/typescript.md:11`

### Advanced Sample Implementation (`index.ts.2`)
The agent below binds an HTTP listener on port `1337` inside the instrumented application, routing web requests directly to internal native functions:

- `import * as http from "http"` [software/index.ts.2:2] — Integrates the Node HTTP module into the compiled Frida agent.
- `http.createServer()` [software/index.ts.2:13] — Intercepts incoming HTTP requests, extracts parameters from `req.url`, and evaluates them using `this.testPin()` [software/index.ts.2:14-15].
- `.listen(1337)` [software/index.ts.2:28] — Binds the server to an internal port inside the target application's network namespace.

Sources: `software/index.ts.2:1-30`, `course/3-chapter-3/typescript.md:11`

---

# Page: frida-tools CLI & Gadget Operating Modes

# frida-tools CLI & Gadget Operating Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/3-chapter-3/channels.md](course/3-chapter-3/channels.md)
- [course/3-chapter-3/frida-tools.md](course/3-chapter-3/frida-tools.md)
- [course/3-chapter-3/operating-modes.md](course/3-chapter-3/operating-modes.md)
- [software/embedded-agent.js](software/embedded-agent.js)
- [software/frida-gadget.config.1](software/frida-gadget.config.1)
- [software/frida-gadget.config.2](software/frida-gadget.config.2)

</details>



## Purpose and Scope
This page covers the command-line utilities bundled with `frida-tools`, contrasting local process injection with remote server architectures (`frida-server`) and embedded shared library instrumentation (`frida-gadget`). It details `LD_PRELOAD` gadget execution, process name translation (`Gadget`), and configuration file structures (`frida-gadget.config`) operating in either network listen mode or automated script execution mode alongside `embedded-agent.js`.

---

## 1. Frida-Tools CLI Utilities

Installing the `frida-tools` package provides several binary tools for process management, tracing, and discovery [course/3-chapter-3/frida-tools.md:1-11]:
- `frida`: The Frida REPL interface.
- `frida-discover`: Dynamic function call discovery tool.
- `frida-kill`: Termination utility for instrumented processes.
- `frida-ls-devices`: Enumerates active local and remote devices running `frida-server`.
- `frida-ps`: Process enumeration utility.
- `frida-trace`: Dynamic function tracing utility.

`frida-trace` automates the generation of `Interceptor.attach()` hooks for target functions [course/3-chapter-3/frida-tools.md:16-19]. When targeting C binaries, it queries OS man pages to auto-populate function argument signatures into auto-generated handlers [course/3-chapter-3/frida-tools.md:20-21]. Matching functions generate script files within an `__handlers__/<library>/<function>.js` directory structure [course/3-chapter-3/frida-tools.md:44-54].

```mermaid
graph TD
    A["CLIUserCommand"] -->|Executes| B["frida-trace"]
    B -->|ResolvesSymbols| C["ManPageParser"]
    B -->|GeneratesHooks| D["Interceptor.attach"]
    D -->|WritesHandler| E["__handlers__/libc_2.30.so/atoi.js"]
    E -->|ExecutesOnEnter| F["onEnterLogArgs"]

    sub5_diagram1_sources["Sources: course/3-chapter-3/frida-tools.md:14-56"]
```
Sources: [course/3-chapter-3/frida-tools.md:1-56]()

---

## 2. Operating Modes: Injected, Server & Gadget

While local injection attaches to processes on the same system via local IPC/debugging bindings, remote and embedded scenarios require alternative deployment architectures [course/3-chapter-3/operating-modes.md:3-5]:

- **Injected Mode**: The client injects runtime agents directly into a running local process via OS debugging primitives.
- **`frida-server`**: A standalone binary that runs on a target system (such as an Android device or container), exposing a TCP management socket (default port `27042`) [course/3-chapter-3/operating-modes.md:7-10]. Clients connect remotely using flags like `-R` (remote device) [course/3-chapter-3/operating-modes.md:29-39].
- **`frida-gadget`**: A compiled shared library (`frida-gadget.so`) loaded into the target process address space, acting as an embedded server or script runner [course/3-chapter-3/operating-modes.md:87-89].

When `frida-server` runs inside a container, remote clients list processes via `frida-ps -R` and attach to specific PIDs using `frida -R -p <PID>` [course/3-chapter-3/operating-modes.md:29-61].

Sources: [course/3-chapter-3/operating-modes.md:1-86]()

---

## 3. Gadget Deployment: LD_PRELOAD & Process Renaming

The `frida-gadget.so` library can be loaded into ELF binaries without source modification using the `LD_PRELOAD` environment variable [course/3-chapter-3/operating-modes.md:93-102]:

```bash
LD_PRELOAD=./../frida-gadget.so ./crypt
```

Upon initialization, the gadget's constructor pauses execution, listens on TCP port `27042`, and renames the process identifier visible to Frida tools from the binary name (`crypt`) to `Gadget` [course/3-chapter-3/operating-modes.md:107-134]. Connecting via the Frida REPL requires specifying `Gadget` under remote mode (`-R`) [course/3-chapter-3/operating-modes.md:111-150]:

```bash
frida -R Gadget
```

Sources: [course/3-chapter-3/operating-modes.md:87-153]()

---

## 4. Gadget Configuration: Listen vs Script Modes

By default, `frida-gadget` enters a network-listening pause state [course/3-chapter-3/operating-modes.md:107-109]. This behavior is controlled via a JSON configuration file (`frida-gadget.config`) placed alongside the shared library (`frida-gadget.so`), matching the library base name.

### Listen Mode (`frida-gadget.config.1`)
Configures the gadget to bind a TCP listener and automatically resume execution upon loading [software/frida-gadget.config.1:1-8]:

```json
{
  "interaction": {
    "type": "listen",
    "address": "127.0.0.1",
    "port": 27042,
    "on_load": "resume"
  }
}
```

### Script Mode (`frida-gadget.config.2`)
Configures the gadget to execute a local JavaScript file (`embedded-agent.js`) immediately upon loading, bypassing network socket initialization [software/frida-gadget.config.2:1-6]:

```json
{
  "interaction": {
    "type": "script",
    "path": "/root/code/embedded-agent.js"
  }
}
```

`embedded-agent.js` resolves internal functions via `DebugSymbol.getFunctionByName()`, wraps them with `NativeFunction`, and executes instrumentation logic programmatically [software/embedded-agent.js:1-13]:

```mermaid
graph TD
    A["TargetProcessLoad"] -->|ReadsConfig| B["frida-gadget.config"]
    B -->|InteractionType| C{"Interaction Selector"}
    C -->|type: listen| D["NetworkListenerChannel"]
    C -->|type: script| E["embedded-agent.js"]
    E -->|ResolvesSymbol| F["DebugSymbol.getFunctionByName"]
    F -->|WrapsPointer| G["NativeFunction"]
    G -->|ExecutesInstrumentation| H["test_pin"]

    sub5_diagram2_sources["Sources: software/frida-gadget.config.1:1-8, software/frida-gadget.config.2:1-6, software/embedded-agent.js:1-13"]
```
Sources: [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6](), [software/embedded-agent.js:1-13]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [course/0-getting-started/starting.md](course/0-getting-started/starting.md)
- [course/1-chapter-1/ld_preload.md](course/1-chapter-1/ld_preload.md)
- [course/2-chapter-2/frida.md](course/2-chapter-2/frida.md)
- [course/2-chapter-2/javascript.md](course/2-chapter-2/javascript.md)
- [course/_media/binja-1.png](course/_media/binja-1.png)
- [course/_media/binja-2.jpg](course/_media/binja-2.jpg)
- [course/_media/binja-3.png](course/_media/binja-3.png)
- [course/_media/edit-frida-index.png](course/_media/edit-frida-index.png)
- [course/_media/frida-arch.excalidraw](course/_media/frida-arch.excalidraw)
- [course/_media/frida-arch.png](course/_media/frida-arch.png)
- [course/_media/frida-jmp-patch.excalidraw](course/_media/frida-jmp-patch.excalidraw)
- [images/frida-boot-web.png](images/frida-boot-web.png)
- [slides/frida-boot 👢.pdf](slides/frida-boot 👢.pdf)
- [software/Makefile](software/Makefile)
- [software/crypt.c](software/crypt.c)
- [software/embedded-agent.js](software/embedded-agent.js)
- [software/frida-gadget.config.1](software/frida-gadget.config.1)
- [software/frida-gadget.config.2](software/frida-gadget.config.2)

</details>



The purpose of this page is to provide a comprehensive technical reference for the jargon, tools, APIs, compiler hardening flags, and binary instrumentation concepts used throughout the `frida-boot` workshop. Each entry includes definitions, behavioral descriptions, and specific code or configuration pointers within the repository.

---

## 1. Core Frida Ecosystem

### Frida
Frida is a dynamic instrumentation toolkit created by Ole André V. Ravnås. It injects a native core (`frida-core`) along with a JavaScript engine into target processes, allowing developers and security researchers to inspect, intercept, modify, and script application behavior at runtime without recompilation.
- **Sources:** [README.md:10-10](), [course/2-chapter-2/frida.md:17-20]()

### frida-server
`frida-server` is a native daemon that runs with administrative privileges on target operating systems (such as Linux or Android) to facilitate process enumeration, injection, and inter-process communication over a local socket or TCP port (typically listening on `27042`).

### frida-gadget
`frida-gadget` is a shared library (`libfrida-gadget.so`) designed to be embedded into target binaries when direct process injection via `frida-server` is not possible or desired (e.g., non-rooted or sandboxed environments). It reads configuration files like `frida-gadget.config.1` or `frida-gadget.config.2` to determine whether to spawn a listening server or execute an embedded JavaScript agent automatically [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]().
- **Sources:** [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]()

### frida-tools
A collection of command-line utilities built on top of the Python Frida bindings. It includes core utilities such as `frida` (the interactive REPL), `frida-ps`, `frida-trace`, and `frida-discover`.
- **Sources:** [course/2-chapter-2/frida.md:39-40]()

### Gum
Gum is Frida's core cross-platform instrumentation library written in C. It provides low-level code manipulation primitives such as instruction rewriting, memory scanning, symbol resolution, and function hooking (interceptors) across diverse architectures (x86, x86_64, ARM, AArch64).
- **Sources:** [course/2-chapter-2/frida.md:37-37]()

```mermaid
graph TD
    sub5["User Code Space"]
    sub5 -->|Python Scripts| A[frida-tools / Python Bindings]
    A -->|DBus Channel| B[frida-server / frida-core]
    B -->|Injected / Embedded| C[Target Process]
    C --> D[Gum Engine]
    D --> E[JavaScript Runtime: V8 / Duktape]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
*Figure 1: Frida Natural Language to Code Entity mapping showing control flow from Python scripts through `frida-core` to the `Gum` engine inside the target process.*

Sources: [course/2-chapter-2/frida.md:29-40]()

---

## 2. JavaScript Instrumentation API & Runtime

### Interceptor
Frida's core API for function hooking and interception. `Interceptor.attach(target, callbacks)` takes a native pointer (resolved via `Module.findExportByName` or `DebugSymbol`) and hook callbacks (`onEnter` and `onLeave`) to inspect or mutate arguments and return values. Under the hood, Gum patches the function prologue with a trampoline jump.

### onEnter / onLeave
Callback hooks defined within an `Interceptor.attach` call. `onEnter(args)` receives an array of `NativePointer` objects representing function arguments which can be read (`args[0].readUtf8String()`) or written (`args[0].writeUtf8String(...)`). `onLeave(retval)` receives a `NativePointer` wrapper representing the return value, which can be replaced using `retval.replace(ptr(1))`.

### NativePointer
A JavaScript wrapper representing an absolute memory address inside the target process. Provides arithmetic operations and memory access methods such as `.readInt()`, `.writeUtf8String()`, and `.toInt32()`.

### NativeFunction
A constructor used to wrap a raw native code address into a callable JavaScript function, specifying its return type and argument types. For example, `new NativeFunction(ptr, "int", ["pointer"])` wraps a native routine like `test_pin` allowing direct invocation from JavaScript [software/embedded-agent.js:2-2]().
- **Sources:** [software/embedded-agent.js:1-2]()

### DebugSymbol
A utility module used to resolve symbols from debugging information or export tables without manually calculating module offsets. Functions like `DebugSymbol.getFunctionByName("test_pin")` return a `NativePointer` to the symbol entry [software/embedded-agent.js:1-1]().
- **Sources:** [software/embedded-agent.js:1-1]()

### rpc.exports
An object exposed by a Frida script agent that registers exported asynchronous functions callable from the host-side Python harness via `script.exports.<method_name>()`. This enables bidirectional communication and remote procedure calls between the instrumentation script and the automation host.

### send / recv
Built-in communication primitives for passing JSON-serializable messages between the injected JavaScript agent and the host Python script. `send(data)` pushes a message to the host, while `recv(callback)` handles incoming messages asynchronously.

### V8 / Duktape
The two JavaScript execution engines supported by Frida. V8 is a high-performance engine supporting modern ECMAScript (ES6+) standards, whereas Duktape is an ultra-compact embeddable engine designed for memory-constrained environments lacking ES6 support.
- **Sources:** [course/2-chapter-2/javascript.md:1-3]()

```mermaid
graph TD
    sub6["API Invocation Space"]
    sub6 --> A[DebugSymbol.getFunctionByName]
    sub6 --> B[NativeFunction]
    sub6 --> C[Interceptor.attach]
    A -->|Returns NativePointer| B
    B -->|Calls Native Routine| D[test_pin routine]
    C -->|Registers Hooks| E[onEnter / onLeave callbacks]
    
    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
```
*Figure 2: API Component mapping illustrating how `DebugSymbol`, `NativeFunction`, and `Interceptor` interact with target binary code.*

Sources: [software/embedded-agent.js:1-7](), [course/1-chapter-1/ld_preload.md:127-145]()

---

## 3. Binary Instrumentation & Linux Linker Fundamentals

### LD_PRELOAD
A dynamic linker environment variable on Linux that forces the loading of specified shared libraries (`.so`) before any other libraries (including `libc.so`) are loaded, enabling function redirection and symbol overriding.
- **Sources:** [course/1-chapter-1/ld_preload.md:3-12]()

### dlsym / RTLD_NEXT
`dlsym` is a dynamic linking function used to obtain the runtime memory address of a symbol given a shared object handle. Passing `RTLD_NEXT` instructs the dynamic linker to search for the next occurrence of a symbol in the subsequent shared libraries, enabling hooked functions in `LD_PRELOAD` libraries to call through to original implementations.
- **Sources:** [course/1-chapter-1/ld_preload.md:135-146]()

### PLT / GOT
Procedure Linkage Table (PLT) and Global Offset Table (GOT). The data structures utilized by ELF binaries to implement lazy dynamic linking. External function calls initially jump to a PLT stub which consults the GOT to resolve the target function's absolute address upon first invocation.

### ASLR
Address Space Layout Randomization. A security mitigation that randomly arranges the address space positions of key data areas (such as the base of the executable, stack, heap, and shared libraries) in process memory to thwart exploitation and static offset assumptions.

### PIE / RELRO / Stack Canary
Compiler hardening flags configured in targets like `secure` in [software/Makefile:10-12]():
- **PIE (Position Independent Executable):** Compiles executables as position-independent shared objects to ensure full ASLR compatibility.
- **RELRO (Relocation Read-Only):** Marks the Global Offset Table as read-only after relocation resolution to prevent GOT-overwrite attacks.
- **Stack Canary:** Places a known random value ("canary") on the stack before the return address, checking for corruption (buffer overflows) prior to function return.
- **Sources:** [software/Makefile:10-12]()

### SYS_PTRACE
A Linux kernel capability (`--cap-add SYS_PTRACE`) required by debugging and instrumentation tools like GDB and Frida to attach to running processes via the `ptrace()` system call.
- **Sources:** [course/0-getting-started/starting.md:6-12]()

---

## 4. Workshop Binaries & Tooling

### pew
The primary sample C application (`pew.c`) used in Chapter 1 and Chapter 2. It executes an infinite loop calling `sleep()` and `rand_range()`, serving as the foundational target for `LD_PRELOAD` detours and Frida REPL session attachments.
- **Sources:** [course/1-chapter-1/ld_preload.md:37-48]()

### crypt / test_pin
A security-themed challenge binary (`crypt.c`) featuring a numeric PIN validation function (`test_pin`) that compares input against an XOR-derived constant (`1111 ^ 2355`). Used for demonstrating brute-force attacks and automated patch injection via Frida and `embedded-agent.js`.
- **Sources:** [software/crypt.c:1-32](), [software/embedded-agent.js:1-13]()

### GEF
GDB Enhanced Features (`GEF`). An advanced debugging framework built on top of GDB that provides improved register displays, memory inspection, and exploit development primitives inside the container environment.

### docsify
A lightweight JavaScript documentation site generator used to render the offline workshop content served on port `9999` within the container.
- **Sources:** [README.md:27-27](), [course/0-getting-started/starting.md:14-14]()

### patchelf
A utility used to modify existing ELF executables and shared libraries—specifically altering dynamic linker paths (`--set-interpreter`) and rpaths (`--set-rpath`) to embed shared objects like `libfrida-gadget.so`.

---

Sources: [README.md:1-41](), [course/0-getting-started/starting.md:1-29](), [course/1-chapter-1/ld_preload.md:1-146](), [course/2-chapter-2/frida.md:1-132](), [course/2-chapter-2/javascript.md:1-35](), [software/Makefile:1-23](), [software/crypt.c:1-32](), [software/embedded-agent.js:1-13](), [software/frida-gadget.config.1:1-8](), [software/frida-gadget.config.2:1-6]()