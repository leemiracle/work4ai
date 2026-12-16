<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker_run.sh](docker_run.sh)

</details>



This page guides users through the initial setup required to begin working with the workshop materials. It covers repository cloning, understanding the dual-environment architecture (host-based analysis tools and Docker-based execution environment), and verifying the installation. For detailed tool installation instructions, see [Prerequisites and Tool Installation](#2.1). For step-by-step Docker execution instructions, see [Running the Docker Environment](#2.2).

## Purpose and Scope

The workshop employs a split-architecture design where reverse engineering analysis occurs on the host machine using graphical tools (Ghidra, Binary Ninja), while binary execution happens inside a Docker container running ARM64 Linux. This section explains this architecture and walks through the initial setup steps required to prepare both environments.

---

## Setup Architecture Overview

The workshop infrastructure separates static analysis from dynamic execution to maximize compatibility across different host operating systems and CPU architectures.

**Diagram: Workshop Environment Architecture**

```mermaid
graph TB
    subgraph HostMachine["Host Machine (Windows/Linux/macOS)"]
        RepoClone["Repository Clone<br/>(git clone)"]
        HostTools["Analysis Tools"]
        Ghidra["Ghidra<br/>(ghidra-sre.org)"]
        BinaryNinja["Binary Ninja Free<br/>(binary.ninja/free)"]
        DockerEngine["Docker Engine"]
    end
    
    subgraph Container["Docker Container<br/>(platform: linux/arm64)"]
        KaliImage["kali-re-tools:arm64"]
        BinUtils["GNU Binutils<br/>(objdump, readelf)"]
        Binwalk["Binwalk"]
        Runtime["ARM64/ARMv7 Runtime<br/>(binfmt handlers)"]
        TaskFiles["Mounted /work<br/>(maps to ./*)"]
    end
    
    RepoClone -->|"provides"| HostTools
    RepoClone -->|"contains"| DockerRunScript["docker_run.sh"]
    RepoClone -->|"contains"| Dockerfile["Dockerfile"]
    RepoClone -->|"contains"| ComposeYAML["compose.yaml"]
    
    HostTools --> Ghidra
    HostTools --> BinaryNinja
    
    DockerRunScript -->|"orchestrates"| DockerEngine
    Dockerfile -->|"defines"| KaliImage
    ComposeYAML -->|"configures"| Container
    
    DockerEngine -->|"builds/runs"| Container
    
    KaliImage --> BinUtils
    KaliImage --> Binwalk
    KaliImage --> Runtime
    
    RepoClone -.->|"volume mount"| TaskFiles
    
    Ghidra -.->|"analyzes"| TaskFiles
    BinaryNinja -.->|"analyzes"| TaskFiles
    Runtime -.->|"executes"| TaskFiles
```

**Sources:** [README.md:18-48](), [docker_run.sh:1-30]()

---

## Repository Structure

The repository follows a standardized layout with infrastructure files at the root and task-specific materials in subdirectories.

| Path | Purpose |
|------|---------|
| `README.md` | Workshop overview and setup instructions |
| `docker_run.sh` | Docker environment orchestration script |
| `Dockerfile` | Kali Linux ARM64 image definition |
| `compose.yaml` | Docker Compose service configuration |
| `slides.pdf` | Workshop presentation materials |
| `tasks/*/` | Individual task directories |
| `tasks/*/samples/` | Binary samples and source code for each task |
| `tasks/*/task.md` | Task instructions and hints |

**Sources:** [README.md:52-56]()

---

## Initial Setup Steps

### Step 1: Clone the Repository

Execute the following commands to clone the repository and navigate to its root directory:

```bash
git clone https://github.com/emproof-com/workshop_firmware_reverse_engineering
cd workshop_firmware_reverse_engineering
```

**Sources:** [README.md:20-25]()

### Step 2: Install Host-Based Analysis Tools

Install the following graphical reverse engineering tools on the host machine (not in the Docker container):

| Tool | Support | Notes |
|------|---------|-------|
| **Ghidra** | AArch64, ARMv7, all architectures | Recommended; free and open-source |
| **Binary Ninja Free** | ARMv7 only | AArch64 **not supported** in free version |
| **Binary Ninja Licensed** | AArch64, ARMv7 | Full commercial version supports all architectures |

These tools are available for Windows, Linux, and macOS. See [Prerequisites and Tool Installation](#2.1) for detailed installation instructions and capability matrices.

**Sources:** [README.md:40-47]()

### Step 3: Build and Run the Docker Environment

Execute the Docker orchestration script:

```bash
./docker_run.sh
```

This script performs the following operations:

1. Installs QEMU binfmt handlers if not present ([docker_run.sh:4-8]())
2. Configures Docker buildx for multi-architecture builds ([docker_run.sh:10-12]())
3. Builds or retrieves cached ARM64 Kali Linux image ([docker_run.sh:14-24]())
4. Launches an interactive container shell ([docker_run.sh:29-30]())

The first execution may take several minutes to build the image. Subsequent runs use cached images identified by the Dockerfile SHA256 hash.

For detailed information about the build process and container contents, see [Running the Docker Environment](#2.2) and [Docker Infrastructure](#3).

**Sources:** [README.md:27-38](), [docker_run.sh:1-30]()

---

## Environment Architecture Details

**Diagram: Dual-Environment Execution Model**

```mermaid
flowchart TB
    subgraph Analysis["Static Analysis Workflow (Host)"]
        OpenBinary["Open binary in<br/>Ghidra/Binary Ninja"]
        Disassemble["Disassemble/Decompile"]
        IdentifyTarget["Identify target logic<br/>(e.g., license validation)"]
        CreatePatch["Apply patch or<br/>extract keygen logic"]
        ExportBinary["Export modified binary"]
    end
    
    subgraph Execution["Dynamic Execution Workflow (Container)"]
        ContainerShell["Container shell<br/>(bash in /work)"]
        RunOriginal["Execute original binary<br/>(./samples/binary)"]
        ObserveBehavior["Observe behavior"]
        RunPatched["Execute patched binary"]
        VerifySuccess["Verify bypass/crack"]
    end
    
    OpenBinary --> Disassemble
    Disassemble --> IdentifyTarget
    IdentifyTarget --> CreatePatch
    CreatePatch --> ExportBinary
    
    ContainerShell --> RunOriginal
    RunOriginal --> ObserveBehavior
    ObserveBehavior -.->|"informs"| IdentifyTarget
    
    ExportBinary -.->|"test"| RunPatched
    RunPatched --> VerifySuccess
    VerifySuccess -.->|"iterate if needed"| OpenBinary
```

The workflow follows an iterative cycle:
1. Execute the binary in the container to observe its behavior
2. Analyze the binary statically on the host using Ghidra or Binary Ninja
3. Create modifications (patches or keygens)
4. Test the modifications in the container
5. Repeat until the objective is achieved

**Sources:** [README.md:40-47]()

---

## Architecture Compatibility

The Docker container runs with `platform: "linux/arm64"` to provide a consistent ARM64 execution environment regardless of the host CPU architecture.

| Host Architecture | Execution Mode | Performance Characteristics |
|-------------------|----------------|----------------------------|
| x86_64 (Intel/AMD) | QEMU emulation | Slower initial build and runtime; expected behavior |
| ARM64 (Apple Silicon, ARM servers) | Native execution | Faster build and runtime; native performance |

The container also supports ARMv7 (armhf) binaries through binfmt handlers registered by `docker_run.sh`. This enables Binary Ninja Free users to analyze the `*.armv7` companion binaries provided with several tasks.

**Sources:** [README.md:35-38](), [docker_run.sh:4-8]()

---

## Verification Workflow

After completing the setup steps, verify the environment is functioning correctly.

**Diagram: Environment Verification Process**

```mermaid
sequenceDiagram
    participant User
    participant Host as "Host Terminal"
    participant Script as "docker_run.sh"
    participant Container as "Container Shell"
    
    User->>Host: ./docker_run.sh
    Host->>Script: Execute orchestration
    
    Script->>Script: Check /proc/sys/fs/binfmt_misc/qemu-aarch64
    
    alt binfmt missing
        Script->>Script: docker run tonistiigi/binfmt --install all
    end
    
    Script->>Script: Calculate SHA256(Dockerfile)
    Script->>Script: Check for cached image
    
    alt image not cached
        Script->>Script: docker buildx build --platform linux/arm64
        Note over Script: Building kali-re-tools:arm64<br/>(may take several minutes)
    end
    
    Script->>Script: docker tag HASH_TAG kali-re-tools:arm64
    Script->>Container: docker compose run --rm kali
    
    Container-->>User: root@container:/work#
    
    User->>Container: file tasks/hello_world/samples/hello_world
    Container-->>User: ELF 64-bit LSB executable, ARM aarch64
    
    User->>Container: ./tasks/hello_world/samples/hello_world
    Container-->>User: Hello, World!
    
    User->>Container: exit
    Container-->>Host: Container stops
```

### Verification Commands

Inside the container shell (after running `./docker_run.sh`), execute:

```bash
# Verify file identification tools
file tasks/hello_world/samples/hello_world

# Expected output: ELF 64-bit LSB executable, ARM aarch64

# Verify binary execution
./tasks/hello_world/samples/hello_world

# Expected output: Hello, World!
```

If both commands produce the expected output, the environment is correctly configured.

**Sources:** [docker_run.sh:4-30](), [README.md:59]()

---

## Task Directory Structure

Each task follows a consistent organizational pattern to facilitate independent exploration.

**Diagram: Task Directory Layout**

```mermaid
graph LR
    TasksDir["tasks/"]
    
    TasksDir --> HelloWorld["hello_world/"]
    TasksDir --> LicenseCheck["license_check/"]
    TasksDir --> Game["game/"]
    TasksDir --> DotDotDot["..."]
    
    HelloWorld --> HWSamples["samples/"]
    HelloWorld --> HWTask["task.md"]
    
    HWSamples --> HWBinary["hello_world (aarch64)"]
    HWSamples --> HWSource["hello_world.c"]
    
    LicenseCheck --> LCSamples["samples/"]
    LicenseCheck --> LCTask["task.md"]
    
    LCSamples --> LCBinary["license_check (aarch64)"]
    LCSamples --> LCBinaryARM["license_check.armv7"]
    LCSamples --> LCSource["license_check.c"]
```

Each task directory contains:
- `samples/`: Binary executables (`.aarch64` default, `.armv7` when provided for Binary Ninja Free compatibility) and sometimes source code
- `task.md`: Step-by-step instructions, hints, and learning objectives

**Sources:** [README.md:52-56]()

---

## Next Steps

After verifying the environment:

1. **Install analysis tools on host**: See [Prerequisites and Tool Installation](#2.1) for Ghidra and Binary Ninja setup details
2. **Understand Docker execution**: See [Running the Docker Environment](#2.2) for container usage patterns
3. **Start with introductory tasks**: See [Introduction: ELF Basics](#4.1) for the first recommended task
4. **Review task progression**: See [Workshop Tasks](#4) for the complete task order and difficulty progression

The recommended starting point is the `hello_world` task ([README.md:59]()), which introduces ELF file analysis and basic usage of Ghidra and Binary Ninja.

**Sources:** [README.md:50-86]()

---

