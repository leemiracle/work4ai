<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 3 Docker Infrastructure · fetched 2026-11-16 -->

# Docker Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [compose.yaml](compose.yaml)
- [docker_run.sh](docker_run.sh)

</details>



## Purpose and Scope

This page provides detailed technical documentation of the multi-architecture Docker setup that enables the workshop's ARM binary execution environment. The infrastructure consists of three primary components: the build orchestration script (`docker_run.sh`), the service definition (`compose.yaml`), and the container image specification (`Dockerfile`). This system ensures students can execute AArch64 and ARMv7 binaries regardless of their host machine architecture.

For step-by-step usage instructions, see [Running the Docker Environment](#2.2). For information about the tools used for static analysis (which run on the host, not in the container), see [Prerequisites and Tool Installation](#2.1).

## Overview

The Docker infrastructure solves a critical challenge: enabling reverse engineering students to execute ARM binaries on x86_64 host machines. Without this infrastructure, students would need physical ARM hardware or manually configure QEMU emulation. The system provides:

- **Cross-architecture execution**: ARM64/ARMv7 binary execution on x86_64 hosts via QEMU binfmt
- **Consistent tooling**: Kali Linux environment with reverse engineering tools
- **Efficient rebuilds**: SHA256-based image caching to avoid unnecessary rebuilds
- **Seamless file access**: Bidirectional volume mounting between host and container

The infrastructure operates transparently—students run a single script (`docker_run.sh`) which handles all setup, caching, and execution.

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

## Component Architecture

The Docker infrastructure consists of three files that work together to create the runtime environment:

### Component Relationships

```mermaid
graph TB
    subgraph "Host System"
        USER["Student"]
        REPO["Repository Files<br/>(./*)"]
        BINFMT["/proc/sys/fs/binfmt_misc/<br/>qemu-aarch64"]
    end
    
    subgraph "Orchestration Layer"
        SCRIPT["docker_run.sh"]
        BUILDX["Docker Buildx<br/>builder: multi"]
    end
    
    subgraph "Service Definition"
        COMPOSE["compose.yaml"]
        SERVICE["service: kali"]
        PLATFORM["platform: linux/arm64"]
        VOLUMES["volumes:<br/>./:/work"]
    end
    
    subgraph "Image Definition"
        DOCKERFILE["Dockerfile"]
        BASE["FROM kalilinux/kali-rolling"]
        PACKAGES["APT packages:<br/>binutils, binwalk, gcc-arm-*"]
        ARMHF["armhf architecture:<br/>dpkg --add-architecture"]
    end
    
    subgraph "Runtime"
        IMAGE["kali-re-tools:arm64"]
        HASH_IMAGE["kali-re-tools:arm64-<br/>${DOCKERFILE_SHA}"]
        CONTAINER["Container Instance<br/>working_dir: /work"]
    end
    
    USER -->|"./docker_run.sh"| SCRIPT
    SCRIPT -->|"check"| BINFMT
    SCRIPT -->|"docker run tonistiigi/binfmt"| BINFMT
    SCRIPT -->|"buildx create --name multi"| BUILDX
    SCRIPT -->|"sha256sum Dockerfile"| DOCKERFILE
    SCRIPT -->|"buildx build"| DOCKERFILE
    SCRIPT -->|"docker tag"| IMAGE
    SCRIPT -->|"docker compose run"| COMPOSE
    
    COMPOSE -->|"references"| SERVICE
    SERVICE -->|"specifies"| PLATFORM
    SERVICE -->|"mounts"| VOLUMES
    SERVICE -->|"uses image"| IMAGE
    
    DOCKERFILE -->|"defines base"| BASE
    DOCKERFILE -->|"installs"| PACKAGES
    DOCKERFILE -->|"configures"| ARMHF
    
    BUILDX -->|"builds to"| HASH_IMAGE
    HASH_IMAGE -->|"tagged as"| IMAGE
    IMAGE -->|"instantiated as"| CONTAINER
    
    VOLUMES -->|"mounts"| REPO
    CONTAINER -->|"accesses"| REPO
```

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

### File Responsibilities

| File | Primary Responsibility | Key Operations |
|------|------------------------|----------------|
| `docker_run.sh` | Build orchestration and execution | binfmt installation, buildx setup, image caching, compose invocation |
| `compose.yaml` | Service configuration | Platform specification, volume mounting, entrypoint definition |
| `Dockerfile` | Image contents | Package installation, cross-compilation setup, multi-architecture support |

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

## Multi-Architecture Execution Strategy

The infrastructure enables ARM binary execution on x86_64 hosts through QEMU user-mode emulation registered via the Linux kernel's binfmt_misc mechanism.

### binfmt_misc Registration Flow

```mermaid
sequenceDiagram
    participant Script as docker_run.sh
    participant Host as Host Kernel
    participant Binfmt as /proc/sys/fs/binfmt_misc/
    participant Docker as Docker Engine
    participant Installer as tonistiigi/binfmt
    
    Script->>Binfmt: Check qemu-aarch64 existence
    Binfmt-->>Script: File exists or not
    
    alt binfmt not registered
        Script->>Docker: docker run --rm --privileged<br/>tonistiigi/binfmt --install all
        Docker->>Installer: Execute binfmt installer
        Installer->>Host: Register QEMU handlers
        Host->>Binfmt: Create /qemu-aarch64<br/>/qemu-arm entries
    end
    
    Note over Script,Binfmt: Host can now execute<br/>ARM binaries transparently
```

Sources: [docker_run.sh:5-8]()

### Architecture Support Matrix

The infrastructure provides two levels of ARM support:

| Architecture | Binary Extension | Execution Method | binfmt Entry | Primary Use Case |
|--------------|------------------|------------------|--------------|------------------|
| AArch64 (ARM64) | `*.aarch64` | Native on ARM64 hosts, QEMU on x86_64 | `/proc/sys/fs/binfmt_misc/qemu-aarch64` | Default task binaries, Ghidra/Binary Ninja (full) |
| ARMv7 (32-bit) | `*.armv7` | QEMU on all hosts | `/proc/sys/fs/binfmt_misc/qemu-arm` | Binary Ninja Free compatibility |

The container platform is always `linux/arm64` ([compose.yaml:3]()), ensuring AArch64 execution. ARMv7 binaries execute via the `armhf` libraries installed in the image ([Dockerfile:28-36]()).

Sources: [compose.yaml:3](), [Dockerfile:28-36](), [docker_run.sh:5-8]()

## Build and Execution Workflow

The `docker_run.sh` script orchestrates a multi-step process that handles setup, caching, and execution:

### Execution Flow with Code Entities

```mermaid
flowchart TD
    START["./docker_run.sh invoked"]
    
    CHECK_BINFMT{"Check<br/>/proc/sys/fs/binfmt_misc/<br/>qemu-aarch64"}
    INSTALL_BINFMT["docker run --privileged<br/>tonistiigi/binfmt --install all"]
    
    BUILDX_CREATE["docker buildx create<br/>--use --name multi"]
    BUILDX_USE["docker buildx use multi"]
    BUILDX_INSPECT["docker buildx inspect<br/>--bootstrap"]
    
    CALC_HASH["DOCKERFILE_SHA=<br/>sha256sum Dockerfile | awk '{print $1}'"]
    SET_TAGS["IMAGE_TAG=kali-re-tools:arm64<br/>HASH_TAG=${IMAGE_TAG}-${DOCKERFILE_SHA}"]
    
    CHECK_IMAGE{"docker image inspect<br/>$HASH_TAG"}
    
    BUILD["docker buildx build<br/>--platform linux/arm64<br/>-t $HASH_TAG --load ."]
    
    TAG["docker tag $HASH_TAG $IMAGE_TAG"]
    COMPOSE["docker compose run --rm kali"]
    
    SHELL["Interactive bash shell<br/>in /work directory"]
    
    START --> CHECK_BINFMT
    CHECK_BINFMT -->|"not found"| INSTALL_BINFMT
    CHECK_BINFMT -->|"exists"| BUILDX_CREATE
    INSTALL_BINFMT --> BUILDX_CREATE
    
    BUILDX_CREATE --> BUILDX_USE
    BUILDX_USE --> BUILDX_INSPECT
    
    BUILDX_INSPECT --> CALC_HASH
    CALC_HASH --> SET_TAGS
    SET_TAGS --> CHECK_IMAGE
    
    CHECK_IMAGE -->|"missing"| BUILD
    CHECK_IMAGE -->|"exists"| TAG
    BUILD --> TAG
    
    TAG --> COMPOSE
    COMPOSE --> SHELL
```

Sources: [docker_run.sh:1-30]()

### Key Variables and Commands

The script uses several critical variables for image management:

| Variable | Definition | Purpose |
|----------|------------|---------|
| `IMAGE_TAG` | `kali-re-tools:arm64` | Stable image name for compose.yaml reference |
| `DOCKERFILE_SHA` | `sha256sum Dockerfile \| awk '{print $1}'` | Content-based hash for cache invalidation |
| `HASH_TAG` | `${IMAGE_TAG}-${DOCKERFILE_SHA}` | Unique tag for cached images |

The caching strategy works as follows:

1. **Hash calculation**: [docker_run.sh:15]() computes `DOCKERFILE_SHA` from Dockerfile contents
2. **Cache check**: [docker_run.sh:19]() uses `docker image inspect "$HASH_TAG"` to verify cache validity
3. **Conditional build**: [docker_run.sh:19-24]() only builds if hash-tagged image is missing
4. **Tag aliasing**: [docker_run.sh:27]() creates stable `kali-re-tools:arm64` alias for compose.yaml

This approach ensures rebuilds only occur when the Dockerfile actually changes, avoiding expensive multi-architecture builds on every invocation.

Sources: [docker_run.sh:14-27]()

## Container Service Configuration

The `compose.yaml` file defines the `kali` service that students interact with:

### Service Configuration Details

```mermaid
graph LR
    subgraph "compose.yaml"
        SERVICE["services:<br/>  kali:"]
        
        PLATFORM["platform:<br/>linux/arm64"]
        BUILD["build: ."]
        IMAGE_REF["image:<br/>kali-re-tools:arm64"]
        WORKDIR["working_dir:<br/>/work"]
        VOLUME["volumes:<br/>- ./:/work"]
        STDIN["stdin_open: true"]
        TTY["tty: true"]
        ENTRY["entrypoint:<br/>[/bin/bash]"]
    end
    
    subgraph "Runtime Behavior"
        ARM_EXEC["ARM64 container<br/>execution"]
        HOST_MOUNT["Host repository<br/>mounted at /work"]
        INTERACTIVE["Interactive bash<br/>session"]
    end
    
    SERVICE --> PLATFORM
    SERVICE --> BUILD
    SERVICE --> IMAGE_REF
    SERVICE --> WORKDIR
    SERVICE --> VOLUME
    SERVICE --> STDIN
    SERVICE --> TTY
    SERVICE --> ENTRY
    
    PLATFORM --> ARM_EXEC
    VOLUME --> HOST_MOUNT
    STDIN --> INTERACTIVE
    TTY --> INTERACTIVE
    ENTRY --> INTERACTIVE
```

Sources: [compose.yaml:1-11]()

### Configuration Properties

| Property | Value | Effect |
|----------|-------|--------|
| `platform` | `"linux/arm64"` | Forces ARM64 architecture regardless of host |
| `image` | `kali-re-tools:arm64` | References image created by docker_run.sh |
| `working_dir` | `/work` | Sets initial directory to repository root |
| `volumes` | `./:/work` | Mounts host repository into container |
| `stdin_open` | `true` | Enables interactive input |
| `tty` | `true` | Allocates pseudo-TTY for terminal interaction |
| `entrypoint` | `["/bin/bash"]` | Launches interactive bash shell |

The volume mount (`./:/work`) enables bidirectional file access—students can create, modify, and execute files in the container, and changes persist on the host filesystem. This allows external tools (Ghidra, Binary Ninja) running on the host to analyze binaries that execute in the container.

Sources: [compose.yaml:1-11]()

## Image Contents and Tooling

The `Dockerfile` defines a Kali Linux-based image with reverse engineering tools and ARM cross-compilation support:

### Package Installation Strategy

```mermaid
graph TD
    BASE["FROM kalilinux/kali-rolling:latest"]
    
    subgraph "Native ARM64 Packages"
        TOOLCHAIN["Development Toolchain:<br/>build-essential, gcc"]
        LIBS["Development Libraries:<br/>libssl-dev, zlib1g-dev,<br/>libzstd-dev"]
        BINTOOLS["Binary Analysis:<br/>binutils, binwalk,<br/>strace, ltrace, patchelf"]
        CROSS["ARM Cross-Compiler:<br/>gcc-arm-linux-gnueabihf<br/>binutils-arm-linux-gnueabihf"]
        UTILS["Utilities:<br/>git, vim, ipython3,<br/>unzip, pkg-config"]
        SECURITY["Security Tools:<br/>john, wordlists"]
    end
    
    subgraph "ARMv7 (armhf) Support"
        ADD_ARCH["dpkg --add-architecture armhf"]
        ARMHF_LIBS["ARMv7 Libraries:<br/>libssl-dev:armhf<br/>zlib1g-dev:armhf<br/>libzstd-dev:armhf<br/>libc6:armhf<br/>libgcc-s1:armhf<br/>libstdc++6:armhf"]
    end
    
    BASE --> TOOLCHAIN
    BASE --> LIBS
    BASE --> BINTOOLS
    BASE --> CROSS
    BASE --> UTILS
    BASE --> SECURITY
    
    BASE --> ADD_ARCH
    ADD_ARCH --> ARMHF_LIBS
```

Sources: [Dockerfile:1-40]()

### Installed Tool Categories

The Dockerfile installs packages in two phases:

**Phase 1: Native ARM64 packages** ([Dockerfile:5-26]()):

| Category | Packages | Purpose |
|----------|----------|---------|
| Build Tools | `build-essential`, `gcc`, `pkg-config` | Compiling C code for AArch64 |
| Development Libraries | `libssl-dev`, `zlib1g-dev`, `libzstd-dev` | Crypto and compression support |
| Binary Analysis | `binutils`, `strace`, `ltrace`, `patchelf` | Binary inspection and modification |
| ARM Cross-Compilation | `gcc-arm-linux-gnueabihf`, `binutils-arm-linux-gnueabihf` | Building ARMv7 binaries |
| Firmware Tools | `binwalk` | Extracting firmware images |
| Security Tools | `john`, `wordlists` | Password cracking |
| Utilities | `git`, `vim`, `ipython3`, `unzip` | General development |

**Phase 2: ARMv7 (armhf) libraries** ([Dockerfile:28-36]()):

The second phase adds `armhf` architecture support via `dpkg --add-architecture armhf`, then installs ARMv7 versions of critical libraries. This enables execution of 32-bit ARM binaries within the ARM64 container:

- `libc6:armhf`, `libgcc-s1:armhf`, `libstdc++6:armhf` - Core runtime libraries
- `libssl-dev:armhf`, `zlib1g-dev:armhf`, `libzstd-dev:armhf` - Crypto and compression

The dual-architecture setup allows students to execute both AArch64 (64-bit) and ARMv7 (32-bit) binaries in the same container.

Sources: [Dockerfile:5-36]()

## Integration with Workshop Workflow

The Docker infrastructure integrates with the broader workshop ecosystem:

```mermaid
graph TB
    subgraph "Student Workflow"
        STUDENT["Student"]
        STATIC["Static Analysis<br/>(Ghidra/Binary Ninja)<br/>on Host"]
        DYNAMIC["Dynamic Analysis<br/>(execute binaries)<br/>in Container"]
        PATCH["Binary Patching<br/>(export from tool)"]
        VERIFY["Verification<br/>(test in container)"]
    end
    
    subgraph "Docker Infrastructure"
        SCRIPT["docker_run.sh<br/>orchestration"]
        CONTAINER["Container<br/>working_dir: /work"]
        VOLUME["Volume Mount<br/>./:/work"]
    end
    
    subgraph "Host Filesystem"
        TASKS["tasks/*/samples/<br/>binary files"]
    end
    
    STUDENT -->|"1. Run"| SCRIPT
    SCRIPT -->|"starts"| CONTAINER
    CONTAINER -->|"mounts"| VOLUME
    VOLUME -->|"provides access to"| TASKS
    
    STUDENT -->|"2. Load binary"| STATIC
    STATIC -->|"reads from"| TASKS
    STATIC -->|"3. Patch"| PATCH
    PATCH -->|"writes to"| TASKS
    
    STUDENT -->|"4. Execute binary"| CONTAINER
    CONTAINER -->|"runs"| TASKS
    TASKS -->|"results"| VERIFY
    VERIFY -->|"informs"| STUDENT
```

Sources: [compose.yaml:7-8](), [docker_run.sh:30]()

The volume mount ([compose.yaml:7-8]()) creates a seamless bridge between host-based static analysis tools and container-based execution. Students can:

1. Analyze binaries in Ghidra/Binary Ninja on the host
2. Modify and export patched binaries to the repository
3. Execute binaries in the container (via `/work` directory)
4. Observe runtime behavior to verify patches

This separation of concerns allows the workshop to support diverse host architectures while maintaining consistent ARM binary execution.

Sources: [compose.yaml:7-8](), [docker_run.sh:30]()

## Related Documentation

For detailed information about specific components:

- **[Build Orchestration (docker_run.sh)](#3.1)**: In-depth analysis of binfmt setup, buildx configuration, and caching logic
- **[Container Service Definition (compose.yaml)](#3.2)**: Complete service configuration reference
- **[Kali Image Contents (Dockerfile)](#3.3)**: Comprehensive package listing and multi-architecture setup

For usage instructions and getting started:

- **[Running the Docker Environment](#2.2)**: Step-by-step guide for students
- **[Prerequisites and Tool Installation](#2.1)**: Host-based tool setup (Ghidra, Binary Ninja)

Sources: [docker_run.sh:1-30](), [compose.yaml:1-11](), [Dockerfile:1-40]()

---

