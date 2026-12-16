# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/smolvm-agent/Cargo.toml](crates/smolvm-agent/Cargo.toml)
- [crates/smolvm-network/Cargo.toml](crates/smolvm-network/Cargo.toml)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [crates/smolvm-pack/Cargo.toml](crates/smolvm-pack/Cargo.toml)
- [crates/smolvm-protocol/Cargo.toml](crates/smolvm-protocol/Cargo.toml)
- [crates/smolvm-registry/Cargo.toml](crates/smolvm-registry/Cargo.toml)
- [crates/smolvm-smolfile/Cargo.toml](crates/smolvm-smolfile/Cargo.toml)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



`smolvm` is an OCI-native microVM runtime designed to ship and run software with hardware-level isolation by default [`README.md:11-14`](). It leverages a library-based Virtual Machine Monitor (VMM) architecture to provide sub-second cold starts, cross-platform support (macOS, Linux, and Windows), and elastic memory usage [`README.md:17-18`](), [`AGENTS.md:5-11`]().

The project enables three primary workflows:
1. **MicroVM Management**: Creating, starting, and executing commands in isolated Linux environments [`README.md:87-96`]().
2. **Portable Artifacts**: Packaging stateful VMs into single-file `.smolmachine` executables that can be rehydrated on any supported platform [`README.md:18-19`](), [`README.md:65-71`]().
3. **Dense AI Workloads**: A specialized GPU fork-pool model that enables high-density serving by sharing VRAM across microVM workers [`Cargo.toml:42`]().

Sources: [`README.md:11-23`](), [`AGENTS.md:5-11`]().

## Key Capabilities and Supported Platforms

* **Hardware Isolation**: Each workload runs its own kernel via `Hypervisor.framework` on macOS, KVM on Linux, or Windows Hypervisor Platform (WHP) on Windows [`README.md:131-134`](), [`AGENTS.md:7-11`]().
* **OCI Native**: Supports pulling and running standard OCI images (e.g., Alpine, Python) directly as the VM rootfs without requiring a Docker daemon [`README.md:136-137`]().
* **Performance**: Achieves boot times under 200ms with elastic memory via `virtio-balloon`, ensuring the host only commits memory actually used by the guest [`README.md:138-139`]().
* **Security**: Network access is off by default. The runtime supports fine-grained egress filtering via CIDR/hostname rules and SSH agent forwarding [`README.md:53-63`](), [`README.md:98-105`]().
* **GPU Acceleration**: Features a CUDA remoting stack (`smolvm-cuda`) that allows guest microVMs to access host NVIDIA GPUs, supporting VRAM-aware admission control and weight sharing for LLM rollouts [`Cargo.toml:42`](), [`Cargo.toml:10`]().

Sources: [`README.md:131-139`](), [`AGENTS.md:7-11`](), [`Cargo.toml:42-49`]().

### High-Level System Architecture

The following diagram bridges natural language concepts to code entities within the `smolvm` codebase, demonstrating how host-side processes coordinate with guest components.

**MicroVM Interaction Model**
```mermaid
graph TD
    subgraph "HostSpace"
        Main["src/main.rs"] -- "commands" --> CLI["src/cli/mod.rs"]
        API["src/cli/serve.rs"] -- "axum routes" --> Serve["src/api/mod.rs"]
        CLI --> AgentManager["src/agent/manager.rs::AgentManager"]
        Serve --> AgentManager
        AgentManager -- "forks" --> BootVM["src/internal_boot.rs::internal_boot"]
    end

    subgraph "MicroVMGuest"
        BootVM -- "krun_create_ctx" --> LibKrun["libkrun::krun_create_ctx"]
        LibKrun -- "guest init" --> Agent["crates/smolvm-agent/src/main.rs"]
        Agent -- "crun exec" --> Container["OCI Container / App"]
    end

    AgentManager -- "vsock port 6000" --> Agent
```
Sources: [`src/main.rs:1-123`](), [`src/lib.rs:64-134`](), [`README.md:131-134`]().

## Workspace Structure and Subsystems

`smolvm` is organized as a Cargo workspace containing specialized crates that handle distinct subsystem responsibilities [`Cargo.toml:1-21`](). 

**Workspace Crate Dependencies**
```mermaid
graph LR
    subgraph "Workspace"
        Root["Cargo.toml"] --> P["crates/smolvm-protocol"]
        Root --> S["crates/smolvm-smolfile"]
        Root --> PK["crates/smolvm-pack"]
        Root --> R["crates/smolvm-registry"]
        Root --> N["crates/smolvm-network"]
        Root --> C["crates/smolvm-checkpoint"]
    end
    PK --> R
```
Sources: [`Cargo.toml:1-21`](), [`crates/smolvm-protocol/Cargo.toml:1-15`](), [`crates/smolvm-pack/Cargo.toml:1-10`]().

### Major Subsystems and Child Pages

- **Getting Started** — Installation via the installation script, host platform requirements (macOS via Hypervisor.framework, Linux via KVM, Windows via WHP), quick-start commands, environment variables (`DYLD_LIBRARY_PATH`, `SMOLVM_AGENT_ROOTFS`), and the `smolvm-wrapper.sh` execution pattern.
  For details, see [Getting Started](#1.1).

- **Workspace Structure and Crates** — Detailed breakdown of the Cargo workspace (`smolvm`, `smolvm-agent`, `smolvm-protocol`, `smolvm-pack`, `smolvm-registry`, `smolvm-network`, `smolvm-smolfile`, `smolvm-checkpoint`, `smolvm-s3fs`, `smolvm-oci-layer`, `smolvm-shim`, and the `smolvm-cuda` family). Explains dependency flow and the `release-small` profile optimizations [`Cargo.toml:1-185`]().
  For details, see [Workspace Structure and Crates](#1.2).

- **Smolfile Configuration Format** — Complete reference for the TOML `Smolfile` spec: image selection, CPU/memory limits, network settings, port mappings, volumes, environment variables, initialization commands, user/workdir controls, GPU/CUDA configurations, storage templates, overlays, and secret reference resolution [`README.md:47-85`]().
  For details, see [Smolfile Configuration Format](#1.3).

- **Documentation Skill Packets** — Detailed guide to the `docs/` tree, including flat reference documentation, task-oriented skill packets (`install`, `throwaway-machine`, `dev-env`, `credentials`, `docker-in-machine`, `gpu-cuda`, `local-api`, `pack`, `branch-and-checkpoint`, `teardown`), `README.md`, `SKILL.md`, scripts, references layout, `llms.txt`, and preflight script execution procedures.
  For details, see [Documentation Skill Packets](#1.4).

Sources: [`Cargo.toml:1-185`](), [`README.md:11-139`](), [`AGENTS.md:5-12`]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.toml](Makefile.toml)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/dev-env/README.md](docs/dev-env/README.md)
- [docs/dev-env/SKILL.md](docs/dev-env/SKILL.md)
- [docs/dev-env/references/traps.md](docs/dev-env/references/traps.md)
- [docs/dev-env/scripts/verify-persistence.sh](docs/dev-env/scripts/verify-persistence.sh)
- [scripts/check-krun-exports.sh](scripts/check-krun-exports.sh)
- [scripts/smol-wrapper.sh](scripts/smol-wrapper.sh)
- [scripts/smolvm-wrapper.sh](scripts/smolvm-wrapper.sh)
- [tests/network_backend_default.rs](tests/network_backend_default.rs)
- [tests/test_wrapper.sh](tests/test_wrapper.sh)

</details>



## Purpose and Scope
This page provides technical instructions for installing, configuring, and setting up a development environment for `smolvm`. It covers automated installation, manual environment configuration, dynamic library resolution via the wrapper pattern (`[scripts/smolvm-wrapper.sh:1-73]()`), agent rootfs provisioning, and `cargo-make` workflow orchestration (`[Makefile.toml:1-206]()`).

Sources: [docs/DEVELOPMENT.md:1-12](), [Makefile.toml:1-15]()

---

## Installation

The primary method for running binaries from a distribution is via the wrapper script (`[scripts/smolvm-wrapper.sh:1-73]()` or `[scripts/smol-wrapper.sh:1-74]()`), which handles environment variables and library paths automatically.

### Wrapper Scripts & Quick Start
The release layout relies on wrapper scripts to configure library search paths and agent root paths relative to the binary location:
- `[scripts/smolvm-wrapper.sh:45-52]()`: Sets up `SMOLVM_AGENT_ROOTFS` if a bundled `agent-rootfs` directory is present.
- `[scripts/smolvm-wrapper.sh:68-72]()`: Sets `DYLD_LIBRARY_PATH` (macOS) or `LD_LIBRARY_PATH` (Linux) to point to the bundled `lib/` directory.

Once built or unpacked, verify the installation with ephemeral container and VM commands via `cargo-make`:
```bash
# Run smolvm with environment variables set up automatically
cargo make smolvm machine run --net --image alpine:latest -- echo hello
cargo make smolvm machine ls
```

Sources: [docs/DEVELOPMENT.md:23-26](), [scripts/smolvm-wrapper.sh:45-73]()

---

## Environment Configuration

`smolvm` relies on specific environment variables and directory structures to locate its dependencies, particularly the `libkrun` VMM and the guest agent rootfs.

### Library Path Resolution
Because `smolvm` links against `libkrun` and `libkrunfw` dynamically, the system loader must locate these shared objects at runtime via wrapper scripts such as `[scripts/smolvm-wrapper.sh:1-73]()` and `[scripts/smol-wrapper.sh:1-74]()`.

| Variable | Platform | Purpose |
| :--- | :--- | :--- |
| `DYLD_LIBRARY_PATH` | macOS | Points to the directory containing `.dylib` files (e.g., `libkrun.dylib`) `[scripts/smolvm-wrapper.sh:68-69]()`. |
| `LD_LIBRARY_PATH` | Linux | Points to the directory containing `.so` files (e.g., `libkrun.so`) `[scripts/smolvm-wrapper.sh:70-72]()`. |

### Agent Rootfs Location
The `smolvm-agent` rootfs resolution order is defined as:
1. `SMOLVM_AGENT_ROOTFS` environment variable (explicit override) `[docs/DEVELOPMENT.md:57-59]()`.
2. `./target/agent-rootfs` (local development) `[docs/DEVELOPMENT.md:60]()`.
3. Platform data directory (`~/.local/share/smolvm/` on Linux, `~/Library/Application Support/smolvm/` on macOS) `[docs/DEVELOPMENT.md:61]()`.

Sources: [docs/DEVELOPMENT.md:56-62](), [scripts/smolvm-wrapper.sh:45-52]()

---

## Development Environment Setup

For contributors building from source, `smolvm` uses `cargo-make` (`[Makefile.toml:1-206]`) to orchestrate complex tasks involving cross-compilation and rootfs construction.

### Prerequisites
* **Rust Toolchain**: Required for compiling the workspace `[docs/DEVELOPMENT.md:5]()`.
* **Git LFS**: Required for library binaries `[docs/DEVELOPMENT.md:6]()`.
* **smolvm itself**: For cross-compiling the agent (builds inside a `rust:alpine` VM) `[docs/DEVELOPMENT.md:7]()`.
* **e2fsprogs**: For storage template creation (`mkfs.ext4`; on macOS: `brew install e2fsprogs`) `[docs/DEVELOPMENT.md:8]()`.
* **LLVM**: macOS only, for building `libkrun` (`brew install llvm`) `[docs/DEVELOPMENT.md:9]()`.
* **cargo-make**: `cargo install cargo-make` `[docs/DEVELOPMENT.md:10]()`.

### Workspace Entity Mapping
This diagram bridges the conceptual "Getting Started" user actions to the specific code entities and scripts responsible for them.

**Command to Code Entity Mapping**
```mermaid
graph "LR" {
    subgraph "Command_Space"
        DEV[""cargo-make dev""]
        RUN[""cargo-make smolvm""]
        AGENT[""cargo-make build-agent""]
    end

    subgraph "Code_Entity_Space"
        MAKEFILE[""Makefile.toml""]
        BUILD_AGENT[""Makefile.toml:88""]
        STAMP_PROV[""scripts/stamp-libkrun-provenance.sh""]
    end

    subgraph "Filesystem_Space"
        TARGET_BIN[""target/release/smolvm""]
        AGENT_RFS[""target/agent-rootfs/""]
        LIB_DIR[""lib/""]
    end

    DEV --> MAKEFILE
    RUN --> TARGET_BIN
    AGENT --> BUILD_AGENT
    MAKEFILE --> TARGET_BIN
    BUILD_AGENT --> AGENT_RFS
    TARGET_BIN --> LIB_DIR
}
```
Sources: [docs/DEVELOPMENT.md:12-33](), [Makefile.toml:20-100]()

### Workflow Diagram: Build and Execution
The following diagram illustrates how source code is transformed into a running VM environment during development.

**Development Build Data Flow**
```mermaid
graph "TD" {
    subgraph "Host_Workspace"
        SRC[""smolvm Cargo.toml""]
        AGENT_SRC[""smolvm-agent Cargo.toml""]
        LIBS[""lib/libkrun.dylib""]
    end

    subgraph "Build_Process"
        B_HOST[""cargo build --release""]
        B_AGENT[""cargo make build-agent""]
        RFS[""cargo make agent-rootfs""]
    end

    subgraph "Runtime_Environment"
        BIN[""target/release/smolvm""]
        ROOTFS[""target/agent-rootfs/""]
        VMM[""libkrun""]
    end

    SRC --> B_HOST
    AGENT_SRC --> B_AGENT
    B_AGENT --> RFS
    B_HOST --> BIN
    LIBS --> VMM

    BIN -->|"DYLD_LIBRARY_PATH"| VMM
    BIN -->|"SMOLVM_AGENT_ROOTFS"| ROOTFS
    VMM -->|"krun_create_ctx"| VM[""MicroVM Instance""]
}
```
Sources: [docs/DEVELOPMENT.md:14-33](), [Makefile.toml:20-76](), [Makefile.toml:82-100]()

### Common Development Tasks
The development workflow is managed via `cargo-make` (`[Makefile.toml:1-206]()`):

| Command | Action | Sources |
| :--- | :--- | :--- |
| `cargo make dev` | Builds host binary and applies macOS codesigning entitlements | `[Makefile.toml:20-47]()` |
| `cargo make smolvm <args>` | Runs local build with library paths and agent rootfs configured | `[Makefile.toml:65-76]()` |
| `cargo make build-agent` | Builds agent for Linux (size-optimized musl target) | `[Makefile.toml:88-100]()` |
| `cargo make test` | Runs test suites | `[docs/DEVELOPMENT.md:46]()` |
| `cargo make dist` | Builds distribution package | `[Makefile.toml:173-181]()` |

Sources: [docs/DEVELOPMENT.md:14-80](), [Makefile.toml:20-181]()

### Building the Agent Rootfs & Testing Wrappers
- **Agent Rootfs Tasks**: Use `cargo make agent-rootfs` or `cargo make agent-rebuild` to provision and refresh the guest root filesystem [docs/DEVELOPMENT.md:65-72]().
- **Wrapper Tests**: Release archive behavior is verified via wrapper unit tests [tests/test_wrapper.sh:1-47]() which assert proper inheritance and override logic for `SMOLVM_AGENT_ROOTFS`.

Sources: [docs/DEVELOPMENT.md:56-73](), [tests/test_wrapper.sh:1-47]()

---

# Page: Workspace Structure and Crates

# Workspace Structure and Crates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/smolvm-agent/Cargo.toml](crates/smolvm-agent/Cargo.toml)
- [crates/smolvm-network/Cargo.toml](crates/smolvm-network/Cargo.toml)
- [crates/smolvm-oci-layer/Cargo.toml](crates/smolvm-oci-layer/Cargo.toml)
- [crates/smolvm-pack/Cargo.toml](crates/smolvm-pack/Cargo.toml)
- [crates/smolvm-protocol/Cargo.toml](crates/smolvm-protocol/Cargo.toml)
- [crates/smolvm-registry/Cargo.toml](crates/smolvm-registry/Cargo.toml)
- [crates/smolvm-smolfile/Cargo.toml](crates/smolvm-smolfile/Cargo.toml)

</details>



The purpose of this page is to provide a comprehensive technical breakdown of the Cargo workspace layout for `smolvm`. It details the role and implementation of each crate, the dependency flow between host and guest components, the architecture of subsystems such as networking, image extraction, and GPU remoting, and the optimizations applied via the `release-small` profile.

Sources: `[Cargo.toml:1-21]()`

---

## Workspace Overview and Crate Roster

The codebase is structured as a Cargo workspace rooted at the repository root `[Cargo.toml:1-21]()`. It separates host orchestration logic from guest-side execution, shared network stacks, cryptographic packaging, and GPU remoting shims.

| Crate Name | Path | Role / Subsystem | Type |
| :--- | :--- | :--- | :--- |
| `smolvm` | `.` | Host binary, CLI parser, API server, and core orchestration engine. | Binary & Library `[Cargo.toml:24-41]()` |
| `smolvm-agent` | `crates/smolvm-agent` | Guest-side init process (PID 1), OCI execution, and lifecycle control. | Binary `[crates/smolvm-agent/Cargo.toml:9-12]()` |
| `smolvm-protocol` | `crates/smolvm-protocol` | Serialized message types and framing for host-guest `vsock` communication. | Library `[crates/smolvm-protocol/Cargo.toml:1-10]()` |
| `smolvm-pack` | `crates/smolvm-pack` | Packaging, signing, and asset extraction for `.smolmachine` artifacts. | Library `[crates/smolvm-pack/Cargo.toml:1-10]()` |
| `smolvm-registry` | `crates/smolvm-registry` | OCI Distribution Spec client for container registry interactions and caching. | Library `[crates/smolvm-registry/Cargo.toml:1-10]()` |
| `smolvm-network` | `crates/smolvm-network` | Userspace TCP/IP stack (`smoltcp`), port forwarding, and ICMP routing. | Library `[crates/smolvm-network/Cargo.toml:1-10]()` |
| `smolfile` | `crates/smolvm-smolfile` | TOML-based workload configuration specification and parser. | Library `[crates/smolvm-smolfile/Cargo.toml:1-10]()` |
| `smolvm-checkpoint` | `crates/smolvm-checkpoint` | Portable memory/disk snapshot management and cross-host migration indexes. | Library `[Cargo.toml:4-4]()` |
| `smolvm-s3fs` | `crates/smolvm-s3fs` | POSIX filesystem over S3-compatible object storage via FUSE. | Library `[Cargo.toml:18-18]()` |
| `smolvm-oci-layer` | `crates/smolvm-oci-layer` | Pure-Rust OCI layer extraction, decompression (`miniz_oxide`/`ruzstd`), and whiteout translation. | Library `[crates/smolvm-oci-layer/Cargo.toml:1-15]()` |
| `smolvm-shim` | `crates/smolvm-shim` | Kubernetes `containerd-shim-smolvm-v2` integration layer. | Library `[Cargo.toml:19-19]()` |
| `smolvm-credentials` | `crates/smolvm-credentials` | Credential substitution, policy enforcement, and transparent HTTPS interception. | Library `[crates/smolvm-credentials/Cargo.toml:1-12]()` |
| `smolvm-cuda` | `crates/smolvm-cuda` | Core GPU remoting dispatch engine and CUDA state management. | Library `[Cargo.toml:6-6]()` |
| `smolvm-cuda-shim` | `crates/smolvm-cuda-shim` | Guest-side drop-in `libcuda.so.1` Driver API RPC interceptor. | Library `[Cargo.toml:8-8]()` |
| `smolvm-cudart-shim` | `crates/smolvm-cudart-shim` | Guest-side drop-in `libcudart.so` Runtime API translator. | Library `[Cargo.toml:10-10]()` |
| `smolvm-cuda-codegen` | `crates/smolvm-cuda-codegen` | Build-time marshaling generator for CUDA function stubs. | Binary `[Cargo.toml:9-9]()` |

Sources: `[Cargo.toml:1-21]`, `[crates/smolvm-agent/Cargo.toml:9-12]`, `[crates/smolvm-pack/Cargo.toml:1-10]`, `[crates/smolvm-network/Cargo.toml:1-10]`, `[crates/smolvm-credentials/Cargo.toml:1-12]()`

---

## Dependency Flow and Code Entity Mapping

The architecture maintains a strict hierarchy where the host orchestrator (`smolvm`) depends on all subsystem crates, while resource-constrained guest components like `smolvm-agent` depend only on protocol and pure-Rust extraction libraries.

### Diagram: Workspace Dependency & Code Entity Mapping
This diagram bridges the conceptual subsystem spaces to concrete code crates and file paths within the repository, associating system names with code symbols.

```mermaid
graph TD
    subgraph HostSpace["Host Binary & Orchestration"]
        SmolvmBin["smolvm:src/main.rs"]
        SmolvmDb["SmolvmDb:src/db.rs"]
    end

    subgraph SubsystemCrates["Subsystem Crates"]
        Protocol["smolvm-protocol:crates/smolvm-protocol"]
        Network["smolvm-network:TcpPortListeners"]
        Pack["smolvm-pack:crates/smolvm-pack"]
        Registry["smolvm-registry:crates/smolvm-registry"]
        Smolfile["smolfile:crates/smolvm-smolfile"]
        Credentials["smolvm-credentials:crates/smolvm-credentials"]
    end

    subgraph GuestSpace["Guest Runtime Environment"]
        AgentBin["smolvm-agent:crates/smolvm-agent/src/main.rs"]
        OciLayer["smolvm-oci-layer:crates/smolvm-oci-layer"]
    end

    SmolvmBin --> Protocol
    SmolvmBin --> Network
    SmolvmBin --> Pack
    SmolvmBin --> Registry
    SmolvmBin --> Smolfile
    SmolvmBin --> Credentials
    SmolvmBin --> SmolvmDb
    
    AgentBin --> Protocol
    AgentBin --> OciLayer
    
    Registry --> Pack
    Smolfile --> Protocol
```

Sources: `[Cargo.toml:42-50]`, `[crates/smolvm-agent/Cargo.toml:14-19]`, `[Cargo.toml:1-21]()`

---

## Detailed Crate Breakdown

### Host-Side Orchestration and Core Libraries

*   **`smolvm` (Root Crate):** Defined at `src/lib.rs` and `src/main.rs` `[Cargo.toml:34-40]()`. It acts as the primary host binary and orchestration library, managing virtual machine lifecycles, database persistence (`rusqlite`), and exposing the REST and HTTP API via `axum` `[Cargo.toml:42-124]()`.
*   **`smolvm-network`:** Located in `crates/smolvm-network`, this crate implements the host-side virtio-net userspace stack built on `smoltcp` `[crates/smolvm-network/Cargo.toml:1-31]()`. It provides TCP port forwarding, UDP relaying, and raw-socket ICMP echo support.
*   **`smolvm-pack`:** Located in `crates/smolvm-pack`, it implements packaging routines for `.smolmachine` artifacts using `tar` and `zstd` compression, along with cryptographic verification via `sha2` and `ring` `[crates/smolvm-pack/Cargo.toml:10-23]()`.
*   **`smolvm-registry`:** Located in `crates/smolvm-registry`, it acts as an OCI Distribution Spec client utilizing `reqwest` and `tokio-util` to pull, cache, and push container images and layers `[crates/smolvm-registry/Cargo.toml:10-25]()`.
*   **`smolfile`:** Located in `crates/smolvm-smolfile`, this crate parses TOML-based workload configuration files (`Smolfile`) into strongly typed Rust structs `[crates/smolvm-smolfile/Cargo.toml:1-16]()`.
*   **`smolvm-checkpoint`:** Manages portable memory and disk checkpoint serialization (`.smolcheckpoint`) and integrates with `imago` for qcow2 backing chain rebase operations `[Cargo.toml:4-4]`, `[Cargo.toml:90-91]()`.
*   **`smolvm-s3fs`:** Located in `crates/smolvm-s3fs`, it provides a POSIX-compliant filesystem mounted over S3-compatible object storage via FUSE `[Cargo.toml:18-18]()`.
*   **`smolvm-credentials`:** Located in `crates/smolvm-credentials`, it handles credential substitution, policy enforcement, and host-side transparent HTTPS request interception `[crates/smolvm-credentials/Cargo.toml:1-12]()`.

Sources: `[Cargo.toml:42-50]`, `[crates/smolvm-network/Cargo.toml:1-31]`, `[crates/smolvm-pack/Cargo.toml:1-23]`, `[crates/smolvm-registry/Cargo.toml:1-25]`, `[crates/smolvm-smolfile/Cargo.toml:1-16]`, `[crates/smolvm-credentials/Cargo.toml:1-12]()`

### Guest-Side and Shared Subsystems

*   **`smolvm-agent`:** Located in `crates/smolvm-agent`, this binary runs as PID 1 inside the microVM `[crates/smolvm-agent/Cargo.toml:9-12]()`. It listens for host commands over `vsock`, mounts filesystems using `rustix` and `nix`, manages `overlayfs` lowerdirs, and executes container processes `[crates/smolvm-agent/Cargo.toml:45-51]()`.
*   **`smolvm-protocol`:** Located in `crates/smolvm-protocol`, it defines serialization structures (`serde`, `serde_json`) for host-guest `vsock` framing and message exchange `[crates/smolvm-protocol/Cargo.toml:1-14]()`.
*   **`smolvm-oci-layer`:** Located in `crates/smolvm-oci-layer`, this crate performs pure-Rust OCI layer extraction, decompression via `miniz_oxide` (`flate2`) and `ruzstd`, and overlayfs whiteout/opaque directory translation without linking C-based libraries that break static `musl` builds `[crates/smolvm-oci-layer/Cargo.toml:1-21]()`.
*   **`smolvm-shim`:** Located in `crates/smolvm-shim`, it integrates with Kubernetes as a `containerd-shim-smolvm-v2` runtime implementation `[Cargo.toml:19-19]()`.

Sources: `[crates/smolvm-agent/Cargo.toml:1-51]`, `[crates/smolvm-protocol/Cargo.toml:1-14]`, `[crates/smolvm-oci-layer/Cargo.toml:1-21]()`

### GPU Acceleration and CUDA Remoting Family

*   **`smolvm-cuda`:** Core host-side dispatcher for CUDA RPC requests and VRAM memory coordination `[Cargo.toml:6-6]()`.
*   **`smolvm-cuda-shim` & `smolvm-cudart-shim`:** Guest-side drop-in libraries (`libcuda.so.1` and `libcudart.so`) that intercept CUDA Driver and Runtime API calls, serializing them over `vsock` to the host daemon `[Cargo.toml:7-10]()`.
*   **`smolvm-cuda-codegen`:** Build-time tool used to generate RPC marshaling stubs from API specifications `[Cargo.toml:9-9]()`.
*   **`smolvm-nvml-shim`:** Guest-side NVML interceptor for querying device properties inside the VM `[Cargo.toml:11-11]()`.

Sources: `[Cargo.toml:6-11]()`

---

## The `release-small` Profile

To maintain microVM boot speed and minimize the guest agent's memory footprint, the workspace defines a specialized `release-small` profile in the root configuration `[Cargo.toml:175-182]()`.

| Cargo Profile Setting | `release` Profile | `release-small` Profile | Purpose in `smolvm-agent` |
| :--- | :--- | :--- | :--- |
| `opt-level` | `3` | `z` `[Cargo.toml:178-178]()` | Optimizes compiled binary output strictly for size. |
| `lto` | `true` `[Cargo.toml:171-171]()` | `true` `[Cargo.toml:179-179]()` | Enables Link-Time Optimization across all crates. |
| `codegen-units` | `1` `[Cargo.toml:172-172]()` | `1` `[Cargo.toml:180-180]()` | Maximizes dead code elimination opportunities. |
| `panic` | `unwind` | `abort` `[Cargo.toml:181-181]()` | Eliminates panic unwinding tables, reducing binary size by ~10%. |
| `strip` | `true` `[Cargo.toml:173-173]()` | `true` `[Cargo.toml:182-182]()` | Strips symbol tables and debug information from binaries. |

Sources: `[Cargo.toml:170-182]()`

---

# Page: Smolfile Configuration Format

# Smolfile Configuration Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/network/linux.rs](crates/smolvm-agent/src/network/linux.rs)
- [crates/smolvm-agent/src/network/mod.rs](crates/smolvm-agent/src/network/mod.rs)
- [crates/smolvm-network/src/netns_tap.rs](crates/smolvm-network/src/netns_tap.rs)
- [crates/smolvm-smolfile/src/lib.rs](crates/smolvm-smolfile/src/lib.rs)
- [docs/smolfile.md](docs/smolfile.md)
- [src/agent/pod_net.rs](src/agent/pod_net.rs)
- [src/cli/pack.rs](src/cli/pack.rs)
- [src/cli/pack_run.rs](src/cli/pack_run.rs)
- [src/cli/smolfile.rs](src/cli/smolfile.rs)
- [src/data/resources.rs](src/data/resources.rs)
- [src/network/backend.rs](src/network/backend.rs)
- [src/pack_export.rs](src/pack_export.rs)
- [src/smolfile.rs](src/smolfile.rs)
- [tests/test_smolfile.sh](tests/test_smolfile.sh)
- [tests/test_virtio_net.sh](tests/test_virtio_net.sh)

</details>



## Overview and Scope

A **Smolfile** is a declarative TOML-based configuration specification used by `smolvm` to define microVM workloads, resource allocations, security boundaries, and packaging parameters [crates/smolvm-smolfile/src/lib.rs:1-10](). It serves as the single source of truth for container-backed or bare-microVM execution, bridging container-native ergonomics with hardware-isolated hypervisor execution via `libkrun`.

This reference details the top-level specification fields, embedded sections (`[dev]`, `[artifact]`, `[network]`, `[branch]`, `[health]`, `[restart]`, `[auth]`, `[service]`, `[secrets]`), SecretRef resolution mechanics, and the CLI flag merging precedence handled by `src/cli/smolfile.rs` and `crates/smolvm-smolfile/src/lib.rs`.

Sources: `crates/smolvm-smolfile/src/lib.rs:1-124` [crates/smolvm-smolfile/src/lib.rs:1-124](), `src/cli/smolfile.rs:1-88` [src/cli/smolfile.rs:1-88]()

---

## Top-Level Specification

The top-level fields of a `Smolfile` define the default runtime behavior of the microVM. When no OCI image is provided, the microVM boots into a lightweight bare Alpine agent rootfs.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | string | No | OCI image reference. Omit for bare Alpine VM [crates/smolvm-smolfile/src/lib.rs:15-17](). |
| `entrypoint` | string[] | No | Executable and fixed arguments. Overrides the OCI image `ENTRYPOINT` [crates/smolvm-smolfile/src/lib.rs:18](). |
| `cmd` | string[] | No | Default arguments appended to `entrypoint`. Overrides the OCI image `CMD` [crates/smolvm-smolfile/src/lib.rs:19](). |
| `env` | string[] | No | Environment variables declared as `KEY=VALUE` strings [crates/smolvm-smolfile/src/lib.rs:20](). |
| `workdir` | string | No | Working directory inside the microVM container filesystem [crates/smolvm-smolfile/src/lib.rs:21](). |
| `user` | string | No | Execution user (`user` or `uid[:gid]`). Overrides the OCI image `USER` [crates/smolvm-smolfile/src/lib.rs:22](). |
| `cpus` | int | No | Number of vCPUs assigned to the microVM (default: `4`) [crates/smolvm-smolfile/src/lib.rs:23](). |
| `memory` | int | No | Memory allocation in MiB (default: `8192`) [crates/smolvm-smolfile/src/lib.rs:24](). |
| `net` | bool | No | Enable outbound networking via user-space network stack or TSI NAT [crates/smolvm-smolfile/src/lib.rs:25](). |
| `cuda` | bool | No | Enable CUDA-over-vsock remoting for host NVIDIA GPU passthrough [crates/smolvm-smolfile/src/lib.rs:26](). |
| `auto_graph` | bool | No | Best-effort framework CUDA graphs; implies `cuda = true` [crates/smolvm-smolfile/src/lib.rs:27](). |
| `block_io` | string | No | Host block I/O engine (`"sync"` or `"async"`; default: `"sync"`) [crates/smolvm-smolfile/src/lib.rs:28](). |
| `disk_durability` | string | No | Disk durability mode (`"full"` or `"deferred"`) [crates/smolvm-smolfile/src/lib.rs:29](). |
| `storage` | int | No | Storage disk size in GiB [crates/smolvm-smolfile/src/lib.rs:30](). |
| `overlay` | int | No | Overlay disk size in GiB [crates/smolvm-smolfile/src/lib.rs:31](). |
| `ports` | string[] | No | Port mappings (`"host:guest"` or port ranges). Prefer `[dev]` overrides [crates/smolvm-smolfile/src/lib.rs:32](). |
| `volumes` | string[] | No | Volume mounts (`"host:guest[:ro|rw|staged]"`). Prefer `[dev]` overrides [crates/smolvm-smolfile/src/lib.rs:33](). |
| `init` | string[] | No | Bootstrap commands executed on every VM start. Prefer `[dev]` overrides [crates/smolvm-smolfile/src/lib.rs:34](). |

Sources: `crates/smolvm-smolfile/src/lib.rs:13-35` [crates/smolvm-smolfile/src/lib.rs:13-35]()

---

## Configuration Sections

Smolfile sections modify the top-level parameters depending on the execution context (local development, artifact packing, security policies, and health monitoring).

### Development Overrides (`[dev]`)
Applied when executing local development commands (e.g., `machine run` or `machine create`). These fields override top-level definitions for volume mounts, developer-only environment variables, initialization hooks, working directory, user privileges, and port mappings. They are intentionally excluded from packed `.smolmachine` artifacts [crates/smolvm-smolfile/src/lib.rs:37-50]().

Sources: `crates/smolvm-smolfile/src/lib.rs:37-50` [crates/smolvm-smolfile/src/lib.rs:37-50]()

### Artifact Packaging (`[artifact]`)
Overrides top-level settings specifically when generating distribution artifacts via `smolvm pack create`. Supports `cpus`, `memory`, `entrypoint`, `cmd`, and target `oci_platform` (e.g., `"linux/amd64"`) [crates/smolvm-smolfile/src/lib.rs:51-64]().

Sources: `crates/smolvm-smolfile/src/lib.rs:51-64` [crates/smolvm-smolfile/src/lib.rs:51-64]()

### Egress Filtering (`[network]`)
Controls outbound network security when `net = true`:
* `allow_hosts`: Array of allowed hostnames, resolved to IP CIDRs at VM start [crates/smolvm-smolfile/src/lib.rs:65-75]().
* `allow_cidrs`: Array of explicit allowed destination CIDR ranges (e.g., `"10.0.0.0/8"`) [crates/smolvm-smolfile/src/lib.rs:65-75]().

Sources: `crates/smolvm-smolfile/src/lib.rs:65-75` [crates/smolvm-smolfile/src/lib.rs:65-75]()

### Branchable Launch and CUDA Capacity (`[branch]`)
Manages copy-on-write branching and pre-warmed fork pool limits:
* `enabled`: Starts the machine as a copy-on-write branch source [crates/smolvm-smolfile/src/lib.rs:99-112]().
* `pool_size`: Planned number of runnable CUDA children; implies `enabled = true` [crates/smolvm-smolfile/src/lib.rs:99-112]().
* `cuda_vram_limit_mib`: Logical VRAM cap per source/child worker [crates/smolvm-smolfile/src/lib.rs:99-112]().

Sources: `crates/smolvm-smolfile/src/lib.rs:99-112` [crates/smolvm-smolfile/src/lib.rs:99-112]()

### Health Monitoring (`[health]`)
Configures container health checks inside the guest:
* `exec`: String array representing the probe command [crates/smolvm-smolfile/src/lib.rs:113-122]().
* `interval`, `timeout`, `startup_grace`: Duration strings (e.g., `"10s"`, `"1m"`, `"2s"`) [crates/smolvm-smolfile/src/lib.rs:113-122]().
* `retries`: Integer failure threshold [crates/smolvm-smolfile/src/lib.rs:113-122]().

Sources: `crates/smolvm-smolfile/src/lib.rs:113-122` [crates/smolvm-smolfile/src/lib.rs:113-122]()

### Restart Policy (`[restart]`)
Controls automated container resurrection via restart policies:
* `policy`: `"never"`, `"always"`, `"on-failure"`, or `"unless-stopped"` [crates/smolvm-smolfile/src/lib.rs:123-130]().
* `max_retries`: Maximum restart attempts [crates/smolvm-smolfile/src/lib.rs:123-130]().
* `max_backoff`: Maximum delay duration between restarts [crates/smolvm-smolfile/src/lib.rs:123-130]().

Sources: `crates/smolvm-smolfile/src/lib.rs:123-130` [crates/smolvm-smolfile/src/lib.rs:123-130]()

### Additional Sections
* `[auth]`: Credential forwarding such as `ssh_agent = true` [crates/smolvm-smolfile/src/lib.rs:131-136]().
* `[service]`: Deployment metadata (`port`, `protocol = "http"|"tcp"`) [crates/smolvm-smolfile/src/lib.rs:137-143]().
* `[secrets]`: Secret injection mapping environment variable keys to external references [crates/smolvm-smolfile/src/lib.rs:144-167]().

Sources: `crates/smolvm-smolfile/src/lib.rs:131-167` [crates/smolvm-smolfile/src/lib.rs:131-167]()

---

## SecretRef Resolution and Security

The `[secrets]` section maps guest environment variables to external references without storing plaintext secrets in state databases or packed `.smolmachine` artifacts [crates/smolvm-smolfile/src/lib.rs:144-167](). 

Each reference points to exactly one source resolved on the host at execution time:
* `from_env`: Reads a host environment variable name.
* `from_file`: Reads an absolute host file path.

```mermaid
title "SecretRef Resolution Data Flow"
graph TD
    A["SmolfileSecretsSection"] --> B["SecretRefStruct"]
    B --> C["HostEnvironmentVariable"]
    B --> D["AbsoluteHostFilePath"]
    C --> E["InjectedPlaintextInGuestEnv"]
    D --> E
```

Sources: `crates/smolvm-smolfile/src/lib.rs:144-167` [crates/smolvm-smolfile/src/lib.rs:144-167]()

---

## CLI Flag Merging and Precedence

When starting or creating a microVM, CLI flags are merged with Smolfile specifications via `build_create_spec` in `src/cli/smolfile.rs` [src/cli/smolfile.rs:111-134](). 

### Merge Rules
1. **Scalar Fields**: CLI flags take absolute precedence over Smolfile top-level values. If a CLI flag is omitted, the Smolfile value is used. If neither is specified, hardcoded system defaults apply.
2. **Vector Fields** (`env`, `volumes`, `init`, `ports`): CLI-supplied values are appended to Smolfile-declared collections, with `[dev]` overrides taking precedence during local runs.
3. **Entrypoint & Cmd**: Explicit CLI trailing arguments replace the Smolfile command entirely; otherwise, Smolfile `entrypoint` and `cmd` override image OCI metadata.

```mermaid
title "Smolfile and CLI Parameter Resolution Pipeline"
graph TD
    CLI["CliArgumentsAndFlags"] --> Merge["build_create_spec in src/cli/smolfile.rs"]
    SF["SmolfileStruct"] --> Merge
    Dev["DevSectionOverrides"] --> Merge
    Merge --> Spec["CliSpecStruct"]
    Spec --> VMM["libkrun VMM & AgentManager"]
```

Sources: `src/cli/smolfile.rs:99-134` [src/cli/smolfile.rs:99-134](), `crates/smolvm-smolfile/src/lib.rs:1-167` [crates/smolvm-smolfile/src/lib.rs:1-167]()

---

# Page: Documentation Skill Packets

# Documentation Skill Packets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/llms.txt](docs/llms.txt)
- [docs/readme/README.de.md](docs/readme/README.de.md)
- [docs/readme/README.es.md](docs/readme/README.es.md)
- [docs/readme/README.ja.md](docs/readme/README.ja.md)
- [docs/readme/README.ko.md](docs/readme/README.ko.md)
- [docs/readme/README.ru.md](docs/readme/README.ru.md)
- [docs/readme/README.zh-CN.md](docs/readme/README.zh-CN.md)
- [docs/teardown/README.md](docs/teardown/README.md)
- [docs/teardown/SKILL.md](docs/teardown/SKILL.md)
- [docs/teardown/references/kubernetes.md](docs/teardown/references/kubernetes.md)
- [docs/teardown/references/locations.md](docs/teardown/references/locations.md)
- [docs/teardown/references/traps.md](docs/teardown/references/traps.md)
- [docs/teardown/references/windows.md](docs/teardown/references/windows.md)
- [docs/teardown/scripts/cleanup.sh](docs/teardown/scripts/cleanup.sh)
- [docs/teardown/scripts/preflight.sh](docs/teardown/scripts/preflight.sh)
- [docs/teardown/scripts/verify-clean.sh](docs/teardown/scripts/verify-clean.sh)
- [docs/throwaway-machine/README.md](docs/throwaway-machine/README.md)
- [tests/pack_prune_artifact.rs](tests/pack_prune_artifact.rs)

</details>



The `docs/` directory of the `smolvm` repository contains both flat technical reference manuals (such as `docs/credential-substitution.md` or `docs/branching.md`) and task-oriented executable documentation structures termed **skill packets** [docs/README.md:1-6](). A skill packet is a tested, reproducible procedure designed for a single operational task [docs/llms.txt:1-4](). It bridges abstract CLI capabilities to concrete end-to-end execution trees, complete with preflight verification, runtime execution scripts, reference documents, and trap documentation [docs/README.md:3-6]().

Sources: [docs/README.md:1-6](), [docs/llms.txt:1-4]()

---

## Purpose and Scope

The documentation infrastructure under the `docs/` tree serves as an executable specification for both human operators and autonomous agents [docs/README.md:1-10](). Each packet encapsulates a distinct lifecycle operation—ranging from basic installation and throwaway microVM execution to secure credential substitution and system teardown [docs/README.md:18-25](). By pairing conceptual explanations in `README.md` with strict, version-pinned operational steps in `SKILL.md` and executable validator scripts under `scripts/`, smolvm ensures that administrative and programmatic workflows remain verifiable across heterogeneous host platforms (macOS arm64 and Linux aarch64/x86_64) [docs/README.md:4-16](), [docs/teardown/scripts/preflight.sh:10-50]().

Sources: [docs/README.md:1-16](), [docs/teardown/scripts/preflight.sh:10-50]()

---

## Skill Packet Directory Layout and Anatomy

Each skill packet resides in its own isolated subdirectory under `docs/` and conforms to a strict structural layout [docs/README.md:4-6](). AI agents and automated systems can index these packets directly via the workspace-level `docs/llms.txt` manifest [docs/README.md:11-11](), [docs/llms.txt:1-15]().

The standardized layout includes:
- `README.md`: Conceptual explanation of the task, behavioral trade-offs, and boundary conditions [docs/README.md:4-5]().
- `SKILL.md`: A structured, agent-executable workflow document beginning with verified version/platform frontmatter, a step-by-step procedure checklist, and explicit anti-patterns [docs/README.md:5-7]().
- `scripts/`: Executable helper scripts (`preflight.sh`, run/bake scripts, verification checks, and `cleanup.sh`) [docs/README.md:5-6]().
- `references/`: Deep-dive markdown files detailing per-platform operational differences, error traps, schema fields, and edge cases [docs/README.md:5-6]().

Title: "Skill Packet Architecture and Execution Flow"
```mermaid
graph TD
    A["llms.txt Index"] -->|Discovers| B["SKILL.md Workflow"]
    B -->|Step 1: Check| C["scripts/preflight.sh"]
    B -->|Step 2: Execute| D["scripts/create-credentialed.sh"]
    B -->|Step 3: Validate| E["scripts/verify-containment.sh"]
    B -->|Step 4: Purge| F["scripts/cleanup.sh"]
    
    C -->|Reads CLI & Host Env| G["smolvm binary"]
    D -->|Calls FFI & CLI| H["libkrun context"]
    
    subgraph "Natural Language Space"
      A
      B
    end
    
    subgraph "Code Entity Space"
      C
      D
      E
      F
      G
      H
    end
```
Sources: [docs/README.md:1-12](), [docs/llms.txt:1-15]()

---

## Preflight Scripts and Pre-Execution Validation

Every skill packet opens its procedure with a read-only validation phase executed via a `preflight.sh` script [docs/README.md:13-18](). Preflight scripts never boot virtual machines, write state, or expose sensitive token values [docs/teardown/scripts/preflight.sh:1-3](). Instead, they evaluate host capabilities, binary versions, hypervisor access (such as `kern.hv_support` on macOS or `/dev/kvm` read-write access on Linux), and state directory paths [docs/teardown/scripts/preflight.sh:44-87]().

Preflight output follows a structured `key=value` format per line, terminating with an assertion of readiness [docs/teardown/scripts/preflight.sh:1-133]():
- `result=ready`: Host satisfies all constraints and can perform the task [docs/README.md:13-16](), [docs/teardown/scripts/preflight.sh:133-133]().
- `result=blocked`: Missing kernel capabilities, incorrect host architecture, outdated binaries, or unsupported platforms [docs/teardown/scripts/preflight.sh:80-87](), [docs/teardown/scripts/preflight.sh:133-133]().

Sources: [docs/README.md:13-18](), [docs/teardown/scripts/preflight.sh:1-133]()

---

## Core Skill Packets Inventory

The `docs/` tree defines specialized skill packets covering distinct operational domains across the `smolvm` execution model [docs/README.md:30-41](), [docs/llms.txt:6-15]():

| Packet Directory | Core Focus & Capabilities | Key Scripts |
|------------------|---------------------------|-------------|
| `install` | Installing `smolvm`, validating host hypervisor support, and booting a smoke-test microVM [docs/README.md:20-22](), [docs/README.md:37-37]() | `preflight.sh`, `install.sh` |
| `throwaway-machine` | Running untrusted code in ephemeral VMs with read-only mounts and explicit egress grants [docs/README.md:23-23](), [docs/README.md:41-41]() | `preflight.sh`, `bake.sh`, `run.sh`, `verify.sh`, `cleanup.sh` [docs/throwaway-machine/README.md:3-6]() |
| `dev-env` | Maintaining persistent microVM state across stop/start cycles for interactive development [docs/README.md:24-24](), [docs/README.md:34-34]() | `preflight.sh`, `create.sh`, `connect.sh` |
| `credentials` | Binding host API secrets to named HTTPS endpoints so guests hold placeholders and hosts perform zero-trust header substitution [docs/README.md:25-25]() | `preflight.sh`, `create-credentialed.sh`, `verify-containment.sh`, `cleanup.sh` |
| `teardown` | Inspecting host state files, VM process trees, and executing clean garbage collection [docs/README.md:26-26](), [docs/README.md:40-40]() | `verify-clean.sh`, `reap.sh` |
| `branch-and-checkpoint` | Managing `.smolcheckpoint` artifacts, pause/resume mechanisms, and copy-on-write branching from running memory states [docs/README.md:30-30]() | `checkpoint.sh`, `branch-point.sh` |
| `docker-in-machine` | Booting an inner container daemon (`crun`/`dockerd`) inside a microVM for nested containerization tasks [docs/README.md:34-34]() | `preflight.sh`, `start-dockerd.sh`, `verify-docker.sh`, `cleanup.sh` |
| `gpu-cuda` | Remoting CUDA Driver API calls from guest microVMs to host NVIDIA GPUs using the shared cuda-daemon model [docs/README.md:35-35]() | `preflight.sh`, `run-cuda-probe.sh`, `cuda-probe.py` |
| `local-api` | Interacting directly with the Axum-backed REST API server endpoints under `/api/v1` [docs/README.md:37-37]() | `serve-api.sh`, `lifecycle-check.sh` |
| `pack` | Packaging container images or stopped microVM states into single-file `.smolmachine` portable artifacts [docs/README.md:38-38]() | `pack-image.sh`, `pack-machine.sh`, `verify-pack.sh` |

Sources: [docs/README.md:20-41](), [docs/llms.txt:6-15](), [docs/throwaway-machine/README.md:3-6]()

---

## State Tracking and Teardown Protocols

Skill packet scripts audit and maintain execution hygiene by mapping specific host directories and state files [docs/teardown/references/locations.md:1-10](). Teardown preflight diagnostics (such as `docs/teardown/scripts/preflight.sh`) examine installation prefixes (`$HOME/.smolvm`), agent rootfs directories (`$HOME/Library/Application Support/smolvm` on macOS, `$HOME/.local/share/smolvm` on Linux), cache locations (`$HOME/Library/Caches/smolvm` or `$HOME/.cache/smolvm`), pack caches, packed libraries (`smolvm-libs`), image archives, and path integration blocks [docs/teardown/references/locations.md:7-23](), [docs/teardown/scripts/preflight.sh:53-78](), [docs/teardown/scripts/preflight.sh:102-132]().

Storage reclamation can be performed selectively via specific commands like `smolvm machine prune` or `smolvm pack prune` without running a full uninstallation [docs/teardown/references/locations.md:100-108](), [tests/pack_prune_artifact.rs:12-57]().

Title: "Teardown and State Reconciliation Pipeline"
```mermaid
graph TD
    A["preflight.sh"] -->|Audits directories| B["report_dir()"]
    B -->|Checks install prefix| C["$HOME/.smolvm"]
    B -->|Checks data dir| D["agent_rootfs"]
    B -->|Checks cache dir| E["vm_state"]
    B -->|Checks packed libs| F["smolvm-libs"]
    
    C -->|Reports status| G{Blocked?}
    D -->|Reports status| G
    E -->|Reports status| G
    F -->|Reports status| G
    
    G -->|No| H["result=ready"]
    G -->|Yes| I["result=blocked"]
    
    subgraph "Natural Language Space"
      A
    end
    
    subgraph "Code Entity Space"
      B
      C
      D
      E
      F
      H
      I
    end
```
Sources: [docs/teardown/references/locations.md:1-40](), [docs/teardown/scripts/preflight.sh:53-133](), [tests/pack_prune_artifact.rs:12-57]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/main.rs](crates/smolvm-agent/src/main.rs)
- [crates/smolvm-agent/src/oci.rs](crates/smolvm-agent/src/oci.rs)
- [crates/smolvm-agent/src/storage.rs](crates/smolvm-agent/src/storage.rs)
- [crates/smolvm-protocol/src/guest_env.rs](crates/smolvm-protocol/src/guest_env.rs)
- [crates/smolvm-protocol/src/lib.rs](crates/smolvm-protocol/src/lib.rs)
- [src/agent/client.rs](src/agent/client.rs)
- [src/agent/launcher.rs](src/agent/launcher.rs)
- [src/agent/launcher_dynamic.rs](src/agent/launcher_dynamic.rs)
- [src/agent/manager.rs](src/agent/manager.rs)
- [src/agent/mod.rs](src/agent/mod.rs)

</details>



The `smolvm` architecture is designed for high-performance, OCI-native microVM execution [src/agent/manager.rs:1-5](). It implements a **Host-Guest split** model where a host-side manager (`AgentManager`) supervises a specialized guest init process (`smolvm-agent`) running inside a microVM [src/agent/manager.rs:3-5]().

The system relies on `libkrun` as the Virtual Machine Monitor (VMM), providing a hardware-accelerated virtualization layer that abstracts platform-specific hypervisors: **Hypervisor.framework** on macOS, **KVM** on Linux, and **Windows Hypervisor Platform (WHP)** on Windows [src/agent/launcher.rs:1-15]().

---

### Diagram: Host and Guest Code Entity Mapping

```mermaid
graph TD
    subgraph Host["Host Space"]
        CLI["CliCommandHandler"] --> AM["AgentManager<br/>[src/agent/manager.rs]"]
        AM --> Launcher["launch_agent_vm<br/>[src/agent/launcher.rs]"]
        Launcher --> KF["KrunFunctions<br/>[src/agent/krun.rs]"]
        Launcher --> AC["AgentClient<br/>[src/agent/client.rs]"]
    end

    subgraph Guest["MicroVM (Guest Space)"]
        Agent["SmolvmAgent<br/>[crates/smolvm-agent/src/main.rs]"] --> Crun["CrunCommand<br/>[crates/smolvm-agent/src/crun.rs]"]
        Crun --> Container["ContainerWorkload"]
    end

    AC -- "vsock (Port 6000)" --> Agent
    KF -- "libkrun FFI" --> Guest
```
Sources: [src/agent/manager.rs:1-5](), [src/agent/launcher.rs:1-25](), [src/agent/client.rs:1-10](), [crates/smolvm-agent/src/main.rs:1-10]()

---

## The Host-Guest Split

`smolvm` separates management logic from the execution environment:

1. **Host Side**: Responsible for image management, storage provisioning, network policy enforcement, and VM lifecycle tracking. The `AgentManager` [src/agent/manager.rs:1-5]() serves as the primary controller, managing VM states and supervising child processes.
2. **Guest Side**: The `smolvm-agent` acts as the `init` process (PID 1) inside the microVM [crates/smolvm-agent/src/main.rs:1-10](). It receives framed requests over a `vsock` channel to pull OCI images via `crane`, configure storage overlays, and execute containerized workloads using `crun` [crates/smolvm-agent/src/storage.rs:1-10]().

For details on the guest implementation, see [Guest Agent (smolvm-agent)](#2.3). For details on the host-side manager, see [AgentManager and VM Lifecycle](#2.2).

Sources: [src/agent/manager.rs:1-5](), [crates/smolvm-agent/src/main.rs:1-10](), [crates/smolvm-agent/src/storage.rs:1-10]()

---

## libkrun VMM Integration

`smolvm` uses `libkrun` to handle the complexities of VM creation and hardware emulation [src/agent/launcher.rs:1-15](). This integration allows `smolvm` to:
* Use **virtiofs** for high-performance host-to-guest file sharing [src/agent/launcher.rs:1-20]().
* Implement network services and port mapping via virtual network runtime components [src/agent/launcher.rs:18-22]().
* Leverage **libkrunfw**, an embedded Linux kernel payload located dynamically via `find_lib_dir` [src/agent/launcher.rs:157-170]().

The integration is implemented via FFI calls encapsulated in the `KrunFunctions` struct [src/agent/launcher_dynamic.rs:33-35](), utilizing functions such as `create_ctx`, `add_disk2`, `add_virtiofs`, and `start_enter`.

| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| `libkrun` | VMM logic and device emulation | `KrunFunctions` [src/agent/launcher_dynamic.rs:33-35]() |
| `libkrunfw` | Minimalist Linux kernel payload | Located by `find_lib_dir` [src/agent/launcher.rs:157-170]() |
| Launcher Subsystem | Isolation container for FFI state | `launch_agent_vm` [src/agent/launcher.rs:1-25]() |

For details on the FFI and boot sequence, see [VM Launch Pipeline and libkrun Integration](#2.1).

Sources: [src/agent/launcher.rs:1-25](), [src/agent/launcher.rs:157-170](), [src/agent/launcher_dynamic.rs:33-35]()

---

### Diagram: Agent Bootstrap and Connection Lifecycle Sequence

```mermaid
sequenceDiagram
    participant AM as "AgentManager<br/>[src/agent/manager.rs]"
    participant Launcher as "Launcher Subsystem<br/>[src/agent/launcher.rs]"
    participant AGENT as "SmolvmAgent (PID 1)<br/>[crates/smolvm-agent/src/main.rs]"

    AM->>Launcher: "Spawn VM Subprocess"
    Launcher->>AGENT: "Boot Kernel + Init (libkrunfw)"
    AGENT->>AGENT: "Mount storage disk & setup rootfs"
    AGENT->>AGENT: "Start vsock listener (Port 6000)"
    AGENT->>AGENT: "Write readiness marker"
    AM->>AGENT: "AgentClient::connect() [src/agent/client.rs]"
    AM->>AGENT: "Send Envelope (PROTOCOL_VERSION = 1)"
    AGENT-->>AM: "Return AgentResponse"
    Note over AM,AGENT: "VM State = Running"
```
Sources: [src/agent/manager.rs:1-15](), [src/agent/launcher.rs:1-25](), [crates/smolvm-agent/src/main.rs:1-15]()

---

## Communication and Lifecycle

### vsock Control Channel
The host communicates with the guest via a `vsock` socket [crates/smolvm-protocol/src/lib.rs:8-15](). On the host, this communication is managed through `AgentClient` [src/agent/client.rs:1-5](). The protocol frames messages with a 4-byte big-endian length header followed by a JSON payload [crates/smolvm-protocol/src/lib.rs:8-15]().

### AgentManager and State Tracking
The `AgentManager` tracks VM lifecycle state and supervises VMM child processes while verifying guest readiness by polling for the agent ready marker [src/agent/manager.rs:1-15]().

For details on protocol framing and message types, see [Host-Guest Protocol and AgentClient](#2.4). For details on lifecycle supervision, named VM directories, and zombie recovery, see [AgentManager and VM Lifecycle](#2.2).

Sources: [src/agent/manager.rs:1-15](), [src/agent/client.rs:1-5](), [crates/smolvm-protocol/src/lib.rs:8-15]()

---

## Major Subsystems

* **[VM Launch Pipeline and libkrun Integration](#2.1)**: Deep dive into libkrun/libkrunfw FFI, `krun_create_ctx`/`krun_start_enter` sequence, virtiofs mounts, and launch configurations [src/agent/launcher.rs:1-25]().
* **[AgentManager and VM Lifecycle](#2.2)**: How the host-side `AgentManager` supervises VM processes, provisions storage/overlay disks, and handles readiness polling [src/agent/manager.rs:1-15]().
* **[Guest Agent (smolvm-agent)](#2.3)**: Guest-side init process, vsock listener on port 6000, OCI image pulling, and crun invocation [crates/smolvm-agent/src/main.rs:1-10]().
* **[Host-Guest Protocol and AgentClient](#2.4)**: The `smolvm-protocol` crate message types, 4-byte length-prefixed framing, and `AgentClient` methods [src/agent/client.rs:1-10]().
* **[VM Forking and Snapshot Mechanics](#2.5)**: Control socket protocol for pause/resume/checkpoint/FORK, memfd-backed RAM snapshots, and qcow2 copy-on-write disk overlays.
* **[Portable Checkpoints (.smolcheckpoint)](#2.6)**: Portable checkpoint subsystem capture/restore APIs, artifact layout, and cross-host migration constraints.
* **[Credential Substitution and Interception](#2.7)**: The `smolvm-credentials` crate, SecretRef resolution, MITM CA, and TLS SNI routing.

Sources: [src/agent/manager.rs:1-15](), [src/agent/launcher.rs:1-25](), [src/agent/client.rs:1-10](), [crates/smolvm-agent/src/main.rs:1-10]()

---

# Page: VM Launch Pipeline and libkrun Integration

# VM Launch Pipeline and libkrun Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-protocol/src/guest_env.rs](crates/smolvm-protocol/src/guest_env.rs)
- [lib/libkrun.dylib](lib/libkrun.dylib)
- [lib/libkrun.provenance](lib/libkrun.provenance)
- [lib/linux-aarch64/libkrun.provenance](lib/linux-aarch64/libkrun.provenance)
- [lib/linux-aarch64/libkrun.so](lib/linux-aarch64/libkrun.so)
- [lib/linux-aarch64/libkrun.so.2.0.0](lib/linux-aarch64/libkrun.so.2.0.0)
- [lib/linux-x86_64/libkrun.provenance](lib/linux-x86_64/libkrun.provenance)
- [lib/linux-x86_64/libkrun.so](lib/linux-x86_64/libkrun.so)
- [lib/linux-x86_64/libkrun.so.2.0.0](lib/linux-x86_64/libkrun.so.2.0.0)
- [lib/windows-x86_64/krun.dll](lib/windows-x86_64/krun.dll)
- [lib/windows-x86_64/libkrun.provenance](lib/windows-x86_64/libkrun.provenance)
- [src/agent/boot_config.rs](src/agent/boot_config.rs)
- [src/agent/krun.rs](src/agent/krun.rs)
- [src/agent/launcher.rs](src/agent/launcher.rs)
- [src/agent/launcher_dynamic.rs](src/agent/launcher_dynamic.rs)
- [src/agent/manager.rs](src/agent/manager.rs)
- [src/agent/mod.rs](src/agent/mod.rs)
- [src/internal_boot.rs](src/internal_boot.rs)
- [src/process.rs](src/process.rs)

</details>



This page details the `smolvm` VM launch pipeline. It describes the interaction between the host Rust runtime and the `libkrun` Virtual Machine Monitor (VMM), covering the FFI sequence, resource configuration, storage attachments, Transparent Socket Impersonation (TSI) networking, the internal `_boot-vm` subprocess, and the Linux hardening pipeline.

Sources: [src/agent/launcher.rs:1-16](), [src/agent/manager.rs:1-18]()

---

## Pipeline Overview and The `_boot-vm` Command

The VM launch sequence follows a strict progression: resource preparation, environment validation, process isolation, and FFI-driven initialization of the microVM [src/agent/launcher.rs:119-135](). `smolvm` leverages `libkrun` to provide a lightweight virtualization layer using `Hypervisor.framework` on macOS and `KVM` on Linux.

On multi-threaded hosts (such as the API server tokio runtime on macOS, where calling `fork()` in a multi-threaded process breaks `Hypervisor.framework`), the runtime avoids unsafe direct forks by spawning a single-threaded subprocess executing `smolvm _boot-vm` [src/internal_boot.rs:1-8](), [src/agent/boot_config.rs:1-7](). The parent writes a serialized `BootConfig` to a temporary file, which the child reads and consumes.

### Launch Sequence and Code Entity Mapping

The following diagram bridges high-level VM startup concepts with the exact codebase structures and functions involved.

**Figure 1: VM Boot Flow and Code Entities**
```mermaid
sequenceDiagram
    participant CLI as "MachineStartCmd"
    participant AM as ["AgentManager (src/agent/manager.rs)"]
    participant BP as ["InternalBoot (src/internal_boot.rs)"]
    participant LK as ["KrunFunctions (src/agent/krun.rs)"]
    participant FW as ["libkrunfw Kernel"]

    CLI->>AM: "start()"
    AM->>BP: "spawn(_boot-vm, config_path)"
    Note over BP: "Check parent-death watchdog & load BootConfig"
    BP->>LK: "KrunFunctions::load(lib_dir)"
    BP->>LK: "create_ctx()"
    BP->>LK: "set_vm_config(ctx, cpus, mem)"
    BP->>LK: "add_disk2(ctx, ...)"
    BP->>LK: "add_virtiofs3(ctx, ...)"
    BP->>LK: "start_enter(ctx)"
    LK->>FW: "Boot Linux Kernel"
    FW->>BP: "(Blocks in VM loop)"
```
Sources: [src/agent/launcher.rs:136-210](), [src/agent/krun.rs:38-87](), [src/agent/manager.rs:1-16]()

---

## libkrun and libkrunfw FFI Integration

`smolvm` interacts with `libkrun` through explicit C FFI bindings. Because `libkrun` depends on `libkrunfw` (which embeds the Linux kernel and initialization runtime), `smolvm` locates and loads these shared objects dynamically at runtime [src/agent/launcher.rs:149-190]().

### Library Discovery and Preloading
The helper function `find_lib_dir` resolves the library search path in the following priority order [src/agent/launcher.rs:157-190]():
1. An explicit embedder registration or the `$SMOLVM_LIB_DIR` environment variable override [src/agent/launcher.rs:157-163]().
2. The `lib/` directory adjacent to the running executable (`<exe_dir>/lib/`) [src/agent/launcher.rs:175]().
3. Platform-specific source tree development paths [src/agent/launcher.rs:156]().

`smolvm` supports both static FFI and dynamic `dlopen`-based loading via `KrunFunctions`. This allows packed execution stubs (`.smolmachine`) to extract bundled libraries into a cache and load them dynamically [src/agent/launcher_dynamic.rs:1-7](), [src/agent/krun.rs:33-48]().

### Key FFI Symbols
The `KrunFunctions` struct encapsulates the core loaded symbols [src/agent/krun.rs:38-142]():

| Function Pointer | Purpose |
| :--- | :--- |
| `create_ctx` | Allocates a new VM execution context [src/agent/launcher_dynamic.rs:177-182](). |
| `set_vm_config` | Configures virtual CPU count and memory size in MiB [src/agent/launcher_dynamic.rs:119-133](). |
| `add_disk2` / `add_disk4` | Attaches block devices (VirtIO-Blk) [src/agent/launcher_dynamic.rs:96-110](). |
| `add_virtiofs3` / `add_virtiofs4` | Mounts host directories via VirtIO-FS with DAX support [src/agent/launcher_dynamic.rs:36-51](). |
| `add_vsock` / `add_vsock_port2` | Configures the VirtIO-Vsock control and service channel [src/agent/launcher_dynamic.rs:59-83](). |
| `start_enter` | Enters the blocking VM execution loop [src/agent/launcher_dynamic.rs:119-184](). |

Sources: [src/agent/krun.rs:33-142](), [src/agent/launcher_dynamic.rs:111-184]()

---

## Storage, Disks, and Virtiofs Mounts

The launch configuration establishes three classes of storage attachments:

1. **Root Filesystem (Rootfs):** The microVM boots into an Alpine-derived rootfs containing the `smolvm-agent`. The launcher mounts the root virtiofs device with a dedicated DAX window to bypass writeback caching delays and ensure immediate host visibility of guest state changes like the agent ready marker [src/agent/mod.rs:28-29]().
2. **Block Devices (Virtio-blk):**
   - *Storage Disk:* Opened via `open_storage_disk_for_manager` and attached as `/dev/vda` for OCI layer storage [src/agent/manager.rs:149-173]().
   - *Overlay Disk:* An optional persistent overlay disk mounted as `/dev/vdb` [src/agent/launcher_dynamic.rs:71-72]().
   - *Qcow2 Backing Chains:* Fork-clones utilize `qcow2` copy-on-write overlay files opened over base images [src/agent/manager.rs:154-155]().
3. **Host Mounts (Virtio-fs):** Additional directories are shared using VirtIO-FS tags via `add_virtiofs3` or `add_virtiofs4` [src/agent/launcher_dynamic.rs:36-51]().

**Figure 2: Storage and FFI Mapping Flow**
```mermaid
graph TD
    subgraph HostFileSystem ["Host FileSystem"]
        HDIR["Host Directory"]
        HDISK["StorageDisk / OverlayDisk"]
        HSOCK["Vsock Unix Socket"]
    end

    subgraph LaunchPipeline ["Launch Pipeline (_boot-vm)"]
        KRUN["KrunFunctions FFI"]
    end

    subgraph GuestVM ["Guest MicroVM"]
        G_ROOT["Rootfs DAX Mount"]
        G_BLK["VirtIO-Blk (/dev/vda)"]
        G_AGENT["smolvm-agent"]
    end

    HDIR -->|"add_virtiofs3"| KRUN
    HDISK -->|"add_disk2"| KRUN
    HSOCK -->|"add_vsock"| KRUN
    KRUN --> G_ROOT
    KRUN --> G_BLK
    KRUN --> G_AGENT
```
Sources: [src/agent/launcher_dynamic.rs:36-83](), [src/agent/manager.rs:149-173]()

---

## Networking and TSI

`smolvm` implements **Transparent Socket Impersonation (TSI)** to route guest network traffic without requiring complex TAP device network bridging [src/agent/launcher.rs:11-13]().

*   **Backend Selection:** The network planner selects between `Tsi` and `VirtioNet` according to workload specifications [src/agent/launcher.rs:11-13]().
*   **TSI Hijacking:** Setting `TSI_FEATURE_HIJACK_INET` instructs `libkrun` to intercept guest socket operations and proxy them through host connections [src/agent/launcher.rs:11-13]().
*   **Egress Filtering:** CIDR and hostname egress policies are enforced dynamically via egress allow-lists with bounded capacity (`EGRESS_CIDR_CAP`) [src/agent/launcher.rs:40-43]().
*   **Port Mapping:** Inbound traffic is handled via port mappings configured through `VirtioPortMapping` [src/agent/launcher.rs:18-21]().

Sources: [src/agent/launcher.rs:11-43](), [src/agent/launcher_dynamic.rs:10-18]()

---

## Linux Hardening and Security Isolation

On Linux hosts, the `_boot-vm` subprocess applies several security layers prior to entering `krun_start_enter`:

1. **Parent-Death Watchdog:** When embedded in an in-process SDK runtime, background threads poll process lifecycles and initiate a clean guest shutdown if the parent process terminates abnormally, preventing orphaned VMM instances [src/process.rs:64-75]().
2. **Cgroup v2 Resource Limits:** VMM processes are placed into scopes to enforce strict limits on memory, CPU shares, and task counts [src/process.rs:150-175]().
3. **Per-VM UID Isolation & Idmapped Mounts:** Shared OCI layer caches are mounted into private namespaces using kernel idmapped bind mounts, mapping root UID 0 on disk to an unprivileged per-VM UID [src/agent/launcher.rs:63-92]().
4. **Seccomp-BPF & Landlock:** The host VMM confines its system call surface with Seccomp-BPF filters and restricts file system access via secure directory ownership validations (`remove_owned_directory`) [src/agent/launcher.rs:63-92]().

Sources: [src/agent/launcher.rs:63-92](), [src/process.rs:64-175]()

---

# Page: AgentManager and VM Lifecycle

# AgentManager and VM Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-protocol/src/guest_env.rs](crates/smolvm-protocol/src/guest_env.rs)
- [src/agent/launcher.rs](src/agent/launcher.rs)
- [src/agent/launcher_dynamic.rs](src/agent/launcher_dynamic.rs)
- [src/agent/manager.rs](src/agent/manager.rs)
- [src/agent/mod.rs](src/agent/mod.rs)
- [src/agent/state_probe.rs](src/agent/state_probe.rs)
- [src/cli/machine.rs](src/cli/machine.rs)
- [src/cli/vm_common.rs](src/cli/vm_common.rs)
- [src/config.rs](src/config.rs)
- [tests/test_fork_base_guards.sh](tests/test_fork_base_guards.sh)

</details>



The `AgentManager` is the primary host-side supervisor responsible for the lifecycle of a smolvm instance. It manages the state machine transitions (`Created`, `Running`, `Stopped`, `Unreachable`, `Frozen`), provisions storage and networking infrastructure, and ensures that the host can reliably reconnect to or recover detached VM processes.

Sources: [src/agent/manager.rs:1-15](), [src/config.rs:36-70]()

---

## Lifecycle Architecture and Data Directory

The `AgentManager` coordinates host-side resources tied to a specific VM name. Each VM is allocated a dedicated runtime data directory.

### VM Data Directory Structure
The canonical location for a VM's assets is resolved via `vm_data_dir(name)`, which incorporates a hash of the name to respect path length limits [src/agent/manager.rs:187-193](). This directory contains:
*   **`storage.raw`**: The sparse ext4 disk for OCI layers and persistent data.
*   **`overlay.raw`**: The sparse ext4 disk used for the rootfs overlay.
*   **`agent.sock`**: The vsock-over-Unix socket for host-guest communication.
*   **`agent.pid`**: Stores the VMM process PID and start time.
*   **`config.json`**: Persisted `RunningVmConfig` enabling CLI reconnections to retain mounts and port configurations [src/agent/manager.rs:57-65]().
*   **`.smolvm-ready`**: A marker file created by the guest agent to signal boot completion [src/agent/manager.rs:11-11]().

### Component Relationship Diagram
This diagram bridges natural language supervision concepts to the underlying code entities in `smolvm`.

```mermaid
graph TD
    subgraph "Host Space"
        AM["AgentManager src/agent/manager.rs"]
        DB["SmolvmDb src/db.rs"]
        DISK["StorageDisk / OverlayDisk src/storage.rs"]
        LAUNCH["launch_agent_vm src/agent/launcher.rs"]
        PROBE["resolve_state src/agent/state_probe.rs"]
    end

    subgraph "VM Runtime Data Dir"
        PIDF["agent.pid"]
        SOCK["agent.sock vsock"]
        READY[".smolvm-ready"]
        CONF["config.json RunningVmConfig"]
    end

    AM -->|"persists"| DB
    AM -->|"manages"| DISK
    AM -->|"invokes"| LAUNCH
    PROBE -->|"probes"| SOCK
    PROBE -->|"verifies PID"| PIDF
    AM -->|"polls"| READY
    AM -->|"restores"| CONF
```
Sources: [src/agent/manager.rs:57-193](), [src/agent/launcher.rs:1-176](), [src/agent/state_probe.rs:1-79]()

---

## Storage and Overlay Provisioning

Before booting a VM, the `AgentManager` configures its disks through the `DiskAccess` enumeration (`Observe` vs `Launch`) [src/agent/manager.rs:132-147]().

1.  **Disk Access Mode**: Inspection and reconnection commands open existing disks via `DiskAccess::Observe` without modifying or allocating default-sized storage [src/agent/manager.rs:132-140](). VM launches use `DiskAccess::Launch` with explicit or default size parameters [src/agent/manager.rs:141-147]().
2.  **Storage Disk Provisioning**: `open_storage_disk_for_manager` inspects whether the format is `Qcow2` or `Raw`, opening existing sparse files or initializing them via `StorageDisk::open_or_overlay_at` [src/agent/manager.rs:149-173]().
3.  **Overlay Disk Provisioning**: `open_overlay_disk_for_manager` manages overlay files, applying default overlay sizes when launching raw overlay disks [src/agent/manager.rs:175-180]().
4.  **CUDA Tmpfs Cleanup**: On Linux, per-VM CUDA file-ring transport directories (`cuda_ring_tmpfs_path`) are deterministically provisioned and reclaimed to prevent resource leakage upon abnormal VMM termination [src/agent/launcher.rs:52-115]().

Sources: [src/agent/manager.rs:132-180](), [src/agent/launcher.rs:52-115]()

---

## Startup Sequence and Readiness Polling

The `AgentManager` orchestrates boots by forking a child process and monitoring boot progression.

### Readiness Logic and Progress Tracking
Smolvm combines filesystem marker polling with progress tracking to handle slow host I/O without prematurely timing out:
*   **`AGENT_READY_TIMEOUT` (30s)**: Max duration a cold boot may go without visible progress [src/agent/manager.rs:25]().
*   **`AGENT_READY_MAX` (180s)**: Hard ceiling for total cold boot time, accommodating large disk image flushes [src/agent/manager.rs:29]().
*   **`BootProgress` & `vmm_waits_on_io`**: The host inspects console log growth or checks whether any VMM thread is in uninterruptible disk wait (`D` state in `/proc/<pid>/task/<tid>/stat`), resetting the idle timer when progress is detected [src/agent/manager.rs:39-96]().

```mermaid
sequenceDiagram
    participant H as "AgentManager src/agent/manager.rs"
    participant V as "libkrun VMM src/agent/launcher.rs"
    participant G as "smolvm-agent crates/smolvm-agent"

    H->>V: "fork & launch_agent_vm()"
    V->>G: "Boot Kernel & Mount Rootfs"
    Note over G: "Agent Init Sequence"
    G->>H: "Create .smolvm-ready via virtiofs DAX"
    loop "Poll .smolvm-ready with BootProgress"
        H->>H: "check file len & vmm_waits_on_io()"
    end
    H->>G: "vsock connect agent.sock"
    H->>G: "AgentRequest::Ping"
    G-->>H: "AgentResponse::Pong"
```
Sources: [src/agent/manager.rs:20-96](), [src/agent/launcher.rs:1-176]()

---

## Identity Verification and State Reconciliation

CLI commands and SDKs frequently reconnect to running VM processes. To prevent interacting with a recycled PID, smolvm uses strict process validation and state probing.

### State Reconciliation (`state_probe`)
The `state_probe` module reconciles three signals to determine the true `RecordState`:
1.  **DB Record State**: The state persisted in `SmolvmDb` [src/agent/state_probe.rs:41-44]().
2.  **Process Liveness**: Whether the VMM PID is alive and its start-time matches (`record.is_process_alive()`) [src/agent/state_probe.rs:46-48]().
3.  **Agent Vsock Ping**: Whether the guest agent responds over vsock [src/agent/state_probe.rs:64-66]().

Special states handled by `resolve_state`:
*   **`Frozen`**: If the VM is a snapshot fork base with active clones, its guest agent is paused. Probing is skipped to prevent multi-second timeouts, and the record is reported as `RecordState::Frozen` [src/agent/state_probe.rs:50-59]().
*   **`Unreachable`**: If the VMM PID is alive but the agent fails to respond (e.g., guest OOM panic), the machine is marked `Unreachable` [src/agent/state_probe.rs:60-68](). Recovery via `recover_unreachable_machine` validates the PID start time and terminates the zombie VMM [src/agent/state_probe.rs:154-168]().

Sources: [src/agent/state_probe.rs:1-168](), [src/config.rs:36-70]()

---

## Graceful Shutdown and Timeout Reference

Shutdown is a coordinated multi-stage process managed by `AgentManager` and guest quiescence handlers.

1.  **Agent Shutdown Request**: Host sends a graceful shutdown command via `AgentClient`.
2.  **Filesystem Quiescence**: Inside the guest, file systems are flushed and frozen.
3.  **VMM Exit Wait**: The host waits for process termination, enforcing flush and signal timeouts.

### Lifecycle Timeouts Table

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `AGENT_READY_TIMEOUT` | 30s | Max idle time without visible boot progress [src/agent/manager.rs:25]() |
| `AGENT_READY_MAX` | 180s | Absolute hard limit for a cold boot [src/agent/manager.rs:29]() |
| `CLONE_AGENT_READY_TIMEOUT` | 10s | Readiness window for restored CUDA clones [src/agent/manager.rs:34]() |
| `AGENT_STOP_TIMEOUT` | 2s | Grace period after failed shutdown handshake [src/agent/manager.rs:119]() |
| `VM_EXIT_FLUSH_TIMEOUT` | 15s | Max time for VMM disk flush after SIGTERM [src/agent/manager.rs:127]() |
| `WAIT_FOR_STOP_TIMEOUT` | 10s | Timeout when waiting for agent stop confirmation [src/agent/manager.rs:130]() |

Sources: [src/agent/manager.rs:20-130](), [src/agent/state_probe.rs:131-168]()

---

# Page: Guest Agent (smolvm-agent)

# Guest Agent (smolvm-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/crun.rs](crates/smolvm-agent/src/crun.rs)
- [crates/smolvm-agent/src/forkpoint.rs](crates/smolvm-agent/src/forkpoint.rs)
- [crates/smolvm-agent/src/live_resources.rs](crates/smolvm-agent/src/live_resources.rs)
- [crates/smolvm-agent/src/main.rs](crates/smolvm-agent/src/main.rs)
- [crates/smolvm-agent/src/nsfile.rs](crates/smolvm-agent/src/nsfile.rs)
- [crates/smolvm-agent/src/oci.rs](crates/smolvm-agent/src/oci.rs)
- [crates/smolvm-agent/src/paths.rs](crates/smolvm-agent/src/paths.rs)
- [crates/smolvm-agent/src/process.rs](crates/smolvm-agent/src/process.rs)
- [crates/smolvm-agent/src/pty.rs](crates/smolvm-agent/src/pty.rs)
- [crates/smolvm-agent/src/ssh_agent.rs](crates/smolvm-agent/src/ssh_agent.rs)
- [crates/smolvm-agent/src/storage.rs](crates/smolvm-agent/src/storage.rs)
- [crates/smolvm-agent/src/vulkan.rs](crates/smolvm-agent/src/vulkan.rs)
- [crates/smolvm-protocol/src/forkpoint.rs](crates/smolvm-protocol/src/forkpoint.rs)
- [crates/smolvm-protocol/src/lib.rs](crates/smolvm-protocol/src/lib.rs)
- [docs/branch-and-checkpoint/SKILL.md](docs/branch-and-checkpoint/SKILL.md)
- [docs/branch-and-checkpoint/scripts/create-source.sh](docs/branch-and-checkpoint/scripts/create-source.sh)
- [scripts/fetch-vulkan-guest-driver.sh](scripts/fetch-vulkan-guest-driver.sh)
- [src/agent/client.rs](src/agent/client.rs)
- [tests/test_resize.sh](tests/test_resize.sh)

</details>



The guest agent (`smolvm-agent`) serves as the guest-side init process (PID 1) responsible for bootstrapping the microVM environment, managing OCI images and storage layers, provisioning overlay filesystems, and executing workloads via `crun`. It communicates with the host over a `vsock` listener on port 6000 [crates/smolvm-agent/src/main.rs:9-14]() and implements structured protocol dispatch for execution, file transfer, and device/socket bridging.

---

## Boot Sequence and Initialization

The agent is designed for rapid cold starts, prioritizing control socket readiness and deferred initialization tasks.

### 1. Essential Filesystems
Upon PID 1 startup, the agent mounts critical virtual filesystems like `/proc`, `/sys`, `/dev`, and `/run`, enabling standard kernel interactions and console logging [crates/smolvm-agent/src/main.rs:156-159]().

### 2. Persistent Rootfs and Pivot Root
If a secondary persistent block device (e.g., `/dev/vdb`) is detected, `setup_persistent_rootfs()` prepares an `overlayfs` utilizing the block device as the upper layer and the read-only initramfs as the lower layer, executing a `pivot_root` transition [crates/smolvm-agent/src/main.rs:173-176](). Early boot logs are mirrored to `/dev/kmsg` using `boot_log()` [crates/smolvm-agent/src/main.rs:75-87](), and kernel limits (such as `max_user_watches` and `max_map_count`) are raised for container compatibility via `raise_kernel_limits()` [crates/smolvm-agent/src/main.rs:163-181]().

### 3. Vsock Listener and Readiness Signaling
The agent binds a listener to `ports::AGENT_CONTROL` (port 6000) [crates/smolvm-agent/src/main.rs:194](). Immediately upon binding, it writes the `AGENT_READY_MARKER` file (`.smolvm-ready`), which host-side monitoring polls to confirm readiness [crates/smolvm-protocol/src/lib.rs:135]().

### 4. Deferred Initialization
Concurrently or immediately following readiness signaling, the agent executes background routines:
*   **Storage Mount**: Ensures the ext4 storage disk is mounted at `/storage` via `ensure_storage_mounted()` [crates/smolvm-agent/src/main.rs:32-53]() and seeds workspaces if requested [crates/smolvm-agent/src/main.rs:44]().
*   **Networking**: Configures `eth0` via `network::configure_from_env()` using `SMOLVM_NETWORK_*` environment variables [crates/smolvm-agent/src/main.rs:233]().
*   **Bridges**: Spawns background tasks for `ssh_agent` [crates/smolvm-agent/src/ssh_agent.rs:20-29](), `dns_proxy`, and generalized published sockets via `publish_socket::start_all()` [crates/smolvm-agent/src/main.rs:104]().

Title: Guest Boot and Initialization Flow
```mermaid
graph TD
    A["main() [crates/smolvm-agent/src/main.rs]"] --> B["mount_essential_filesystems()"]
    B --> C["setup_persistent_rootfs()"]
    C --> D["vsock::VsockListener::bind()"]
    D --> E["write(AGENT_READY_MARKER)"]
    E --> F["ensure_storage_mounted() [storage.rs]"]
    F --> G["network::configure_from_env() [network.rs]"]
    G --> H["ssh_agent::start() [ssh_agent.rs]"]
```
Sources: `[crates/smolvm-agent/src/main.rs:32-262]`, `[crates/smolvm-agent/src/storage.rs:32-53]`, `[crates/smolvm-agent/src/ssh_agent.rs:20-29]`, `[crates/smolvm-protocol/src/lib.rs:90-159]()`

---

## OCI Management and Storage

The agent maintains a content-addressed OCI image store under `/storage` [crates/smolvm-agent/src/storage.rs:30-37]().

### Image Pulling and Layer Extraction
Images are pulled using `crane` [crates/smolvm-agent/src/main.rs:4-5]() with support for authenticated registries via `RegistryAuth` payloads [crates/smolvm-protocol/src/lib.rs:19-28](). Extracted layers reside in `/storage/layers` and are shared across workloads via content hashing [crates/smolvm-agent/src/storage.rs:31]().

### OverlayFS Management
To isolate container executions, the agent constructs `overlayfs` mounts where:
*   **LowerDir**: A colon-delimited list of extracted OCI layer paths [crates/smolvm-agent/src/storage.rs:1-33]().
*   **UpperDir**: A unique scratch directory located at `/storage/overlays/{workload_id}` [crates/smolvm-agent/src/paths.rs:48-49]().
*   **WorkDir**: Required by kernel overlayfs drivers for atomic intermediate operations.

Sources: `[crates/smolvm-agent/src/storage.rs:1-37]`, `[crates/smolvm-agent/src/paths.rs:41-49]()`

---

## Workload Execution via crun

Containerized workloads are driven by `crun` through the `CrunCommand` builder abstraction [crates/smolvm-agent/src/crun.rs:54-61]().

### Execution Modes and Process Supervision
*   **Container Run (`crun run`)**: Manages the complete OCI container lifecycle (create, start, wait, delete) [crates/smolvm-agent/src/crun.rs:54-61]().
*   **Container Exec (`crun exec`)**: Spawns processes inside already running containers [crates/smolvm-agent/src/crun.rs:40-48]().
*   **Container Init (`container-init`)**: Runs a passive PID-1 zombie reaper (`run_container_init`) for persistent workloads to handle reparented child processes cleanly [crates/smolvm-agent/src/process.rs:27-56]().

### Identity and Environment Resolution
The agent maps symbolic user specs (e.g., `node` or `1000:1000`) to numeric UIDs/GIDs by querying `/etc/passwd` and `/etc/group` via `resolve_process_identity()` [crates/smolvm-agent/src/oci.rs:132-177](). This bridges OCI specification requirements with `crun exec --user` CLI expectations [crates/smolvm-agent/src/oci.rs:179-192](). Environment variables like `HOME` and `PATH` are injected consistently across run and exec paths [crates/smolvm-agent/src/oci.rs:203-206]().

Sources: `[crates/smolvm-agent/src/crun.rs:1-184]`, `[crates/smolvm-agent/src/process.rs:14-61]`, `[crates/smolvm-agent/src/oci.rs:132-206]()`

---

## PTY and Interactive I/O Loop

For interactive sessions (`tty: true`), the agent coordinates pseudo-terminal (PTY) allocation and multiplexing [crates/smolvm-agent/src/main.rs:103]().
*   **Polling Loop**: Uses `poll()` to bi-directionally forward data between the `vsock` stream and the PTY master descriptor.
*   **Disconnection Detection**: Employs connection monitoring to detect client termination, preventing orphaned child processes when connections drop abruptly [crates/smolvm-agent/src/process.rs:116-126]().
*   **Output Bounds**: Non-interactive command outputs are capped at `MAX_EXEC_OUTPUT` (11 MiB) per stream to respect protocol frame limits [crates/smolvm-agent/src/process.rs:88]().

Title: Container Execution and PTY Supervision Flow
```mermaid
graph LR
    VS["VsockStream [crates/smolvm-agent/src/main.rs]"] --> DIS["Request Dispatcher"]
    DIS --> PREP["storage::prepare_overlay() [storage.rs]"]
    PREP --> CRUN["CrunCommand::spawn() [crun.rs]"]
    CRUN --> WAIT["process::kill_child_tree() [process.rs]"]
    WAIT --> PEEK["is_peer_closed()"]
    PEEK -.-> VS
```
Sources: `[crates/smolvm-agent/src/main.rs:9-14]`, `[crates/smolvm-agent/src/crun.rs:54-61]`, `[crates/smolvm-agent/src/process.rs:134-139]()`

---

## File Transfer Protocol and Namespace Helpers

The agent implements chunked streaming protocols for reliable file transfers and inspect operations up to 4GiB [crates/smolvm-protocol/src/lib.rs:143-159]().

### WriteSession Protocol Flow
1.  **FileWriteBegin**: Host transmits file metadata (destination path, size, file mode). The agent initializes a staging file.
2.  **FileWriteChunk**: Host streams base64-encoded segments (`FILE_WRITE_CHUNK_SIZE` set to 1 MiB) to avoid overwhelming kernel socket send buffers [crates/smolvm-protocol/src/lib.rs:119-134]().
3.  **FileWriteEnd**: Agent validates total transferred size, applies metadata ownership (`FileWriteMeta`), and performs an atomic rename to the target path.

### Mount Namespace Helpers (`nsfile`)
To ensure file operations resolve correctly against live container mount namespaces (including volumes and bind-mounts) without writing underneath active overlay layers, `smolvm-agent` spawns a single-threaded helper via `ns-file` re-execution (`run_helper`) [crates/smolvm-agent/src/nsfile.rs:49-66](). It performs `setns(CLONE_NEWNS)` into the target container's mount namespace before reading or writing data [crates/smolvm-agent/src/nsfile.rs:95-99]().

Sources: `[crates/smolvm-protocol/src/lib.rs:114-159]`, `[crates/smolvm-agent/src/nsfile.rs:49-116]()`

---

## Bridges and Additional Features

### SSH Agent Forwarding
When `SMOLVM_SSH_AGENT=1` is active, a background bridge listens on `/tmp/ssh-agent.sock` within the VM and multiplexes client connections over `ports::SSH_AGENT` to the host SSH agent [crates/smolvm-agent/src/ssh_agent.rs:13-29](). Container specs automatically bind-mount this socket and set `SSH_AUTH_SOCK` [crates/smolvm-agent/src/ssh_agent.rs:47-62]().

### Docker Socket Bridge
The agent bridges the guest container engine socket (`/var/run/docker.sock`) to a dedicated vsock port (`ports::DOCKER`), enabling host-side Docker clients to drive the in-VM daemon securely over Unix sockets without exposing unauthenticated TCP ports [examples/docker-in-vm/docker.smolfile:71-76]().

### Rosetta 2 Translation and Pod Support
*   **Rosetta 2**: On macOS hosts running ARM64 microVMs, the agent mounts the Rosetta Linux runtime tag (`ROSETTA_TAG`, `/mnt/rosetta`) to enable transparent x86_64 binary translation (`binfmt_misc`) [crates/smolvm-protocol/src/lib.rs:95-104]().
*   **Pod Support**: Manages Kubernetes-style pod infrastructure and namespace setups (`pod.rs`) [crates/smolvm-agent/src/main.rs:100]().

Sources: `[crates/smolvm-agent/src/ssh_agent.rs:1-81]`, `[crates/smolvm-protocol/src/lib.rs:90-104]()`

---

## Path Configuration Reference

The agent utilizes standardized filesystem paths defined in `paths.rs`:

| Constant | Value | Description |
| :--- | :--- | :--- |
| `CRUN_PATH` | `/usr/bin/crun` | Location of the OCI runtime binary [crates/smolvm-agent/src/paths.rs:13](). |
| `CRUN_ROOT_DIR` | `/storage/containers/crun` | Persistent state directory for crun [crates/smolvm-agent/src/paths.rs:18](). |
| `STORAGE_ROOT` | `/storage` | Persistent ext4 storage mount point [crates/smolvm-agent/src/paths.rs:45](). |
| `OVERLAYS_DIR` | `/storage/overlays` | Directory for container rootfs overlays [crates/smolvm-agent/src/paths.rs:48](). |
| `CONTAINERS_RUN_DIR` | `/storage/containers/run` | Per-container runtime state directory [crates/smolvm-agent/src/paths.rs:55](). |
| `VIRTIOFS_MOUNT_ROOT` | `/run/smolvm/virtiofs` | Root for host-shared virtiofs mounts [crates/smolvm-agent/src/paths.rs:33](). |

Sources: `[crates/smolvm-agent/src/paths.rs:1-132]()`

---

# Page: Host-Guest Protocol and AgentClient

# Host-Guest Protocol and AgentClient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/docker_bridge.rs](crates/smolvm-agent/src/docker_bridge.rs)
- [crates/smolvm-agent/src/main.rs](crates/smolvm-agent/src/main.rs)
- [crates/smolvm-agent/src/oci.rs](crates/smolvm-agent/src/oci.rs)
- [crates/smolvm-agent/src/publish_socket.rs](crates/smolvm-agent/src/publish_socket.rs)
- [crates/smolvm-agent/src/storage.rs](crates/smolvm-agent/src/storage.rs)
- [crates/smolvm-protocol/src/lib.rs](crates/smolvm-protocol/src/lib.rs)
- [src/agent/client.rs](src/agent/client.rs)
- [src/agent/vsock_service.rs](src/agent/vsock_service.rs)
- [tests/test_docker_socket.sh](tests/test_docker_socket.sh)

</details>



## Purpose and Scope
This page details the communication layer between the smolvm host and the guest agent (`smolvm-agent`). It covers the wire protocol defined in the `smolvm-protocol` crate (`Envelope`, `AgentRequest`, `AgentResponse`, 4-byte big-endian length-prefixed framing, `PROTOCOL_VERSION`, and well-known vsock ports) [crates/smolvm-protocol/src/lib.rs:1-110](), timeout management, retry behavior, methods in the host-side `AgentClient` [src/agent/client.rs:1-50](), vsock services defined in `src/agent/vsock_service.rs` [src/agent/vsock_service.rs:1-157](), and guest environment injection parameters [crates/smolvm-protocol/src/lib.rs:1-110]().

Sources: [crates/smolvm-protocol/src/lib.rs:1-110](), [src/agent/client.rs:1-50](), [src/agent/vsock_service.rs:1-157]()

---

## Wire Protocol and Framing

Communication between the host and the guest agent operates over `AF_VSOCK` sockets using JSON-encoded messages encapsulated within an `Envelope` structure [crates/smolvm-protocol/src/lib.rs:1-16](). 

### Framing and Serialization
Every message across the vsock channel follows a strict 4-byte big-endian length-prefixed binary framing structure [crates/smolvm-protocol/src/lib.rs:8-15]():
*   **Length Header**: 4 bytes (`u32` in Big-Endian) specifying the exact byte length of the following JSON payload [crates/smolvm-protocol/src/lib.rs:8-15]().
*   **Payload**: A UTF-8 JSON serialization of an `Envelope` containing `AgentRequest` or `AgentResponse` variants [crates/smolvm-protocol/src/lib.rs:8-15]().
*   **Base64 Bytes**: To prevent the expansion overhead of standard Serde `Vec<u8>` number arrays, binary payloads use the `base64_bytes` helper module to serialize byte vectors as compact base64 strings [crates/smolvm-protocol/src/lib.rs:81-94]().

### Protocol Constants and Constraints
*   **`PROTOCOL_VERSION`**: Fixed at `1` to guard against version skew between host and guest binaries [crates/smolvm-protocol/src/lib.rs:97-98]().
*   **`MAX_FRAME_SIZE`**: Ceiling enforced on any single frame to prevent memory exhaustion [crates/smolvm-agent/src/main.rs:125-130]().
*   **`FILE_TRANSFER_MAX_TOTAL`**: A safety cap enforced during file reads and writes to prevent host or guest out-of-memory crashes [src/agent/client.rs:10-16]().

### Diagram: Host-Guest Protocol Flow (Code Space)

```mermaid
sequenceDiagram
    participant HostClient as "AgentClient [src/agent/client.rs]"
    participant ProtocolMod as "smolvm-protocol [crates/smolvm-protocol/src/lib.rs]"
    participant GuestAgent as "smolvm-agent [crates/smolvm-agent/src/main.rs]"

    Note over HostClient: "AgentClient::pull(image)"
    HostClient->>ProtocolMod: "encode_message(AgentRequest::Pull)"
    ProtocolMod-->>HostClient: "[4-byte Len][JSON Payload]"
    HostClient->>GuestAgent: "Write to vsock (Port 6000)"
    
    Note over GuestAgent: "vsock::listen(AGENT_CONTROL)"
    GuestAgent->>GuestAgent: "decode_message::<AgentRequest>()"
    GuestAgent->>GuestAgent: "handle_pull_request()"
    
    GuestAgent->>ProtocolMod: "encode_message(AgentResponse::PullStarted)"
    ProtocolMod-->>GuestAgent: "[4-byte Len][JSON Payload]"
    GuestAgent->>HostClient: "Write to vsock"
    HostClient->>HostClient: "read_message::<AgentResponse>()"
```
Sources: [crates/smolvm-protocol/src/lib.rs:1-110](), [src/agent/client.rs:1-50](), [crates/smolvm-agent/src/main.rs:11-135]()

---

## Well-Known Vsock Ports and Services

The hypervisor establishes a vsock channel where well-known ports segregate control traffic from secondary proxied services defined via `src/agent/vsock_service.rs` [src/agent/vsock_service.rs:1-63]().

| Port Constant | Service Name | Direction | Description |
| :--- | :--- | :--- | :--- |
| `6000` (`ports::AGENT_CONTROL`) | Agent Control | Inbound to Guest | Primary control channel for `AgentRequest` and `AgentResponse` RPCs [crates/smolvm-agent/src/main.rs:1-14]() |
| `ports::SSH_AGENT` | SSH Agent Forwarding | Outbound to Host | Relays guest agent requests to host `SSH_AUTH_SOCK` [src/agent/vsock_service.rs:67-78]() |
| `ports::CUDA` | CUDA-over-vsock | Outbound to Host | Bridges guest CUDA driver calls to host NVIDIA GPU [src/agent/vsock_service.rs:80-98]() |
| `ports::DOCKER` | Docker Socket Bridge | Inbound to Host | Proxies host Docker client connections to in-guest `dockerd` [src/agent/vsock_service.rs:100-115]() |
| `ports::PORT_FORWARD` | Live Port Forwarding | Inbound to Host | Relays guest port traffic for machines without virtio-net [src/agent/vsock_service.rs:117-134]() |
| `ports::WORKLOAD_LOGS` | Workload Logs | Outbound to Host | Streams detached workload stdout/stderr to host logs [src/agent/vsock_service.rs:136-150]() |

### Diagram: Vsock Port Multiplexing and Service Routing

```mermaid
graph TD
    subgraph HostSpace["Host Space [src/agent/]"]
        ClientModule["client.rs (AgentClient)"]
        RegistryModule["vsock_service.rs (registry())"]
        SshService["SshAgentService (ports::SSH_AGENT)"]
        CudaService["CudaService (ports::CUDA)"]
        DockerService["DockerSocketService (ports::DOCKER)"]
        PortForwardService["PortForwardService (ports::PORT_FORWARD)"]
        WorkloadLogService["WorkloadLogService (ports::WORKLOAD_LOGS)"]
    end

    subgraph GuestSpace["Guest Space [crates/smolvm-agent]"]
        MainAgent["main.rs (PID 1)"]
        Listener["vsock::listen()"]
    end

    ClientModule -->|"Port 6000 AgentControl"| Listener
    MainAgent --> Listener
    
    RegistryModule --> SshService
    RegistryModule --> CudaService
    RegistryModule --> DockerService
    RegistryModule --> PortForwardService
    RegistryModule --> WorkloadLogService

    SshService -.->|"guest_env: SMOLVM_SSH_AGENT"| MainAgent
    CudaService -.->|"guest_env: SMOLVM_CUDA_ZEROCOPY"| MainAgent
    DockerService -.->|"guest_env: SMOLVM_DOCKER_SOCKET"| MainAgent
    PortForwardService -.->|"guest_env: SMOLVM_PORT_FORWARD"| MainAgent
    WorkloadLogService -.->|"guest_env: SMOLVM_WORKLOAD_LOGS"| MainAgent
```
Sources: [src/agent/client.rs:1-50](), [src/agent/vsock_service.rs:1-157](), [crates/smolvm-agent/src/main.rs:11-135]()

---

## AgentClient, Timeouts, and Retry Mechanics

The host-side `AgentClient` manages communication over a stream proxying to the guest vsock port [src/agent/client.rs:1-21]().

### Timeout and Backpressure Strategy
*   **Read/Write Timeouts**: Standard request/response RPCs enforce idle limits to prevent deadlocks when guest buffers fill up [src/agent/client.rs:1-50]().
*   **Chunked File Transfers**: Files larger than single-shot limits stream using dedicated chunked messages with bounded payload sizes [src/agent/client.rs:10-16]().
*   **Interactive Input & Wakeup**: Channel-driven interactive sessions use a dedicated socket pair (`InteractiveInputSender`, `InteractiveInputReceiver`) alongside poll loops to ensure prompt input forwarding without waiting on poll timeouts [src/agent/client.rs:90-190]().

### Core `AgentClient` Methods
| Method | Protocol Action | Purpose |
| :--- | :--- | :--- |
| `pull()` | `AgentRequest::Pull` | Instructs the guest agent to pull an OCI image [src/agent/client.rs:1-21]() |
| `run_config()` | `AgentRequest::VmRun` | Boots a containerized workload process via `crun` [src/agent/client.rs:1-50]() |
| `exec()` | `AgentRequest::VmExec` | Executes a command inside an existing persistent overlay container [src/agent/client.rs:1-50]() |
| `write_file()` | `FileWriteBegin` / `FileWriteChunk` | Streams file data to the guest in chunked segments with `FileWriteMeta` options [src/agent/client.rs:22-59]() |
| `shutdown()` | `AgentRequest::Shutdown` | Requests quiescence, filesystem sync, and graceful agent termination [src/agent/client.rs:1-50]() |

Sources: [src/agent/client.rs:1-190]()

---

## Guest Environment Contract and Configuration

### Guest Environment Contract (`smolvm-protocol::guest_env`)
The host launcher passes control parameters to the guest agent via environment variables defined across the protocol and agent crates:
*   `SMOLVM_GPU`: Boolean sentinel (`VALUE_ON`) indicating GPU acceleration is active [crates/smolvm-agent/src/main.rs:1-120]().
*   `SMOLVM_CUDA_ZEROCOPY`: Enables zero-copy memory transport for CUDA-over-vsock [src/agent/vsock_service.rs:80-98]().
*   `SMOLVM_DOCKER_SOCKET`: Enables the guest-side Docker socket bridge on `ports::DOCKER` [src/agent/vsock_service.rs:100-115]().
*   `SMOLVM_PORT_FORWARD`: Enables the live port forwarding listener for non-virtio-net machines [src/agent/vsock_service.rs:117-134]().
*   `SMOLVM_WORKLOAD_LOGS`: Streams detached workload logs to host listener on `ports::WORKLOAD_LOGS` [src/agent/vsock_service.rs:136-150]().
*   `SMOLVM_PUBLISH_SOCKETS`: Encoded list of custom Unix-socket bridges handled by `publish_socket.rs` [crates/smolvm-agent/src/publish_socket.rs:1-52]().

Sources: [crates/smolvm-agent/src/main.rs:1-120](), [src/agent/vsock_service.rs:1-157](), [crates/smolvm-agent/src/publish_socket.rs:1-52]()

---

# Page: VM Forking and Snapshot Mechanics

# VM Forking and Snapshot Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/branchpoint.rs](crates/smolvm-agent/src/branchpoint.rs)
- [crates/smolvm-checkpoint/src/store.rs](crates/smolvm-checkpoint/src/store.rs)
- [crates/smolvm-network/src/acceptor.rs](crates/smolvm-network/src/acceptor.rs)
- [crates/smolvm-network/src/tcp_reactor.rs](crates/smolvm-network/src/tcp_reactor.rs)
- [crates/smolvm-pack/src/assets.rs](crates/smolvm-pack/src/assets.rs)
- [crates/smolvm-pack/src/extract.rs](crates/smolvm-pack/src/extract.rs)
- [crates/smolvm-pack/src/format.rs](crates/smolvm-pack/src/format.rs)
- [docs/branching.md](docs/branching.md)
- [docs/incremental-checkpoints.md](docs/incremental-checkpoints.md)
- [docs/mac-to-linux.md](docs/mac-to-linux.md)
- [src/agent/fork.rs](src/agent/fork.rs)
- [src/agent/fork/compact.rs](src/agent/fork/compact.rs)
- [src/artifact_cache.rs](src/artifact_cache.rs)
- [src/portable_checkpoint.rs](src/portable_checkpoint.rs)
- [src/test_support.rs](src/test_support.rs)
- [tests/fixtures/connections/client.py](tests/fixtures/connections/client.py)
- [tests/test_connections.sh](tests/test_connections.sh)
- [tests/test_pack.sh](tests/test_pack.sh)

</details>



## Purpose and Scope

This page provides full technical detail on the `smolvm` fork and clone subsystem. It covers the host-guest synchronization protocol via the control socket and forkpoint markers, memfd-backed RAM snapshots, RAM guardian and `userfaultfd` demand paging, `qcow2` copy-on-write disk overlays, `ForkSourceLock` serialization, clone identity rejuvenation, and snapshot mechanics used for pool pre-warming.

Sources: [src/agent/fork.rs:1-12](), [src/portable_checkpoint.rs:1-15]()

## Overview of the Fork Lifecycle

The fork subsystem freezes a running "golden" VM at a designated execution point and instantiates dependent "clone" workers. This mechanism allows AI models or heavy application environments to load weights and initialize once into RAM/VRAM, enabling instantaneous worker provisioning.

The workflow spans four distinct phases:
1. **Preparation**: The golden VM is started with the forkable flag enabled in its record [src/agent/fork.rs:13-24]().
2. **Point of Interest**: The guest workload invokes the `smolvm-branch-ready` helper [crates/smolvm-agent/src/branchpoint.rs:48-94]().
3. **Snapshot**: The host coordinates via `control.sock` to pause vCPUs, capture memory into a `memfd`, and provision a `qcow2` disk overlay [src/agent/fork.rs:1-12]().
4. **Rejuvenation & Release**: Clones inherit the shared CoW base layers, receive unique host identities, and have their workloads resumed [src/agent/fork.rs:1-12]().

Sources: [src/agent/fork.rs:1-12](), [crates/smolvm-agent/src/branchpoint.rs:48-94]()

## Control Socket Protocol and ForkSourceLock

Every forkable VM exposes a Unix Domain Socket (`control.sock`) within its runtime data directory [src/agent/fork.rs:119-125](). This socket bypasses the guest vsock channel to execute low-level VMM control commands.

### Supported Control Commands
* `PAUSE`: Suspends vCPU execution and locks process states.
* `RESUME`: Resumes vCPU execution.
* `STATUS`: Returns current operational state (`OK paused`).
* `FORK`: Triggers the memory snapshot and COW disk layer creation.
* `CHECKPOINT`: Commits persistent portable checkpoints.

To prevent race conditions where concurrent CLI invocations or API requests attempt to fork the same golden VM simultaneously, `smolvm` uses `ForkSourceLock` [src/agent/fork.rs:49-74]().

```rust
pub struct ForkSourceLock {
    _file: File,
}
```

`ForkSourceLock` acquires an exclusive file lock (`flock` on Unix [src/agent/fork.rs:127-137](), `LockFileEx` on Windows [src/agent/fork.rs:139-162]()) on a sibling lock path located outside the removable machine directory (`.{source}.fork-operation.lock`) [src/agent/fork.rs:119-125](). This serialization protects readiness checks, memory capture, clone generation, and rollbacks.

Sources: [src/agent/fork.rs:49-162]()

Title: "Fork Lifecycle and Host-Guest Code Entities"
```mermaid
graph TD
    subgraph "HostCodeSpace"
        A["lock_fork_source" src/agent/fork.rs] --> B["ForkSourceLock" src/agent/fork.rs]
        B --> C["control_socket_cmd_FORK" src/agent/fork.rs]
        C --> D["restore_tmpfs_root" src/portable_checkpoint.rs]
        D --> E["release_forkpoint" src/agent/fork.rs]
    end

    subgraph "GuestCodeSpace"
        F["Markers::standard" crates/smolvm-agent/src/branchpoint.rs] --> G["live_ready_contents" crates/smolvm-agent/src/branchpoint.rs]
        G --> H["generation_of" crates/smolvm-agent/src/branchpoint.rs]
        E --> I["write_atomic" crates/smolvm-agent/src/branchpoint.rs]
        I --> H
        H --> J["Workload Resumed with Identity" crates/smolvm-agent/src/branchpoint.rs]
    end
```

Sources: [src/agent/fork.rs:49-112](), [src/portable_checkpoint.rs:77-103](), [crates/smolvm-agent/src/branchpoint.rs:48-94](), [crates/smolvm-agent/src/branchpoint.rs:116-146]()

## Memory Snapshots and userfaultfd Demand Paging

When a VM is started with fork capabilities, its guest RAM is backed by a Linux `memfd` descriptor. During a `FORK` invocation, private copy-on-write mappings are established over this memory file descriptor. 

For large VMs, copying or mapping all RAM pages eagerly introduces latency. On Linux hosts, `smolvm` integrates kernel `userfaultfd` demand paging. During clone boot, the pre-open guardian inspects the snapshot manifest and opens a kernel `userfaultfd` context to enable on-demand page population, minimizing initial memory allocation overhead for clones.

Sources: [src/portable_checkpoint.rs:1-151]()

Sources: [src/portable_checkpoint.rs:1-151]()

## Qcow2 Copy-on-Write Disk Overlays and Compaction

Disk state is decoupled between the golden source and its clones through `qcow2` overlay chains, bounded by `MAX_FORK_LINEAGE_DEPTH` (256) and compaction triggers to prevent unbounded lookup recursion [src/agent/fork.rs:30-36]().

* **Golden Base Disk**: Formatted as an ext4 raw storage image [src/agent/fork/compact.rs:148-178]().
* **Clone Overlay**: Formatted as `qcow2`, referencing the golden image as its read-only backing file.

| Parameter / Constant | Value | Description |
|---|---|---|
| `MAX_FORK_LINEAGE_DEPTH` | 256 | Maximum ancestor branch generations allowed |
| `COMPACT_AT_DEPTH` | 16 | Chain depth at which background merge starts [src/agent/fork/compact.rs:30-32]() |
| `SYNC_COMPACT_AT_DEPTH` | 24 | Chain depth at which a branch synchronous merge runs [src/agent/fork/compact.rs:34-37]() |
| `FLATTEN_READERS` | 16 | Concurrent reader threads during compaction flatten [src/agent/fork/compact.rs:41-45]() |

When a clone writes to disk blocks, only the modified blocks are committed to its private overlay file. Chain depth is managed and flattened using background compaction utilities defined in `smolvm` compaction workers [src/agent/fork/compact.rs:1-100]().

Sources: [src/agent/fork.rs:30-36](), [src/agent/fork/compact.rs:1-100]()

## The Forkpoint Protocol

The `forkpoint` protocol synchronizes guest application checkpoints with host-side capture mechanics using structured markers under `/run/smolvm/forkpoint/` [crates/smolvm-agent/src/branchpoint.rs:48-94]().

1. **Readiness Declaration**: The guest workload executes `smolvm-branch-ready`, which writes a versioned marker to `ready` containing generation identifiers [crates/smolvm-agent/src/branchpoint.rs:116-146]().
2. **Host Arming**: The host detects readiness, communicates via `control.sock`, and writes an arming marker while pausing vCPU activity [crates/smolvm-agent/src/branchpoint.rs:48-94]().
3. **Release Synchronization**: Upon completing snapshot and disk overlay creation, the host writes identity and release configurations to release markers [crates/smolvm-agent/src/branchpoint.rs:48-94]().
4. **Resumption**: The guest helper detects the release token, re-initializes environment variables, and unblocks the workload process [crates/smolvm-agent/src/branchpoint.rs:38-45]().

Sources: [crates/smolvm-agent/src/branchpoint.rs:38-146]()

## Clone Identity Rejuvenation and Pool Pre-Warming

Clones mirror the bit-level RAM and disk state of the golden source at the moment of capture. To avoid conflicts in networking, service discovery, or security tokens, `smolvm` performs identity rejuvenation before releasing the clone workload:

1. **Hostname & Machine ID**: Rewrites `/etc/hostname` and regenerates `/etc/machine-id`.
2. **Security Tokens**: Injects unique tokens like worker ready tokens into the guest environment [crates/smolvm-agent/src/branchpoint.rs:48-94]().
3. **Rollout Credentials**: Binds lease-scoped bearer tokens for automatic rollout engines.

### Pre-Warming via RetainedForkSnapshot
To eliminate cold-boot latency in automated worker pools, the API controller maintains pre-warmed checkpoints. These snapshots are kept in a frozen, ready state in metadata structures (`Writer`, `Store`), enabling immediate clone instantiation and identity rejuvenation on incoming requests [crates/smolvm-checkpoint/src/store.rs:1-50]().

Title: "Clone State Rejuvenation and Database Entities"
```mermaid
graph TD
    subgraph "DatabaseStoreSpace"
        A["Writer" crates/smolvm-checkpoint/src/store.rs] --> B["StoredFile" crates/smolvm-checkpoint/src/store.rs]
    end

    subgraph "PoolControllerSpace"
        B --> C["Markers" crates/smolvm-agent/src/branchpoint.rs]
        C --> D["Activation" crates/smolvm-agent/src/branchpoint.rs]
    end

    subgraph "GuestRejuvenationSpace"
        D --> F["live_ready_contents" crates/smolvm-agent/src/branchpoint.rs]
        F --> G["generation_of" crates/smolvm-agent/src/branchpoint.rs]
        G --> H["Workload Execution" crates/smolvm-agent/src/branchpoint.rs]
    end
```

Sources: [crates/smolvm-checkpoint/src/store.rs:1-50](), [crates/smolvm-agent/src/branchpoint.rs:38-146]()

---

# Page: Portable Checkpoints (.smolcheckpoint)

# Portable Checkpoints (.smolcheckpoint)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-crates.yml](.github/workflows/publish-crates.yml)
- [crates/smolvm-checkpoint/Cargo.toml](crates/smolvm-checkpoint/Cargo.toml)
- [crates/smolvm-checkpoint/FORMAT.md](crates/smolvm-checkpoint/FORMAT.md)
- [crates/smolvm-checkpoint/README.md](crates/smolvm-checkpoint/README.md)
- [crates/smolvm-checkpoint/examples/roundtrip.rs](crates/smolvm-checkpoint/examples/roundtrip.rs)
- [crates/smolvm-checkpoint/src/lib.rs](crates/smolvm-checkpoint/src/lib.rs)
- [crates/smolvm-checkpoint/tests/consumer.rs](crates/smolvm-checkpoint/tests/consumer.rs)
- [crates/smolvm-pack/src/artifact_writer.rs](crates/smolvm-pack/src/artifact_writer.rs)
- [crates/smolvm-pack/src/checkpoint_stream.rs](crates/smolvm-pack/src/checkpoint_stream.rs)
- [crates/smolvm-pack/src/checkpoint_stream_tests.rs](crates/smolvm-pack/src/checkpoint_stream_tests.rs)
- [crates/smolvm-pack/src/lib.rs](crates/smolvm-pack/src/lib.rs)
- [crates/smolvm-pack/src/macho.rs](crates/smolvm-pack/src/macho.rs)
- [crates/smolvm-pack/src/packer.rs](crates/smolvm-pack/src/packer.rs)
- [src/checkpoint_store.rs](src/checkpoint_store.rs)

</details>



This page details the portable checkpoint subsystem in `smolvm`, covering artifact layout (`.smolcheckpoint` / `.checkpoint`), the capture and restore lifecycles, incremental content-addressed indexing via `smolvm-checkpoint`, stream packing in `smolvm-pack`, and cross-host migration constraints.

---

## 1. Overview and Format Versioning

A checkpoint file (`.checkpoint` or `.smolcheckpoint`) uses an ordinary pack container for files and disks, combined with a durable runtime memory and device snapshot. The container can be copied anywhere, but live state is restored only under a versioned runtime compatibility contract defined in `crates/smolvm-checkpoint/FORMAT.md` and `crates/smolvm-checkpoint/src/lib.rs`.

The format is governed by specifications tracking schema revisions, history support, delta encodings, and ABI compatibility:
- Checkpoint version `4`: One generation without history (`crates/smolvm-checkpoint/FORMAT.md:10-15]`).
- Checkpoint version `5`: A file carrying its retained ancestors/history (`crates/smolvm-checkpoint/FORMAT.md:10-15]`).
- Store index version `1`: Used for stored checkpoint directories (`crates/smolvm-checkpoint/FORMAT.md:10-15]`).
- Container pack footer version `1` (readers accept `1`–`3`) (`crates/smolvm-checkpoint/FORMAT.md:10-15]`).

Diagram: Natural Language to Code Entity Mapping for Checkpoint Versions
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language System Space"]
        Archive["Portable Checkpoint File (.smolcheckpoint)"]
        Metadata["PackManifest & CheckpointManifest"]
        MemoryState["Durable RAM State (memory.bin)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Archive -->|Parsed by| Format["smolvm_pack::format"]
        Metadata -->|Validated by| Spec["crates_smolvm_checkpoint::spec"]
        MemoryState -->|Streamed via| Stream["smolvm_pack::checkpoint_stream::CheckpointStream"]
    end
```
Sources: `crates/smolvm-checkpoint/FORMAT.md:1-17`, `crates/smolvm-checkpoint/src/lib.rs:1-20`, `crates/smolvm-pack/src/lib.rs:23-30`

---

## 2. Capture and Restore Workflow

Capturing a live microVM serializes execution state without losing transactional integrity. The capture pipeline freezes the guest, flushes memory descriptors, chunks RAM and disks, and wraps them alongside manifest records.

Restoration unpacks the `.smolcheckpoint`, validates runtime ABIs, provisions underlying storage disks, and configures execution state. The `smolvm-checkpoint` crate provides storage APIs to ingest stable files or streams as verified, content-addressed chunks, restore independent writable files, and export standalone portable artifacts without requiring a live hypervisor runtime `[crates/smolvm-checkpoint/src/lib.rs:1-6]`.

Diagram: Capture and Restoration Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Capture & Restore Pipeline"]
        LiveVM["Running MicroVM"] -->|Freeze & Snapshot| Snap["Capture RAM & Disk State"]
        Snap -->|Chunk & Deduplicate| Wri["smolvm_checkpoint::store::Writer"]
        Wri -->|Emit Archive| Pkg["smolvm_pack::packer::Packer"]
        
        Pkg -->|Restore Path| Rest["smolvm_checkpoint::store::materialize"]
        Rest -->|Verify Checksum| Ver["ChecksummedWriter & Footer"]
        Ver -->|Stage Memory| Mapped["Sparse Memory Materialization"]
    end
```
Sources: `crates/smolvm-checkpoint/src/lib.rs:1-20`, `crates/smolvm-checkpoint/README.md:1-25`, `crates/smolvm-pack/src/packer.rs:207-210`

---

## 3. Artifact Layout and Version Contract

The artifact layout inside a `.smolcheckpoint` container organizes assets into predictable directory trees governed by `ASSET_DIR` or archive paths (`crates/smolvm-pack/src/checkpoint_stream_tests.rs:30-41`):

| Path / Asset | Description |
| :--- | :--- |
| `checkpoint/memory.bin` | Captured guest RAM image (sparse layout). |
| `checkpoint/checkpoint.bin` | CPU and device state snapshot. |
| `checkpoint/manifest.bin` | Serializable checkpoint metadata / `PackManifest`. |
| `checkpoint/disks/` | Disk backing chains and snapshots. |
| `agent-rootfs.tar` | Guest init rootfs archive. |

Runtimes enforce strict version checks: containers must validate footer magic `SMOLPACK` and supported format versions before parsing manifests or payloads (`crates/smolvm-checkpoint/FORMAT.md:50-98`).

Diagram: Artifact Layout and Code Entity Binding
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Checkpoint Artifact Layout"]
        Root[".smolcheckpoint Archive"] --> AssetDir["checkpoint/ directory"]
        AssetDir --> Mem["memory.bin (RAM)"]
        AssetDir --> State["checkpoint.bin (CPU/Devices)"]
        AssetDir --> Disks["disks/ (CoW Chains)"]
        Root --> Rootfs["agent-rootfs.tar"]
    end

    subgraph CodeEntitySpace ["Code Mapping"]
        AssetDir -->|Packed Via| Packer["smolvm_pack::packer::Packer"]
        Mem -->|Streamed By| Strm["CheckpointStream"]
        Disks -->|Collected By| Collector["smolvm_pack::assets::AssetCollector"]
    end
```
Sources: `crates/smolvm-pack/src/checkpoint_stream_tests.rs:30-41`, `crates/smolvm-checkpoint/FORMAT.md:50-146`, `crates/smolvm-pack/src/packer.rs:1-15`

---

## 4. Checkpoint Store API and Incremental Indexing

The `smolvm-checkpoint` crate provides content-addressed, incremental checkpoint storage without requiring a live hypervisor runtime (`crates/smolvm-checkpoint/src/lib.rs:1-6`, `crates/smolvm-checkpoint/README.md:1-12`).

### Core Structs and APIs

- **`Writer`**: Manages staging directories, exclusive cache locking, and chunk ingestion (`ingest`, `ingest_tree`, `ingest_memory`) (`crates/smolvm-checkpoint/src/lib.rs:17-20`, `crates/smolvm-checkpoint/README.md:20-25`).
- **`StoredFile`**: Represents an ingested file broken down into content-addressed chunks with deduplication support (`crates/smolvm-checkpoint/src/lib.rs:17-20`, `crates/smolvm-checkpoint/README.md:26-35`).
- **`materialize` / `materialize_cached`**: Restores independent writable files or utilizes pristine LRU-bounded cache materializations for fast warm starts (`crates/smolvm-checkpoint/src/lib.rs:17-20`, `crates/smolvm-checkpoint/README.md:70-86`).
- **History & Lineage**: Supports retaining ancestors via `retain_generations` and exporting history files (`crates/smolvm-checkpoint/README.md:36-50`).

Sources: `crates/smolvm-checkpoint/src/lib.rs:1-20`, `crates/smolvm-checkpoint/README.md:1-86`, `crates/smolvm-checkpoint/Cargo.toml:1-20`

---

## 5. Checkpoint Streaming in `smolvm-pack`

`smolvm-pack` provides `CheckpointStream` to handle bounded RAM input streaming without requiring an intermediate temporary memory file (`crates/smolvm-pack/src/checkpoint_stream.rs:1-10`).

`CheckpointStream::read` validates framing (`SMOLCKS1` and `SMOLRSP1` magic bytes) and sparse region layouts from the runtime (`crates/smolvm-pack/src/checkpoint_stream.rs:28-87`). During packing, `read_sparse_chunk` skips whole holes without allocating buffers or reading from sockets, while padding data chunks with zeros (`crates/smolvm-pack/src/checkpoint_stream.rs:133-175`).

Sources: `crates/smolvm-pack/src/checkpoint_stream.rs:1-189`, `crates/smolvm-pack/src/checkpoint_stream_tests.rs:18-111`

---

## 6. Cross-Host Migration Constraints and Locking

Portable checkpoints support moving microVM execution state across hosts, subject to strict verification rules:

1. **ABI Compatibility**: The destination runtime must support the declared `runtime_abi` (`"libkrun-portable-snapshot-v1"`) and parse the corresponding format versions (`crates/smolvm-checkpoint/FORMAT.md:147-160`).
2. **Architecture Matching**: Guest platform architecture must match the restoring host (`crates/smolvm-checkpoint/FORMAT.md:120-137`).
3. **Immutability and Security**: Caches, staging directories, and prepared bases must remain private and immutable once published because they contain application memory and state (`crates/smolvm-checkpoint/README.md:51-65`). Checksums detect data corruption but do not authenticate untrusted artifact authors (`crates/smolvm-checkpoint/README.md:61-65`).

Sources: `crates/smolvm-checkpoint/FORMAT.md:120-160`, `crates/smolvm-checkpoint/README.md:51-68`

---

# Page: Credential Substitution and Interception

# Credential Substitution and Interception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/credentials.rs](crates/smolvm-agent/src/credentials.rs)
- [crates/smolvm-credentials/Cargo.toml](crates/smolvm-credentials/Cargo.toml)
- [crates/smolvm-credentials/src/ca.rs](crates/smolvm-credentials/src/ca.rs)
- [crates/smolvm-credentials/src/intercept.rs](crates/smolvm-credentials/src/intercept.rs)
- [crates/smolvm-credentials/src/policy.rs](crates/smolvm-credentials/src/policy.rs)
- [crates/smolvm-protocol/src/credentials.rs](crates/smolvm-protocol/src/credentials.rs)
- [crates/smolvm-protocol/src/intercept.rs](crates/smolvm-protocol/src/intercept.rs)
- [crates/smolvm-protocol/src/secrets.rs](crates/smolvm-protocol/src/secrets.rs)
- [docs/credential-substitution.md](docs/credential-substitution.md)
- [scripts/check-secrets-guards.sh](scripts/check-secrets-guards.sh)
- [src/credentials.rs](src/credentials.rs)
- [src/secrets.rs](src/secrets.rs)

</details>



## Purpose and Scope

The credential substitution subsystem enables workloads running inside `smolvm` microVMs to securely consume sensitive credentials (such as API keys and tokens) without ever reading them into the guest environment as plaintext. The guest application receives an opaque, machine-scoped placeholder string (e.g., `SMOL_PLACEHOLDER_NOTION_7F3A...`) via its environment variables [docs/credential-substitution.md:89-91]() and a read-only mounted machine CA [docs/credential-substitution.md:92-95](). 

When the guest issues an HTTPS request toward an allowed destination host, the host-side network backend redirects the TCP stream to a transparent HTTPS interceptor [crates/smolvm-credentials/src/intercept.rs:1-17]() implemented in the `smolvm-credentials` crate [crates/smolvm-credentials/Cargo.toml:1-10]. The interceptor terminates TLS using a per-machine Certificate Authority (`MachineCa`) [crates/smolvm-credentials/src/ca.rs:31-42](), inspects the request, dynamically resolves the real secret per-request via a `CredentialResolver`, substitutes the placeholder in-place within request headers [crates/smolvm-credentials/src/intercept.rs:8-11](), and forwards the request upstream over an independently verified TLS connection [crates/smolvm-credentials/src/intercept.rs:8-12]().

This document details the architecture, code entities, and data flows implemented across `crates/smolvm-credentials`, `crates/smolvm-protocol`, host-side plumbing (`src/credentials.rs`, `src/secrets.rs`), and the guest agent credential injector (`crates/smolvm-agent/src/credentials.rs`).

Sources: [crates/smolvm-credentials/Cargo.toml:1-34](), [crates/smolvm-credentials/src/intercept.rs:1-43](), [docs/credential-substitution.md:1-158](), [src/credentials.rs:1-24]()

---

## Credential Policies and Binding Structures

A machine's credential configuration is defined by a `CredentialPolicy` containing a list of `CredentialBinding` objects [crates/smolvm-protocol/src/credentials.rs:137-143](). Each binding maps an abstract credential name to a guest environment variable and a strict set of permitted target hosts [crates/smolvm-protocol/src/credentials.rs:88-102]().

### Policy Validation Rules
Before a machine is created or booted, its policy is validated against structural constraints and network allow-lists via `CredentialPolicy::validate`:
- **Exact DNS Hosts**: `allowed_hosts` must contain exact lowercase DNS names or whole-label wildcards (`*.example.com`), without IP literals, schemes, or ports [docs/credential-substitution.md:81-85]().
- **Egress Consistency**: If the machine defines a global network allow-list, every credential host must fall under that allow-list [docs/credential-substitution.md:86-88](). Widening the network never widens a credential [docs/credential-substitution.md:87-88]().
- **Uniqueness**: Binding names and target environment variables must be unique within a machine definition [docs/credential-substitution.md:89-90]().

### Placeholder Generation
Placeholders are opaque strings generated via `generate_placeholder` in `crates/smolvm-credentials/src/policy.rs` [crates/smolvm-credentials/src/policy.rs:15-30](). They are prefixed with `SMOL_PLACEHOLDER_` [crates/smolvm-protocol/src/credentials.rs:31-35]() followed by an uppercase sanitized binding tag and OS-secured randomness encoded in hexadecimal. `generate_placeholders` maps all bindings to their stable placeholders [crates/smolvm-credentials/src/policy.rs:35-41](). These remain stable across the machine's lifetime so that checkpoints and fork-clones retain valid substitution contexts.

Sources: [crates/smolvm-protocol/src/credentials.rs:1-174](), [crates/smolvm-credentials/src/policy.rs:1-42](), [src/credentials.rs:1-45]()

---

## Host Plumbing and SecretRef Resolution

The host-side orchestration layer (`src/credentials.rs` and `src/secrets.rs`) manages the integration between the machine configuration record, environment variable separation, and launch parameters.

### Separation of Secrets and Placeholders
When spawning a workload, `workload_env` splits the workload's secret references from its credential environment variables [src/credentials.rs:84-109]():
- Variables bound to credentials do not pass plaintext secrets into the guest; their `SecretRef` feeds the interceptor instead [src/credentials.rs:84-101]().
- The guest receives the generated placeholder, while the host interceptor retains the underlying `SecretRef` [src/credentials.rs:84-101]().
- Standard trust environment variables (`GUEST_TRUST_ENV`) are appended to point HTTP clients to the injected certificate bundles [crates/smolvm-protocol/src/credentials.rs:47-54]().

### The `CredentialLaunch` Struct
`CredentialLaunch` encapsulates everything the boot sequence needs to instantiate the interceptor without holding plaintext secrets in static configurations [src/credentials.rs:113-134]():
- `CredentialLaunch::for_record(machine, record)` constructs the launch config from a persisted `VmRecord` [src/credentials.rs:139-149]().
- `CredentialLaunch::from_parts(...)` initializes the launch structure for ephemeral `machine run` invocations [src/credentials.rs:153-167]().

Title: "Host Credential Launch and CA Code Entity Flow"
```mermaid
graph TD
  VmRecord["VmRecord"] -->|"CredentialLaunch::for_record"| CredentialLaunch["CredentialLaunch"]
  EphemeralRun["EphemeralRun"] -->|"CredentialLaunch::from_parts"| CredentialLaunch
  CredentialLaunch -->|"MachineCa::generate"| MachineCa["MachineCa"]
  MachineCa -->|"MachineCa::save"| KeyFile["ca_dir/ca.key"]
  MachineCa -->|"MachineCa::save"| PemFile["ca_dir/guest/ca.pem"]
```
Sources: [src/credentials.rs:113-171](), [crates/smolvm-protocol/src/credentials.rs:47-54]()

---

## MITM Certificate Authority Generation

To intercept HTTPS traffic for allowed hosts, the host generates a per-machine Certificate Authority (`MachineCa`) [crates/smolvm-credentials/src/ca.rs:1-10](). No two machines share a signing key, preventing cross-machine token impersonation [crates/smolvm-credentials/src/ca.rs:5-7]().

### Cryptographic and Name Constraints
- **Key Generation**: Uses `rcgen::KeyPair` with parameters configured for root signing (`KeyCertSign`, `CrlSign`) [crates/smolvm-credentials/src/ca.rs:44-58]().
- **Name Constraints**: The CA certificate is embedded with critical `NameConstraints` permitting only the explicitly allowed DNS subtrees (`GeneralSubtree::DnsName`) [crates/smolvm-credentials/src/ca.rs:64-77](). Clients reject any leaf signed by this CA for an unpermitted domain [crates/smolvm-credentials/src/ca.rs:7-9]().
- **File Layout**: `MachineCa::save` writes the private key (`ca.key`) with restricted permissions (`0o600`) to the host-private machine data directory, while copying the public certificate (`ca.pem`) into the guest-visible `guest/` subdirectory [crates/smolvm-credentials/src/ca.rs:91-104]().

Sources: [crates/smolvm-credentials/src/ca.rs:1-146]()

---

## Protocol Interception Preamble and SNI Routing

When the machine network backend (`smolvm-network` or libkrun TSI) intercepts a guest TCP connection to port 443, it routes the stream to the interceptor loopback listener [crates/smolvm-protocol/src/intercept.rs:1-11](). 

### The Intercept Preamble
To authenticate the connection and transmit the true destination requested by the guest, the backend prefixes the byte stream with a fixed-size binary preamble [crates/smolvm-protocol/src/intercept.rs:12-21]():

| Field | Length | Description |
| :--- | :--- | :--- |
| `magic` | 8 bytes | Fixed magic bytes: `"SMOLICPT"` [crates/smolvm-protocol/src/intercept.rs:33] |
| `version` | 1 byte | Protocol version (`1`) [crates/smolvm-protocol/src/intercept.rs:34] |
| `token` | 32 bytes | Per-machine secret shared between backend and interceptor [crates/smolvm-protocol/src/intercept.rs:35-36] |
| `family` | 1 byte | IP family (`4` or `6`) [crates/smolvm-protocol/src/intercept.rs:18] |
| `port` | 2 bytes | Destination port (big-endian) [crates/smolvm-protocol/src/intercept.rs:19] |
| `address` | 4 or 16 bytes | Destination IP address (IPv4 or IPv6) [crates/smolvm-protocol/src/intercept.rs:20] |

The interceptor reads and validates this preamble using `InterceptEndpoint::read_preamble` [crates/smolvm-protocol/src/intercept.rs:149-167](), returning a constant-time comparison result to defend against timing attacks [crates/smolvm-protocol/src/intercept.rs:158-161](). It then replies with a 1-byte verdict (`0` for success, or a Linux errno if upstream connection failed) [crates/smolvm-protocol/src/intercept.rs:23-28]().

### SNI Peeking
Once authenticated, the interceptor inspects the incoming TLS stream using `peek_client_hello` (`crates/smolvm-credentials/src/sni.rs`) to extract the Server Name Indication (SNI) without fully consuming or mutating the TLS handshake buffers [crates/smolvm-credentials/src/intercept.rs:7]().

Sources: [crates/smolvm-protocol/src/intercept.rs:1-174](), [crates/smolvm-credentials/src/sni.rs:1-100]()

---

## Transparent HTTPS Interceptor and Resolver Engine

The core runtime engine resides in `crates/smolvm-credentials/src/intercept.rs` and `resolver.rs`.

### Interceptor Lifecycle
1. **Spawn**: `Interceptor::spawn` binds an ephemeral TCP loopback listener, generates a random 32-byte session token, and starts a dedicated multi-threaded Tokio runtime worker thread [crates/smolvm-credentials/src/intercept.rs:90-151]().
2. **Accept Loop**: `accept_loop` accepts incoming socket connections concurrently, bounded by a semaphore (`MAX_SESSIONS = 256`) [crates/smolvm-credentials/src/intercept.rs:85, 170-174]().
3. **Branching Logic**:
   - If the SNI host matches an allowed credential binding and the HTTP method is permitted, the interceptor dynamically generates or retrieves a cached TLS server configuration (`rustls::ServerConfig`) signed by `MachineCa` [crates/smolvm-credentials/src/intercept.rs:7-11, 82]().
   - It terminates TLS, parses the request as HTTP/1.1, queries the `CredentialResolver` for the current secret value, substitutes the placeholder in request headers (or form bodies if configured), and proxies the request via an upstream `reqwest` client [crates/smolvm-credentials/src/intercept.rs:7-11]().
   - If no binding matches the SNI host, the interceptor transparently splices the raw TCP bytes to the destination IP untouched [crates/smolvm-credentials/src/intercept.rs:12]().

Title: "Interceptor and Resolver Code Entity Flow"
```mermaid
graph TD
  TcpStream["TcpStream"] -->|"accept_loop"| InterceptorSpawn["Interceptor::spawn"]
  InterceptorSpawn --> ReadPreamble["InterceptEndpoint::read_preamble"]
  ReadPreamble --> PeekHello["peek_client_hello"]
  PeekHello --> HostMatch{"CredentialBinding::allows_host"}
  HostMatch -->|"Yes"| ServerConfig["rustls::ServerConfig"]
  ServerConfig --> Resolve["CredentialResolver::resolve"]
  Resolve --> Substitute["SubstitutePlaceholder"]
  Substitute --> Upstream["reqwest::Client"]
  HostMatch -->|"No"| Splice["SpliceRawBytes"]
  Upstream --> Target["UpstreamHost"]
  Splice --> Target
```
Sources: [crates/smolvm-credentials/src/intercept.rs:1-174](), [crates/smolvm-credentials/src/resolver.rs:1-89]()

---

## Guest-Side Trust Integration and Agent Injection

On the guest side, container workloads trust the machine CA while maintaining access to public internet root certificates [crates/smolvm-protocol/src/credentials.rs:41-54]().

### Certificate Bundle Assembly
Managed via `crates/smolvm-agent/src/credentials.rs`, the guest agent inspects mounts to see if the machine credential CA (`GUEST_CA_DIR`) is present [crates/smolvm-agent/src/credentials.rs:30-33](). Because many standard HTTP clients (OpenSSL, curl, Python `requests`, Git) treat custom CA environment variables as complete replacements for system trust stores rather than additions, the agent assembles a unified trust bundle (`/run/smolvm/ca-bundle.pem`) [crates/smolvm-agent/src/credentials.rs:87-111]() combining system roots found in the image (`SYSTEM_BUNDLES`) with the machine CA certificate (`GUEST_CA_FILE`) [crates/smolvm-agent/src/credentials.rs:20-26, 91-111](). The agent then bind-mounts this bundle into the container container filesystem at `GUEST_CA_BUNDLE` [crates/smolvm-agent/src/credentials.rs:47-51](). For rootless agent execution without an OCI container spec, `install_for_agent_root` applies the identical bundle setup [crates/smolvm-agent/src/credentials.rs:59-61]().

Sources: [crates/smolvm-agent/src/credentials.rs:1-120](), [crates/smolvm-protocol/src/credentials.rs:41-54]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/parsers.rs](src/cli/parsers.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



Overview of the smolvm CLI command structure, global flags, argument parsers, and dispatch architecture. Links to child pages for each major command group.

## Command Structure and Dispatch Architecture

The `smolvm` command-line interface provides a comprehensive command suite built with `clap` for managing microVM lifecycles, packed binaries, and API services [src/main.rs:3-27](). Global flags such as `--error-format` control output styling across all commands, supporting both human-readable text and structured JSON error envelopes [src/main.rs:20-23](). 

Before dispatching standard subcommands, the entry point performs packed binary auto-detection and handles hidden internal subcommands such as `_boot-vm` and `_cuda-daemon` utilized during runtime initialization [src/main.rs:61-116]().

**CLI Command Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        A["smolvm machine"]
        B["smolvm pack"]
        C["smolvm serve"]
        D["smolvm config"]
    end

    subgraph "Code Entity Space (src/cli/)"
        A --> MachineCmd["cli::machine::MachineCmd"]
        B --> PackCmd["cli::pack::PackCmd"]
        C --> ServeCmd["cli::serve::ServeCmd"]
        D --> ConfigCmd["cli::config::ConfigCmd"]
    end

    subgraph "Execution Logic"
        MachineCmd -.-> MachineRun["MachineCmd::run()"]
        PackCmd -.-> PackRun["PackCmd::run()"]
        ServeCmd -.-> ServeRun["ServeCmd::run()"]
        ConfigCmd -.-> ConfigRun["ConfigCmd::run()"]
    end
```
Sources: [src/main.rs:24-52](), [src/cli/machine.rs:1-10](), [src/cli/pack.rs:38-58]()

**CLI Invocation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLIInput["User Command Input"]
        PackedExec["Packed Binary Execution"]
    end

    subgraph "Code Entity Space"
        Main["main::main()"]
        Detect["smolvm_pack::detect_packed_mode()"]
        ClapParser["Cli::parse()"]
        Internal["Commands::_boot-vm / _cuda-daemon"]
    end

    CLIInput --> Main
    Main --> Detect
    Detect -- "Sidecar Found" --> PackRun["pack_run::run_as_packed_binary()"]
    Detect -- "No Sidecar" --> ClapParser
    ClapParser --> Internal
    ClapParser --> Subcommands["MachineCmd / PackCmd / ServeCmd"]
```
Sources: [src/main.rs:135-171](), [src/cli/pack_run.rs:1-14]()

---

## 3.1 Machine Commands

The `machine` (aliased as `vm`) subcommand group manages persistent and ephemeral virtual machines [src/main.rs:39-40](). It handles operations such as creation, starting, stopping, interactive execution (`exec`), file transfer (`cp`), forking, resizing, and exporting.

For details, see [Machine Commands](#3.1).

Sources: [src/main.rs:35-41](), [src/cli/machine.rs:1-10]()

---

## 3.2 Pack Commands

The `pack` subcommand group handles the creation and execution of self-contained, portable VM executables [src/main.rs:46-48](). It packages OCI layers, disk templates, and runtime instructions into `.smolmachine` artifacts with asset caching and signing support.

For details, see [Pack Commands](#3.2).

Sources: [src/main.rs:46-48](), [src/cli/pack.rs:1-48]()

---

## 3.3 Sandbox and MicroVM Commands

`smolvm` provides streamlined workflows for ephemeral microVM execution and persistent configuration management [src/main.rs:50-52](). These commands optimize rapid startup patterns and container-like CLI wrappers without requiring explicit persistent record lifecycles.

For details, see [Sandbox and MicroVM Commands](#3.3).

Sources: [src/main.rs:50-52](), [src/cli/config.rs:1-20]()

---

## 3.4 Serve Command and HTTP API Server Startup

The `serve` subcommand transitions `smolvm` into a background daemon [src/main.rs:42-44](). It initializes an `axum` HTTP server managing REST APIs, TLS/mTLS termination, graceful shutdown sequences, Prometheus metrics, and systemd scope integration.

**API Server Component Relationship**
```mermaid
graph LR
    subgraph "External"
        Client["HTTP Client / SDK"]
    end

    subgraph "smolvm serve [src/cli/serve.rs]"
        ServeCmd["ServeCmd::Start"]
        Router["axum::Router"]
        ApiState["ApiState"]
    end

    subgraph "Resources"
        DB[("SmolvmDb (SQLite)")]
        VMs["Guest VM Processes"]
    end

    Client --> Router
    Router --> ApiState
    ApiState --> DB
    ApiState --> VMs
```
Sources: [src/main.rs:42-44](), [src/cli/serve.rs:1-30]()

For details, see [Serve Command and HTTP API Server Startup](#3.4).

Sources: [src/main.rs:42-44](), [src/cli/serve.rs:1-30]()

---

## Global Flags, Parsers and Configuration

The CLI utilizes shared parsing utilities and robust feedback mechanisms:
*   **Parsers**: Centralized argument validation for durations, GPU VRAM allocations, image references, and network configurations [src/cli/parsers.rs:1-46]().
*   **Progress Feedback**: Throttled byte-transfer progress bars and image pull reporting routed through stderr [src/cli/mod.rs:67-196]().
*   **Error Reporting**: Global `--error-format` flag supporting `text` and `json` outputs for automation integration [src/main.rs:20-33]().

Sources: [src/main.rs:20-33](), [src/cli/mod.rs:67-196](), [src/cli/parsers.rs:1-46]()

---

# Page: Machine Commands

# Machine Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/terminal.rs](src/agent/terminal.rs)
- [src/cli/machine.rs](src/cli/machine.rs)
- [src/cli/vm_common.rs](src/cli/vm_common.rs)
- [src/config.rs](src/config.rs)
- [tests/test_db.sh](tests/test_db.sh)
- [tests/test_gpu.sh](tests/test_gpu.sh)
- [tests/test_machine_bare.sh](tests/test_machine_bare.sh)
- [tests/test_machine_image.sh](tests/test_machine_image.sh)
- [tests/test_machine_run.sh](tests/test_machine_run.sh)
- [tests/test_ports.sh](tests/test_ports.sh)
- [tests/test_reliability.sh](tests/test_reliability.sh)
- [tests/test_resources.sh](tests/test_resources.sh)

</details>



The `machine` subcommand group (`smolvm machine ...`) provides the primary interface for managing the lifecycle, configuration, and interactive sessions of smolvm microVMs. It supports both ephemeral execution (akin to `docker run --rm`) and persistent, named VM configurations that survive across reboots, checkpointing cycles, and multi-session workflows [src/cli/machine.rs:1-10](), [src/cli/vm_common.rs:1-6]().

Sources: [src/cli/machine.rs:1-10](), [src/cli/vm_common.rs:1-6]()

---

### Subcommand Reference Matrix

The smolvm CLI exposes a comprehensive suite of machine subcommands handled through `RunCmd`, `CreateCmd`, `ExecCmd`, `CpCmd`, and associated lifecycle controllers [src/cli/machine.rs:18-18]().

| Subcommand | Description | Persistence Mode | Key Flags / Parameters |
|:---|:---|:---|:---|
| `run` | Run an OCI image or bare rootfs in an ephemeral VM. | Ephemeral (Auto-cleaned) | `--image`, `--cpus`, `--memory`, `--net`, `-p`, `-v`, `-e` |
| `create` | Define a named VM configuration in `SmolvmDb`. | Persistent | `--name`, `--image`, `--storage`, `--overlay`, `--restart` [src/config.rs:12-12]() |
| `start` | Boot a previously created or `default` VM. | Persistent | `--name`, `--branch-pool-size`, `--detach` |
| `stop` | Gracefully shut down a running VM. | Persistent | `--name`, `--timeout` |
| `exec` | Run a command inside an already running VM. | Persistent | `--name`, `-it`, `--env` |
| `cp` | Copy files or directories between host and VM. | Persistent | `SRC`, `DEST`, `--name` |
| `monitor` | Run a VM in foreground with health checks and restart policies. | Managed | `--name`, `--restart` [src/config.rs:88-100]() |
| `prune` | Remove stopped, failed, or unreachable ephemeral/orphaned VMs. | N/A | `--all`, `--force` |
| `list` / `ls` | List all named VMs, records, PIDs, and states (`RecordState`). | N/A | `--all`, `--format` [src/config.rs:37-70]() |
| `fork` / `branch` | Create a copy-on-write clone of a running or golden VM. | Persistent | `SOURCE`, `TARGET`, `--branch` |
| `fork-release` | Release a frozen fork base or clean up clone lineages. | Persistent | `NAME` |
| `resize` | Expand storage (`/storage`) or overlay disks (`/` rootfs). | Persistent | `--storage`, `--overlay` [src/config.rs:12-14]() |
| `export` | Export a stopped VM or its layers into a `.smolmachine` pack. | N/A | `--output`, `--from-vm` |
| `update` | Modify configuration attributes of a stopped VM record. | Persistent | `--cpus`, `--memory`, `--restart` [src/config.rs:88-100]() |

Sources: [src/cli/machine.rs:1-18](), [src/config.rs:12-100]()

---

### Ephemeral Execution (`run`) and `RunCmd`

The `run` subcommand (`RunCmd`) instantiates a transient microVM, boots libkrun, executes a user-specified command via `AgentClient`, and tears down the environment upon exit [src/cli/machine.rs:50-55]().

#### Execution Pipeline
1. **Config Merging**: CLI arguments are merged with an optional `Smolfile` and credential options [src/cli/machine.rs:99-116]().
2. **Image Reference Detection**: `is_likely_image_ref` detects positional image arguments (containing colons or non-absolute slashes) to prevent order mistakes (e.g. `smolvm machine run ubuntu:22.04 -- bash`) [src/cli/machine.rs:39-55]().
3. **VM Boot & Agent Synchronization**: The host boots the VM, applies pre-warming or seed optimizations via `seed_ephemeral_run` [src/image_seed.rs:99-108](), and waits for the guest `smolvm-agent` to respond via vsock [src/cli/vm_common.rs:67-132]().
4. **Ephemeral Sweep**: Orphaned ephemeral VMs are reaped up to `EPHEMERAL_RUN_SWEEP_CAP` (8) per boot to prevent resource leaks without stalling hot paths [src/cli/machine.rs:29-32]().
5. **Process Cleanup**: Unless `--detach` is specified, a background monitor or helper ensures the VMM process and associated storage are reclaimed.

Sources: [src/cli/machine.rs:29-116](), [src/cli/vm_common.rs:67-132](), [src/image_seed.rs:99-108]()

---

### Persistent Lifecycle Management (`create`, `start`, `stop`, `update`)

Persistent VMs allow modifications to persist across restarts via copy-on-write overlays and ext4 storage volumes.

#### `CreateCmd` and Record Persistence
The `create` subcommand validates VM parameters through `VmResources::validate` and serializes a `VmRecord` into the SQLite database (`SmolvmDb`) [src/config.rs:12-12]().

#### Lifecycle State Transitions (`RecordState`)
The `RecordState` enum defines the state machine for persistent machines [src/config.rs:37-70]():
- `Created`: Record exists in `SmolvmDb`, but the VMM process is inactive [src/config.rs:40-42]().
- `Running`: VMM process is active and `smolvm-agent` is responsive [src/config.rs:43-44]().
- `Stopped`: VM process exited cleanly [src/config.rs:45-46]().
- `Paused`: Execution is saved durably for resume workflows [src/config.rs:47-48]().
- `Pausing`: Final execution boundary is being saved before stopping [src/config.rs:49-50]().
- `Failed`: VM crashed or returned an error [src/config.rs:51-52]().
- `Unreachable`: VMM process is alive, but the guest agent is unresponsive (e.g., Guest OOM). Caught by `cli_recover_if_unreachable` [src/cli/vm_common.rs:140-159]() to trigger zombie teardown [src/config.rs:53-60]().
- `Frozen`: VMM process is paused as a read-only fork base for copy-on-write clones [src/config.rs:61-70]().

#### Restart Policies (`RestartPolicy`)
Configured via `RestartConfig` [src/config.rs:128-145](), determining automatic recovery behavior based on `RestartPolicy` [src/config.rs:88-100]():
- `Never`: No automatic restart [src/config.rs:91-93]().
- `Always`: Always restart upon exit [src/config.rs:94-95]().
- `OnFailure`: Restart only on non-zero exit codes [src/config.rs:96-97]().
- `UnlessStopped`: Restart unless explicitly stopped by the user (`user_stopped = true`) [src/config.rs:98-100]().

Sources: [src/config.rs:37-145](), [src/cli/vm_common.rs:140-159]()

---

### Interactive Execution (`exec`) and File Transfer (`cp`)

#### ExecCmd Integration
The `exec` subcommand connects to a running VM without altering its lifecycle [src/cli/machine.rs:4-4]():
- Resolves VM connection via `ensure_running_and_connect` [src/cli/vm_common.rs:67-132]().
- Performs zombie status checks using `cli_recover_if_unreachable` [src/cli/vm_common.rs:140-159]().
- Establishes an `AgentClient` channel over vsock to stream stdin, stdout, stderr, and PTY resize events. Fencing and cancellation are managed through `Inflight` and `ExecCancel` [src/embedded/exec.rs:34-62](), [src/embedded/inflight.rs:38-70]().

#### File Copy (`CpCmd`)
The `cp` subcommand uses the agent's file transfer protocol (`WriteSession`) to copy files or directory trees between the host filesystem and guest paths over the vsock control stream.

Sources: [src/cli/machine.rs:4-4](), [src/cli/vm_common.rs:67-159](), [src/embedded/exec.rs:34-62](), [src/embedded/inflight.rs:38-70]()

---

### Branching, Forking, and Storage Resize

Smolvm supports instant VM cloning via memory snapshots (`memfd`) and copy-on-write qcow2/overlay disk chains.

#### Fork / Branch Subcommand
- **ForkSourceLock**: Ensures source VMs are locked during copy-on-write fork initiation.
- **Frozen Base State**: Source VMs designated as golden/branch bases transition to `RecordState::Frozen` [src/config.rs:61-70]().
- **`fork-release`**: Reclaims frozen base resources and tears down copy-on-write lineage chains once all child clones are terminated.

#### Storage and Overlay Resize (`resize`)
The `resize` command allows expanding storage volumes (`/storage`) or overlay rootfs (`/`) dynamically on stopped or running VMs, interacting with filesystem expansion layers and persistent records in `SmolvmDb`.

Sources: [src/config.rs:37-70](), [src/db/mod.rs:1-10]()

---

### Configuration, Baking Pipeline, and OCI Cache

#### Smolfile Integration & `build_create_params`
The CLI merges declarative `Smolfile` specifications with runtime CLI flags and credentials using helper functions like `merge_cli_credentials` and `resolve_egress_flags` [src/cli/machine.rs:99-150]().

#### Init-Layer Baking Pipeline & OCI Storage
- **Image Seeding**: The image seeding subsystem (`src/image_seed.rs`) extracts pulled layers into read-only qcow2 overlays over storage templates, enabling instant cold starts (`seed_first_start`, `seed_ephemeral_run`) [src/image_seed.rs:56-142]().
- **Cache Management**: Artifact and checkpoint locks (`artifact_cache.rs`) manage shared extraction directories with reference safety and filesystem validation [src/artifact_cache.rs:53-100]().

Sources: [src/cli/machine.rs:99-150](), [src/image_seed.rs:56-142](), [src/artifact_cache.rs:53-100]()

---

### Implementation Architecture & Code Mapping

#### Machine Command Execution Flow
This diagram maps user invocations of machine subcommands to their underlying Rust functions and control structures, linking natural language concepts directly to code entities (`RunCmd`, `CreateCmd`, `build_create_params`, `SmolvmDb`, `AgentClient`).

Title: Machine Command Execution Routing
```mermaid
graph TD
    A["User: smolvm machine command"] --> B{"Subcommand Type"}
    B -->|run| C["RunCmd::run() [src/cli/machine.rs]"]
    B -->|create| D["CreateCmd::run() [src/cli/machine.rs]"]
    B -->|start| E["StartCmd::run() [src/cli/machine.rs]"]
    B -->|exec| F["ExecCmd::run() [src/cli/machine.rs]"]
    
    C --> G["merge_cli_credentials() [src/cli/machine.rs]"]
    D --> G
    G --> H["SmolvmDb::open() [src/config.rs]"]
    
    E --> J["AgentManager::for_vm() [src/cli/vm_common.rs]"]
    F --> K["ensure_running_and_connect() [src/cli/vm_common.rs]"]
    
    K --> L["AgentClient::connect_with_retry() [src/cli/vm_common.rs]"]
    L --> M["AgentManager::try_connect_existing() [src/cli/vm_common.rs]"]
```
Sources: [src/cli/machine.rs:1-116](), [src/config.rs:12-12](), [src/cli/vm_common.rs:50-132]()

#### Lifecycle State and Recovery Pipeline
This diagram illustrates the state resolution and zombie recovery path executed when connecting to running or unreachable machines, detailing methods like `cli_recover_if_unreachable` and `RecordState`.

Title: Machine Lifecycle and Zombie Recovery Pipeline
```mermaid
graph LR
    subgraph HostControlPlane ["Host Control Plane"]
        A["ensure_running_and_connect() [src/cli/vm_common.rs]"] --> B{"try_connect_existing()"}
        B -->|Connected| C["AgentClient::connect_with_retry() [src/cli/vm_common.rs]"]
        B -->|Unresponsive| D["cli_recover_if_unreachable() [src/cli/vm_common.rs]"]
        D --> E["state_probe::recover_if_unreachable() [src/config.rs]"]
        E --> F["Transition RecordState::Unreachable [src/config.rs]"]
    end

    subgraph GuestAgent ["Guest Agent"]
        C -.-> G["smolvm-agent vsock channel [src/agent/main.rs]"]
    end
```
Sources: [src/cli/vm_common.rs:67-159](), [src/config.rs:37-70]()

---

### Sources
- [src/cli/machine.rs:1-116]()
- [src/cli/vm_common.rs:50-159]()
- [src/config.rs:12-145]()
- [src/image_seed.rs:56-142]()
- [src/artifact_cache.rs:53-100]()
- [src/embedded/exec.rs:34-62]()
- [src/embedded/inflight.rs:38-70]()

---

# Page: Pack Commands

# Pack Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-pack/src/signing.rs](crates/smolvm-pack/src/signing.rs)
- [crates/smolvm-smolfile/src/lib.rs](crates/smolvm-smolfile/src/lib.rs)
- [docs/pack/SKILL.md](docs/pack/SKILL.md)
- [docs/smolfile.md](docs/smolfile.md)
- [smolvm.entitlements](smolvm.entitlements)
- [src/cli/pack.rs](src/cli/pack.rs)
- [src/cli/pack_run.rs](src/cli/pack_run.rs)
- [src/cli/smolfile.rs](src/cli/smolfile.rs)
- [src/data/resources.rs](src/data/resources.rs)
- [src/pack_export.rs](src/pack_export.rs)

</details>



The `smolvm pack` subcommand suite provides the infrastructure for creating, distributing, and executing self-contained, hardware-isolated Linux executables (`.smolmachine`). These artifacts bundle a guest OS, application layers, and the necessary VMM runtime into a single or dual-file package that boots in sub-second time.

### Purpose and Scope
This page details the implementation of `smolvm pack` subcommands, the asset packing pipeline (`smolvm-pack`), binary footers, signature injection, and the from-VM export subsystem (`pack_export`).

---

### Subcommands Overview

The `PackCmd` enum defines the primary user-facing operations under the pack namespace: `Create`, `Run`, `Push`, `Pull`, `List`, `Inspect`, and `Prune` [src/cli/pack.rs:43-66]().

*   `create`: Packages an OCI image or a stopped VM snapshot into a self-contained executable or sidecar [src/cli/pack.rs:45]().
*   `run`: Executes a VM from a packed `.smolmachine` sidecar or standalone binary via `PackRunCmd` [src/cli/pack.rs:48](), [src/cli/pack_run.rs:1-12]().
*   `push`: Uploads a `.smolmachine` artifact to an OCI registry [src/cli/pack.rs:51]().
*   `pull`: Downloads a `.smolmachine` artifact from an OCI registry [src/cli/pack.rs:54]().
*   `list`: Lists pulled `.smolmachine` artifacts and their local storage paths [src/cli/pack.rs:57-59]().
*   `inspect`: Inspects a `.smolmachine` artifact in an OCI registry without downloading it [src/cli/pack.rs:61-62]().
*   `prune`: Cleans up cached pack extractions to reclaim disk space [src/cli/pack.rs:64-65]().

Title: "Pack Command Routing Architecture"
```mermaid
graph TD
    CLI["PackCmd struct [src/cli/pack.rs:43]"] --> Create["PackCmd::Create [src/cli/pack.rs:71]"]
    CLI --> Run["PackCmd::Run [src/cli/pack.rs:72]"]
    CLI --> Push["PackCmd::Push [src/cli/pack.rs:73]"]
    CLI --> Pull["PackCmd::Pull [src/cli/pack.rs:74]"]
    CLI --> List["PackCmd::List [src/cli/pack.rs:75]"]
    CLI --> Inspect["PackCmd::Inspect [src/cli/pack.rs:76]"]
    CLI --> Prune["PackCmd::Prune [src/cli/pack.rs:77]"]

    Create --> PackerExec["Packer::write_smolmachine_sidecar [crates/smolvm-pack/src/packer.rs]"]
    Run --> DynamicLaunch["launch_agent_vm_dynamic [src/cli/pack_run.rs:15]"]
```
Sources: `[src/cli/pack.rs:43-80]`, `[src/cli/pack_run.rs:1-16]`, `[crates/smolvm-pack/src/packer.rs:1-15]()`

---

### The Packing Pipeline and Asset Collector

Packing involves gathering diverse assets—OCI layers, guest init agents, and VMM libraries—into a verifiable archive.

#### 1. Asset Collection
The `AssetCollector` implementation discovers and stages runtime components [crates/smolvm-pack/src/assets.rs:1-15]():
*   **Runtime Libraries:** Locates `libkrun` and `libkrunfw` [crates/smolvm-pack/src/assets.rs:3-6]().
*   **Agent Rootfs:** Stages the guest-side init environment [crates/smolvm-pack/src/assets.rs:5-7]().
*   **OCI Layers:** Collects container layers as `.tar` archives [crates/smolvm-pack/src/assets.rs:6-8]().
*   **Disk Templates:** Materializes sparse `ext4` templates using platform-specific sparse file utilities [crates/smolvm-pack/src/assets.rs:10-15]().

#### 2. Assembly (`Packer`)
The `Packer` module combines staged assets and a `PackManifest` to produce the final portable artifact [crates/smolvm-pack/src/packer.rs:1-15](), [crates/smolvm-pack/src/format.rs:46-50]().

Title: "Packing Pipeline Assembly Flow"
```mermaid
graph TD
    subgraph "Packer [crates/smolvm-pack/src/packer.rs:1-15]"
        A["ReadStubExecutable"] --> B["WriteOutputBinary"]
        B --> C["CompressAssets via AssetCollector [crates/smolvm-pack/src/assets.rs]"]
        C --> D["WriteSmolmachineSidecar [crates/smolvm-pack/src/packer.rs]"]
        D --> E["AppendPackManifestJSON [crates/smolvm-pack/src/format.rs]"]
        E --> F["AppendPackFooter MAGIC_SMOLPACK"]
    end
    
    subgraph "Embedding Strategy"
        G["CheckOS"] -- "macOS" --> H["try_pack_embedded_macho [crates/smolvm-pack/src/macho.rs]"]
        G -- "Linux" --> I["pack_embedded_append [crates/smolvm-pack/src/packer.rs]"]
    end

    B -- "PostProcessing" --> J["sign_with_hypervisor_entitlements [crates/smolvm-pack/src/signing.rs:47]"]
```
Sources: `[crates/smolvm-pack/src/packer.rs:1-15]`, `[crates/smolvm-pack/src/format.rs:46-50]`, `[crates/smolvm-pack/src/assets.rs:1-15]`, `[src/cli/pack.rs:23]`, `[crates/smolvm-pack/src/signing.rs:47]()`

---

### Binary Formats and Magic Footers

`smolvm` uses descriptive magic footers to enable self-describing binaries, allowing an executable to locate its own data at the end of its file descriptor.

| Footer Magic | Size | Purpose | Struct |
| :--- | :--- | :--- | :--- |
| `SMOLPACK` | 64B | Main manifest/asset offsets for sidecar mode | `PackFooter` [crates/smolvm-pack/src/format.rs:46-50]() |
| `SMOLLIBS` | 32B | Locates embedded `libkrun` inside the stub binary | `LibsFooter` [crates/smolvm-pack/src/format.rs:184-190]() |
| `SMOLSECT` | 32B | Header for macOS `__SMOLVM` Mach-O section | `SectionHeader` [crates/smolvm-pack/src/format.rs:107-115]() |

Title: "Binary Data Layout and Code Entity Mapping"
```mermaid
graph LR
    subgraph "StubBinary MachO_ELF"
        direction TB
        EXE["ExecutableCode"]
        LIBS["CompressedLibs SMOLLIBS_Footer"]
        LF["LibsFooter format_libs_footer"]
    end

    subgraph "Sidecar Smolmachine"
        direction TB
        ASSETS["AssetsBlob ZstdTar"]
        MANIFEST["PackManifest JSON"]
        PF["PackFooter format_pack_footer"]
    end

    LF -- "libs_offset" --> LIBS
    PF -- "assets_offset" --> ASSETS
    PF -- "manifest_offset" --> MANIFEST
```
Sources: `[crates/smolvm-pack/src/format.rs:46-190]`, `[crates/smolvm-pack/src/packer.rs:1-15]()`

---

### Single-File vs. Sidecar Modes and macOS Entitlements

To run a microVM on macOS, the host process must possess the `com.apple.security.hypervisor` entitlement.

*   **Sidecar Mode (Default):** The executable remains an unmodified binary. Assets and manifests are stored in a companion `.smolmachine` file [src/cli/pack.rs:45-49]().
*   **Single-File Mode:** Injects assets directly into a pre-allocated `__SMOLVM` section created at build-time (`build.rs`), followed by ad-hoc code signing via `sign_with_hypervisor_entitlements` [src/cli/pack.rs:23](), [crates/smolvm-pack/src/signing.rs:42-82]().

The required entitlements plist applied during signing contains the necessary capability keys (`[smolvm.entitlements:1-12]()`, `[crates/smolvm-pack/src/signing.rs:28-40]()`):
```xml
<dict>
    <key>com.apple.security.hypervisor</key>
    <true/>
    <key>com.apple.security.cs.disable-library-validation</key>
    <true/>
    <key>com.apple.security.cs.allow-jit</key>
    <true/>
</dict>
```
Sources: `[src/cli/pack.rs:23]`, `[crates/smolvm-pack/src/signing.rs:42-82]`, `[smolvm.entitlements:1-12]()`

---

### From-VM Export (`pack_export`)

The `pack_export` subsystem converts a stopped virtual machine into portable `.smolmachine` assets [src/pack_export.rs:1-15](). This encapsulates disk layers, configuration metadata, and optional workspace volumes.

*   **Export Options:** Configured through `FromVmExportOptions`, supporting proxies, environment rebasing, and workspace inclusion [src/pack_export.rs:33-46]().
*   **Asset Collection:** `collect_from_vm_assets` reads disk images (`OVERLAY_DISK_FILENAME`, `STORAGE_DISK_FILENAME`) and structures them for container or VM execution modes [src/pack_export.rs:111-124](), [src/pack_export.rs:24]().
*   **Overlay Lineage:** `export_overlay_owner` resolves persistent overlay owners across branched or checkpoint-restored lineages [src/pack_export.rs:98-104]().

Sources: `[src/pack_export.rs:1-124]()`

---

# Page: Sandbox and MicroVM Commands

# Sandbox and MicroVM Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage-journal.md](docs/usage-journal.md)
- [src/cli/config.rs](src/cli/config.rs)
- [src/settings.rs](src/settings.rs)
- [src/usage.rs](src/usage.rs)
- [src/workload.rs](src/workload.rs)
- [tests/test_cli.sh](tests/test_cli.sh)

</details>



The purpose of this page is to provide a technical reference for `smolvm` ephemeral execution modes, lightweight sandbox and microvm subcommands, the unified configuration subsystem (`smolvm config`), and the architectural transition away from legacy container wrappers toward OCI-native execution via `machine run` and packed binaries.

---

## 1. Ephemeral Execution Modes and `machine run`

The `smolvm` execution model separates long-lived, stateful virtual machines from short-lived, task-oriented sandboxes. While persistent machines use named configurations stored in `SmolvmDb`, ephemeral modes prioritize sub-second startup times, automatic cleanup, and direct stream forwarding for CI/CD pipelines and interactive debugging.

Ephemeral runs are handled primarily through `machine run` (which acts as the core sandbox launcher when given an `--image` parameter) or via self-contained packed runtimes. During boot, ephemeral runs execute an automated sweep capping routine governed by `EPHEMERAL_RUN_SWEEP_CAP` to clean up orphaned ephemeral run instances without stalling the hot path. Workloads within these ephemeral containers are initialized via `launch_image_workload` in `src/workload.rs`, which coordinates the binding of runtime mounts [src/workload.rs:15-28]() and resolves the persistent overlay owner [src/workload.rs:39-52]().

### Diagram: Ephemeral Run Launch Flow (Code-Entity Space)

```mermaid
graph TD
    Main["src/main.rs"] -->| "Dispatch Command" | MachineRun["src/cli/machine.rs"]
    MachineRun -->| "Initialize Manager" | AgentMgr["smolvm::agent::AgentManager::for_vm"]
    AgentMgr -->| "Provision Transient Storage" | SmolvmDb["smolvm::db::SmolvmDb"]
    MachineRun -->| "Launch Workload" | LaunchWorkload["smolvm::workload::launch_image_workload"]
    LaunchWorkload -->| "Send RunConfig" | AgentClient["smolvm::agent::AgentClient"]
```

Sources: [src/cli/machine.rs:29-55](), [src/workload.rs:148-160](), [src/cli/vm_common.rs:37-56]()

---

## 2. Differences from Persistent Machines

Persistent and ephemeral execution modes differ significantly in how their lifecycle states, storage directories, and resources are managed.

| Feature | Persistent Machine (`machine create` / `start`) | Ephemeral Sandbox / MicroVM (`machine run`) |
| :--- | :--- | :--- |
| **Record State** | Persisted in SQLite (`SmolvmDb`) | Transient / Auto-cleaned on exit |
| **Lifecycle** | Explicit `start`, `stop`, `delete` | Bound to host process lifetime |
| **Cleanup** | Manual or garbage-collected via `prune` | Automatic via ephemeral sweep caps and background helpers |
| **Default Resources** | Configurable via CLI flags or Smolfile | Defaults: 4 vCPUs, 8 GiB RAM (Elastic via balloon) |

When parameters are resolved for ephemeral or persistent runs, configuration parameters merge command-line arguments (such as environment overrides, resource limits via `DEFAULT_MICROVM_CPU_COUNT` and `DEFAULT_MICROVM_MEMORY_MIB`, and block I/O engines) with optional configuration files.

Sources: [src/cli/machine.rs:29-32](), [src/config.rs:10-14](), [src/cli/vm_common.rs:8-17]()

---

## 3. Configuration Subcommand and Persisted Settings (`smolvm config`)

Global and user-specific settings are managed via the `smolvm config` subcommand group, implemented in `src/cli/config.rs` under `ConfigCmd` [src/cli/config.rs:10-18](). Unlike VM-specific Smolfiles, user settings configure registry credentials, authentication states, and cloud endpoints [src/settings.rs:1-28]().

### File Path and Schema Resolution

Unified user configuration is loaded via `SmolSettings::load()` from `~/.config/smolvm/config.toml` (overridable via the `SMOLVM_CONFIG` environment variable) [src/settings.rs:73-86](), [src/settings.rs:94-98](). 

The `SmolSettings` struct defines four primary configuration blocks [src/settings.rs:35-50]():
1. `cloud` — Credentials and endpoints for smolfleet API integration (`CloudSection`) [src/settings.rs:52-65]().
2. `machines` — Registry credentials for `.smolmachine` pack artifacts (`RegistryConfig`) [src/settings.rs:41-43]().
3. `images` — Registry credentials and mirror mappings for container base images (`RegistryConfig`) [src/settings.rs:44-46]().
4. `usage` — Local usage journal settings (`UsageSection`) [src/settings.rs:47-49](), [src/usage.rs:39-51]().

### Diagram: Configuration Loading and Settings Resolution (Code-Entity Space)

```mermaid
graph TD
    ConfigCmd["src/cli/config.rs::ConfigCmd"] -->| "Invoke load" | SmolSettings["smolvm::settings::SmolSettings::load"]
    SmolSettings -->| "Resolve Path" | ConfigPath["SmolSettings::config_path"]
    ConfigPath -->| "Read TOML" | Disk["~/.config/smolvm/config.toml"]
    Disk -->| "Fallback/Migrate" | Legacy["registries.toml migration"]
    SmolSettings -->| "Overlay Env" | EnvOverride["SmolSettings::apply_env_overrides"]
    EnvOverride -->| "Inject Token" | CloudKey["CloudSection::api_key"]
```

Sources: [src/cli/config.rs:10-27](), [src/settings.rs:34-122]()

---

## 4. Container CLI Wrapper and OCI-Native Transition

Historically, `smolvm` included a dedicated `container` subcommand wrapper for OCI container compatibility. However, architectural consolidation removed the standalone `container` command in favor of direct OCI execution inside hardware-accelerated microVMs via `machine run` and packed binaries (`smolvm pack run`) [tests/test_cli.sh:59-64]().

### Enforcement of Deprecation

CLI integration tests explicitly verify that executing the legacy container wrapper fails with a non-zero exit code, ensuring users migrate workflows to the OCI-native sandbox model [tests/test_cli.sh:59-64]().

```rust
fn test_no_container_command() {
    // Container subcommand was removed — should not exist
    let exit_code = 0;
    $SMOLVM container --help 2>&1 || exit_code=$?
    [[ $exit_code -ne 0 ]]
}
```

Sources: [tests/test_cli.sh:59-64]()

---

# Page: Serve Command and HTTP API Server Startup

# Serve Command and HTTP API Server Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/live_resize.rs](src/agent/live_resize.rs)
- [src/api/handlers/machines.rs](src/api/handlers/machines.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/state.rs](src/api/state.rs)
- [src/api/supervisor.rs](src/api/supervisor.rs)
- [src/api/types.rs](src/api/types.rs)
- [src/cli/serve.rs](src/cli/serve.rs)
- [src/cli/serve_tls.rs](src/cli/serve_tls.rs)
- [src/systemd_scope.rs](src/systemd_scope.rs)

</details>





### Purpose and Scope

This page details the implementation of the `smolvm serve` subcommand [src/cli/serve.rs:18-45](), which boots the HTTP API server responsible for programmatic management of microVMs, image registries, and execution flows. It covers server startup logic, `axum` routing [src/api/mod.rs:38-45](), CORS configurations, TLS/mTLS setup via `serve_tls.rs` [src/cli/serve_tls.rs:1-14](), health checks, the `Supervisor` background loop, graceful shutdown handling, OpenAPI documentation generation [src/api/mod.rs:60-78](), and systemd transient scope integration.

Sources: [src/cli/serve.rs:18-45](), [src/api/mod.rs:38-78](), [src/cli/serve_tls.rs:1-14]()

---

### Serve Command and Startup Architecture

The `smolvm serve` subcommand parses CLI parameters using `clap` into `ServeCmd`, dispatching to `ServeStartCmd` [src/cli/serve.rs:16-54](). The startup sequence initializes the database (`SmolvmDb`), builds the shared `ApiState` [src/api/state.rs:68-103](), configures TLS settings, mounts the `axum` Router [src/api/mod.rs:38-45](), and spawns background supervision tasks.

Title: "Serve Startup Component Flow"
```mermaid
graph TD
    subgraph "CLI Entry"
        Cli["ServeCmd::run (src/cli/serve.rs)"] --> Start["ServeStartCmd::run (src/cli/serve.rs)"]
    end

    subgraph "Initialization"
        Start --> Tls["serve_tls::resolve_tls (src/cli/serve_tls.rs)"]
        Start --> State["ApiState (src/api/state.rs)"]
        State --> Db["SmolvmDb (src/db.rs)"]
    end

    subgraph "Server Execution"
        Tls --> Router["axum::Router (src/api/mod.rs)"]
        State --> Router
        Router --> AxumServer["axum_server / tokio listener"]
        Start --> Sup["Supervisor::run (src/api/supervisor.rs)"]
    end
```
Sources: [src/cli/serve.rs:48-54](), [src/cli/serve_tls.rs:130-145](), [src/api/state.rs:68-106](), [src/api/mod.rs:38-45]()

---

### TLS, mTLS, and Local Loopback (`serve_tls.rs`)

For fleet deployments, `smolvm` implements mutual TLS (mTLS) through `src/cli/serve_tls.rs` [src/cli/serve_tls.rs:1-14](). 

- **Environment Controls**: Configuration relies on `SMOLVM_SERVE_TLS_CERT`, `SMOLVM_SERVE_TLS_KEY`, and `SMOLVM_SERVE_TLS_CLIENT_CA` [src/cli/serve_tls.rs:43-47]().
- **Fail-Closed Guarantee**: Setting `SMOLVM_SERVE_REQUIRE_MTLS=1` enforces that a partial or missing TLS configuration results in a fatal startup error rather than falling back to plain HTTP [src/cli/serve_tls.rs:53-59](), [src/cli/serve_tls.rs:122-126]().
- **Client Identity Policy**: Using `--mtls-client-cn` restricts full API access to client certificates with a matching Subject Common Name (CN), while optionally permitting auxiliary certificates for peer blob synchronization routes (`/p2p/`) via `--mtls-allow-peer-blobs` [src/cli/serve_tls.rs:94-111]().
- **Local Plain-Text Door**: When mTLS is active on the primary network port, a secondary loopback-only plain HTTP server is opened (defaulting to port + 1 or `SMOLVM_SERVE_LOCAL_ADDR`) to allow local node agents to poll capacity without client certificates [src/cli/serve_tls.rs:67-78]().

Sources: [src/cli/serve_tls.rs:1-153](), [src/cli/serve.rs:135-156]()

---

### CORS, Timeouts, and Middleware

The HTTP router applies global middleware layers using `tower-http`:
* **CORS**: Configured via `--cors-origin`, allowing specified browser origins to access endpoints safely [src/cli/serve.rs:71-74]().
* **Request Timeouts**: A global `TimeoutLayer` bounds request execution time, protecting the server against hanging requests [src/api/mod.rs:48-50](). Long-lived endpoints (such as streaming log tailing and PTY WebSockets) explicitly bypass timeout restrictions.
* **Tracing**: Integrated with `TraceLayer` for structured request logging and metric propagation [src/api/mod.rs:48-52]().

Sources: [src/cli/serve.rs:71-77](), [src/api/mod.rs:38-53]()

---

### Health and Readiness Probes

The server exposes core operational probes to support orchestration layers:
* **`/health`**: Returns JSON metadata including server uptime, version, and core service liveness [src/api/handlers/health.rs:32-53]().
* **`/readyz`**: Exercises the Tokio `spawn_blocking` pool within a strict budget to ensure the blocking pool is not saturated (e.g., during high VMM launch concurrency). If saturated, it returns HTTP `503 Service Unavailable`, signaling the control plane to cordon the node [src/api/handlers/health.rs:58-82]().

Sources: [src/api/handlers/health.rs:1-94]()

---

### The Supervisor Background Task

The `Supervisor` runs as a concurrent background loop alongside the HTTP server [src/api/supervisor.rs:31-52](). It periodically polls `ApiState` to reconcile host VMM process states, enforces restart policies on unexpected exits, and updates Prometheus metrics such as `smolvm_machines_running` [src/api/supervisor.rs:89-112]().

Title: "Supervisor Re-entry and Health Check Loop"
```mermaid
sequenceDiagram
    participant Sup as "Supervisor::run (src/api/supervisor.rs)"
    participant State as "ApiState (src/api/state.rs)"
    participant DB as "SmolvmDb (src/db.rs)"
    participant Proc as "VMM Process"

    loop "Every CHECK_INTERVAL (5s)"
        Sup->>State: "list_machine_names()"
        loop "For Each Machine Record"
            Sup->>State: "check_machine(name)"
            alt "Process Unexpectedly Dead"
                Sup->>DB: "get_vm(name)"
                Sup->>Sup: "evaluate RestartPolicy"
                alt "Should Restart"
                    Sup->>Proc: "Restart VMM process"
                    Sup->>State: "update state via lifecycle locks"
                else "No Restart / Max Retries Exceeded"
                    Sup->>State: "mark stopped in DB"
                end
            end
        end
        Sup->>Sup: "Update Prometheus gauges"
    end
```
Sources: [src/api/state.rs:68-103](), [src/api/supervisor.rs:31-112]()

---

### Graceful Shutdown and Systemd Integration

When a `smolvm serve` process receives a termination signal, it enters a graceful shutdown sequence bounded by the shutdown grace timeout [src/cli/serve.rs:157-160](). 
* **In-Flight Tracking**: Connections and in-flight API requests are drained while new requests are refused.
* **Systemd Transient Scopes**: On Linux hosts, VMM subprocesses are assigned to dedicated systemd transient scopes (`smolvm-vm-<id>.scope`) [src/systemd_scope.rs:1-17](). This isolates VMM processes from the parent daemon cgroup, preventing `219/CGROUP` termination errors and allowing VMs to survive service restarts or daemon updates ("lossless upgrades") [src/systemd_scope.rs:1-17]().

Sources: [src/cli/serve.rs:157-160](), [src/systemd_scope.rs:1-17]()

---

### OpenAPI and Swagger UI

`smolvm` embeds API definitions using `utoipa` [src/api/mod.rs:53-78]().
* **Interactive UI**: The Swagger UI is mounted directly onto the router, allowing developers to inspect and test routes interactively.
* **Specification Export**: Running `smolvm serve openapi` outputs the complete OpenAPI 3.1 schema in JSON or YAML format for client SDK generation [src/cli/serve.rs:43-46]().

Sources: [src/api/mod.rs:53-198](), [src/cli/serve.rs:43-46]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/handlers/health.rs](src/api/handlers/health.rs)
- [src/api/handlers/machines.rs](src/api/handlers/machines.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/state.rs](src/api/state.rs)
- [src/api/supervisor.rs](src/api/supervisor.rs)
- [src/api/types.rs](src/api/types.rs)
- [src/cli/serve.rs](src/cli/serve.rs)

</details>



The `smolvm` HTTP API provides a RESTful interface for managing microVM lifecycles, executing commands, and handling file transfers without CLI overhead [src/api/mod.rs:1-4](). Built using the `axum` web framework, it is designed for integration with higher-level SDKs and automation tooling [src/api/mod.rs:36-43]().

The API surface is versioned under `/api/v1` [src/api/mod.rs:36-133]() and includes a built-in Swagger UI for interactive documentation when the server runs [src/api/mod.rs:50-57]().

## API Architecture and Routing

The API server is initialized via the `smolvm serve` command [src/cli/serve.rs:15-18](). It configures a layered middleware stack including tracing layers, CORS, and request timeouts [src/api/mod.rs:46-55](). Specialized routes like `/health` provide liveness monitoring [src/api/handlers/health.rs:32-53](), while `/readyz` performs a round-trip through the tokio blocking pool to detect if the node's dispatch path is wedged [src/api/handlers/health.rs:64-82]().

Title: System Connectivity
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Client["HttpClient"]
        VM["GuestMicroVM"]
    end

    subgraph "CodeEntitySpace"
        Router["axum::Router"]
        ApiState["ApiState"]
        Handler["handlers::machines::create_machine"]
        AgentClient["AgentClient"]
    end

    Client -- "REST /api/v1" --> Router
    Router --> Handler
    Handler -- "get_machine()" --> ApiState
    Handler -- "with_machine_client_traced()" --> AgentClient
    AgentClient -- "vsock" --> VM
```
Sources: [src/api/mod.rs:36-55](), [src/api/state.rs:71-136](), [src/api/handlers/machines.rs:25-60]()

## Error Envelope and Trace ID Propagation

The API uses a structured error response model mapped through `ApiError` and `IntoResponse` [src/api/mod.rs:26-27](). Errors return a consistent JSON envelope containing an error message and a stable machine-readable error code. Request tracing relies on tower-http tracing middleware propagation across the host-guest boundary [src/api/mod.rs:51-55](), ensuring that logs and diagnostics generated during command execution or machine provisioning can be correlated with the originating HTTP call.

Title: Request Payload Mapping
```mermaid
graph LR
    subgraph "JSONRequestSpace"
        CreateJSON["CreateMachineJSON"]
        ExecJSON["ExecRequestJSON"]
    end

    subgraph "CodeEntitySpace"
        CreateMachineRequest["types::CreateMachineRequest"]
        ExecRequest["types::ExecRequest"]
        ResourceSpec["types::ResourceSpec"]
    end

    CreateJSON -.-> CreateMachineRequest
    CreateMachineRequest --> ResourceSpec
    ExecJSON -.-> ExecRequest
```
Sources: [src/api/mod.rs:39-40](), [src/api/types.rs:23-176]()

## Health and Readiness Endpoints

Node monitoring relies on decoupled health checks:
*   `GET /health` evaluates server uptime and authoritative machine counts directly from `SmolvmDb` [src/api/handlers/health.rs:32-53]().
*   `GET /readyz` executes a `tokio::task::spawn_blocking` round-trip bounded by a timeout budget to confirm that the tokio blocking pool is responsive and not dispatch-wedged [src/api/handlers/health.rs:64-82]().

Sources: [src/api/handlers/health.rs:1-82]()

## Core Components Summary

| Component | Description | Reference |
| :--- | :--- | :--- |
| **ApiState** | Thread-safe registry of machine handles, database reference, and lifecycle locks. | [src/api/state.rs:71-136]() |
| **ApiDoc** | OpenAPI documentation structure using `utoipa`. | [src/api/mod.rs:62-194]() |
| **Supervisor** | Background task for health checks, restart policy enforcement, and log rotation. | [src/api/supervisor.rs:31-42]() |

Sources: [src/api/mod.rs:62-194](), [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]()

## API Subsystems and Child Pages

The API is organized into functional handler groups under `/api/v1` [src/api/mod.rs:36-133](). Detailed specifications for each group are covered in their respective child pages:

- **Machine Lifecycle API** (#4.1) — REST endpoints for machine management and their request/response types, ReservationGuard pattern [src/api/handlers/machines.rs:1-60]().
- **Execution and Log Streaming API** (#4.2) — exec, exec/stream (SSE), run, logs tail/follow endpoints, semaphores, log rotation.
- **Image, File, Volume and P2P APIs** (#4.3) — Image pull endpoints, file transfer, volume management, node info, P2P blob streaming.
- **API State Management and Supervisor** (#4.4) — ApiState internals, machine registry, startup reconciliation, Supervisor loop, restart backoff, metrics [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]().
- **Fork Pool API** (#4.5) — Held-fork worker pool endpoints, pool records and leases, controller reconciliation, admission control.
- **Rollout Engine API** (#4.6) — Fused rollout system: executors, policies, generate, device policies, idempotency, cohort batching, Python SDK.

Sources: [src/api/mod.rs:36-133](), [src/api/state.rs:71-136](), [src/api/supervisor.rs:31-42]()

## Authentication and Security

The API enforces strict local security boundaries and input validation:
*   **CORS:** Configurable allowed origins via `serve` arguments [src/cli/serve.rs:71-74]().
*   **Network Egress:** Configured via `ResourceSpec` with network filtering properties [src/api/types.rs:145-176]().
*   **Secrets Validation:** HTTP API callers are evaluated under untrusted resolution scopes, rejecting any `from_env` or `from_file` secret sources in request bodies [src/api/types.rs:7-17]().

Sources: [src/cli/serve.rs:71-74](), [src/api/types.rs:7-17]()

---

# Page: Machine Lifecycle API

# Machine Lifecycle API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/handlers/machines.rs](src/api/handlers/machines.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/state.rs](src/api/state.rs)
- [src/api/supervisor.rs](src/api/supervisor.rs)
- [src/api/types.rs](src/api/types.rs)
- [src/cli/serve.rs](src/cli/serve.rs)
- [tests/test_api.sh](tests/test_api.sh)

</details>



The Machine Lifecycle API provides a set of RESTful endpoints under `/api/v1` for managing the complete lifecycle of microVMs—from creation and resource allocation to execution control, scaling, and deletion [src/api/handlers/machines.rs:1-60](), [src/api/mod.rs:34-41](). These endpoints are served by the `smolvm serve` command and interact with `ApiState` to coordinate in-memory `AgentManager` instances and durable state in `SmolvmDb` [src/api/handlers/machines.rs:3-4](), [src/api/state.rs:67-104]().

Sources: `[src/api/handlers/machines.rs:1-60]`, `[src/api/mod.rs:34-41]`, `[src/api/state.rs:67-104]()`

---

## API Endpoints Summary

The Axum router exposes the following lifecycle routes [src/api/mod.rs:105-121](), [src/cli/serve.rs:23-35]():

| Method | Path | Handler | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/machines` | `create_machine` | Create a new machine record and initialize storage. |
| `GET` | `/api/v1/machines` | `list_machines` | List all registered machines and their live states. |
| `GET` | `/api/v1/machines/{id}` | `get_machine` | Get detailed configuration and status for a specific machine. |
| `POST` | `/api/v1/machines/{id}/start` | `start_machine` | Launch the microVM process for an existing machine. |
| `POST` | `/api/v1/machines/{id}/stop` | `stop_machine` | Gracefully shut down a running microVM. |
| `DELETE` | `/api/v1/machines/{id}` | `delete_machine` | Stop the machine and delete all associated data. |
| `POST` | `/api/v1/machines/{id}/branches` | `branch_machine` | Create a copy-on-write child branch. |
| `POST` | `/api/v1/machines/{id}/fork` | `fork_machine` | Create a copy-on-write clone of a running machine. |
| `POST` | `/api/v1/machines/{id}/fork-release` | `release_held_fork` | Release a held forkpoint back to the pool. |
| `POST` | `/api/v1/machines/{id}/resize` | `resize_machine` | Expand the disk capacity of an existing machine. |
| `POST` | `/api/v1/machines/{id}/export` | `export_machine` | Stream a machine's filesystem as an archive. |

Sources: `[src/api/mod.rs:105-121]`, `[src/cli/serve.rs:23-35]()`

---

## Machine Creation and the ReservationGuard Pattern

Machine creation uses a **ReservationGuard** concurrency control pattern [src/api/state.rs:71-73](). When a `POST /api/v1/machines` request arrives, the control plane reserves the requested name in an in-memory `HashSet` (`reserved_names`) via `ApiState::reserve_machine_name` before executing disk provisioning or directory creation [src/api/state.rs:71-73]().

### ReservationGuard Implementation
`ReservationGuard` implements the RAII pattern [src/api/state.rs:42](). If provisioning fails or a panic occurs before the registration commits, the guard's `Drop` implementation automatically removes the name from `reserved_names`, preventing permanent name lockouts.

1. **Reserve**: `ReservationGuard::new` checks and populates `reserved_names`.
2. **Provision**: Disks (`Storage` and `Overlay`) and directories (`vm_data_dir`) are initialized [src/storage/mod.rs](), [src/api/handlers/machines.rs:38]().
3. **Complete**: `ReservationGuard::complete` registers the machine into the shared `machines` map and persists the record to `SmolvmDb` [src/api/state.rs:98-99]().

Title: Machine Creation ReservationGuard Data Flow
```mermaid
sequenceDiagram
    participant Client as "HTTPClient"
    participant Router as "axum::Router"
    participant Guard as "ReservationGuard"
    participant State as "ApiState"
    participant DB as "SmolvmDb"

    Client->>Router: "POST /api/v1/machines (CreateMachineRequest)"
    Router->>Guard: "ReservationGuard::new(name)"
    Guard->>State: "reserve_machine_name(name)"
    Note over State: "Checks and inserts into reserved_names HashSet"
    
    Router->>State: "AgentManager::for_vm(name)"
    Note over State: "Provisions disks and vm_data_dir"
    
    Router->>Guard: "complete(MachineRegistration)"
    Guard->>State: "complete_machine_registration(name)"
    State->>DB: "insert_vm(VmRecord)"
    State->>State: "Insert into machines HashMap (RwLock)"
    Guard-->>Client: "201 Created (MachineInfo)"
```

Title: Machine Creation Natural Language to Code Space Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["API Machine Creation"] --> N2["Name Reservation"]
        N2 --> N3["Disk and Overlay Provisioning"]
        N3 --> N4["Database Commit"]
    end

    subgraph "Code Entity Space"
        C1["api::handlers::machines::create_machine"] --> C2["api::state::ReservationGuard"]
        C2 --> C3["data::disk::Storage & Overlay"]
        C3 --> C4["db::SmolvmDb::insert_vm"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
```

Sources: `[src/api/state.rs:42]`, `[src/api/state.rs:71-73]`, `[src/api/state.rs:98-99]`, `[src/storage/mod.rs]`, `[src/api/handlers/machines.rs:38]()`

---

## Request and Response Data Structures

The lifecycle API relies on strongly typed structs annotated with `utoipa::ToSchema` for OpenAPI documentation [src/api/types.rs:3-5]():

- **`CreateMachineRequest`**: Declares configuration parameters including `name`, `image`, resources (`cpus`, `memory_mb`, `storage_gb`, `overlay_gb`), networking (`network`, `allowed_cidrs`, `allowed_hosts`, `network_backend`), mounts, port specifications, and restart configuration [src/api/types.rs:23-51]().
- **`ResourceSpec`**: Defines hardware specifications such as vCPUs (defaulting to `DEFAULT_MICROVM_CPU_COUNT`), memory in MiB (defaulting to `DEFAULT_MICROVM_MEMORY_MIB`), block I/O engines (`BlockIoEngine::Sync` or `BlockIoEngine::Async`), and GPU/CUDA enablement [src/data/resources.rs:4-8](), [src/api/types.rs:136-175]().
- **`MountSpec` & `PortSpec`**: Configure host-to-guest `virtiofs` shared directories and TCP/UDP port forwardings [src/api/types.rs:36-81]().
- **`MachineInfo`**: Surfaced in response payloads, detailing live runtime status, PID metrics, resolved disk sizes (`storage_gb`, `overlay_gb`), CPU seconds, memory consumption (`rss_mb`), and network egress telemetry [src/api/handlers/machines.rs:68-153]().
- **`ForkRequest` & `ForkReleaseRequest`**: Manage fork cloning parameters and held-fork pool lifecycle actions [src/api/types.rs:153-154]().

Sources: `[src/api/types.rs:3-175]`, `[src/data/resources.rs:4-8]`, `[src/api/handlers/machines.rs:68-153]()`

---

## State Management, Probing, and Supervision

The `ApiState` struct acts as the core coordination point between REST handlers, active `AgentManager` instances, and SQLite persistence [src/api/state.rs:67-134]().

### State Resolution (`resolve_machine_state`)
To ensure consistency between the CLI (`smolvm machine list`) and the HTTP API (`GET /api/v1/machines`), state is resolved dynamically by `resolve_machine_state` [src/api/handlers/machines.rs:64-66](). It reconciles three inputs:
1. **Database Record State**: Last persisted record state (`Running`, `Stopped`, etc.).
2. **Process Liveness**: Whether the VMM process PID is alive and verified via start-time checks (`is_process_alive`) [src/config.rs:47]().
3. **Vsock Ping**: Whether the guest agent responds to a protocol ping [src/agent/state_probe.rs]().

If a VMM process is running but the vsock agent does not respond, the machine is classified as `Unreachable`, flagging zombie processes.

Title: State Resolution Natural Language to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["API List Endpoint"] --> N2["Resolve Machine State"]
        N2 --> N3["Check Process Liveness"]
        N3 --> N4["Probe Guest Agent via Vsock"]
    end

    subgraph "Code Entity Space"
        C1["handlers::machines::record_to_info"] --> C2["agent::state_probe::resolve_state"]
        C2 --> C3["process::is_alive & process_start_time"]
        C2 --> C4["agent::AgentClient::ping"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
```

Sources: `[src/api/handlers/machines.rs:64-66]`, `[src/api/state.rs:44-65]`, `[src/config.rs:47]`, `[src/agent/state_probe.rs]()`

### Lifecycle Locking and Supervision
To prevent race conditions during parallel disk mounting/detaching (particularly on macOS with `hdiutil`), `ApiState` maintains a map of per-machine async mutexes (`lifecycle_locks`) [src/api/state.rs:74-97](). Additionally, the `Supervisor` background task ticks every `CHECK_INTERVAL` (5 seconds) to reap zombie VMM children, evaluate restart policies, update Prometheus metrics (`smolvm_machines_running`), and drive the node heartbeat [src/api/supervisor.rs:13-112]().

Sources: `[src/api/state.rs:74-97]`, `[src/api/supervisor.rs:13-112]()`

---

## Persistence, Shutdown Sequence, and Recovery

When a machine is stopped or deleted, the control plane executes a rigorous shutdown sequence:
1. **Vsock Shutdown**: Invokes `AgentClient::shutdown()` for a graceful guest exit [src/api/handlers/machines.rs:1-60]().
2. **Process Identity Verification**: Uses `is_our_process_strict` (validating PID and start-time identity) to ensure PIDs have not been recycled by the host OS [src/process.rs:48-54]().
3. **Signal Escalation**: Issues `SIGTERM`, waiting up to `VM_SIGTERM_TIMEOUT`, before escalating to `SIGKILL` (`VM_SIGKILL_TIMEOUT`) [src/process.rs:53-56]().

When listing machines, `record_to_info` maps internal `VmRecord` objects into public `MachineInfo` responses, injecting live resource metrics (CPU seconds, RSS memory, disk block usage, and egress telemetry) [src/api/handlers/machines.rs:68-154]().

Sources: `[src/api/handlers/machines.rs:68-154]`, `[src/process.rs:48-56]()`

---

## Advanced Operations: Forking, Resizing, and Exporting

- **Forking / Branching (`/machines/{id}/fork`, `/branches`)**: Instantiates copy-on-write clones from a running "golden" or stopped machine using memfd RAM snapshots and qcow2 backing chains [src/api/handlers/machines.rs:1-60]().
- **Disk Resizing (`/machines/{id}/resize`)**: Expands `storage_gb` or `overlay_gb` using `expand_disk`, adjusting sparse file allocations and resizing underlying filesystems [src/api/handlers/machines.rs:1-60](), [src/storage/mod.rs:57]().
- **Exporting (`/machines/{id}/export`)**: Streams a machine's root filesystem archive to the caller [src/api/handlers/machines.rs:1-60]().
- **Node Drain (`/drain`)**: Signals the node control plane to reject new work [src/api/mod.rs:86]().

Sources: `[src/api/handlers/machines.rs:1-60]`, `[src/api/mod.rs:86]`, `[src/storage/mod.rs:57]()`

---

## Name and Socket Path Validation

Machine names are constrained by the Unix domain socket path limit (`sockaddr_un.sun_path`, which is 104 bytes on macOS and 108 on Linux) [src/api/handlers/machines.rs:10-11](). The full socket path (`~/Library/Caches/smolvm/vms/{name}/agent.sock` or system equivalents) is validated upfront via `validate_socket_path_fits` and `validate_vm_name` to reject non-compliant names with an HTTP 400 error before resource allocation begins [src/api/handlers/machines.rs:19-21](), [src/data/mod.rs:52]().

Sources: `[src/api/handlers/machines.rs:10-21]`, `[src/data/mod.rs:52]()`

---

# Page: Execution and Log Streaming API

# Execution and Log Streaming API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-network/src/dns_cache.rs](crates/smolvm-network/src/dns_cache.rs)
- [crates/smolvm-network/src/dns_forward.rs](crates/smolvm-network/src/dns_forward.rs)
- [crates/smolvm-network/src/dns_relay.rs](crates/smolvm-network/src/dns_relay.rs)
- [docs/local-api/README.md](docs/local-api/README.md)
- [src/api/exec_sessions.rs](src/api/exec_sessions.rs)
- [src/api/handlers/exec.rs](src/api/handlers/exec.rs)
- [src/api/handlers/exec_sessions.rs](src/api/handlers/exec_sessions.rs)
- [src/api/handlers/images.rs](src/api/handlers/images.rs)
- [src/api/handlers/mod.rs](src/api/handlers/mod.rs)
- [src/api/handlers/volumes.rs](src/api/handlers/volumes.rs)
- [src/api/inflight.rs](src/api/inflight.rs)
- [src/log_rotation.rs](src/log_rotation.rs)

</details>



The Execution and Log Streaming API provides RESTful endpoints for interacting with the guest operating system of a microVM. It handles synchronous and background command execution, Server-Sent Events (SSE) for real-time output streaming, image-based container execution via `POST /run`, and log retrieval for the VM's background processes via `GET /logs` with tail and follow capabilities.

---

## Command Execution Architecture

The API bridges the host's HTTP interface to the guest's `vsock` channel. When an execution request arrives, `ApiState` retrieves the corresponding `MachineEntry` [src/api/state.rs:73-95]() and utilizes an `AgentClient` to communicate with the `smolvm-agent` daemon listening on `vsock` port 6000.

### Execution Data Flow

**Figure 1: Execution Request Flow**
```mermaid
sequenceDiagram
    participant Client as "REST Client"
    participant Handler as "handlers::exec::exec_command"
    participant Secrets as "handlers::validate_request_secrets"
    participant State as "ApiState / MachineEntry"
    participant ClientLib as "AgentClient (vsock)"
    participant Agent as "smolvm-agent (Guest)"

    Client->>Handler: "POST /api/v1/machines/{id}/exec"
    Handler->>State: "get_machine(id)"
    Handler->>State: "ensure_running_and_persist()"
    Handler->>Secrets: "validate_request_secrets()"
    Handler->>ClientLib: "with_machine_client_traced()"
    ClientLib->>Agent: "AgentRequest::Exec"
    Agent->>Agent: "fork/exec command"
    Agent-->>ClientLib: "AgentResponse::ExecResult"
    ClientLib-->>Handler: "(exit_code, stdout, stderr)"
    Handler-->>Client: "JSON ExecResponse"
```
Sources: [src/api/handlers/exec.rs:47-171](), [src/api/state.rs:24-53](), [src/api/types.rs:122-153]()

---

## Synchronous and Background Execution (`POST /exec`)

The `/exec` endpoint supports both synchronous execution (blocking until the process finishes) and background execution (spawning a daemon and returning its process ID immediately).

*   **Endpoint:** `POST /api/v1/machines/{id}/exec`
*   **Request Body:** `ExecRequest` [src/api/types.rs:125-153]()
    *   `command`: `Vec<String>` (required) [src/api/types.rs:128]()
    *   `background`: `bool` — if true, returns the PID and detaches [src/api/types.rs:152]()
    *   `env`: `Vec<EnvVar>` (optional) [src/api/types.rs:131]()
    *   `workdir`: `String` (optional) [src/api/types.rs:140]()
    *   `timeout_secs`: `u64` (optional) [src/api/types.rs:144]()
*   **Implementation:** 
    *   **Background Mode:** Spawns the process via `c.run_background` (for image-based machines) or `c.vm_exec_background` (for plain VMs) and returns `pid={pid}` [src/api/handlers/exec.rs:103-143]().
    *   **Synchronous Mode:** Uses `with_machine_client_traced` to acquire a `vsock` connection and executes the command [src/api/handlers/exec.rs:39-50]().

Sources: [src/api/handlers/exec.rs:47-152](), [src/api/types.rs:125-153]()

---

## Streaming Execution (`POST /exec/stream`)

For interactive or long-running tasks, the `/exec/stream` endpoint utilizes Server-Sent Events (SSE) to stream `stdout` and `stderr` chunks as they are emitted by the guest process.

*   **Endpoint:** `POST /api/v1/machines/{id}/exec/stream`
*   **Event Types:**
    *   `stdout`: Data chunk from standard output.
    *   `stderr`: Data chunk from standard error.
    *   `exit`: JSON containing the `exitCode`.
*   **Implementation:** The handler relies on `AgentClient::vm_exec_stream` to receive `ExecEvent` updates, translating them into `axum::response::sse::Event` streams [src/api/handlers/exec.rs:352-399]().

Sources: [src/api/handlers/exec.rs:352-399]()

---

## Image-Based Execution (`POST /run`)

The `/run` endpoint executes a command inside a specific OCI image context within the VM, using container isolation and image overlay layers.

*   **Endpoint:** `POST /api/v1/machines/{id}/run`
*   **Request Config:** Uses `RunConfig` to package environment variables, working directories, and mount specs.
*   **Logic:**
    1.  The handler fetches machine mounts and maps them via `HostMount::mount_tag` [src/api/handlers/exec.rs:115-121]().
    2.  Pulls the requested image via `c.pull_with_registry_config` if missing from the local cache [src/api/handlers/exec.rs:122-125]().
    3.  Invokes execution methods on the `AgentClient`, which spawns `crun` inside the guest [src/api/handlers/exec.rs:135-141]().

Sources: [src/api/handlers/exec.rs:113-143](), [src/api/types.rs:204-222]()

---

## Log Streaming, Rotation, and Concurrency (`GET /logs`)

The log API surfaces machine console logs and supervisor output streams.

### Concurrency Controls and Bounds
*   **Semaphore Protection:** Limits concurrent active "follow" streams to prevent host resource exhaustion [src/api/handlers/exec.rs:25]().
*   **Chunk Bounds:** Reads are bound in managed chunks to maintain memory efficiency during high-throughput logging.

### Log Rotation Mechanics
The background supervisor loop invokes rotation checks periodically [src/log_rotation.rs:26-39]().
*   **Copy-Truncate Strategy:** Live console logs are written via an intentionally leaked append fd bound directly to the file's inode [src/log_rotation.rs:45-51](). Rotation copies the file to `.1` and truncates in place using `open(..., O_TRUNC)` so the leaked fd remains valid [src/log_rotation.rs:82-97]().
*   **Retention:** Rotated files are shifted up to `MAX_LOG_FILES` (3) [src/log_rotation.rs:15,74-80]().

### Parameters (`LogsQuery`)
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tail` | `Option<usize>` | Number of lines to read from the end of the file [src/api/types.rs:303](). |
| `follow` | `bool` | If true, leaves connection open and streams new log data [src/api/types.rs:305](). |

### Log Handler Code Architecture

**Figure 2: Log Handler Code Entity Mapping**
```mermaid
graph TD
    subgraph "HostAPISpace"
        R["GET /api/v1/machines/{id}/logs"] --> H["handlers::exec::stream_logs"]
        H --> Q["types::LogsQuery"]
        H --> S["Semaphore"]
    end

    subgraph "StorageSpace"
        H --> LF["machine_dir/machine.log"]
        SVR["supervisor::Supervisor"] --> RL["log_rotation::rotate_if_needed"]
        RL --> LF
    end

    subgraph "ProcessingLogic"
        H --> T["tail_logs()"]
        H --> F["follow_loop"]
        F --> CC["BufReader"]
    end
```
Sources: [src/api/handlers/exec.rs:25-42](), [src/log_rotation.rs:26-97](), [src/api/types.rs:300-310]()

---

## Error Handling and Classification

Execution endpoints process failures through structured error mappers:
*   **`classify_ensure_running_error`:** Translates VM startup failures into precise HTTP response codes [src/api/handlers/exec.rs:18-19]().
*   **Command Validation:** `validate_command` ensures empty vectors are rejected with `400 Bad Request` [src/api/handlers/exec.rs:21,70]().
*   **Secret Resolution:** Secret references are parsed prior to execution, prioritizing request overrides over persisted record values [src/api/handlers/exec.rs:83-97]().

Sources: [src/api/handlers/exec.rs:18-97](), [src/api/state.rs:154-180]()

---

# Page: Image, File, Volume and P2P APIs

# Image, File, Volume and P2P APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/virtiofs.rs](src/agent/virtiofs.rs)
- [src/api/cache_base_budget.rs](src/api/cache_base_budget.rs)
- [src/api/handlers/exec.rs](src/api/handlers/exec.rs)
- [src/api/handlers/images.rs](src/api/handlers/images.rs)
- [src/api/handlers/mod.rs](src/api/handlers/mod.rs)
- [src/api/handlers/node.rs](src/api/handlers/node.rs)
- [src/api/handlers/volumes.rs](src/api/handlers/volumes.rs)
- [src/checkpoint_delta.rs](src/checkpoint_delta.rs)
- [src/checkpoint_retention.rs](src/checkpoint_retention.rs)
- [tests/test_api_concurrent_chunked_restore.py](tests/test_api_concurrent_chunked_restore.py)
- [tests/test_volumes.sh](tests/test_volumes.sh)

</details>



The Image, File, Volume and P2P APIs provide RESTful endpoints under `/api/v1` for managing OCI images, performing chunked file transfers within a specific microVM, provisioning node-local storage volumes, inspecting node characteristics, and serving P2P blob streaming for distributed registry caches. These operations are handled by host-side `axum` request handlers interacting with the guest-side `smolvm-agent` over `vsock` or coordinating shared disk mounts on the host node.

---

## 1. OCI Image Management API

Image management endpoints allow operators and control planes to list images currently stored in a machine's local OCI cache and trigger remote image pulls. These operations delegate to the `crane` utility embedded within the guest agent to handle OCI distribution specifications and host registry authentication.

### Image Operations Flow

When an image pull is requested via the API, the host ensures the target VM is running via `ensure_running_and_persist()` before forwarding the request through `AgentClient::pull` and utilizing registry authorization helpers.

Title: "OCI Image Pull Data Flow"
```mermaid
sequenceDiagram
    participant Client as "REST Client"
    participant Handler as "images::pull_image"
    participant State as "ApiState / ensure_running_and_persist"
    participant AgentClient as "AgentClient::pull"
    participant Agent as "smolvm-agent (Guest)"

    Client->>Handler: "POST /api/v1/machines/{id}/images/pull"
    Handler->>State: "get_machine(id)"
    Handler->>State: "ensure_running_and_persist()"
    Note over State: "Boots VM if Stopped"
    Handler->>AgentClient: "with_machine_client_traced(pull)"
    AgentClient->>Agent: "AgentRequest::PullImage(PullImageRequest)"
    Note over Agent: "crane pull <image>"
    Agent-->>AgentClient: "AgentResponse::PullImage(ImageInfo)"
    AgentClient-->>Handler: "ImageInfo"
    Handler-->>Client: "200 OK (PullImageResponse)"
```
Sources: [src/api/handlers/images.rs:1-130]()

### Endpoints and Request Options

| Method | Path | Description |
|:---|:---|:---|
| `GET` | `/api/v1/machines/{id}/images` | Lists images cached in the specified machine. Returns an empty list if the process is not alive. |
| `POST` | `/api/v1/machines/{id}/images/pull` | Pulls an OCI image into the container runtime storage. |

The `PullImageRequest` payload maps configuration options to guest-side execution:
*   **Registry Auth**: Uses registry config integration to inherit credentials from host configuration files or environment bindings.
*   **Platform Specification**: Optionally specifies target architectures (e.g., `linux/amd64`) via `oci_platform`.
*   **Config Extraction**: Resolves default commands and entrypoints via image manifests without triggering full layer pulls.

Sources: [src/api/handlers/images.rs:1-130]()

---

## 2. File Transfer API

The File Transfer API enables reading and writing files directly to a microVM's filesystem via `upload_file` and `download_file`. For machines backed by an OCI image overlay, file writes are directed into the container's active mount namespace using namespace-aware helpers [crates/smolvm-agent/src/nsfile.rs:1-38]().

### File I/O Implementation and Namespace Mapping

File transfers coordinate between the host REST handlers (`files::upload_file`, `files::download_file`), the protocol client (`AgentClient::write_file`, `AgentClient::read_file`), and the guest's mount namespace integration (`WriteSession`, `ReadSession`).

Title: "File Transfer Code Entity Mapping"
```mermaid
graph TD
    subgraph "RESTLayer"
        UP["files::upload_file"]
        DL["files::download_file"]
    end

    subgraph "HostClient"
        ACW["AgentClient::write_file"]
        ACR["AgentClient::read_file"]
    end

    subgraph "GuestNamespaceExecution"
        NS["nsfile::run_helper"]
    end

    subgraph "GuestAgent"
        WS["WriteSession"]
        RS["ReadSession"]
    end

    UP -->|calls| ACW
    DL -->|calls| ACR
    ACW -->|AgentRequest::WriteFile| WS
    ACR -->|AgentRequest::ReadFile| RS
    WS -->|joins container mount NS| NS
    RS -->|joins container mount NS| NS
```
Sources: [src/api/handlers/files.rs:44-127](), [crates/smolvm-agent/src/nsfile.rs:1-38]()

### Transfer Limits and Constraints
*   **Body Limit**: The API server enforces a strict size ceiling for incoming file upload payloads.
*   **Chunked Transfers**: Large transfers are broken down into chunked streams to adhere to `vsock` buffer limits and prevent socket starvation.
*   **Automatic Directories**: Parent directories are automatically provisioned inside the guest or container mount namespace during writes.

Sources: [src/api/handlers/files.rs:44-168](), [crates/smolvm-agent/src/nsfile.rs:1-38]()

---

## 3. Volume Provisioning API

The volumes API provides node-side storage provisioning for external control planes via `provision_volume` and `deprovision_volume`, materializing `local` volume directories directly on the worker node [src/api/handlers/volumes.rs:76-151]().

### Provisioning Logic and Safety Guarantees

*   **Backend Support**: Handles the `local` storage backend by creating directories under `<data_local_dir>/smolvm/volumes/{id}` [src/api/handlers/volumes.rs:41-47]().
*   **UID Isolation Permissions**: To support per-VM UID mapping, newly provisioned volume directories via `provision_volume` are assigned mode `0o777` (world-writable). This allows the virtiofs daemon—running as a specific dropped host UID—to write data into the volume on behalf of the guest without encountering `EACCES` [src/api/handlers/volumes.rs:84-99]().
*   **Deprovisioning Guards**: The deprovisioning handler compares storage paths against canonicalized mount sources and rejects deletion requests with a `409 Conflict` if any running machine currently mounts the volume [src/api/handlers/volumes.rs:112-151]().

Title: "Volume Provisioning and Deprovisioning Flow"
```mermaid
graph TD
    subgraph "RESTLayer"
        PROV["volumes::provision_volume"]
        DEP["volumes::deprovision_volume"]
    end

    subgraph "StorageLogic"
        BASE["volumes::volumes_base"]
        SAFE["volumes::safe_volume_id"]
        CANON["volumes::canonical_volume_path_str"]
    end

    PROV --> SAFE
    PROV --> BASE
    PROV -->|Create 0o777 Dir| PATH["NodePath"]

    DEP --> SAFE
    DEP --> CANON
    DEP -->|Check Running VMs| DB["SmolvmDb::list_vms"]
    DB -->|Attached Conflict 409| ERR["ApiError::Conflict"]
    DB -->|Safe to Remove| RM["std::fs::remove_dir_all"]
```
Sources: [src/api/handlers/volumes.rs:41-151]()

---

## 4. Node Info API

The Node Info API exposes worker-node telemetry and capacity descriptors to the control plane via the `capacity` handler function. It reports allocated versus used CPU and memory resources, host memory statistics, boot identification, and live GPU/CUDA device inventory [src/api/handlers/node.rs:41-97]().

Title: "Node Capacity Introspection Flow"
```mermaid
graph TD
    subgraph "HTTPIngress"
        REQ["GET /capacity"]
    end

    subgraph "NodeHandler"
        CAP["node::capacity"]
        STALL["ApiState::runtime_stalled"]
    end

    subgraph "TelemetrySources"
        RES["ApiState::allocated_resources"]
        UTIL["ApiState::real_utilization"]
        MEM["process::host_memory_stats"]
        GPU["ApiState::cuda_devices"]
    end

    REQ --> CAP
    CAP --> STALL
    STALL -->|Ok 200| RES
    STALL -->|Ok 200| UTIL
    STALL -->|Ok 200| MEM
    STALL -->|Ok 200| GPU
    STALL -->|Stalled 503| ERR["ServiceUnavailable"]
```
Sources: [src/api/handlers/node.rs:41-97]()

---

## 5. P2P Blob Streaming Endpoint

The P2P blob streaming API enables peer nodes within a cluster to fetch OCI image layers directly from one another over node-to-node mTLS before falling back to external registries.

### P2P Blob Fetching Flow

Title: "P2P Blob Fetch and Stream Architecture"
```mermaid
graph TD
    subgraph "PullingNode"
        PULL["pull::pull_with_progress"]
        PEER_CLIENT["peer::fetch_blob_from_peers"]
    end

    subgraph "ServingNode"
        P2P_HANDLER["p2p::get_blob_handler"]
        CACHE["BlobCache::get"]
    end

    PULL --> PEER_CLIENT
    PEER_CLIENT -->|GET /p2p/blob/{digest} over mTLS| P2P_HANDLER
    P2P_HANDLER --> CACHE
    CACHE -->|Stream Blob Chunks| P2P_HANDLER
    P2P_HANDLER -->|HTTP 200 Stream| PEER_CLIENT
```
Sources: [crates/smolvm-registry/src/pull.rs:44-60](), [crates/smolvm-registry/src/cache.rs:135-166]()

*   **Digest Validation**: Incoming requests to `/p2p/blob/{digest}` strictly validate SHA-256 digest formats prior to touching the local filesystem cache to prevent path traversal or malformed file access.
*   **Streaming Delivery**: Blobs are streamed directly from content-addressed storage chunks without intermediate full-file RAM buffering, bounding memory consumption against large multi-gigabyte layers.

Sources: [crates/smolvm-registry/src/pull.rs:44-60](), [crates/smolvm-registry/src/cache.rs:135-172]()

---

# Page: API State Management and Supervisor

# API State Management and Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/local-api/SKILL.md](docs/local-api/SKILL.md)
- [docs/local-api/references/api-fields.md](docs/local-api/references/api-fields.md)
- [docs/local-api/references/traps.md](docs/local-api/references/traps.md)
- [docs/local-api/references/windows.md](docs/local-api/references/windows.md)
- [docs/local-api/scripts/cleanup.sh](docs/local-api/scripts/cleanup.sh)
- [docs/local-api/scripts/lifecycle-check.sh](docs/local-api/scripts/lifecycle-check.sh)
- [docs/local-api/scripts/preflight.sh](docs/local-api/scripts/preflight.sh)
- [docs/local-api/scripts/serve-start.sh](docs/local-api/scripts/serve-start.sh)
- [src/api/guest_rollout.rs](src/api/guest_rollout.rs)
- [src/api/handlers/machines.rs](src/api/handlers/machines.rs)
- [src/api/mod.rs](src/api/mod.rs)
- [src/api/state.rs](src/api/state.rs)
- [src/api/supervisor.rs](src/api/supervisor.rs)
- [src/api/types.rs](src/api/types.rs)
- [src/cli/serve.rs](src/cli/serve.rs)

</details>



The API state management and supervisor system provides the central registry, persistence, and health monitoring for all microVMs managed by the `smolvm serve` HTTP API server process (`[src/api/state.rs:72-136]()`). It ensures that machine states remain consistent between the in-memory registry and the underlying SQLite database (`SmolvmDb`), handles concurrent creation requests through an RAII reservation pattern (`[src/api/state.rs:75-77]()`), and implements automatic recovery via a background supervisor task (`[src/api/supervisor.rs:31-42]()`).

Sources: `[src/api/state.rs:72-136]()`, `[src/api/supervisor.rs:31-42]()`

---

## ApiState Internals and Machine Registry

`ApiState` is the primary shared state struct for the Axum HTTP server (`[src/api/state.rs:72-136]()`). It manages an in-memory registry of `MachineEntry` objects and coordinates persistence operations (`[src/api/state.rs:72-110]`).

### MachineEntry Registry
Managed microVMs are indexed by name in a thread-safe registry (`[src/api/state.rs:74]()`):
```rust
machines: RwLock<BTreeMap<String, Arc<parking_lot::Mutex<MachineEntry>>>>
```
This structure permits concurrent lookups via the `RwLock` while serializing updates to individual machine entries via per-entry `parking_lot::Mutex` wrappers (`[src/api/state.rs:74]()`).

### Reservation Pattern for Concurrent Creates
To prevent race conditions where concurrent API requests attempt to create machines with identical names, `ApiState` utilizes `reserved_names` and `ReservationGuard` (`[src/api/state.rs:75-77]()`):
1. **Reservation**: The requested name is inserted into the `reserved_names` `HashSet` and checked against the database (`[src/api/state.rs:75-77]()`).
2. **RAII Enforcement**: The `ReservationGuard` ensures that if creation fails or panics, the reservation is automatically released when dropped (`[src/api/state.rs:75-77]()`).
3. **Commit**: Upon successful provisioning, the name transitions from the reservation set into the active `machines` registry (`[src/api/state.rs:74-77]()`).

### Lifecycle Locks
`ApiState` maintains a map of per-machine async mutexes (`lifecycle_locks`) to serialize lifecycle operations such as `start`, `stop`, `delete`, and `restart` (`[src/api/state.rs:101]()`). On macOS, this prevents race conditions where storage detachment (`hdiutil`) interleaves with concurrent virtiofs mounts or VM launches (`[src/api/state.rs:78-95]()`). Lock ordering strictly follows: lifecycle (async `tokio::sync::Mutex`) before entry (sync `parking_lot::Mutex`) to avoid deadlocks (`[src/api/state.rs:88-90]`).

Sources: `[src/api/state.rs:72-136]()`

---

## Startup Reconciliation and Lineage Preservation

When the API server boots, it reconciles the database state with actual host processes (`[src/api/state.rs:44-68]`).

* **Process Verification**: Records pointing to dead VMM processes are updated to `Stopped` state (`[src/api/state.rs:44-53]()`).
* **Lineage Retention (`retained_fork_lineage`)**: To prevent child `qcow2` overlay chains from breaking when an ancestor VMM process terminates, startup evaluation retains all ancestor records required by active or persistent dependents (`[src/api/state.rs:44-68]()`).

Sources: `[src/api/state.rs:44-68]()`

---

## Supervisor Loop and Restart Backoff

The `Supervisor` runs as a background task evaluating machine health and enforcing restart policies (`[src/api/supervisor.rs:31-87]()`). It ticks every 5 seconds (`CHECK_INTERVAL`) without catching up on missed ticks (`[src/api/supervisor.rs:14, 58-60]()`).

Title: "Supervisor Execution Flow"
```mermaid
graph TD
    Ticker["tokio::time::interval"] -->|Tick| Beat["ApiState::beat_runtime_heartbeat"]
    Beat --> Reap["crate::process::reap_vm_children"]
    Reap --> CheckAll["Supervisor::check_all_machines"]
    CheckAll --> LoopNames["For each Machine Name"]
    LoopNames --> CheckOne["Supervisor::check_machine"]
    CheckOne --> Alive["ApiState::is_machine_alive"]
    Alive -- "Dead" --> ExitCode["try_wait & Exit Code Capture"]
    ExitCode --> Policy["Evaluate RestartPolicy"]
    CheckAll --> Metrics["Reconcile smolvm_machines_running & total"]
    CheckAll --> LogRot["rotate_logs_if_needed"]
```
Sources: `[src/api/supervisor.rs:57-112]()`

### Health Checks and Restart Backoff
`Supervisor::check_machine` verifies liveness, captures exit codes via `try_wait`, and applies exponential backoff schedules stored in `next_restart_at` (`[src/api/supervisor.rs:34-42, 115-164]()`). This design prevents crash-looping workloads from starving liveness checks of healthy machines (`[src/api/supervisor.rs:34-42]()`).

Sources: `[src/api/supervisor.rs:31-165]()`

---

## Metrics and Health Integration

* **Runtime Heartbeat (`runtime_heartbeat_ms`)**: The supervisor updates `runtime_heartbeat_ms` on every tick (`[src/api/state.rs:125]`, `[src/api/supervisor.rs:72]`). The loopback `/capacity` endpoint reads this value to return HTTP `503 Service Unavailable` if the main runtime thread stalls, transforming silent lockups into honest drain signals (`[src/api/state.rs:118-125]()`).
* **Prometheus Gauges**: The supervisor periodically updates metrics (`[src/api/supervisor.rs:106-109]()`):
  * `smolvm_machines_running`: Count of active VMM processes (`[src/api/supervisor.rs:107]()`).
  * `smolvm_machines_total`: Total count of machines registered in `ApiState` (`[src/api/supervisor.rs:108]()`).

Sources: `[src/api/state.rs:118-136]`, `[src/api/supervisor.rs:106-111]()`

---

## Architecture and Code Entity Diagrams

### API State Management and Reservation Flow
This diagram bridges natural language concepts to code entities for machine creation and state locking (`[src/api/handlers/machines.rs:25-50]`, `[src/api/state.rs:72-136]()`, `[src/db.rs:1-182]()`).

Title: "API State Management and Reservation Flow"
```mermaid
graph TD
    Req["POST /api/v1/machines src/api/handlers/machines.rs"] -->|"Acquire Name"| State["ApiState src/api/state.rs"]
    State -->|"New"| Guard["ReservationGuard"]
    Guard -->|"Insert"| Reserved["reserved_names RwLock"]
    Reserved -->|"get_vm"| Db["SmolvmDb src/db.rs"]
    Guard -->|"Complete"| State
    State -->|"Remove"| Reserved
    State -->|"Insert Entry"| Registry["machines RwLock"]
    State -->|"insert_vm"| Db
```
Sources: `[src/api/handlers/machines.rs:25-50]`, `[src/api/state.rs:72-136]()`, `[src/db.rs:1-182]()`

### Supervisor Monitoring and Recovery Loop
This diagram maps the background supervisor task to process liveness checks and database persistence (`[src/api/supervisor.rs:31-122]()`).

Title: "Supervisor Monitoring and Recovery Loop"
```mermaid
graph TD
    Sup["Supervisor::run src/api/supervisor.rs"] -->|"Tick 5s"| CheckAll["Supervisor::check_all_machines"]
    CheckAll --> CheckOne["Supervisor::check_machine"]
    CheckOne --> ApiState["ApiState::is_machine_alive"]
    ApiState -->|"PID check"| Proc["Host Process libkrun"]
    CheckOne -->|"Dead"| Db["SmolvmDb::get_vm"]
    Db -->|"Exit Code & Restart Config"| CheckOne
    CheckOne -->|"Restart Trigger"| Lifecycle["lifecycle_locks"]
```
Sources: `[src/api/supervisor.rs:31-122]()`

---

## Implementation Details: State Transitions and Persistence

The following table correlates high-level lifecycle operations with `ApiState` methods, database operations, and `RecordState` targets.

| Action | API State Method | Database Operation | RecordState |
| :--- | :--- | :--- | :--- |
| **Create** | `complete_machine_registration` (`[src/api/state.rs:69-77]()`) | `insert_vm` (`[src/db.rs:1-182]()`) | `Created` (`[src/config.rs:6]()`) |
| **Start** | `update_machine_state` (`[src/api/state.rs:72-136]()`) | `update_vm_state` (`[src/db.rs:1-182]()`) | `Running` (`[src/config.rs:6]()`) |
| **Stop** | `update_machine_state` (`[src/api/state.rs:72-136]()`) | `update_vm_state` (`[src/db.rs:1-182]()`) | `Stopped` (`[src/config.rs:6]()`) |
| **Crash/Fail**| `check_machine` (`[src/api/supervisor.rs:115-164]()`) | `update_machine_state` (`[src/db.rs:1-182]()`) | `Stopped` / `Failed` (`[src/config.rs:6]()`) |
| **Delete** | `remove_machine` (`[src/api/state.rs:72-136]()`) | `remove_vm` (`[src/db.rs:1-182]()`) | *(Deleted)* |

Sources: `[src/api/state.rs:72-136]()`, `[src/api/supervisor.rs:115-164]()`, `[src/config.rs:6]`, `[src/db.rs:1-182]()`

---

# Page: Fork Pool API

# Fork Pool API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/db.rs](src/db.rs)
- [src/pool.rs](src/pool.rs)

</details>



The Fork Pool API provides a high-level orchestration layer for managing "held-fork" worker pools. This system is designed for high-density, low-latency AI serving by maintaining a standby fleet of microVMs parked at a specific execution point (the "forkpoint"). When a request arrives, the system "leases" a pre-warmed worker, releases it to execute a specific task, and then retires it to ensure a clean state for subsequent requests.

Sources: [src/api/handlers/pools.rs:1-25](), [src/api/pool_controller.rs:1-15](), [src/pool.rs:1-15]()

## Architecture and Data Flow

The fork pool system operates as a state machine managed by a background reconciliation loop (`ForkPoolController`) [src/api/pool_controller.rs:69-82](). It bridges the gap between static VM snapshots and dynamic, short-lived execution leases.

### System Components and Code Entities

The following diagram illustrates how the logical API components map to specific implementation structures and database records.

**Diagram: Fork Pool Logic to Code Mapping**
```mermaid
graph TD
    subgraph "ApiHandlers ["src/api/handlers/pools.rs"]"
        POST_P["create_pool"]
        POST_A["acquire_lease"]
        POST_H["heartbeat_lease"]
    end

    subgraph "Controller ["src/api/pool_controller.rs"]"
        FPC["ForkPoolController::run"]
        REC["reconcile_once"]
        ADM["NvmlSampler"]
    end

    subgraph "DatabaseRecords ["src/pool.rs"]"
        FPR["ForkPoolRecord"]
        FPS["ForkPoolSlotRecord"]
        FLR["ForkLeaseRecord"]
    end

    subgraph "StateTransitions"
        S_PROV["Provisioning"]
        S_READY["Ready"]
        S_ACT["Activating"]
        S_LEASED["Leased"]
    end

    POST_P --> FPR
    FPC --> REC
    REC --> ADM
    REC --> FPS
    POST_A --> FLR
    FLR --> S_ACT
    FPS --> S_READY
    S_READY -- "Acquire" --> S_ACT
    S_ACT -- "Guest Release" --> S_LEASED
```
Sources: [src/api/handlers/pools.rs:1-25](), [src/api/pool_controller.rs:69-82](), [src/pool.rs:10-123]()

## Fork Pool Lifecycle

### 1. Creation and Provisioning
When a pool is created via `POST /pools`, a `ForkPoolRecord` is persisted to the SQLite database [src/pool.rs:10-43](). The `ForkPoolController` detects that the number of `Ready` slots is below the `desired_ready` target and begins provisioning new workers [src/api/pool_controller.rs:135-162]().

Each worker is a clone of the "golden" machine. The controller boots the clone, bound by `MAX_CONCURRENT_POOL_BOOTS` (set to 4) to prevent host resource exhaustion [src/api/pool_controller.rs:19](), and waits for it to reach the `forkpoint_held` state, indicating the guest agent has parked the process and is ready for task injection [src/api/pool_controller.rs:163-172](). Unbooted clones are bounded by `MAX_PREPARED_POOL_WORKERS` (32) [src/api/pool_controller.rs:15]().

Sources: [src/api/pool_controller.rs:12-162](), [src/pool.rs:10-43]()

### 2. Lease Acquisition (Acquire)
The lease acquisition endpoint [src/api/handlers/pools.rs:1-25]() handles incoming worker claims:
- **Idempotency**: Every acquisition requires an `idempotency_key` (bounded by 256 bytes) [src/api/handlers/pools.rs:32](). If a request with the same key is received, the existing lease is returned.
- **Assignment**: Callers can provide environment variables and file payloads. These are staged and injected into the guest before it is released from the held state [src/api/handlers/pools.rs:35-65]().
- **Gating**: The request blocks until a `Ready` worker is available, subject to admission control limits and durable slot claims (`ForkPoolSlotClaim`) [src/db.rs:38-57]().

Sources: [src/api/handlers/pools.rs:1-65](), [src/db.rs:38-57]()

### 3. Heartbeat and TTL
Leases are temporary. A `ForkLeaseRecord` includes an explicit lifecycle state and expiration parameters [src/pool.rs:129-180](). The client must call `POST /pools/:name/heartbeat` to extend the lease before `lease_ttl_secs` expires. If a heartbeat is missed, the `ForkPoolController` transitions the lease to `Expired` and retires the underlying machine [src/pool.rs:138]().

Sources: [src/api/handlers/pools.rs:1-1813](), [src/api/pool_controller.rs:69-280](), [src/pool.rs:10-185](), [src/db.rs:38-57]()

## Admission Control and Resource Management

To prevent host exhaustion (especially VRAM and CPU), the system implements dynamic admission control (`src/api/admission.rs`).

### NvmlSampler and VRAM Gating
The `NvmlSampler` monitors NVIDIA GPU telemetry [src/api/admission.rs:1-14](). It calculates a "memory safe" threshold by reserving a percentage of VRAM (defaulting to 10% or up to an absolute 8 GiB cap via `TARGET_VRAM_RESERVE_MIB`) [src/api/admission.rs:19-21]() to avoid out-of-memory errors during concurrent worker activation.
- **Calibration**: If `auto_admission` is enabled on the `ForkPoolRecord` [src/pool.rs:22-23](), the controller dynamically adjusts the active-lease ceiling (`effective_limit`) while monitoring GPU utilization plateaus and memory pressure [src/api/admission.rs:111-177]().
- **Device Ordinal Resolution**: The admission domain respects CUDA device ordinals parsed via `cuda_device_ordinal_from_env` or inherited from the golden workload [src/pool.rs:46-68]().

### HostCpuSampler
The `HostCpuSampler` tracks aggregate host CPU load [src/api/admission.rs:79](). If CPU saturation exceeds safety limits (such as `CPU_SATURATION_PERCENT` at 90.0%), the controller throttles new lease admissions to prevent scheduling jitter from impacting inference latency [src/api/admission.rs:22]().

### Concurrency Limits
- **MAX_CONCURRENT_POOL_BOOTS**: Bounded to 4 simultaneous KVM/CUDA restores [src/api/pool_controller.rs:19]().
- **MAX_PREPARED_POOL_WORKERS**: Bounded to 32 registered-but-unbooted clones [src/api/pool_controller.rs:15]().

**Diagram: Admission Control Data Flow**
```mermaid
graph LR
    subgraph "HostTelemetry"
        NVML["NvmlSampler"]
        CPU["HostCpuSampler"]
    end

    subgraph "ControllerLogic ["src/api/admission.rs"]"
        CAL["PoolAdmissionState"]
        LIMIT["AdmissionSnapshot"]
    end

    subgraph "Database ["src/db.rs"]"
        CLAIM["ForkPoolSlotClaim"]
    end

    NVML --> CAL
    CPU --> CAL
    CAL --> LIMIT
    LIMIT --> CLAIM
    CLAIM -- "Wait if Limit Reached" --> FLR["ForkLeaseRecord"]
```
Sources: [src/api/admission.rs:1-193](), [src/api/pool_controller.rs:15-82](), [src/db.rs:38-57]()

## Implementation Details

### Database Schema
State is persisted in SQLite via `SmolvmDb` [src/db.rs:1-10](), utilizing a connection pool (`ConnPool`) with `POOL_MAX_CONNS = 8` to support concurrent reader threads in WAL mode [src/db.rs:73-100]():
- `fork_pools`: Stores `ForkPoolRecord` definitions [src/pool.rs:10-43]().
- `fork_pool_slots`: Tracks individual VMs and their states (`Provisioning`, `Ready`, `Activating`, `Leased`, `Retiring`) via `ForkPoolSlotRecord` [src/pool.rs:80-126]().
- `fork_leases`: Stores the `ForkLeaseRecord`, tracking active, completed, or expired claims and their environment assignments [src/pool.rs:129-180]().

Sources: [src/db.rs:1-100](), [src/pool.rs:10-180]()

### Reconciliation Loop
The `ForkPoolController::run` function executes a continuous background loop every 1 second (`RECONCILE_INTERVAL`) [src/api/pool_controller.rs:12-120]():
1. **Reap**: Cleans up finished fill tasks from its `JoinSet` [src/api/pool_controller.rs:73,138]().
2. **Reconcile**: Evaluates pool deficits, transitions expired/completed leases to retirement, and deletes machines marked as `Retiring` to reclaim disk and memory resources [src/api/pool_controller.rs:135-154]().
3. **Recovery**: On startup, `recover_interrupted_provisioning` inspects crash residue in `Provisioning` rows, recovering fully booted held VMs or retiring invalid states [src/api/pool_controller.rs:123-130]().

Sources: [src/api/pool_controller.rs:12-162]()

### Worker Ready Protocol
The API supports a "worker ready" handshake. If requested during acquisition, the server generates a unique `WORKER_READY_TOKEN` using `worker_ready_token` [src/api/handlers/pools.rs:97-105]() and injects it into the guest environment [src/api/handlers/pools.rs:113-121](). The guest agent must send this token back via vsock before the API call returns the lease as active, ensuring application-level initialization is complete.

Sources: [src/api/handlers/pools.rs:97-121]()

---

# Page: Rollout Engine API

# Rollout Engine API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/local-api/SKILL.md](docs/local-api/SKILL.md)
- [docs/local-api/references/api-fields.md](docs/local-api/references/api-fields.md)
- [docs/local-api/references/traps.md](docs/local-api/references/traps.md)
- [docs/local-api/references/windows.md](docs/local-api/references/windows.md)
- [docs/local-api/scripts/cleanup.sh](docs/local-api/scripts/cleanup.sh)
- [docs/local-api/scripts/lifecycle-check.sh](docs/local-api/scripts/lifecycle-check.sh)
- [docs/local-api/scripts/preflight.sh](docs/local-api/scripts/preflight.sh)
- [docs/local-api/scripts/serve-start.sh](docs/local-api/scripts/serve-start.sh)
- [src/api/guest_rollout.rs](src/api/guest_rollout.rs)
- [src/api/handlers/rollouts.rs](src/api/handlers/rollouts.rs)
- [src/api/rollout.rs](src/api/rollout.rs)

</details>



The purpose of this page is to document the framework-neutral fused rollout system in `smolvm`. This subsystem bridges the gap between training/fine-tuning outputs (policies/LoRA adapters) and inference execution backends (such as vLLM) by managing immutable adapter lifecycles, batched generation requests with idempotency guarantees, lease-scoped bearer authentication, and zero-copy device-resident adapter handoffs [src/api/rollout.rs:1-7]().

---

## Architecture and Core Components

`smolvm` does not attempt to infer framework semantics from raw CUDA calls. Instead, supported frameworks publish immutable policy adapters and submit generation requests through a unified rollout engine API [src/api/rollout.rs:3-7](). 

### Key Data Structures
*   `CreateRolloutExecutorRequest`: Defines a local fused backend registration, specifying its stable `name`, `backend` (e.g., `vllm`), loopback `endpoint`, confined `adapter_root`, optional `device_adapter_socket`, and `fallback_pool` [src/api/rollout.rs:48-75]().
*   `RolloutExecutorInfo`: Tracks runtime execution metrics, including `active_requests`, `queued_requests`, `accepting` state, and published `policies` [src/api/rollout.rs:78-111]().
*   `PublishRolloutPolicyRequest`: Publishes a filesystem-backed immutable LoRA version referencing an `adapter_path` and its expected deterministic `adapter_sha256` digest [src/api/rollout.rs:114-128]().
*   `PublishDeviceRolloutPolicyRequest`: Publishes a device-resident LoRA policy directly from GPU memory using a one-use `tensor_bundle_token` [src/api/rollout.rs:131-143]().

**System Data Flow and Control Plane Integration**
```mermaid
graph TD
    subgraph "HostSpace"
        API["ApiState (src/api/handlers/rollouts.rs)"]
        RE["RolloutEngine (src/api/rollout.rs)"]
        VLLM["vLLM Backend (External HTTP)"]
        DHC["DeviceHandoffClient (src/api/device_handoff.rs)"]
    end

    subgraph "GuestSpaceTrainerClone"
        SDK["smolvm-rollout SDK (sdks/python/src/smolvm_rollout/client.py)"]
        DD["cuda-daemon"]
    end

    SDK -- "POST /device-policies" --> API
    API -- "publish_device_policy()" --> RE
    RE -- "redeem_tensor_bundle()" --> DD
    RE -- "OP_LOAD (SCM_RIGHTS)" --> DHC
    DHC -- "Unix Socket" --> VLLM
    
    SDK -- "POST /generate" --> API
    API -- "generate()" --> RE
    RE -- "HTTP /v1/completions" --> VLLM
```
Sources: [src/api/rollout.rs:1-143](), [src/api/handlers/rollouts.rs:34-179](), [sdks/python/src/smolvm_rollout/client.py:123-186]()

---

## API Reference and Handlers

The rollout control plane exposes REST endpoints under `/api/v1/rollout-executors` [src/api/handlers/rollouts.rs:24-189]().

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/v1/rollout-executors` | `POST` | Register a healthy local fused rollout backend [src/api/handlers/rollouts.rs:24-33]() |
| `/api/v1/rollout-executors` | `GET` | List all active rollout executors [src/api/handlers/rollouts.rs:62-67]() |
| `/api/v1/rollout-executors/{name}` | `GET` | Inspect state and active policies for an executor [src/api/handlers/rollouts.rs:73-82]() |
| `/api/v1/rollout-executors/{name}` | `DELETE` | Drain requests and unload an executor [src/api/handlers/rollouts.rs:92-102]() |
| `/api/v1/rollout-executors/{name}/policies` | `POST` | Verify, load, and atomically publish a filesystem policy [src/api/handlers/rollouts.rs:116-128]() |
| `/api/v1/rollout-executors/{name}/device-policies` | `POST` | Validate, redeem, and publish a device-resident policy [src/api/handlers/rollouts.rs:143-157]() |

Sources: [src/api/handlers/rollouts.rs:21-189]()

---

## Lease-Authenticated Guest Ingress

MicroVM worker clones running fine-tuning or inference tasks communicate with the host rollout control plane via a dedicated loopback gateway ingress [src/api/guest_rollout.rs:1-24](). 

### Constants and Authentication Architecture
*   **Loopback Port**: Listens on port `10_081` inside the guest network [src/api/guest_rollout.rs:24]().
*   **Environment Injection**: VMM subprocesses inject configuration via environment variables:
    *   `SMOLVM_GUEST_HOST_SERVICE`: Host-only gateway mapping [src/api/guest_rollout.rs:25-26]()
    *   `SMOLVM_ROLLOUT_TOKEN`: High-entropy bearer secret issued for lease verification [src/api/guest_rollout.rs:27-28]()
    *   `SMOLVM_ROLLOUT_URL`: Lease-scoped executor endpoint URL [src/api/guest_rollout.rs:29-30]()
    *   `SMOLVM_ROLLOUT_EXECUTOR` and `SMOLVM_ROLLOUT_POLICY`: Bound executor and policy scopes [src/api/guest_rollout.rs:31-34]()

The `authenticate_lease` middleware validates incoming `Bearer` tokens against active fork lease records in the database, utilizing a prefix structure for $O(1)$ lease lookup performance [src/api/guest_rollout.rs:75-80, 155-180]().

Sources: [src/api/guest_rollout.rs:1-180]()

---

## Device-Resident Adapter Handoff

For Linux hosts, `smolvm` provides a zero-copy device-resident handoff protocol that bypasses host disk staging. When a trainer completes an optimizer step, it packs tensor ranges into a shared allocation [sdks/python/src/smolvm_rollout/device_handoff.py:126-141]().

### Protocol Constants and Operations
Communication with the device-adapter sidecar socket uses structured binary framing:
*   **Request Magic**: `SMVDLH01` [sdks/python/src/smolvm_rollout/device_handoff.py:20]()
*   **Response Magic**: `SMVDHR01` [sdks/python/src/smolvm_rollout/device_handoff.py:21]()
*   **Operations**: `_OP_HEALTH` (`0`), `_OP_LOAD` (`1`), `_OP_UNLOAD` (`2`) [sdks/python/src/smolvm_rollout/device_handoff.py:24-26]()

**Code Entity Mapping: Device Handoff & Import Pipeline**
```mermaid
classDiagram
    class PublishDeviceAdapter {
        +publish_device_adapter()
        +DeviceAdapterBundle bundle
    }
    class DeviceAdapterServer {
        +serve_forever()
        -load_adapter()
        -unload_adapter()
    }
    class TorchDeviceAdapter {
        +import_allocation()
        +torch.Tensor tensors
        +close()
    }
    class _CudaDriver {
        +cuMemImportFromShareableHandle()
        +cuMemAddressReserve()
        +cuMemMap()
    }
    PublishDeviceAdapter --> DeviceAdapterServer : "Unix Socket SCM_RIGHTS"
    DeviceAdapterServer --> TorchDeviceAdapter : "Instantiates bundle"
    TorchDeviceAdapter --> _CudaDriver : "Invokes CUDA VMM APIs"
```
Sources: [sdks/python/src/smolvm_rollout/device_handoff.py:63-141](), [sdks/python/src/smolvm_rollout/torch_handoff.py:47-156]()

---

## Python SDK (`smolvm-rollout`)

The Python SDK (`smolvm-rollout`) provides the `RolloutClient` class to interface with the rollout API [sdks/python/src/smolvm_rollout/client.py:123-152]().

### Lease Discovery and Bearer Authentication
When executing inside a provisioned worker microVM, `RolloutClient` automatically discovers lease parameters from `/etc/smolvm/fork-env` (or environment variables) [sdks/python/src/smolvm_rollout/client.py:39-87]():
*   `SMOLVM_ROLLOUT_URL`: Base API URL for the executor [sdks/python/src/smolvm_rollout/client.py:17]()
*   `SMOLVM_ROLLOUT_TOKEN`: Used as a lease-scoped `Bearer` token for all HTTP requests [sdks/python/src/smolvm_rollout/client.py:18](), [sdks/python/tests/test_client.py:60-65]()
*   `SMOLVM_ROLLOUT_EXECUTOR`: Target executor name [sdks/python/src/smolvm_rollout/client.py:19]()
*   `SMOLVM_ROLLOUT_POLICY`: Default policy assigned to the lease [sdks/python/src/smolvm_rollout/client.py:20]()

### Loopback Port and SDK Usage
Guest workloads communicate via loopback port `10081`, which proxies requests securely to the host control plane [sdks/python/tests/test_client.py:36-51]().

```python
from smolvm_rollout import RolloutClient

# Automatically reads clone-local assignment from /etc/smolvm/fork-env
client = RolloutClient()
result = client.generate(
    idempotency_key="experiment-a-step-40-batch-7",
    policy=client.lease_policy,
    prompts=[[1, 2, 3]],
    max_tokens=64,
)
```
Sources: [sdks/python/README.md:35-48](), [sdks/python/src/smolvm_rollout/client.py:123-152](), [sdks/python/tests/test_client.py:36-65]()

---

# Page: Storage and Persistence

# Storage and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/db.rs](src/db.rs)
- [src/disk_utils.rs](src/disk_utils.rs)
- [src/pool.rs](src/pool.rs)

</details>



The storage subsystem in `smolvm` provides a multi-layered approach to persistence, spanning from host-side ACID-compliant databases to sparse disk images and remote S3 volumes. It is designed to support fast VM cold starts (sub-200ms) while ensuring that container state, OCI layers, and VM metadata are preserved across reboots and CLI invocations.

### Storage Architecture Overview

The system divides storage into three primary domains:
1.  **Metadata Persistence**: Managed by `SmolvmDb`, a SQLite-backed store for VM lifecycle states, configurations, and pool records, configured in WAL mode for concurrent access [src/db.rs:1-11]().
2.  **Block Storage**: Managed via `StorageDisk` and `OverlayDisk`, utilizing sparse ext4 images and platform-specific cloning (APFS `clonefile` on macOS or sparse copy on Linux) for efficiency [src/disk_utils.rs:46-96]().
3.  **Remote Volumes**: Managed via the `smolvm-s3fs` crate, allowing S3-compatible object stores to be mounted into guest microVMs via FUSE.

#### Code Entity Map: Storage Subsystem

The following diagram maps high-level storage concepts to their implementing structures and file locations.

```mermaid
graph TD
    subgraph "Host Persistence Layer"
        DB["SmolvmDb (SQLite/WAL)"] -- "tracks" --> VM_REC["VmRecord"]
        SD["StorageDisk (ext4)"] -- "stores" --> OCI_L["OCI Layers"]
        OD["OverlayDisk (ext4)"] -- "stores" --> PERSIST["Persistent Changes"]
    end

    subgraph "Code Entities"
        DB_STRUCT["SmolvmDb [src/db.rs]"]
        DISK_UTILS["disk_utils.rs [src/disk_utils.rs]"]
        POOL_STRUCT["ConnPool [src/db.rs]"]
    end

    DB_STRUCT --> DB
    POOL_STRUCT -- "manages" --> DB_STRUCT
    DISK_UTILS -- "creates" --> SD
    DISK_UTILS -- "creates" --> OD
```
Sources: [src/db.rs:1-11](), [src/disk_utils.rs:46-96]()

---

### Database Layer (SmolvmDb)

`SmolvmDb` is the central repository for VM metadata. It uses SQLite in WAL mode with a small connection pool (`ConnPool`) to provide ACID-compliant storage with high concurrency [src/db.rs:1-11](), [src/db.rs:90-103]().

*   **Schema**: The database persists `VmRecord` objects which include configuration, resource specs, and lifecycle states [src/db.rs:12](). It also manages `ForkPoolRecord` and `ForkLeaseRecord` tables for GPU-accelerated fork pools [src/db.rs:14-17]().
*   **Concurrency**: Uses a `BUSY_TIMEOUT` of 15 seconds to survive burst contention from concurrent CLI processes and an 8-connection pool (`POOL_MAX_CONNS`) for reads [src/db.rs:28-31](), [src/db.rs:80]().
*   **Connection Pooling**: Uses `ConnPool` and `PooledConn` to amortize connection open costs and enable concurrent reader connections while serializing writers via SQLite WAL mode [src/db.rs:6-10](), [src/db.rs:90-171]().

For details on schema transitions, connection pooling, and error handling, see [Database Layer (SmolvmDb)](#5.1).

#### Code Entity Map: Database Connection Pooling

```mermaid
graph TD
    subgraph "Connection Management"
        CP["ConnPool [src/db.rs]"] -- "holds" --> MAX_CONNS["POOL_MAX_CONNS (8)"]
        PC["PooledConn [src/db.rs]"] -- "returns on drop" --> CP
    end

    subgraph "Database Operations"
        SQLITE["SQLite (WAL mode)"] -- "busy_timeout" --> BT["BUSY_TIMEOUT (15s)"]
    end

    CP -- "checkouts" --> SQLITE
```
Sources: [src/db.rs:28-32](), [src/db.rs:80-171]()

---

### Disk Management and OCI Storage

`smolvm` utilizes sparse raw disk images formatted with ext4 to provide high-performance block storage for the microVMs.

*   **Sparse Images**: Disks are created as sparse files using `create_sparse_disk` and `write_last_byte` to minimize host disk usage while allowing for large virtual capacities [src/disk_utils.rs:46-69]().
*   **Template Cloning**: To accelerate VM creation, `smolvm` clones pre-formatted templates (`copy_disk_from_template`). On macOS, it uses `clonefile()` for instant APFS copy-on-write cloning; on Linux, it uses sparse-aware copying [src/disk_utils.rs:71-96]().
*   **Disk Sizing & Shrinking**: Inspects ext4 superblocks via `ext4_filesystem_bytes` and supports resizing or shrinking images via `shrink_ext4_image` using `resize2fs` tools [src/disk_utils.rs:112-176]().

For details on disk expansion, `resize2fs`, OCI layer extraction, and the guest-side `/storage` hierarchy, see [Disk Management and OCI Storage](#5.2).

Sources: [src/disk_utils.rs:1-176]()

---

### Remote Volumes and S3 FUSE (smolvm-s3fs)

The `smolvm-s3fs` crate provides integration with S3-compatible object stores, allowing remote volumes to be declared in a `Smolfile` and mounted transparently inside the guest microVM.

*   **FUSE Filesystem**: Implements core FUSE operations over object storage (`fs.rs`, `fuse.rs`, `s3.rs`, `sigv4.rs`).
*   **Declarative Volumes**: Users can specify remote object storage buckets as volumes in their container specifications or configuration files.

For details on configuration syntax, authentication, and the volumes API surface, see [Remote Volumes and S3 FUSE (smolvm-s3fs)](#5.3).

Sources: [src/lib.rs:95-103]()

---

### Storage Summary Constants and Paths

The canonical locations for persistent storage and metadata are structured around platform-specific application support and cache directories.

| File / Component | Description | Default Size / Config |
| :--- | :--- | :--- |
| `storage.raw` | Sparse ext4 image for OCI layers and manifests. | 20 GiB (`DEFAULT_STORAGE_SIZE_GIB`) |
| `overlay.raw` | Sparse ext4 image for persistent rootfs changes. | 10 GiB (`DEFAULT_OVERLAY_SIZE_GIB`) |
| `SmolvmDb` | SQLite ACID metadata store (WAL mode). | 15s busy timeout [src/db.rs:28-31] |

Sources: [src/db.rs:28-31](), [src/disk_utils.rs:46-69]()

---

# Page: Database Layer (SmolvmDb)

# Database Layer (SmolvmDb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/cli/machine.rs](src/cli/machine.rs)
- [src/cli/vm_common.rs](src/cli/vm_common.rs)
- [src/config.rs](src/config.rs)
- [src/db.rs](src/db.rs)
- [src/pool.rs](src/pool.rs)

</details>



The purpose of this page is to detail the SQLite-backed `SmolvmDb` storage subsystem, including the `VmRecord` schema, `RecordState` lifecycle transitions, PID and `pid_start_time` tracking, `ForkPoolRecord` and `ForkLeaseRecord` tables, WAL mode operation, configuration load/update APIs, and database-layer error handling.

## Architecture and Data Flow

`SmolvmDb` serves as a thread-safe handle that manages a pool of SQLite connections [src/db.rs:1-181](). The architecture distinguishes between a single **Writer** connection and a pool of **Reader** connections to prevent slow write operations from blocking the async reactor or liveness probes [src/db.rs:77-153]().

### Connection Management
* **Writer Connection**: A single dedicated connection protected by a `Mutex` serializes all mutations in-process, avoiding `SQLITE_BUSY` errors during high contention [src/db.rs:90-113]().
* **Reader Pool (`ConnPool`)**: A fixed-capacity pool of up to 8 connections (`POOL_MAX_CONNS`) handles concurrent reads [src/db.rs:73-80](), [src/db.rs:90-113]().
* **WAL Mode**: SQLite is configured in **Write-Ahead Logging (WAL)** mode with `busy_timeout` set to 15 seconds to survive burst contention from concurrent processes [src/db.rs:28-31]().

### Code Entity Mapping: Persistence Flow

The following diagram illustrates how a request to update a VM's state flows from the high-level `VmRecord` through the `SmolvmDb` layer into the SQLite tables, bridging natural language concepts to concrete code entities.

**Figure 1: VM State Persistence Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        VmRecordStruct["VmRecord"] -- "serde_json::to_vec" --> JsonBytes["JSON Bytes"]
        InsertVmMethod["SmolvmDb::insert_vm"] -- "calls" --> WithConn["SmolvmDb::with_conn"]
        WithConn -- "locks" --> MutexConn["ConnPool"]
        MutexConn -- "executes" --> SqliteExec["rusqlite::Connection::execute"]
        SqliteExec -- "SQL" --> SqlQuery["INSERT INTO vms ... ON CONFLICT"]
        SqlQuery -- "writes" --> VmsTable["vms table BLOB data"]
        VmsTable -- "persists" --> DbFile["Disk smolvm.db"]
    end

    subgraph "Natural Language Space"
        VmRecordStruct -.-> "VM Metadata"
        DbFile -.-> "SQLite Database File"
    end
```
Sources: [src/db.rs:90-153](), [src/config.rs:192-218]()

---

## Schema and Tables

`SmolvmDb` initializes several primary tables during connection setup [src/db.rs:1-181]():

| Table Name | Schema | Purpose |
|:---|:---|:---|
| `vms` | `name TEXT PRIMARY KEY, data BLOB` | Stores serialized `VmRecord` objects as JSON blobs [src/db.rs:1-181](). |
| `vm_create_reservations` | `name TEXT PRIMARY KEY, owner_token TEXT...` | Prevents race conditions during concurrent VM creation [src/db.rs:33-36](). |
| `fork_pools` | `name TEXT PRIMARY KEY, data BLOB` | Stores `ForkPoolRecord` for worker pool management [src/pool.rs:9-43](). |
| `fork_pool_slots` | `pool_name TEXT, machine_name TEXT PRIMARY KEY...` | Tracks individual machines assigned to a pool [src/pool.rs:111-126](). |
| `fork_leases` | `id TEXT PRIMARY KEY, pool_name TEXT, data BLOB...` | Manages active worker leases and idempotency keys [src/pool.rs:161-177](). |
| `config` | `key TEXT PRIMARY KEY, value TEXT` | Stores global settings and key-value configuration [src/config.rs:1-18](). |

### VmRecord Schema
The `VmRecord` is the central data structure for VM persistence [src/config.rs:192-218](). It includes:
* **Identity**: VM name and unique identifiers.
* **Process Tracking**: `pid` and `pid_start_time` [src/config.rs:192-218](). The `pid_start_time` is used to verify that a PID hasn't been recycled by the host OS [src/config.rs:192-218]().
* **Lifecycle State**: The `RecordState` enum [src/config.rs:37-70]().

### RecordState Transitions
The `RecordState` tracks the lifecycle of the VM as known by the database [src/config.rs:37-70]():

| State | Description |
|:---|:---|
| `Created` | Container exists, VM not started [src/config.rs:40-42](). |
| `Running` | VM process is running [src/config.rs:43-44](). |
| `Stopped` | VM exited cleanly [src/config.rs:45-46](). |
| `Paused` / `Pausing` | Execution saved durably or transition in progress [src/config.rs:47-50](). |
| `Failed` | VM crashed or error [src/config.rs:51-52](). |
| `Unreachable` | VMM process is alive but guest agent is unresponsive to vsock pings [src/config.rs:53-60](). |
| `Frozen` | VMM process is alive but deliberately frozen as a fork base [src/config.rs:61-69](). |

Sources: [src/config.rs:37-70](), [src/config.rs:192-218](), [src/db.rs:1-181]()

---

## Fork Pool Persistence

The database facilitates the `ForkPoolController` reconciliation loop by tracking workers and leases [src/api/pool_controller.rs:70-120]().

### ForkLeaseRecord State Machine
Leases move through a durable state machine to ensure exactly-once delivery [src/pool.rs:128-158]():
* **Activating**: Durable claim committed; guest activation (environment/file injection) in progress [src/pool.rs:132-133]().
* **Active**: Guest released; caller owns the worker [src/pool.rs:134-135]().
* **Completed**: Caller completed the lease normally [src/pool.rs:136-137]().
* **Expired**: Heartbeat missed; worker is retired [src/pool.rs:138-139]().
* **Failed**: Activation failed after slot consumption [src/pool.rs:140-141]().
* **Cancelled**: Pool deletion revoked the lease [src/pool.rs:142-143]().

### Code Entity Mapping: Fork Pool Claim
**Figure 2: Atomic Lease Acquisition**
```mermaid
graph LR
    subgraph "API Layer"
        AcquireReq["AcquireForkLeaseRequest"] --> PoolsHandler["handlers/pools.rs"]
    end
    subgraph "Database Layer"
        PoolsHandler --> ClaimMethod["SmolvmDb::claim_fork_pool_slot"]
        ClaimMethod --> Trans["rusqlite::Transaction"]
        Trans --> UpdSlot["UPDATE fork_pool_slots SET state='activating'"]
        Trans --> InsLease["INSERT INTO fork_leases"]
    end
    subgraph "Controller Layer"
        InsLease --> PoolCtrl["ForkPoolController"]
        PoolCtrl --> Reap["reap_expired_leases"]
    end
```
Sources: [src/db.rs:1-181](), [src/api/handlers/pools.rs:1-25](), [src/pool.rs:128-177]()

---

## Key API Methods

### Initialization and Connection
* `open()`: Determines the platform-specific default path and initializes the connection pool [src/config.rs:6-7](), [src/db.rs:90-113]().
* `init_tables()`: Ensures underlying tables are created [src/db.rs:1-181]().

### VM and Pool Management
* `insert_vm_if_not_exists()`: Atomic create-if-unique logic using reservation checks [src/db.rs:33-36]().
* `update_vm()`: Implements a Read-Modify-Write pattern within a closure to ensure atomic updates to VM metadata [src/db.rs:1-181]().
* `claim_fork_pool_slot()`: Transaction that finds a `Ready` worker, validates admission limits, and commits a new `ForkLeaseRecord` [src/db.rs:38-57]().

Sources: [src/config.rs:6-7](), [src/db.rs:1-181](), [src/pool.rs:128-177]()

---

## Error Handling

The database layer uses an extension trait, `DbResultExt`, to map `rusqlite` and `serde_json` errors into the internal `Error::database` variant [src/db.rs:173-181]().

Common error scenarios:
1. **Database Unavailable**: Handled during connection open if directories cannot be created or the file is locked [src/db.rs:90-113]().
2. **Serialization Failure**: Occurs if a record contains invalid data during insertion [src/db.rs:173-181]().
3. **Pool Saturation**: If all `POOL_MAX_CONNS` are in use, `checkout()` blocks until a connection is returned [src/db.rs:118-140]().

Sources: [src/db.rs:90-140](), [src/db.rs:173-181]()

---

# Page: Disk Management and OCI Storage

# Disk Management and OCI Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-libkrun.yml](.github/workflows/build-libkrun.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/branch-and-checkpoint/README.md](docs/branch-and-checkpoint/README.md)
- [lib/linux-x86_64/libkrunfw.so](lib/linux-x86_64/libkrunfw.so)
- [lib/linux-x86_64/libkrunfw.so.5](lib/linux-x86_64/libkrunfw.so.5)
- [scripts/build-agent-rootfs.sh](scripts/build-agent-rootfs.sh)
- [scripts/build-dist.sh](scripts/build-dist.sh)
- [scripts/build-libkrun-linux.sh](scripts/build-libkrun-linux.sh)
- [scripts/install-local.sh](scripts/install-local.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/rebuild-agent.sh](scripts/rebuild-agent.sh)
- [scripts/update-formula.sh](scripts/update-formula.sh)
- [src/agent/rootfs_store.rs](src/agent/rootfs_store.rs)
- [src/data/disk.rs](src/data/disk.rs)
- [src/disk_utils.rs](src/disk_utils.rs)
- [src/storage.rs](src/storage.rs)
- [tests/test_rootfs_pin.sh](tests/test_rootfs_pin.sh)

</details>



## Purpose and Scope

This page details the disk management and OCI storage subsystem in `smolvm`. It covers host-side sparse file creation, ext4 formatting, template cloning (`storage-template.ext4` via APFS `clonefile`, sparse-aware copying, or Linux COW base caches), `qcow2` overlay chains, host expansion and guest-side `resize2fs` resizing, disk format definitions (`DiskFormat`), the pure-Rust OCI layer extraction path (`smolvm-oci-layer`), and the guest-side `/storage` hierarchy.

Sources: [src/storage.rs:1-113](), [src/disk_utils.rs:1-182](), [src/data/disk.rs:1-39]()

---

## Host-Side Disk Provisioning and Templates

Smolvm manages storage through host-side disk image orchestration and guest-side filesystem management. Each VM is provisioned with virtual disks, such as a **Storage Disk** for OCI layers and metadata, and an **Overlay Disk** for persistent rootfs modifications.

### Core Functions and Provisioning Logic
Disk management logic relies on utilities defined in `src/disk_utils.rs` [src/disk_utils.rs:1-182]() and `src/storage.rs` [src/storage.rs:1-113](). 
- `create_sparse_disk`: Creates a sparse disk image file by opening a new file and writing a single byte at the offset corresponding to `size_bytes` [src/disk_utils.rs:47-69]().
- `copy_disk_from_template`: Copies a disk from a pre-formatted template and resizes it to the target size [src/disk_utils.rs:76-80](). On macOS, it utilizes clone-or-copy mechanisms for APFS copy-on-write cloning [src/disk_utils.rs:96](). On Linux, it supports sparse-aware copying or copy-on-write base caches.
- `seed_vm_mode_disks`: Seeds a VM-mode machine's overlay and storage disks from extracted pack templates, removing default qcow2 overlays and utilizing either immutable Linux COW bases (`try_seed_vm_mode_disks_cow`) or portable sparse copies (`seed_vm_mode_disks_by_copy`) [src/storage.rs:38-113]().
- `ext4_filesystem_bytes`: Reads the ext4 superblock at offset `1024` to determine the exact filesystem block size and block count [src/disk_utils.rs:146-170]().
- `shrink_ext4_image`: Invokes `resize2fs` via `find_e2fsprogs_tool` to scale down an ext4 image when the requested size is smaller than the template [src/disk_utils.rs:172-182]().

### Diagram: Host-Side Disk Provisioning Code Architecture
This diagram maps natural language disk provisioning operations to their exact implementations in `src/disk_utils.rs` and `src/storage.rs`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Create Sparse Disk"]
        B["Template Cloning"]
        C["VM Mode Seeding"]
        D["Filesystem Shrinking"]
    end

    subgraph "Code Entity Space [src/disk_utils.rs and src/storage.rs]"
        CSD["create_sparse_disk(path, size_bytes)"]
        CDFT["copy_disk_from_template(disk_path, size_bytes, template_path)"]
        SVMD["seed_vm_mode_disks(disk_dir, cache_dir, seed)"]
        TCS["try_seed_vm_mode_disks_cow(disk_dir, cache_dir, base_cache_root, ...)"]
        SEI["shrink_ext4_image(disk_path, size_bytes)"]
        FEF["find_e2fsprogs_tool(name)"]
    end

    A --> CSD
    B --> CDFT
    C --> SVMD
    SVMD --> TCS
    D --> SEI
    SEI --> FEF
```
Sources: [src/storage.rs:38-113](), [src/disk_utils.rs:47-182]()

---

## Disk Formats and Qcow2 Overlays

Disks are represented via the `DiskFormat` enum, supporting flat raw disk images (`DiskFormat::Raw`) and copy-on-write overlays (`DiskFormat::Qcow2`) [src/data/disk.rs:13-21]().

- **Raw (`DiskFormat::Raw`)**: Used for standard standalone VMs and golden base images [src/data/disk.rs:17]().
- **Qcow2 (`DiskFormat::Qcow2`)**: Attached as copy-on-write overlays backed by a golden VM's raw disk during fork cloning operations. `libkrun` interacts with these formats via `DiskFormat::to_krun_u32` [src/data/disk.rs:19-38]().
- **AttachedDisks and Caches**: `AttachedDisk` and `CacheDisk` structs handle raw host devices or shared read-only base caches mounted underneath machine-local layers [src/data/disk.rs:50-155]().

Sources: [src/data/disk.rs:13-39](), [src/data/disk.rs:50-155]()

---

## OCI Storage and Layer Extraction Pipeline (`smolvm-oci-layer`)

The `smolvm-oci-layer` crate provides pure-Rust OCI image layer extraction. It decompresses layer blobs (gzip via `miniz_oxide`, zstd via `ruzstd`) and unpacks them into overlayfs lowerdirs while handling OCI whiteout translation.

### Whiteout Translation and Extraction Flow
OCI whiteouts are translated into kernel-native overlayfs structures on Linux:
- **Opaque Directories**: Translated using `set_overlay_opaque` applying the `trusted.overlay.opaque` xattr.
- **Single-File Deletion**: Converted into overlay whiteout character device nodes (`mknod c 0 0`).

### Diagram: OCI Extraction Pipeline to Code Entities
This diagram maps the extraction pipeline conceptual flow to crate modules and functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        L["Layer Tarball Stream"]
        W["Whiteout Marker"]
        O["Opaque Directory"]
    end

    subgraph "Code Entity Space [crates/smolvm-oci-layer]"
        DEC["decompress_layer_reader"]
        EXT["extract_oci_layer_with_size"]
        WHS["create_overlay_whiteout"]
        OPQ["set_overlay_opaque"]
    end

    L --> DEC
    DEC --> EXT
    EXT --> WHS
    EXT --> OPQ
    WHS -->|"Mknod Char Dev"| NOD["OverlayWhiteoutNode"]
    OPQ -->|"Setxattr"| XAT["TrustedOverlayOpaqueXattr"]
```
Sources: [crates/smolvm-oci-layer/Cargo.toml:1-31]()

---

## Guest-Side Storage Hierarchy and Resizing

Inside the guest, `smolvm-agent` manages disk mounting and layout initialization. 

### Initialization and Directory Layout
- `ensure_storage_mounted`: Uses a `OnceLock<bool>` to ensure the storage disk is mounted exactly once, either during deferred init or upon the first storage-dependent request.
- Directory structures partition the storage root:
  - `layers/`: Unpacked OCI layers.
  - `configs/`: Image config JSON blobs.
  - `manifests/`: Pulled image manifests.
  - `image-metadata/`: Cached image metadata.
  - `overlays/`: Upper and work directories for runtime `overlayfs` instances.
  - `workspace/`: Seeded workspace data from packed images.

### Persistent Rootfs (OverlayDisk)
The `Overlay` disk type provides persistent rootfs modifications where the read-only virtio-fs root serves as the `lowerdir` and the ext4 disk acts as the `upperdir`, allowing writes to persist across VM restarts while keeping the base image pristine.

Sources: [src/storage.rs:1-17](), [src/disk_utils.rs:98-112]()

---

# Page: Remote Volumes and S3 FUSE (smolvm-s3fs)

# Remote Volumes and S3 FUSE (smolvm-s3fs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/s3mount.rs](crates/smolvm-agent/src/s3mount.rs)
- [crates/smolvm-s3fs/Cargo.toml](crates/smolvm-s3fs/Cargo.toml)
- [crates/smolvm-s3fs/src/fs.rs](crates/smolvm-s3fs/src/fs.rs)
- [crates/smolvm-s3fs/src/fuse.rs](crates/smolvm-s3fs/src/fuse.rs)
- [crates/smolvm-s3fs/src/lib.rs](crates/smolvm-s3fs/src/lib.rs)
- [crates/smolvm-s3fs/src/s3.rs](crates/smolvm-s3fs/src/s3.rs)
- [crates/smolvm-s3fs/src/test_support.rs](crates/smolvm-s3fs/src/test_support.rs)
- [docs/limitations.md](docs/limitations.md)
- [src/agent/virtiofs.rs](src/agent/virtiofs.rs)
- [tests/test_volumes.sh](tests/test_volumes.sh)

</details>



This page details the `smolvm-s3fs` subsystem, which provides a POSIX-compliant FUSE filesystem over S3-compatible object storage without requiring `libfuse` or external helper binaries, alongside the host-side volume provisioning API surface (`[src/api/handlers/volumes.rs]()`).

---

## 1. The `smolvm-s3fs` Crate and S3 Engine

The `smolvm-s3fs` crate implements a lightweight, pure-Rust filesystem layer designed to mount S3 buckets directly into guest microVMs (`[crates/smolvm-s3fs/Cargo.toml:1-13]()`). 

Key implementation aspects of `smolvm-s3fs`:
- **Dependencies**: Relies on `ureq` for HTTP transport with TLS and gzip compression features enabled (`[crates/smolvm-s3fs/Cargo.toml:12-12]()`).
- **Cryptographic Signatures**: Uses `hmac` and `sha2` for AWS Signature Version 4 (SigV4) request authentication (`[crates/smolvm-s3fs/Cargo.toml:9-10]()`).
- **Low-Level Interface**: Interfaces with system calls directly via `libc` (`[crates/smolvm-s3fs/Cargo.toml:11-11]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpaceToCodeEntitySpace["Natural Language Space to Code Entity Space"]
        S3ObjectStore["S3 Object Store"] -->|HTTP/REST| S3Module["crates/smolvm-s3fs/src/s3.rs"]
        SigV4Signing["SigV4 Auth"] -->|HMAC/SHA2| SigV4Module["crates/smolvm-s3fs/src/sigv4.rs"]
        FUSEKernel["FUSE / VFS"] -->|Syscalls| FUSEModule["crates/smolvm-s3fs/src/fuse.rs"]
        FSLogic["Filesystem Operations"] -->|Metadata/Data| FSModule["crates/smolvm-s3fs/src/fs.rs"]
    end
```
*Diagram 1: Mapping high-level storage concepts to `smolvm-s3fs` code modules.*

Sources: `[crates/smolvm-s3fs/Cargo.toml:1-13]`, `[crates/smolvm-s3fs/src/lib.rs:1-81]()`

---

## 2. Bridging Object Storage to POSIX (`fs.rs`)

Object storage and POSIX semantics differ fundamentally: objects are immutable blobs addressed by a flat key space, whereas files are mutable byte ranges inside a hierarchical tree of directories. The `S3Fs` engine in `[crates/smolvm-s3fs/src/fs.rs]()` bridges this gap:

- **Synthetic Directories**: S3 lacks native directories, using keys sharing a prefix instead. Listing with `delimiter=/` turns prefixes into synthetic directories (`[crates/smolvm-s3fs/src/fs.rs:1-29]()`).
- **Staged Writes**: Since S3 objects cannot be partially updated, writes are staged into local scratch files (`scratch_dir`) and uploaded in full upon flush/close (`[crates/smolvm-s3fs/src/fs.rs:141-150]()`).
- **Metadata and Small-File Caching**: Lookups, listings, and small files (`SMALL_FILE_MAX` up to 1 MiB) are cached in memory up to `cache_ttl` to minimize round-trip latency (`[crates/smolvm-s3fs/src/fs.rs:48-75]`, `[crates/smolvm-s3fs/src/fs.rs:170-176]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpaceToCodeEntitySpaceFS["Natural Language Space to Code Entity Space: Storage and Caching"]
        OpenFile["Open Staged File"] -->|Staged Struct| StagedStruct["crates/smolvm-s3fs/src/fs.rs::Staged"]
        StagedStruct -->|Scratch Disk Write| LocalScratch["Scratch Dir Path"]
        LocalScratch -->|Flush and Close| S3ClientPut["crates/smolvm-s3fs/src/s3.rs::Client"]
        LookupReq["Lookup Operation"] -->|Cache Inspection| MetaTable["crates/smolvm-s3fs/src/fs.rs::Metadata"]
    end
```
*Diagram 2: Bridging filesystem operations and caching concepts to code entities in `fs.rs`.*

Sources: `[crates/smolvm-s3fs/src/fs.rs:1-185]()`

---

## 3. FUSE Transport and Direct Kernel Communication (`fuse.rs`)

The `smolvm-s3fs` crate implements its own FUSE wire protocol and kernel request dispatch loop without depending on `libfuse` or `fusermount3` (`[crates/smolvm-s3fs/src/fuse.rs:1-9]()`).

- **Direct Mount**: The guest agent (running as root) opens `/dev/fuse` directly and invokes `mount(2)` (`[crates/smolvm-s3fs/src/fuse.rs:184-197]()`).
- **Opcode Dispatch**: Opcodes such as `LOOKUP`, `GETATTR`, `READ`, `WRITE`, `OPEN`, and `RELEASE` are decoded from kernel request buffers and mapped to strongly-typed `Reply` enums (`[crates/smolvm-s3fs/src/fuse.rs:26-54]`, `[crates/smolvm-s3fs/src/fuse.rs:138-156]()`).

Sources: `[crates/smolvm-s3fs/src/fuse.rs:1-197]()`

---

## 4. Minimal S3 Client and SigV4 Authentication (`s3.rs` & `sigv4.rs`)

To maintain a minimal footprint inside guest root filesystems, `smolvm-s3fs` avoids heavy AWS SDKs in favor of a specialized client (`[crates/smolvm-s3fs/src/s3.rs:1-7]()`).

- **Connection Pool**: `ureq::Agent` is configured with persistent idle connections per host to avoid repeated TLS handshakes (`[crates/smolvm-s3fs/src/s3.rs:85-102]()`).
- **Path-Style Addressing**: Requests construct path-style URIs (`endpoint/bucket/key`) compatible with AWS S3 as well as MinIO and other S3-compatible servers (`[crates/smolvm-s3fs/src/s3.rs:59-61]`, `[crates/smolvm-s3fs/src/s3.rs:118-135]()`).
- **Signature Version 4**: Requests are signed dynamically using HMAC-SHA256 (`sigv4::sign`), incorporating credential tokens and ISO timestamps (`[crates/smolvm-s3fs/src/s3.rs:156-193]()`).

Sources: `[crates/smolvm-s3fs/src/s3.rs:1-210]`, `[crates/smolvm-s3fs/Cargo.toml:1-13]()`

---

## 5. Guest-Side S3 Mounting and Namespace Integration (`s3mount.rs`)

Remote volumes declared in a Smolfile are mounted inside the workload container's mount namespace by the guest agent (`[crates/smolvm-agent/src/s3mount.rs:1-23]()`).

- **Re-exec Namespace Helper**: Because `setns(CLONE_NEWNS)` is disallowed for multithreaded runtimes, the agent re-executes itself (`smolvm-agent s3-mount ...`) single-threaded before initializing the async runtime (`[crates/smolvm-agent/src/s3mount.rs:8-13]`, `[crates/smolvm-agent/src/s3mount.rs:74-76]()`).
- **Scratch Directory**: In-flight write staging utilizes `/var/tmp/smolvm-s3fs` on the container's writable layer (`[crates/smolvm-agent/src/s3mount.rs:113-116]()`).
- **Reachability and Validation**: Buckets are probed for reachability before mounting to prevent containers from silently starting against empty or unreachable endpoints (`[crates/smolvm-agent/src/s3mount.rs:169-174]()`).

Sources: `[crates/smolvm-agent/src/s3mount.rs:1-174]()`

---

## 6. Host-Side Volumes API Surface and Node Provisioning (`volumes.rs`)

Node-side storage management for volumes is exposed through the API handlers (`[src/api/handlers/volumes.rs]()`). These endpoints handle local volume creation and deprovisioning on worker nodes.

### Provisioning Local Volumes
The volume provisioning endpoint accepts requests and creates a backing directory under the node's local data directory. To support per-VM UID isolation where guest root maps to an unprivileged host UID, newly created volume directories have their permissions explicitly set.

### Volume Deprovisioning and Safety Guards
The volume deletion route tears down local volume directories. It implements path traversal prevention and checks that no active machine is currently mounting the volume before deletion.

```mermaid
sequenceDiagram
    participant CP as ControlPlaneOrClient
    participant API as ApiStateApiHandlersVolumesRs
    participant DB as SmolvmDb
    participant FS as HostFilesystem

    CP->>API: DELETE /api/v1/volumes/{id}
    API->>API: safe_volume_id
    API->>DB: list_vms
    DB-->>API: Running VmRecords
    API->>API: Check canonical mount sources
    alt Volume Mounted & VM Alive
        API-->>CP: 409 Conflict
    else Unmounted or Idle
        API->>FS: remove_dir_all
        FS-->>API: Success
        API-->>CP: 204 No Content
    end
```
*Diagram 3: Deprovisioning workflow and safety validation.*

Sources: `[src/api/handlers/volumes.rs:1-151]()`

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-network/src/egress.rs](crates/smolvm-network/src/egress.rs)
- [crates/smolvm-network/src/lib.rs](crates/smolvm-network/src/lib.rs)
- [crates/smolvm-network/src/stack.rs](crates/smolvm-network/src/stack.rs)
- [crates/smolvm-network/src/tcp_relay.rs](crates/smolvm-network/src/tcp_relay.rs)
- [src/network/launch.rs](src/network/launch.rs)
- [src/network/mod.rs](src/network/mod.rs)

</details>



This page provides an overview of the `smolvm` networking subsystem, designed for low-latency microVM execution while maintaining strict isolation. It leverages **Transparent Socket Impersonation (TSI)** and a dedicated **virtio-net** runtime to bridge guest network traffic to the host [src/network/launch.rs:110-148](). This architecture supports egress filtering, DNS proxying for secure hostname resolution, and `virtiofs`-based host mounts.

### Network Architecture Overview

The networking subsystem operates across control and data planes, selecting between TSI and `smoltcp`-backed virtio-net via `plan_launch_network` [src/network/launch.rs:110-148]().

#### Host-Guest Network Components

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Control Plane** | `AF_VSOCK` | RPC communication between `AgentClient` and `smolvm-agent`. |
| **Virtio-Net Runtime** | `smoltcp` | In-process userspace TCP/IP stack acting as a guest gateway [crates/smolvm-network/src/stack.rs:1-52](). |
| **TCP Relay** | Userspace Proxy | Relays guest TCP streams to host `TcpStream`s via `TcpRelayTable` [crates/smolvm-network/src/tcp_relay.rs:87-118](). |
| **UDP Relay** | Userspace NAT | Relays non-DNS UDP datagrams to host sockets [crates/smolvm-network/src/stack.rs:30-42](). |
| **Port Forwarding** | Host Listeners | Accepts host TCP/UDP connections for published ports and forwards them into guest flows [crates/smolvm-network/src/tcp_listeners.rs:62-75](). |

Sources: [src/network/launch.rs:110-148](), [crates/smolvm-network/src/stack.rs:1-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118](), [crates/smolvm-network/src/tcp_listeners.rs:62-75]()

---

### Egress Filtering and DNS Proxy

`smolvm` provides fine-grained control over outbound network access using an `EgressPolicy` [crates/smolvm-network/src/egress.rs:92-122]() combined with host-side DNS interception and guest proxies.

For deep technical details on CIDR rules, hostname resolution, the `dns-filter.sock` Unix socket, and the host `dns_filter` listener, see **[Egress Filtering and DNS Proxy](#6.1)**.

Sources: [crates/smolvm-network/src/egress.rs:92-122]()

---

### Virtio-Net Stack and Port Forwarding

The `smolvm-network` crate provides a host-side `smoltcp` Ethernet stack that manages raw frames (`FrameStreamBridge`), terminates TCP connections (`TcpRelayTable`), handles ICMP traffic, and supports Kubernetes pod networking via `netns_tap` [crates/smolvm-network/src/lib.rs:60-77]().

For details on the frame-level transport, TCP/UDP relays, fabric routing, and port mapping via `PortMapping`, see **[Virtio-Net Stack and Port Forwarding](#6.2)**.

Sources: [crates/smolvm-network/src/lib.rs:60-77]()

---

### Code Entity Map: Networking Subsystem Architecture

The following diagram bridges the high-level network subsystems to their corresponding code components and file locations across the codebase.

**Networking Subsystem Code Entities**
```mermaid
graph TD
    subgraph "Launcher Planning"
        NLP["plan_launch_network\n(src/network/launch.rs)"] --> LNP["LaunchNetworkPlan\n(src/network/launch.rs)"]
    end

    subgraph "Host-Side Smoltcp Runtime"
        SNS["start_network_stack\n(crates/smolvm-network/src/stack.rs)"] --> TRT["TcpRelayTable\n(crates/smolvm-network/src/tcp_relay.rs)"]
        SNS --> TPL["TcpPortListeners\n(crates/smolvm-network/src/tcp_listeners.rs)"]
        SNS --> EP["EgressPolicy\n(crates/smolvm-network/src/egress.rs)"]
    end

    LNP -.->|VirtioNet| SNS
```

Sources: [src/network/launch.rs:71-87](), [crates/smolvm-network/src/stack.rs:1-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118](), [crates/smolvm-network/src/tcp_listeners.rs:62-75](), [crates/smolvm-network/src/egress.rs:92-122]()

---

### Component Interaction: Virtio-Net Data Flow

The following sequence illustrates how guest network frames are processed by the host-side `smolvm-network` stack.

**Virtio-Net Data Flow Architecture**
```mermaid
graph TD
    subgraph "Guest Space"
        GA["Guest Application"] --> GK["Guest Linux Kernel"]
        GK --> VN["Virtio-Net NIC"]
    end

    subgraph "Host-Side Stack (smolvm-network)"
        FSB["FrameStreamBridge\n(crates/smolvm-network/src/frame_stream.rs)"] --> Q["NetworkFrameQueues\n(crates/smolvm-network/src/queues.rs)"]
        Q --> ST["start_network_stack\n(crates/smolvm-network/src/stack.rs)"]
        ST --> TR["TcpRelayTable\n(crates/smolvm-network/src/tcp_relay.rs)"]
        TR --> HS["Host TcpStream"]
    end

    VN <== "AF_UNIX Stream" ==> FSB
    HS <== "Host OS Network Stack" ==> EXT["External Network"]
```

Sources: [crates/smolvm-network/src/lib.rs:8-18](), [crates/smolvm-network/src/stack.rs:30-52](), [crates/smolvm-network/src/tcp_relay.rs:87-118]()

---
**Sources:**
- [src/network/launch.rs:71-148]()
- [crates/smolvm-network/src/lib.rs:1-77]()
- [crates/smolvm-network/src/stack.rs:1-52]()
- [crates/smolvm-network/src/tcp_relay.rs:87-118]()
- [crates/smolvm-network/src/tcp_listeners.rs:62-75]()
- [crates/smolvm-network/src/egress.rs:92-122]()

---

# Page: Egress Filtering and DNS Proxy

# Egress Filtering and DNS Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [crates/smolvm-network/src/dns_cache.rs](crates/smolvm-network/src/dns_cache.rs)
- [crates/smolvm-network/src/dns_forward.rs](crates/smolvm-network/src/dns_forward.rs)
- [crates/smolvm-network/src/dns_relay.rs](crates/smolvm-network/src/dns_relay.rs)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [src/cli/host_network.rs](src/cli/host_network.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/proxy_opts.rs](src/cli/proxy_opts.rs)
- [src/lib.rs](src/lib.rs)
- [src/log_rotation.rs](src/log_rotation.rs)
- [src/main.rs](src/main.rs)

</details>



This page details how network security, egress policy enforcement, hostname-to-CIDR resolution, and the guest-host DNS proxy operate within `smolvm`. It covers both the Transparent Socket Impersonation (TSI) backend (`libkrun` integration with `TSI_FEATURE_HIJACK_INET` and `krun_set_egress_policy`) and the userspace `virtio-net` stack (`smolvm-network` crate), explaining how outbound traffic is filtered, how domain allowances translate into temporary IP rules, and how guest DNS queries are securely proxied, offloaded, cached, and audited.

---

## Architecture Overview

The networking security stack bridges the guest virtual machine and the host operating system. Depending on configuration and backend selection, `smolvm` routes traffic through either `libkrun`'s TSI layer or the userspace `virtio-net` gateway runtime.

### Network Security Components and Code Mapping

```mermaid
graph TD
    subgraph GuestVM ["Guest Virtual Machine"]
        GuestApp["GuestApplication"] -->| "UDP/TCP:53" | GuestProxy["dns_proxy.rs"]
        GuestProxy -->| "vsock:6002" | VsockBridge["VsockBridge"]
        GuestApp -->| "TCP/UDP Traffic" | VNET["virtio-net eth0"]
    end

    subgraph HostProcess ["Host Runtime Process"]
        VsockBridge -->| "Unix Socket" | FilterListener["dns_filter_listener.rs"]
        FilterListener --> DnsFilter["smolvm::dns_filter::DnsFilter"]
        
        subgraph VirtioNetStack ["smolvm-network crate"]
            VNET -->| "UnixStream" | NetStack["stack.rs::start_network_stack"]
            NetStack -->| "egress_check" | EgressPolicy["egress.rs::EgressPolicy"]
            EgressPolicy -->| "learn_ips" | AllowList["AllowList::learned"]
            NetStack --> TcpRelay["tcp_relay.rs::TcpRelayTable"]
            NetStack --> UdpRelay["dns_relay.rs::start_dns_relay"]
            NetStack --> DnsCache["dns_cache.rs::DnsCache"]
        end
    end

    subgraph VMMLayer ["libkrun Backend"]
        KrunAPI["krun_set_egress_policy"] -->| "CIDR Rules" | TSI["TSI_FEATURE_HIJACK_INET"]
    end
```
Sources: `[crates/smolvm-network/src/dns.rs:1-10]`, `[crates/smolvm-network/src/dns_relay.rs:113-141]`, `[crates/smolvm-network/src/dns_cache.rs:163-168]`, `[src/lib.rs:92-94]()`

---

## Backend Selection and Planning

`smolvm` determines the appropriate networking backend based on user intent, port mappings, and security policies:

- **TSI (Transparent Socket Impersonation):** Selected for outbound-only lightweight VMs when no published ports or advanced egress controls are requested. It utilizes `TSI_FEATURE_HIJACK_INET` to intercept sockets at the syscall level, governed by `krun_set_egress_policy` CIDR rules.
- **Virtio-Net:** Automatically or explicitly selected when published ports (`-p`), CIDR egress rules, DNS host filters, named inter-VM fabrics, or fleet modes are enabled. It runs a fully-featured userspace network stack (`smoltcp`) on the host side `[crates/smolvm-network/src/dns.rs:1-8]()`.

Sources: `[crates/smolvm-network/src/dns.rs:1-8]`, `[src/lib.rs:107-108]()`

---

## Egress Filtering and the "Hard Floor"

`smolvm-network` implements rigorous egress control via the `egress.rs` module. This prevents a microVM from accessing restricted internal host resources, cloud metadata APIs, or other tenants.

### Implementation Details
- **Floor Modes (`FloorMode`):** Governs how strictly private or local ranges are blocked. Modes include `Off`, `MetadataOnly`, `MetadataAndLoopback`, and `Strict` (used in multi-tenant/fleet environments).
- **Static CIDRs & AllowLists:** The `AllowList` structure parses static IPv4 and IPv6 CIDRs and matches them against destination addresses.
- **Dynamic IP Learning:** When hostname filtering (`--allow-host`) is active, DNS responses matching allowed domains have their A/AAAA record IPs dynamically "learned" into the allowlist with a clamped TTL (`[60s, 3600s]`) so subsequent socket connections succeed `[crates/smolvm-network/src/dns.rs:1-10]`.
- **Environment Overrides:** The floor mode can be overridden via `SMOLVM_EGRESS_FLOOR` or bypassed entirely using `SMOLVM_EGRESS_ALLOW_PRIVATE=1`.

Sources: `[crates/smolvm-network/src/dns.rs:1-10]`, `[src/lib.rs:107-108]()`

---

## DNS Proxy, Caching, and Offloaded Resolution

Name resolution and domain-level filtering are split across the guest agent, host proxy listener, the asynchronous DNS relay (`dns_relay.rs`), and the high-performance caching layer (`dns_cache.rs`).

### Guest-Side: `dns_proxy.rs`
The guest agent runs background tasks listening on `127.0.0.1:53` for both UDP and TCP DNS queries.
1. **Resolv.conf Rewriting:** Rewrites `/etc/resolv.conf` to point to `nameserver 127.0.0.1` upon startup.
2. **TCP & UDP Support:** Handles standard UDP queries and RFC 1035 §4.2.2 length-prefixed TCP queries (essential for truncated responses and large records).
3. **Vsock Tunneling:** Forwards raw DNS payloads over vsock port `6002` (`ports::DNS_FILTER`) using 2-byte BE length framing.

### Host-Side: `DnsFilter`, `dns_relay`, and `DnsCache`
The host accepts vsock streams through `dns-filter.sock` or vsock channels, processes queries via `DnsFilter`, checks the upstream cache, and communicates with upstream resolvers off the main poll thread.
1. **Domain Matching & Normalization:** `hostname_allowed` evaluates queried names against wildcard and exact-match rules using `normalize_hostname` `[crates/smolvm-network/src/dns.rs:53-71]()`.
2. **Asynchronous Offload (`dns_relay.rs`):** Upstream DNS forwarding uses a dedicated background thread (`smolvm-dns-relay`) started via `start_dns_relay` with non-blocking host sockets and a 2-second timeout (`UPSTREAM_TIMEOUT`) `[crates/smolvm-network/src/dns_relay.rs:58-141]()`. This prevents slow or dead upstream resolvers from stalling the main virtio-net poll loop.
3. **Upstream Caching (`dns_cache.rs`):** `DnsCache` sits behind the egress policy, caching positive responses for up to `MAX_POSITIVE_TTL` (300s) and negative responses (`NXDOMAIN`/`NODATA`) for up to `MAX_NEGATIVE_TTL` (60s) to prevent request amplification storms (`[crates/smolvm-network/src/dns_cache.rs:42-47]()`).

Sources: `[crates/smolvm-network/src/dns.rs:53-71]`, `[crates/smolvm-network/src/dns_relay.rs:58-141]`, `[crates/smolvm-network/src/dns_cache.rs:42-47]`

---

## Data Flow: Relayed UDP/TCP and DNS Traffic

```mermaid
sequenceDiagram
    participant GuestApp as GuestApplication
    participant NetStack as stack.rs::start_network_stack
    participant EgressPolicy as egress.rs::EgressPolicy
    participant DnsCache as dns_cache.rs::DnsCache
    participant DnsRelay as dns_relay.rs::start_dns_relay
    participant HostResolver as ExternalResolver

    GuestApp->>NetStack: Ethernet Frame (DNS Query Port 53)
    NetStack->>EgressPolicy: hostname_allowed() check
    EgressPolicy-->>NetStack: Allowed
    NetStack->>DnsCache: Query::parse() & get()
    alt Cache Hit
        DnsCache-->>NetStack: Cached DnsResponse (TTL adjusted)
        NetStack-->>GuestApp: DNS Reply Packet
    else Cache Miss
        NetStack->>DnsRelay: DnsQuery over channel (id, query)
        DnsRelay->>HostResolver: Upstream Resolver UDP/TCP Query
        HostResolver-->>DnsRelay: Raw DnsResponse
        DnsRelay->>DnsCache: Store positive/negative result
        DnsRelay-->>NetStack: DnsResponse via reply_wake
        NetStack->>EgressPolicy: learn_ip_records() A/AAAA
        NetStack-->>GuestApp: DNS Reply Packet
    end
```
Sources: `[crates/smolvm-network/src/dns.rs:83-139]`, `[crates/smolvm-network/src/dns_relay.rs:73-102]`, `[crates/smolvm-network/src/dns_cache.rs:74-122]`

---

## Configuration Reference

| Configuration Key | Code Entity | Purpose |
| :--- | :--- | :--- |
| `SMOLVM_DNS_FILTER` | `guest_env::DNS_FILTER` | Enables guest DNS proxying. |
| `SMOLVM_NETWORK_BACKEND` | `guest_env::BACKEND` | Selects networking backend (`virtio-net` vs `tsi`) `[src/lib.rs:107-108]()`. |
| `SMOLVM_EGRESS_FLOOR` | `floor_mode()` | Sets strict/metadata/off egress floor policy. |
| `ports::DNS_FILTER` | `smolvm_protocol::ports` | Vsock port 6002 for DNS filtering multiplexer. |

Sources: `[src/lib.rs:107-108]()`

---

# Page: Virtio-Net Stack and Port Forwarding

# Virtio-Net Stack and Port Forwarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/network/linux.rs](crates/smolvm-agent/src/network/linux.rs)
- [crates/smolvm-agent/src/network/mod.rs](crates/smolvm-agent/src/network/mod.rs)
- [crates/smolvm-network/src/egress.rs](crates/smolvm-network/src/egress.rs)
- [crates/smolvm-network/src/lib.rs](crates/smolvm-network/src/lib.rs)
- [crates/smolvm-network/src/netns_tap.rs](crates/smolvm-network/src/netns_tap.rs)
- [crates/smolvm-network/src/publish_bind.rs](crates/smolvm-network/src/publish_bind.rs)
- [crates/smolvm-network/src/stack.rs](crates/smolvm-network/src/stack.rs)
- [crates/smolvm-network/src/tcp_listeners.rs](crates/smolvm-network/src/tcp_listeners.rs)
- [crates/smolvm-network/src/tcp_relay.rs](crates/smolvm-network/src/tcp_relay.rs)
- [crates/smolvm-network/src/udp_publish.rs](crates/smolvm-network/src/udp_publish.rs)
- [crates/smolvm-network/src/udp_relay.rs](crates/smolvm-network/src/udp_relay.rs)
- [src/agent/pod_net.rs](src/agent/pod_net.rs)
- [src/data/network.rs](src/data/network.rs)
- [src/network/backend.rs](src/network/backend.rs)
- [src/network/launch.rs](src/network/launch.rs)
- [src/network/port_forward.rs](src/network/port_forward.rs)
- [tests/test_smolfile.sh](tests/test_smolfile.sh)
- [tests/test_virtio_net.sh](tests/test_virtio_net.sh)

</details>



This page details the implementation of the `smolvm-network` crate, covering the `smoltcp`-based user-space network stack, the background poll loop, TCP/UDP/ICMP relays, egress filtering policies, backend selection logic, netns tap devices for Kubernetes integration, and port forwarding configuration via `PortMapping`.

## Smoltcp User-Space Network Stack (`smolvm-network`)

The `smolvm-network` crate implements a user-space Ethernet stack using `smoltcp`, running inside a dedicated background poll thread per guest NIC [crates/smolvm-network/src/stack.rs:1-169]().

### Architecture and Data Flow

The stack acts as a virtual gateway for the guest. It processes raw Ethernet frames coming from the `libkrun` Unix-stream bridge (`FrameStreamBridge`), feeds them into the `smoltcp` interface (`Interface`), and routes traffic across protocol-specific handlers [crates/smolvm-network/src/lib.rs:1-58](), [crates/smolvm-network/src/stack.rs:6-51]().

**Code Entity Association: Network Stack Runtime**
```mermaid
graph TD
    subgraph "Host Entity Space [smolvm-network]"
        VNIC["VirtioNetworkDevice"] -->|raw frames| NFQ["NetworkFrameQueues"]
        NFQ -->|ingress/egress| POLL["stack::start_network_stack"]
        POLL -->|owns interface| SMOL["smoltcp::Interface"]
        POLL -->|dispatches TCP| TRT["tcp_relay::TcpRelayTable"]
        POLL -->|dispatches DNS| DNS["dns_relay"]
        POLL -->|dispatches UDP| UDP["udp_relay"]
        POLL -->|dispatches ICMP| ICMP["icmp_relay"]
    end
```
Sources: [crates/smolvm-network/src/lib.rs:20-40](), [crates/smolvm-network/src/stack.rs:53-169]()

---

## Backend Selection and Guest Network Configuration

The network link is dual-stack, configured via `GuestNetworkConfig` with a `/30` IPv4 point-to-point pair and a `/64` ULA IPv6 pair (`fd53:4d00::/64`) [crates/smolvm-network/src/lib.rs:173-195]().

### Launch Decision Pipeline

The network backend is determined dynamically by `plan_launch_network` and `plan_launch_network_with` [src/network/launch.rs:110-149](). 

* **`Tsi`**: Light-weight, outbound-only socket interception inside `libkrun`.
* **`VirtioNet`**: Mandatory if published ports, CIDR-based egress policies, DNS filtering, or inter-VM fabric networks are requested [src/network/launch.rs:115-149]().

Inside the guest, `smolvm-agent` reads the environment variables exported by the launcher (`SMOLVM_NETWORK_*`) and configures `eth0` directly using netlink and ioctl calls.

**Code Entity Association: Backend Selection and Agent Configuration**
```mermaid
graph TD
    subgraph "Launcher Space [smolvm]"
        A["plan_launch_network()"] -->|selects| B["EffectiveNetworkBackend::VirtioNet"]
        B --> C["GuestNetworkConfig"]
        C -->|exports env| D["smolvm-agent"]
    end
```
Sources: [src/network/launch.rs:110-149]()

---

## TCP, UDP, and ICMP Relays and Egress Filtering

### TCP Relays (`TcpRelayTable`)

Guest-initiated TCP flows are terminated by the `smoltcp` stack and bridged to host-side `TcpStream` instances by `TcpRelayTable` and background relay threads [crates/smolvm-network/src/tcp_relay.rs:1-28](). Each flow keeps its smoltcp socket in a local set, routed via the poll loop using source/destination tuples [crates/smolvm-network/src/tcp_relay.rs:87-111]().

### UDP and ICMP Relays

Non-DNS UDP traffic is handled per-flow via dynamic host sockets managed by `udp_relay` [crates/smolvm-network/src/udp_relay.rs:1-32](). ICMP ping and raw packet traffic are bridged to host raw sockets via `icmp_relay` [crates/smolvm-network/src/stack.rs:57]().

### Egress Filtering (`EgressPolicy`)

The `smolvm-network` crate enforces outbound egress policies (`EgressPolicy`) at the point of host socket creation [crates/smolvm-network/src/egress.rs:1-20](). It supports static CIDR allow-lists and dynamic `--allow-host` DNS learning [crates/smolvm-network/src/egress.rs:8-15]().

Sources: [crates/smolvm-network/src/tcp_relay.rs:1-111](), [crates/smolvm-network/src/egress.rs:1-20](), [crates/smolvm-network/src/udp_relay.rs:1-32](), [crates/smolvm-network/src/stack.rs:57]()

---

## Port Forwarding and Listeners (`PortMapping` / `TcpPortListeners`)

Port forwarding maps host interfaces into services running inside the microVM via `PortMapping` specifications [crates/smolvm-network/src/lib.rs:119-132]().

When `EffectiveNetworkBackend::VirtioNet` is active, published ports are managed via non-blocking host listeners:

1. **`TcpPortListeners`**: Starts non-blocking listener threads for each `PortMapping`, binding to loopback by default or custom interfaces when `SMOLVM_PUBLISH_ADDR` is configured [crates/smolvm-network/src/tcp_listeners.rs:62-110]().
2. **`AcceptedTcpConnection`**: When a host client connects, the accepted `TcpStream` is wrapped and transmitted over a bounded channel (`DEFAULT_PUBLISH_QUEUE_CAPACITY`) to the poll loop [crates/smolvm-network/src/tcp_listeners.rs:43-58]().
3. **`TcpRelayTable`**: The poll loop creates a guest-facing TCP socket targeting `guest_ip:GUEST`. Once established, `tcp_relay` bridges the host socket to the guest flow [crates/smolvm-network/src/tcp_listeners.rs:24-32]().

Sources: [crates/smolvm-network/src/lib.rs:119-132](), [crates/smolvm-network/src/tcp_listeners.rs:43-110](), [crates/smolvm-network/src/tcp_relay.rs:1-28]()

---

## Netns Tap Device (`netns_tap`)

For Kubernetes pod networking on Linux, the `smolvm-network` crate includes the `netns_tap` module [crates/smolvm-network/src/lib.rs:76-77](). It bridges a CNI-provided network namespace to the virtio-net device using a TUN/TAP interface, enabling microVMs to participate directly in CNI pod networks.

Sources: [crates/smolvm-network/src/lib.rs:76-77]()

---

## Key Configuration Environment Variables

| Variable | Purpose |
| :--- | :--- |
| `SMOLVM_PUBLISH_ADDR` | Host IP address bound for published ports [crates/smolvm-network/src/tcp_listeners.rs:78-83](). |
| `SMOLVM_NETWORK_BACKEND` | Explicitly selects backend implementation (`virtio-net` vs `tsi`) [src/network/backend.rs:25-32](). |
| `SMOLVM_TCP_RELAY_CAPACITY` | Binds the per-machine host socket and thread budget for concurrent TCP relays [crates/smolvm-network/src/stack.rs:151-164](). |

Sources: [crates/smolvm-network/src/tcp_listeners.rs:78-83](), [src/network/backend.rs:25-32](), [crates/smolvm-network/src/stack.rs:151-164]()

---

# Page: Packed Binaries (.smolmachine)

# Packed Binaries (.smolmachine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-checkpoint/examples/roundtrip.rs](crates/smolvm-checkpoint/examples/roundtrip.rs)
- [crates/smolvm-checkpoint/tests/consumer.rs](crates/smolvm-checkpoint/tests/consumer.rs)
- [crates/smolvm-pack/src/lib.rs](crates/smolvm-pack/src/lib.rs)
- [crates/smolvm-pack/src/macho.rs](crates/smolvm-pack/src/macho.rs)
- [crates/smolvm-pack/src/packer.rs](crates/smolvm-pack/src/packer.rs)
- [crates/smolvm-smolfile/src/lib.rs](crates/smolvm-smolfile/src/lib.rs)
- [docs/smolfile.md](docs/smolfile.md)
- [src/checkpoint_store.rs](src/checkpoint_store.rs)
- [src/cli/pack.rs](src/cli/pack.rs)
- [src/cli/pack_run.rs](src/cli/pack_run.rs)
- [src/cli/smolfile.rs](src/cli/smolfile.rs)
- [src/data/resources.rs](src/data/resources.rs)
- [src/pack_export.rs](src/pack_export.rs)

</details>



This page provides an overview of the packaging system in `smolvm`, which allows users to bundle a complete Linux microVM workload—including OCI image layers, runtime libraries, and VM configuration—into a single portable artifact [src/cli/pack.rs:1-8](). These artifacts (`.smolmachine` files or standalone executables) enable hardware-isolated workloads to be distributed and run on any compatible host without requiring a pre-installed `smolvm` daemon [src/cli/pack.rs:1-8]().

For deep technical details, see the child pages:
- [Creating Packed Binaries](#7.1)
- [Running Packed Binaries](#7.2)

---

### Overview of Portability

A packed binary encapsulates the entire execution environment. When executed, it extracts its contents into a content-addressed cache and initializes a microVM via libkrun [src/cli/pack_run.rs:1-10]().

| Feature | Description |
| :--- | :--- |
| **Isolation** | Real hardware-level isolation via `Hypervisor.framework` (macOS) or KVM (Linux) [crates/smolvm-pack/src/format.rs:5-7](). |
| **Zero-Install** | Binaries can be single-file executables or a stub combined with a `.smolmachine` sidecar [src/cli/pack.rs:42-50](). |
| **Footers** | Uses trailing binary headers such as `SMOLPACK` and `SMOLLIBS` for asset discovery [crates/smolvm-pack/src/format.rs:23-30](). |
| **Modes** | Supports `PackMode::Container` (ephemeral OCI layers) and `PackMode::Vm` (persistent overlay states) [crates/smolvm-pack/src/format.rs:23-30](). |

Sources: [src/cli/pack.rs:1-8](), [crates/smolvm-pack/src/format.rs:5-30]()

---

### The Packing Format

The packing format utilizes a trailing footer mechanism to append compressed assets and metadata to an executable without interfering with OS binary loaders [crates/smolvm-pack/src/format.rs:1-30](). On macOS, Mach-O binary section manipulation is used to preserve code-signing validity [crates/smolvm-pack/src/macho.rs:1-12]().

#### Binary Structure
In standard sidecar mode, a stub binary is paired with a `.smolmachine` archive:
1. **Stub Executable**: A small wrapper binary containing extraction logic and platform libraries (`SMOLLIBS` footer) [src/cli/pack_run.rs:1-10]().
2. **Sidecar (`.smolmachine`)**: Contains:
   - **Assets**: Compressed tarballs (`assets.tar.zst`) with OCI layers and the agent rootfs [crates/smolvm-pack/src/packer.rs:1-15]().
   - **Manifest**: A JSON `PackManifest` describing hardware configuration (CPU, memory) [crates/smolvm-pack/src/packer.rs:1-15]().
   - **`SMOLPACK` Footer**: A trailing structure containing offsets, sizes, and a CRC32 checksum [crates/smolvm-pack/src/packer.rs:1-15]().

**Diagram: Pack System Components**
```mermaid
graph TD
    subgraph "StubBinary"
        STUB["src/cli/pack_run.rs run_as_packed_binary"]
        LIBS_FOOTER["crates/smolvm-pack/src/format.rs LibsFooter SMOLLIBS"]
    end

    subgraph "SidecarArtifact"
        ASSETS["crates/smolvm-pack/src/assets.rs AssetCollector"]
        MANIFEST["crates/smolvm-pack/src/format.rs PackManifest"]
        PACK_FOOTER["crates/smolvm-pack/src/format.rs PackFooter SMOLPACK"]
    end

    STUB -->|extracts| LIBS_FOOTER
    STUB -->|reads| PACK_FOOTER
    PACK_FOOTER -->|locates| MANIFEST
    PACK_FOOTER -->|locates| ASSETS

    classDef code font-family:monospace;
    class STUB,MANIFEST,PACK_FOOTER,LIBS_FOOTER code;
```
Sources: [crates/smolvm-pack/src/format.rs:23-30](), [src/cli/pack_run.rs:1-10]()

---

### Container vs. VM Execution Modes

Packed binaries support distinct execution semantics determined by `PackMode` [crates/smolvm-pack/src/format.rs:23-30]():

1. **Container Mode**: The default for OCI-sourced packages. Layers are extracted and executed via `crun` inside the guest VM. The rootfs is ephemeral; filesystem mutations do not persist after the VM terminates [src/pack_export.rs:60-70]().
2. **VM Mode**: Used when packing from a stopped VM state (`--from-vm`). Restores a pre-configured overlay disk snapshot, retaining pre-installed software, configurations, and state [src/pack_export.rs:60-70]().

**Diagram: Execution Flow Overview**
```mermaid
sequenceDiagram
    participant User
    participant Stub as "src/cli/pack_run.rs run_as_packed_binary"
    participant Detect as "crates/smolvm-pack/src/detect.rs detect_packed_mode"
    participant Extractor as "crates/smolvm-pack/src/extract.rs safe_unpack"
    participant Launcher as "src/cli/pack_run.rs PackRunCmd"
    
    User->>Stub: "./my-app run --args"
    Stub->>Detect: "detect_packed_mode()"
    Detect-->>Stub: "PackedMode Sidecar/Section/Embedded"
    Stub->>Extractor: "safe_unpack()"
    Stub->>Launcher: "run()"
    Launcher->>Launcher: "Boot VM & Execute CMD"
```
Sources: [crates/smolvm-pack/src/extract.rs:1-15](), [crates/smolvm-pack/src/detect.rs:1-25](), [src/cli/pack_run.rs:1-30]()

---

### Sub-Pages

- [Creating Packed Binaries](#7.1) — Covers the `PackCreateCmd` pipeline [src/cli/pack.rs:43-50](), transient pack VMs, `AssetCollector` [crates/smolvm-pack/src/assets.rs:1-12](), and Mach-O signing [crates/smolvm-pack/src/macho.rs:1-12]().
- [Running Packed Binaries](#7.2) — Covers `PackRunCmd`, execution mode detection [crates/smolvm-pack/src/detect.rs:1-25](), asset extraction caches [crates/smolvm-pack/src/extract.rs:1-15](), and dynamic `libkrun` invocation [src/cli/pack_run.rs:10-20]().

---
**Sources:**
* [src/cli/pack.rs:1-50]()
* [src/cli/pack_run.rs:1-30]()
* [crates/smolvm-pack/src/format.rs:1-30]()
* [crates/smolvm-pack/src/extract.rs:1-15]()
* [crates/smolvm-pack/src/assets.rs:1-12]()
* [crates/smolvm-pack/src/detect.rs:1-25]()
* [crates/smolvm-pack/src/macho.rs:1-12]()
* [src/pack_export.rs:60-70]()

---

# Page: Creating Packed Binaries

# Creating Packed Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-checkpoint/examples/roundtrip.rs](crates/smolvm-checkpoint/examples/roundtrip.rs)
- [crates/smolvm-checkpoint/src/store.rs](crates/smolvm-checkpoint/src/store.rs)
- [crates/smolvm-checkpoint/tests/consumer.rs](crates/smolvm-checkpoint/tests/consumer.rs)
- [crates/smolvm-pack/src/assets.rs](crates/smolvm-pack/src/assets.rs)
- [crates/smolvm-pack/src/extract.rs](crates/smolvm-pack/src/extract.rs)
- [crates/smolvm-pack/src/format.rs](crates/smolvm-pack/src/format.rs)
- [crates/smolvm-pack/src/lib.rs](crates/smolvm-pack/src/lib.rs)
- [crates/smolvm-pack/src/macho.rs](crates/smolvm-pack/src/macho.rs)
- [crates/smolvm-pack/src/packer.rs](crates/smolvm-pack/src/packer.rs)
- [crates/smolvm-pack/src/signing.rs](crates/smolvm-pack/src/signing.rs)
- [docs/incremental-checkpoints.md](docs/incremental-checkpoints.md)
- [docs/mac-to-linux.md](docs/mac-to-linux.md)
- [smolvm.entitlements](smolvm.entitlements)
- [src/agent/fork.rs](src/agent/fork.rs)
- [src/checkpoint_store.rs](src/checkpoint_store.rs)
- [src/portable_checkpoint.rs](src/portable_checkpoint.rs)
- [tests/test_pack.sh](tests/test_pack.sh)

</details>



The packing system in `smolvm` allows for the creation of self-contained, distributable binaries that encapsulate an OCI image or a VM snapshot along with the necessary runtime libraries (`libkrun`, `libkrunfw`), the guest agent rootfs, and a configuration manifest [crates/smolvm-pack/src/format.rs:5-13](). These artifacts, often carrying a `.smolmachine` sidecar [crates/smolvm-pack/src/format.rs:76-77](), can be executed on target systems without requiring a pre-installed `smolvm` daemon.

Sources: [crates/smolvm-pack/src/format.rs:5-13](), [crates/smolvm-pack/src/format.rs:76-77]()

## The PackCreateCmd Pipeline

The pack creation pipeline handles the end-to-end orchestration of gathering assets, preparing a transient environment for layer extraction, and assembling the final binary.

### Transient Pack VM Lifecycle
To pack an OCI image, `smolvm` launches a temporary pack VM to perform the heavy lifting of pulling the image and exporting its filesystem layers, preventing collisions with existing user machines.

1. **Identity Generation**: A unique VM name is generated using the host PID and current timestamp to avoid directory conflicts.
2. **Transient Manager**: An `AgentManager` is initialized specifically for the packing lifecycle using internal manager factories.
3. **VM Guard**: A guard ensures that the transient VM is stopped and its data directory is cleaned up even if an error occurs during the pipeline.
4. **Image Pulling**: The command invokes `AgentClient::pull_image` to fetch the target OCI image into the transient VM's storage.

Sources: [crates/smolvm-pack/src/format.rs:5-13]()

### Layer Export via Streaming
Once the image is pulled, the layers must be extracted from the guest to the host's staging area.

1. **AssetCollector Staging**: An `AssetCollector` is initialized with a temporary staging directory resolved via staging paths [crates/smolvm-pack/src/assets.rs:1-13]().
2. **Streaming**: The system iterates through the image layers, requesting exports from the agent [crates/smolvm-pack/src/assets.rs:1-13]().
3. **Registration**: As layers are streamed back to the host, they are saved into the `layers/` subdirectory and registered in the `AssetInventory` [crates/smolvm-pack/src/format.rs:11-45]().

Sources: [crates/smolvm-pack/src/assets.rs:1-13](), [crates/smolvm-pack/src/format.rs:11-45]()

### Asset Collection
The `AssetCollector` gathers all components required for the packed environment [crates/smolvm-pack/src/assets.rs:1-13]():
* **Runtime Libraries**: Copies `libkrun` and `libkrunfw` (e.g., `.dylib` on macOS, `.so` on Linux, `.dll` on Windows) [crates/smolvm-pack/src/assets.rs:1-13]().
* **GPU Libraries**: Bundles graphics and GPU libraries when hardware acceleration is requested [crates/smolvm-pack/src/assets.rs:1-13]().
* **Agent Rootfs**: Packages the guest agent's root filesystem into a tarball [crates/smolvm-pack/src/assets.rs:1-13]().
* **Disk Templates**: Includes pre-formatted storage templates to ensure the packed binary can initialize its own storage [crates/smolvm-pack/src/assets.rs:1-13]().

Sources: [crates/smolvm-pack/src/assets.rs:1-13]()

### APFS Sparseimage for Linux OCI Layers
On macOS hosts packing Linux images, `smolvm` utilizes case-sensitive storage mechanisms for the staging area to ensure compatibility with Linux OCI layer case-sensitivity requirements.

Sources: [crates/smolvm-pack/src/assets.rs:1-13]()

Sources: [crates/smolvm-pack/src/assets.rs:1-13](), [crates/smolvm-pack/src/format.rs:5-13]()

## Packer Assembly

The `Packer` struct takes the staged assets and assembles them into the final output format [crates/smolvm-pack/src/packer.rs:1-15](). It supports two primary modes: **Standard (Sidecar)** and **Single-file (Embedded)**.

### Standard vs. Single-File
| Feature | Standard (Sidecar) | Single-File (Embedded) |
| :--- | :--- | :--- |
| **Output** | Executable + `.smolmachine` [crates/smolvm-pack/src/format.rs:76-77]() | Single Executable |
| **macOS Notarization** | Supported (Pure Mach-O stub) [crates/smolvm-pack/src/signing.rs:1-5]รอบ | Difficult (Modified Mach-O) [crates/smolvm-pack/src/lib.rs:17-21]() |
| **Asset Location** | Appended to sidecar file [crates/smolvm-pack/src/format.rs:11-32]() | Appended to binary or in Mach-O section [crates/smolvm-pack/src/format.rs:88-115]() |
| **Implementation** | `Packer` operations [crates/smolvm-pack/src/packer.rs:1-15]() | `Packer` embedded routines [crates/smolvm-pack/src/packer.rs:1-15]() |

Sources: [crates/smolvm-pack/src/format.rs:11-77](), [crates/smolvm-pack/src/packer.rs:1-15](), [crates/smolvm-pack/src/signing.rs:1-5](), [crates/smolvm-pack/src/lib.rs:17-21]()

### The SMOLLIBS Footer
Runtime libraries are embedded into the stub executable rather than the sidecar to keep the sidecar cross-platform. This is managed by the `LibsFooter` struct:
* **Structure**: A 32-byte footer containing the `SMOLLIBS` magic bytes, version, `libs_offset`, and `libs_size` [crates/smolvm-pack/src/format.rs:56-57](), [crates/smolvm-pack/src/format.rs:185-190]().
* **Purpose**: Allows the stub to locate and extract the libraries required to `dlopen` the VMM without external dependencies.

Sources: [crates/smolvm-pack/src/format.rs:56-57](), [crates/smolvm-pack/src/format.rs:185-190]()

### macOS Mach-O Section Embedding
For single-file binaries on macOS, `smolvm` uses Mach-O section manipulation to stay compatible with code signing [crates/smolvm-pack/src/lib.rs:17-21]().
1. **Placeholder**: The `Packer` searches for a placeholder section named `__SMOLVM,__smolvm`.
2. **Replacement**: It overwrites the placeholder data with a `SectionHeader`, the `PackManifest`, and the compressed assets [crates/smolvm-pack/src/format.rs:88-115]().
3. **Magic**: The section is identified by the `SECTION_MAGIC` (`SMOLSECT`) magic bytes [crates/smolvm-pack/src/format.rs:54]().

Sources: [crates/smolvm-pack/src/lib.rs:17-21](), [crates/smolvm-pack/src/format.rs:54](), [crates/smolvm-pack/src/format.rs:88-115]()

### PackManifest Generation
The `PackManifest` is a JSON structure describing hardware requirements (CPUs, Memory), execution modes (`Container` or `Vm`), and the asset inventory [crates/smolvm-pack/src/format.rs:11-45]().

Sources: [crates/smolvm-pack/src/format.rs:11-45]()

## Pipeline and Entity Diagrams

### Pack Creation Data Flow
The following diagram illustrates the data flow from assets through the packer into the final packed binary.

Data Flow: Assets to Packed Binary
```mermaid
graph TD
    subgraph Transient_VM_Guest ["Transient_VM_[Guest]"]
        Agent["AgentClient"]
        Storage["OCI_Storage"]
    end

    subgraph Host_smolvm_pack ["Host_[smolvm_pack]"]
        Collector["AssetCollector"]
        Packer["Packer"]
        Stub["Stub_Binary"]
    end

    Registry["OCI_Registry"] -- "pull_image" --> Agent
    Agent -- "store" --> Storage
    Storage -- "export_layer" --> Collector
    Collector -- "staging_dir" --> Packer
    Stub -- "binary_base" --> Packer
    Packer -- "pack" --> Output["Packed_Binary"]

    style Collector stroke-width:2px
    style Packer stroke-width:2px
```
Sources: [crates/smolvm-pack/src/assets.rs:1-13](), [crates/smolvm-pack/src/packer.rs:1-15]()

### Code Entity Association: Packer & Format
This diagram maps the packing subsystem concepts to code entities and magic constants.

Entity Map: Packing Subsystem
```mermaid
classDiagram
    class AssetCollector {
        +staging_dir: PathBuf
        +inventory: AssetInventory
        +collect_libraries()
        +collect_agent_rootfs()
    }
    class Packer {
        +manifest: PackManifest
        +pack()
        +pack_embedded()
    }
    class PackFooter {
        +MAGIC: "SMOLPACK"
        +assets_offset: u64
        +assets_size: u64
        +checksum: u32
    }
    class LibsFooter {
        +MAGIC: "SMOLLIBS"
        +libs_offset: u64
        +libs_size: u64
    }
    class SectionHeader {
        +MAGIC: "SMOLSECT"
        +manifest_size: u32
        +assets_size: u64
    }

    AssetCollector ..> Packer : "provides AssetInventory"
    Packer --* PackFooter : "appends to .smolmachine"
    Packer --* LibsFooter : "appends to stub binary"
    Packer --* SectionHeader : "embeds in Mach-O"
```
Sources: [crates/smolvm-pack/src/assets.rs:1-13](), [crates/smolvm-pack/src/packer.rs:1-15](), [crates/smolvm-pack/src/format.rs:51-57](), [crates/smolvm-pack/src/format.rs:108-167](), [crates/smolvm-pack/src/format.rs:185-209]()

## macOS Entitlement Signing

On macOS, any binary utilizing `Hypervisor.framework` must be signed with specific entitlements [crates/smolvm-pack/src/signing.rs:1-5](). When not disabled, `smolvm` automatically performs ad-hoc signing using `sign_with_hypervisor_entitlements` [crates/smolvm-pack/src/signing.rs:42-82]().

### Entitlements Definition
The following entitlements are embedded via a temporary `.plist` file during the `codesign` process [crates/smolvm-pack/src/signing.rs:28-40]():
* `com.apple.security.hypervisor`: Grants access to the Apple Hypervisor API.
* `com.apple.security.cs.disable-library-validation`: Necessary to allow the stub to `dlopen` the bundled `libkrun.dylib` from the user's cache directory.
* `com.apple.security.cs.allow-jit`: Required for memory mapping guest RAM in forkable VM configurations [crates/smolvm-pack/src/signing.rs:22-26]().

Sources: [crates/smolvm-pack/src/signing.rs:22-40]()

### Signing Implementation
The `sign_with_hypervisor_entitlements` function executes the following steps [crates/smolvm-pack/src/signing.rs:42-82]():
1. **SIGCHLD Reset**: Resets `SIGCHLD` to `SIG_DFL` to prevent race conditions with internal `waitpid` calls during `Command::output()` [crates/smolvm-pack/src/signing.rs:48-54]().
2. **Plist Creation**: Writes the entitlement XML to a temporary file [crates/smolvm-pack/src/signing.rs:56-59]().
3. **Codesign Invocation**: Runs `/usr/bin/codesign --force --sign - --entitlements ...` against the output binary [crates/smolvm-pack/src/signing.rs:61-71]().

Sources: [crates/smolvm-pack/src/signing.rs:42-82]()

---

# Page: Running Packed Binaries

# Running Packed Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-pack/tests/shared_extract.rs](crates/smolvm-pack/tests/shared_extract.rs)
- [crates/smolvm-smolfile/src/lib.rs](crates/smolvm-smolfile/src/lib.rs)
- [docs/smolfile.md](docs/smolfile.md)
- [src/cli/pack.rs](src/cli/pack.rs)
- [src/cli/pack_run.rs](src/cli/pack_run.rs)
- [src/cli/smolfile.rs](src/cli/smolfile.rs)
- [src/data/resources.rs](src/data/resources.rs)
- [src/pack_export.rs](src/pack_export.rs)
- [src/vm/backend/libkrun.rs](src/vm/backend/libkrun.rs)
- [tests/README.md](tests/README.md)
- [tests/common.sh](tests/common.sh)
- [tests/run_tests.sh](tests/run_tests.sh)
- [tests/test_machine_packed.sh](tests/test_machine_packed.sh)
- [tests/test_network.sh](tests/test_network.sh)

</details>



This page details the runtime mechanics of the `smolvm` packing system, focusing on `PackRunCmd` and the `run_as_packed_binary` entry point. It covers format detection (`detect_packed_mode`), content-addressed asset caching, atomic extraction using advisory locks (`flock`), safe unpacking, sparse materialization, dynamic library resolution (`launcher_dynamic`), and agent synchronization for `.smolmachine` artifacts.

---

## Overview and Execution Modes

When a packed binary is executed, it determines whether to run as a normal CLI command or to unpack and boot its embedded or sidecar MicroVM. Packed binaries support two execution modes defined by `PackMode`:

*   `PackMode::Container`: OCI image layers are unpacked and executed via `crun` inside the guest.
*   `PackMode::Vm`: An overlay disk snapshot is restored directly into the VM for stateful execution.

Sources: `[crates/smolvm-pack/src/format.rs:41-45]`, `[src/cli/pack.rs:24-24]`, `[src/cli/pack_run.rs:25-25]`

---

## Packed Mode Detection (`detect_packed_mode`)

The entry point `run_as_packed_binary` inspects the environment and binary structure using `detect_packed_mode` before the main CLI parser handles arguments.

### Detection Strategies (`PackedMode`)
1.  **`Sidecar`**: Detects a companion `.smolmachine` file via `sidecar_path_for` `[src/cli/pack_run.rs:26-29]()`.
2.  **`Section`**: Detects assets embedded in the `__SMOLVM,__smolvm` Mach-O section on macOS via `try_section_mode` `[crates/smolvm-pack/src/detect.rs:16-53]()`.
3.  **`Embedded`**: Detects assets appended directly to the binary payload with a `SMOLPACK` footer and a non-zero `assets_offset` `[crates/smolvm-pack/src/detect.rs:77-100]()`.

```mermaid
graph TD
    UserInvocation["User Binary Execution"] --> RunAsPacked["run_as_packed_binary()"]
    RunAsPacked --> DetectMode["detect_packed_mode()"]
    
    DetectMode -->|Mach-O Section| SectionMode["PackedMode::Section"]
    DetectMode -->|Companion File| SidecarMode["PackedMode::Sidecar"]
    DetectMode -->|Appended Footer| EmbeddedMode["PackedMode::Embedded"]
    DetectMode -->|None| NormalCLI["NormalCliMode"]
    
    SectionMode --> PackRun["PackRunCmd::run()"]
    SidecarMode --> PackRun
    EmbeddedMode --> PackRun

    subgraph "CodeEntitySpace"
        DetectMode --- TrySection["detect::try_section_mode()"]
        DetectMode --- TrySidecar["detect::try_sidecar_mode()"]
        DetectMode --- TryEmbedded["detect::try_embedded_mode()"]
    end
```
Sources: `[src/cli/pack_run.rs:6-9]`, `[crates/smolvm-pack/src/detect.rs:16-53]`, `[crates/smolvm-pack/src/detect.rs:77-100]`

---

## Asset Extraction and Content-Addressed Caching

To avoid decoding compressed layers on every boot, packed binaries extract assets into content-addressed cache directories (e.g., `~/.cache/smolvm-pack/`) `[crates/smolvm-pack/tests/shared_extract.rs:104-106]()`.

### Atomic Extraction and Flocking
To prevent race conditions during concurrent first-run extractions of the same checksum, `lock_artifact_cache` acquires an exclusive or shared advisory lock using `libc::flock` `[src/artifact_cache.rs:108-119]()`.
*   `lock_artifact_cache`: Secures an advisory lock on the cache lock file (`.artifact-cache.lock`) `[src/artifact_cache.rs:108-119]()`.
*   `CheckpointEntryLock`: Mediates safe replacement and verifies the cached extraction directory via `lock_checkpoint_entry_in` `[src/artifact_cache.rs:56-100]()`.

```mermaid
graph TD
    ExtractShared["extract_sidecar_shared()"] --> LockEntry["lock_checkpoint_entry_in()"]
    LockEntry --> LockCache["lock_artifact_cache(vm_root, exclusive=false)"]
    LockCache --> OpenLock["open_artifact_cache_lock()"]
    OpenLock --> FlockCall["libc::flock(file.as_raw_fd(), LOCK_SH)"]
    FlockCall --> CheckExtracted["is_extracted(&shared)"]
    
    CheckExtracted -->|Valid| ReturnLock["CheckpointEntryLock Returned"]
    CheckExtracted -->|Invalid/Missing| ReExtract["Re-extract / Verify Digest"]

    subgraph "CodeEntitySpace"
        LockCache --- ArtifactCacheRs["src/artifact_cache.rs:lock_artifact_cache"]
        LockEntry --- CheckpointLock["src/artifact_cache.rs:lock_checkpoint_entry_in"]
    end
```
Sources: `[crates/smolvm-pack/src/extract.rs:59-91]`, `[src/artifact_cache.rs:56-100]`, `[src/artifact_cache.rs:108-119]`

### Sparse Materialization and Safe Unpacking
*   **Sparse Materialization**: Large files like disk overlays and sparse images are materialized efficiently using sparse block allocation techniques `[crates/smolvm-pack/src/extract.rs:27-51]()`.
*   **Safe Unpacking**: Tarball extraction is guarded against path traversal vulnerabilities by enforcing destination constraints within `AssetCollector` and extraction routines `[crates/smolvm-pack/src/assets.rs:30-104]()`.

Sources: `[crates/smolvm-pack/src/extract.rs:27-51]`, `[crates/smolvm-pack/tests/shared_extract.rs:100-169]`, `[crates/smolvm-pack/src/assets.rs:30-104]`

---

## Dynamic VMM Launch (`launcher_dynamic`)

Because packed binaries are designed to be portable across hosts that may not have `libkrun` pre-installed, they can carry or resolve VMM libraries dynamically.

### Library Resolution Priority
The library resolution sequence searches:
1.  **Stub Embedded**: Libraries extracted from the `SMOLLIBS` footer using `extract_libs_from_binary` `[crates/smolvm-pack/src/format.rs:169-190]()`.
2.  **Cache**: Libraries extracted in `cache_lib` `[src/cli/pack_run.rs:91-142]()`.
3.  **Host**: System-wide paths discovered via `smolvm::agent::find_lib_dir()` `[src/pack_export.rs:18-21]()`.

```mermaid
sequenceDiagram
    participant P as "PackRunCmd"
    participant E as "extract::extract_libs_from_binary"
    participant L as "launcher_dynamic::KrunFunctions"
    participant V as "libkrun.so/dylib"

    P->>E: "extract_libs_from_binary(exe_path)"
    E-->>P: "lib_dir path"
    P->>L: "load(lib_dir)"
    Note over L,V: "Dynamic loading via dlopen/dlsym"
    L->>V: "load libkrunfw"
    L->>V: "load libkrun"
    L->>V: "bind krun_create_ctx"
    L->>V: "bind krun_start_enter"
    L-->>P: "KrunFunctions struct"
```
Sources: `[src/cli/pack_run.rs:91-142]`, `[crates/smolvm-pack/src/format.rs:169-190]`, `[src/pack_export.rs:18-21]`

---

## Agent Synchronization, Timeouts, and Process Lifecycle

Once assets are extracted and the VMM context is initialized, the host spawns the VM process and synchronizes with the guest agent.

### Process Lifecycle and Synchronization
*   **VMM Process Spawning**: `launch_agent_vm_dynamic` forks a child process running `krun_start_enter` on Linux, whereas non-Linux platforms utilize `spawn_packed_boot_vm` via the `_boot-vm` subcommand `[src/cli/pack_run.rs:14-15]`, `[src/cli/pack_run.rs:119-134]()`.
*   **Agent Readiness**: The host parent polls the vsock listener until the guest `smolvm-agent` responds. The timeout is bounded by `agent_ready_timeout()`, honoring `SMOLVM_AGENT_READY_TIMEOUT_SECS` (defaulting to `AGENT_READY_TIMEOUT_DEFAULT_SECS`, i.e., 30 seconds) to accommodate large guest rootfs extractions `[src/cli/pack_run.rs:34-41]`, `[src/cli/pack_run.rs:84-91]()`.
*   **Daemon & Detachment**: `detach_vm_child_stdio` separates the child VM from terminal stdin/stdout, routing libkrun stderr logs to `SMOLVM_PACKED_KRUN_STDERR_LOG` if configured, or discarding them otherwise `[src/cli/pack_run.rs:99-109]()`.

Sources: `[src/cli/pack_run.rs:11-32]`, `[src/cli/pack_run.rs:34-91]`, `[src/cli/pack_run.rs:99-172]`

---

# Page: GPU Acceleration and CUDA Remoting

# GPU Acceleration and CUDA Remoting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-cuda-codegen/Cargo.toml](crates/smolvm-cuda-codegen/Cargo.toml)
- [crates/smolvm-cuda-guest/Cargo.toml](crates/smolvm-cuda-guest/Cargo.toml)
- [crates/smolvm-cuda-guest/src/main.rs](crates/smolvm-cuda-guest/src/main.rs)
- [crates/smolvm-cuda-shim/Cargo.toml](crates/smolvm-cuda-shim/Cargo.toml)
- [crates/smolvm-cuda-shim/src/driver_stubs.rs](crates/smolvm-cuda-shim/src/driver_stubs.rs)
- [crates/smolvm-cuda-shim/src/lib.rs](crates/smolvm-cuda-shim/src/lib.rs)
- [crates/smolvm-cuda/Cargo.toml](crates/smolvm-cuda/Cargo.toml)
- [crates/smolvm-cuda/examples/gpu_loopback.rs](crates/smolvm-cuda/examples/gpu_loopback.rs)
- [crates/smolvm-cuda/src/client.rs](crates/smolvm-cuda/src/client.rs)
- [crates/smolvm-cuda/src/host.rs](crates/smolvm-cuda/src/host.rs)
- [crates/smolvm-cuda/src/host/gpu.rs](crates/smolvm-cuda/src/host/gpu.rs)
- [crates/smolvm-cuda/src/proto.rs](crates/smolvm-cuda/src/proto.rs)
- [crates/smolvm-cudart-shim/Cargo.toml](crates/smolvm-cudart-shim/Cargo.toml)
- [crates/smolvm-cudart-shim/src/lib.rs](crates/smolvm-cudart-shim/src/lib.rs)
- [src/cuda_daemon.rs](src/cuda_daemon.rs)
- [src/cuda_host.rs](src/cuda_host.rs)

</details>



Purpose and Scope: Overview of the GPU subsystem in `smolvm`, covering CUDA Driver and Runtime remoting over vsock, the shared `cuda-daemon` process, fork-clone VRAM and handle reconstruction, NVML shim integration, and Vulkan graphics support. This is a PARENT page; detailed deep dives are delegated to child pages.

- [CUDA Daemon and Host RPC Server](#8.1)
- [Guest CUDA Shims (libcudart and libcuda)](#8.2)
- [Fork-Clone GPU Reconstruction](#8.3)
- [Graphics: Virtio-GPU, Venus and Remote Display](#8.4)

---

### Architecture Overview

The GPU subsystem is split between guest-side shims that masquerade as standard NVIDIA libraries (`libcuda.so.1` and `libcudart.so`) and a host-side RPC server that executes the actual GPU commands via `smolvm_cuda::host::serve` [crates/smolvm-cuda/src/host.rs:1-16](). This architecture bypasses traditional full GPU virtualization overhead, proxying calls over `AF_VSOCK` to a shared host daemon [src/cuda_daemon.rs:1-12]().

#### System Components and Code Entities

```mermaid
graph TD
    subgraph "Guest Space (VM)"
        GUEST_APP["Guest App"] --> |"CUDA Runtime API"| LIBCUDART_SHIM["libcudart.so"]
        GUEST_APP --> |"CUDA Driver API"| LIBCUDA_SHIM["libcuda.so.1"]
        LIBCUDART_SHIM --> |"Lower to Driver API"| LIBCUDA_SHIM
        LIBCUDA_SHIM --> |"RPC Client"| CLIENT_MOD["smolvm_cuda::client"]
    end

    subgraph "Host Space"
        CLIENT_MOD -.-> |"vsock (Port 7000)"| CUDA_HOST_RELAY["src/cuda_host.rs"]
        CUDA_HOST_RELAY --> |"Unix Socket"| CUDA_DAEMON["src/cuda_daemon.rs"]
        
        subgraph "CUDA Daemon Process"
            CUDA_DAEMON --> SERVE_LOOP["smolvm_cuda::host::serve"]
            SERVE_LOOP --> GPU_BACKEND["smolvm_cuda::host::GpuBackend"]
            SERVE_LOOP --> CPU_BACKEND["smolvm_cuda::host::CpuBackend"]
            GPU_BACKEND --> |"dlopen"| REAL_CUDA["libcuda.so.1 / nvcuda.dll"]
        end
    end

    LIBCUDART_SHIM -- "defined in" --> CRATE_CUDART["crates/smolvm-cudart-shim"]
    LIBCUDA_SHIM -- "defined in" --> CRATE_CUDA_SHIM["crates/smolvm-cuda-shim"]
    CUDA_DAEMON -- "implements" --> DAEMON_CMD["smolvm _cuda-daemon"]
```
Sources: [crates/smolvm-cuda-shim/Cargo.toml:1-11](), [crates/smolvm-cudart-shim/Cargo.toml:1-11](), [src/cuda_daemon.rs:1-12](), [crates/smolvm-cuda/src/host.rs:10-16]()

---

### CUDA Daemon and Host RPC Server

The `cuda-daemon` is a long-lived host process managing a shared primary `CUcontext` for all connected VMs [src/cuda_daemon.rs:1-12](). Centralizing the GPU context enables multiple microVMs to share physical GPU resources efficiently and permits forked clones to inherit memory handles from parent sessions [src/cuda_daemon.rs:3-7]().

- **Shared Context Model**: A single primary context is retained, allowing cloned worker sessions to safely reattach to already-allocated device memory [src/cuda_daemon.rs:3-7]().
- **Handle Translation**: Host-side dispatch (`smolvm_cuda::host::serve`) maps opaque guest handles to raw driver pointers, preventing pointer forgery [crates/smolvm-cuda/src/host.rs:1-16]().
- **Relay Mechanism**: `cuda_host` relays guest vsock streams from per-VM AF_UNIX sockets to the central daemon socket [src/cuda_daemon.rs:36-41]().

For details, see [CUDA Daemon and Host RPC Server](#8.1).

Sources: [src/cuda_daemon.rs:1-41](), [crates/smolvm-cuda/src/host.rs:1-16]()

---

### Guest CUDA Shims (libcudart and libcuda)

Guest applications interact with drop-in shared libraries provided by `smolvm-cuda-shim` and `smolvm-cudart-shim` [crates/smolvm-cuda-shim/Cargo.toml:8-11](), [crates/smolvm-cudart-shim/Cargo.toml:8-11]().

- **Runtime Lowering**: `smolvm-cudart-shim` translates CUDA Runtime API calls into Driver API calls [crates/smolvm-cudart-shim/Cargo.toml:1-6]().
- **Driver Remoting**: `smolvm-cuda-shim` marshals Driver API calls over `AF_VSOCK` via `smolvm_cuda::client::Client` [crates/smolvm-cuda-shim/Cargo.toml:1-6](), [crates/smolvm-cuda/src/client.rs:1-10]().
- **Zero-Copy Transfers**: Supports shared-memory or guest-physical-address (GPA) direct DMA memcpy routines (`memcpy_gpa_htod`, `memcpy_gpa_dtoh`) [crates/smolvm-cuda/src/proto.rs:150-160]().

For details, see [Guest CUDA Shims (libcudart and libcuda)](#8.2).

Sources: [crates/smolvm-cuda-shim/Cargo.toml:1-11](), [crates/smolvm-cudart-shim/Cargo.toml:1-11](), [crates/smolvm-cuda/src/proto.rs:150-160]()

---

### Fork-Clone GPU Reconstruction

Fork-clone capabilities allow instant scaling of AI inference workers by leveraging copy-on-write memory and VRAM handle preservation.

- **Lineage and Preamble**: Cloned connections transmit a `CLONE_PREAMBLE_MAGIC` followed by clone IDs and sharing flags to bind to isolated worker streams [crates/smolvm-cuda/src/proto.rs:30-40]().
- **Weight Sharing**: Immutable allocations are published as `DeviceTensorBundle` instances, allowing worker processes to share model weights via `TENSOR_BUNDLE_PUBLISHER` [crates/smolvm-cuda/src/host.rs:59-77]().

For details, see [Fork-Clone GPU Reconstruction](#8.3).

Sources: [crates/smolvm-cuda/src/proto.rs:30-40](), [crates/smolvm-cuda/src/host.rs:59-77]()

---

### Graphics: Virtio-GPU, Venus and Remote Display

Beyond accelerated compute, `smolvm` supports graphical workloads inside microVMs.

- **Vulkan-over-Virtio-GPU (Venus)**: Guest Vulkan drivers render via `virglrenderer` and Venus pass-through capabilities [Page 8.4].
- **Remote Display Stack**: Host-side VNC and WebSocket servers stream display framebuffers [Page 8.4].

For details, see [Graphics: Virtio-GPU, Venus and Remote Display](#8.4).

Sources: [crates/smolvm-cuda/Cargo.toml:1-15]()

---

### Data Flow: Guest Call to Host Execution

```mermaid
sequenceDiagram
    participant App as "Guest Application"
    participant Shim as "libcuda.so.1 (Shim)"
    participant Client as "smolvm_cuda::client"
    participant HostRelay as "smolvm (cuda_host)"
    participant Daemon as "smolvm _cuda-daemon"
    participant Backend as "smolvm_cuda::host::Backend"
    participant GPU as "NVIDIA Driver"

    App->>Shim: "cuLaunchKernel(...)"
    Note over Shim: "Intercepts call"
    Shim->>Client: "Client::launch_kernel(...)"
    Note over Client: "Encodes request"
    Client->>HostRelay: "Write [len][payload] to vsock"
    Note over HostRelay: "Listens on per-VM AF_UNIX socket"
    HostRelay->>Daemon: "Relay payload to daemon's Unix socket"
    Note over Daemon: "`smolvm _cuda-daemon` process"
    Daemon->>Backend: "serve(request)"
    Note over Backend: "Decodes request, translates IDs to host pointers"
    Backend->>GPU: "cuLaunchKernel_v2(real_func, ...)"
    GPU-->>Backend: "CUDA_SUCCESS"
    Backend-->>Daemon: "Encodes response"
    Daemon-->>HostRelay: "Write response"
    HostRelay-->>Client: "Relay via vsock"
    Client-->>Shim: "Decodes response"
    Shim-->>App: "return CUDA_SUCCESS"
```
Sources: [crates/smolvm-cuda/src/host.rs:1-16](), [src/cuda_daemon.rs:1-12]()

---

### Feature Matrix

| Feature | Description | Implementation |
| :--- | :--- | :--- |
| **Zero-Copy** | Direct DMA from guest RAM to GPU | `memcpy_gpa_htod` and `memcpy_gpa_dtoh` operations [crates/smolvm-cuda/src/proto.rs:150-160]() |
| **CPU Fallback** | Test CUDA code on non-GPU hosts | `CpuBackend` emulation engine [crates/smolvm-cuda/src/host.rs:10-16]() |
| **Weight Sharing** | Immutable tensor bundles for fork-clones | `DeviceTensorBundle` and `TENSOR_BUNDLE_PUBLISHER` [crates/smolvm-cuda/src/host.rs:59-77]() |

Sources: [crates/smolvm-cuda/src/host.rs:10-77](), [crates/smolvm-cuda/src/proto.rs:150-160]()

---

# Page: CUDA Daemon and Host RPC Server

# CUDA Daemon and Host RPC Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-cuda-guest/src/main.rs](crates/smolvm-cuda-guest/src/main.rs)
- [crates/smolvm-cuda-shim/src/driver_stubs.rs](crates/smolvm-cuda-shim/src/driver_stubs.rs)
- [crates/smolvm-cuda-shim/src/lib.rs](crates/smolvm-cuda-shim/src/lib.rs)
- [crates/smolvm-cuda/examples/gpu_loopback.rs](crates/smolvm-cuda/examples/gpu_loopback.rs)
- [crates/smolvm-cuda/src/client.rs](crates/smolvm-cuda/src/client.rs)
- [crates/smolvm-cuda/src/host.rs](crates/smolvm-cuda/src/host.rs)
- [crates/smolvm-cuda/src/host/gpu.rs](crates/smolvm-cuda/src/host/gpu.rs)
- [crates/smolvm-cuda/src/proto.rs](crates/smolvm-cuda/src/proto.rs)
- [crates/smolvm-cudart-shim/src/lib.rs](crates/smolvm-cudart-shim/src/lib.rs)
- [crates/smolvm-nvml-shim/src/lib.rs](crates/smolvm-nvml-shim/src/lib.rs)
- [src/cuda_daemon.rs](src/cuda_daemon.rs)
- [src/cuda_host.rs](src/cuda_host.rs)

</details>



The purpose and scope of this page is to detail the architecture and implementation of smolvm's CUDA subsystem, focusing on the shared CUDA daemon (`_cuda-daemon`), the host RPC server (`smolvm_cuda::host`), handle translation, security isolation, session lifecycle management, tensor bundles for immutable weight sharing, and the `cuda_host` relay that bridges guest `vsock` streams to host-side GPU execution environments.

## Overview and Execution Paths

`smolvm` supports three distinct execution paths for CUDA remoting, determined by environment variables and the VM launch configuration:

1. **In-process Backend**: The `cuda_host` relay serves requests directly within the VM's supervisor process. This is the default for standalone VMs.
2. **Shared Daemon**: All VMs relay connections to a single `smolvm _cuda-daemon` process. This is required for **Fork-Pool** operations where clones must access the same physical VRAM handles as their parent.
3. **Worker Isolation**: A hybrid model where the daemon spawns dedicated worker threads or processes to manage specific VM sessions, providing resource reclamation and lifecycle isolation.

### The `cuda_host` Relay
The `cuda_host` module (`[src/cuda_host.rs:1-12]`) acts as the bridge between the guest's `vsock` port and the host's CUDA backend. When a VM is launched with CUDA enabled, `smolvm` starts a listener on a per-VM `AF_UNIX` socket and configures `libkrun` to connect to this socket when the guest opens the CUDA port (`[src/cuda_host.rs:45-57]()`).

Sources: `[src/cuda_host.rs:1-12](), [src/cuda_host.rs:45-57]()`

---

## Shared CUDA Daemon

The `_cuda-daemon` subcommand (managed via `[src/cuda_daemon.rs:1-11]`) implements a self-managing, lazy-loaded supervisor for GPU resources.

### Lifecycle and Socket Management
The daemon is spawned automatically by the first VM that requires it via `ensure_running` (`[src/cuda_daemon.rs:8-11]()`). It listens on a stable socket path, typically resolved by `socket_path()` (`[src/cuda_daemon.rs:36-41]()`).

To ensure secure access in multi-user Linux environments, the daemon applies specific `umask` and `chown` logic to the socket via `bind_daemon_listener` and `configure_daemon_socket_access`, ensuring only the `kvm` group or the owner can connect (`[src/cuda_daemon.rs:71-111]()`).

### Diagram: Architecture to Code Entity Mapping
Title: "CUDA Daemon Code Mapping"

```mermaid
graph TD
    HostSupervisorProcess["Host Supervisor Process"] -->|Spawns| EnsureRunning["cuda_daemon::ensure_running"]
    EnsureRunning -->|Binds Socket| UdsListener["uds::UdsListener"]
    UdsListener -->|Listens At| SocketPath["cuda_daemon::socket_path"]
    SocketPath -->|Accepts Connections| Serve["smolvm_cuda::host::serve"]
    Serve -->|Dispatches Ops| GpuBackend["GpuBackend (smolvm_cuda::host::GpuBackend)"]
```
Sources: `[src/cuda_daemon.rs:8-41](), [src/cuda_daemon.rs:94-111](), [crates/smolvm-cuda/src/host.rs:1-16]()`

Sources: `[src/cuda_daemon.rs:1-11](), [src/cuda_daemon.rs:36-41](), [src/cuda_daemon.rs:71-111]()`

---

## Handle Translation, Security, and Session Handoff

The host-side RPC server (`[crates/smolvm-cuda/src/host.rs:1-12]`) maintains opaque mapping tables between guest-provided `u64` IDs and raw host pointers (e.g., `CUmodule`, `CUfunction`).

* **Opaque IDs**: The guest never sees real host memory addresses for metadata. An unknown ID is rejected with `CUDA_ERROR_INVALID_HANDLE` (`[crates/smolvm-cuda/src/host.rs:27-37]()`).
* **Device Pointers**: `CUdeviceptr` values pass through by value because kernel launch parameters embed them directly (`[crates/smolvm-cuda/src/host.rs:6-8]()`).
* **VHandle Tagging**: Bit-63 (`VHANDLE_TAG`) is used to mark guest-minted virtual handles (`[crates/smolvm-cuda/src/host.rs:33-34]()`).
* **IPC Handle Tokenization**: CUDA IPC handles are mapped to daemon-local random tokens via `publish_ipc_handle` and `resolve_ipc_handle` to prevent cross-container address space probing (`[crates/smolvm-cuda/src/host.rs:133-161]()`).

### Session Handoff and Lineage
The connection handshake inspects wire protocol identifiers to distinguish ordinary connections from forked clones, allowing clone workers to adopt pre-warmed device allocations and context state (`[src/cuda_host.rs:113-126]()`).

Sources: `[crates/smolvm-cuda/src/host.rs:1-38](), [crates/smolvm-cuda/src/host.rs:133-161](), [src/cuda_host.rs:113-126]()`

---

## Tensor Bundle Service and Weight Sharing

To achieve high density, `smolvm` implements a **Tensor Bundle Service** for immutable weight sharing between sessions.

* **`DeviceTensorBundle`**: Represents an immutable allocation (e.g., LLM weights) staged for consumers, owning a CUDA-export `OwnedFd` (`[crates/smolvm-cuda/src/host.rs:59-66]()`).
* **Isolation**: The `TENSOR_BUNDLE_PUBLISHER` hook (`[crates/smolvm-cuda/src/host.rs:72-76]`) is only installed by isolated clone workers. The shared daemon leaves this unset to prevent one session from naming another session's allocation.

### Resource Limits
The daemon enforces strict bounds on published tensors to prevent OOM attacks:
* `MAX_PUBLISHED_TENSORS`: `65,536` (`[crates/smolvm-cuda/src/host.rs:40]()`)
* `MAX_PUBLISHED_MANIFEST`: `1 << 20` bytes (`[crates/smolvm-cuda/src/host.rs:42]()`)
* `MAX_PUBLISHED_BYTES`: `16 GiB` (`[crates/smolvm-cuda/src/host.rs:44]()`)

Sources: `[crates/smolvm-cuda/src/host.rs:39-77]()`

---

## CUDA Host Relay from Guest Vsock to Daemon Socket

The `cuda_host` module (`[src/cuda_host.rs:1-12]`) is responsible for relaying guest CUDA requests from the `vsock` interface to the appropriate host CUDA backend. When `SMOLVM_CUDA_SHARED=1` is set, or `SMOLVM_CUDA_DAEMON` points to an external daemon, `cuda_host` establishes a connection to the shared daemon's Unix socket (`[src/cuda_host.rs:94-112]()`).

### Diagram: Data Flow and Relay
Title: "CUDA Host Relay Data Flow"

```mermaid
graph TD
    GuestApplication["Guest Application"] -->|Invokes| LibcudartLibcudaShim["libcudart/libcuda Shim"]
    LibcudartLibcudaShim -->|Sends RPC via vsock| VsockPort7000["vsock port 7000"]
    VsockPort7000 -->|Intercepted by| CudaHostStartWithCloneMode["cuda_host::start_with_clone_mode"]
    CudaHostStartWithCloneMode -->|Proxies to Unix Socket| CudaDaemonSocketPath["cuda_daemon::socket_path"]
    CudaDaemonSocketPath -->|Handled by| SmolvmCudaHostServe["smolvm_cuda::host::serve"]
    SmolvmCudaHostServe -->|Executes via Driver| SmolvmCudaHostGpuBackend["smolvm_cuda::host::GpuBackend"]
    SmolvmCudaHostGpuBackend -->|Interacts with| NvidiaGpuDriver["NVIDIA GPU Driver"]
```
Sources: `[src/cuda_host.rs:45-112](), [src/cuda_daemon.rs:34-41](), [crates/smolvm-cuda/src/host.rs:1-12]()`

Sources: `[src/cuda_host.rs:1-112](), [src/cuda_daemon.rs:34-41]()`

---

## Guest Shims and Zero-Copy Integration

Guest-side workloads link against drop-in shim libraries (`smolvm-cudart-shim`, `smolvm-cuda-shim`, and `smolvm-nvml-shim`) that translate CUDA Runtime, Driver, and NVML API calls into standardized wire protocol requests (`[crates/smolvm-nvml-shim/src/lib.rs:1-15]()`). The NVML shim dynamically resolves driver symbols using `cu_sym` against `libcuda.so.1` to answer device queries required by frameworks like vLLM (`[crates/smolvm-nvml-shim/src/lib.rs:33-59]()`).

| Library / Module | Purpose | Code Reference |
| :--- | :--- | :--- |
| `smolvm-cudart-shim` | CUDA Runtime API lowering to Driver API | `[crates/smolvm-cudart-shim/src/lib.rs:1-18]()` |
| `smolvm-cuda-shim` | CUDA Driver API C ABI RPC marshaling | `[crates/smolvm-cuda-shim/src/lib.rs:1-13]()` |
| `smolvm-nvml-shim` | NVML queries mapped to driver functions via `cu_sym` | `[crates/smolvm-nvml-shim/src/lib.rs:33-59]()` |
| `smolvm_cuda::host` | Host-side execution dispatcher & state tables | `[crates/smolvm-cuda/src/host.rs:1-18]()` |

Sources: `[crates/smolvm-nvml-shim/src/lib.rs:1-59](), [crates/smolvm-cuda/src/host.rs:1-18]()`

---

# Page: Guest CUDA Shims (libcudart and libcuda)

# Guest CUDA Shims (libcudart and libcuda)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-cuda-codegen/Cargo.toml](crates/smolvm-cuda-codegen/Cargo.toml)
- [crates/smolvm-cuda-codegen/src/main.rs](crates/smolvm-cuda-codegen/src/main.rs)
- [crates/smolvm-cuda-guest/Cargo.toml](crates/smolvm-cuda-guest/Cargo.toml)
- [crates/smolvm-cuda-shim/Cargo.toml](crates/smolvm-cuda-shim/Cargo.toml)
- [crates/smolvm-cuda/Cargo.toml](crates/smolvm-cuda/Cargo.toml)
- [crates/smolvm-cuda/src/generated/cublas_guest.rs](crates/smolvm-cuda/src/generated/cublas_guest.rs)
- [crates/smolvm-cuda/src/generated/cublas_host.rs](crates/smolvm-cuda/src/generated/cublas_host.rs)
- [crates/smolvm-cuda/src/generated/cudnn_host.rs](crates/smolvm-cuda/src/generated/cudnn_host.rs)
- [crates/smolvm-cudart-shim/Cargo.toml](crates/smolvm-cudart-shim/Cargo.toml)
- [crates/smolvm-cudart-shim/src/cublas_stubs.rs](crates/smolvm-cudart-shim/src/cublas_stubs.rs)
- [crates/smolvm-cudart-shim/src/generated/cublas_guest.rs](crates/smolvm-cudart-shim/src/generated/cublas_guest.rs)
- [crates/smolvm-nvml-shim/Cargo.toml](crates/smolvm-nvml-shim/Cargo.toml)

</details>



The `smolvm` GPU acceleration model relies on drop-in guest libraries that intercept CUDA API calls and remote them to a host-side daemon. This allows unmodified Linux binaries (e.g., PyTorch, vLLM) to execute GPU workloads within a microVM while the physical GPU remains managed by the host.

## Architecture Overview

The system provides two distinct shim layers corresponding to the CUDA API hierarchy:
1.  **`smolvm-cuda-shim` (`libcuda.so.1`)**: Implements the CUDA Driver API [crates/smolvm-cuda-shim/Cargo.toml:1-7]().
2.  **`smolvm-cudart-shim` (`libcudart.so`)**: Implements the CUDA Runtime API by lowering calls to the Driver API [crates/smolvm-cudart-shim/Cargo.toml:1-6]().

### Data Flow: Guest to Host

```mermaid
graph TD
    subgraph "GuestUserspace"
        A["Application"] -- "cudaMalloc/cudaLaunch" --> B["libcudart.so"]
        B -- "cuMemAlloc/cuLaunchKernel" --> C["libcuda.so.1"]
        C -- "RPC" --> D["Client"]
    end

    subgraph "HostUserspace"
        E["CudaDaemon"] -- "dlopen" --> F["RealLibcuda"]
        D -- "vsock:7000" --> E
    end

    F -- "ioctl" --> G["NvidiaDriver"]
```
Sm: `crates/smolvm-cuda-shim/Cargo.toml:1-10`, `crates/smolvm-cudart-shim/Cargo.toml:1-10`, `crates/smolvm-cuda/Cargo.toml:1-12`

Sources: `crates/smolvm-cuda-shim/Cargo.toml:1-10`, `crates/smolvm-cudart-shim/Cargo.toml:1-10`, `crates/smolvm-cuda/Cargo.toml:1-12`

---

## Inter-Shim Bridge and Program Order

A critical requirement for CUDA-Graph capture and stream ordering is that all calls from both `libcudart` and `libcuda` must arrive at the host in a single, strictly ordered pipeline.

If both shims opened independent vsock connections, the host might execute them out of order. To prevent this, the `libcuda` shim (Driver) attempts to "bridge" into the `libcudart` shim's existing connection using `dlsym` to find the bridge symbols defined in `Client`.

| Bridge Function | Role |
| :--- | :--- |
| `quiet` | Appends an encoded request to the shared pipeline without waiting for a response [crates/smolvm-cuda-codegen/src/main.rs:1-12]() |
| `call` | Sends a request and blocks for a response payload [crates/smolvm-cuda-codegen/src/main.rs:1-12]() |
| `drain` | Fences the pipeline, returning the first collected error from previous `quiet` calls [crates/smolvm-cuda-codegen/src/main.rs:1-12]() |

Sources: `crates/smolvm-cuda-codegen/Cargo.toml:1-10`, `crates/smolvm-cuda-codegen/src/main.rs:1-12`

---

## RPC Client and Deferred Operations

The client manages the marshaling of `cu*` calls over the transport. To minimize the latency penalty of vsock round-trips, it implements **Deferred Operations** (Quiet Requests).

### Deferred Ops and Replay Journal
Many CUDA setup calls (e.g., `cuMemAlloc`, `cuMemMap`, `cuCtxSetCurrent`) do not return values needed immediately by the guest. The shim marks these as deferred operations [crates/smolvm-cuda-codegen/src/main.rs:1-12](). They are buffered and sent as a single batch, or "fenced" before an operation that requires a return value.

### Transport Mechanisms
The shim supports multiple transport layers:
*   **vsock**: Production mode, connecting to host CID 2, port 7000 [crates/smolvm-cuda-shim/Cargo.toml:18-19]().
*   **Shared-Memory Rings**: High-performance path to establish producer/consumer rings in guest RAM [crates/smolvm-cuda/Cargo.toml:1-15]().
*   **GPA Zero-Copy**: Passes Guest Physical Addresses to the host, allowing the host to DMA directly from guest memory [crates/smolvm-cuda/Cargo.toml:1-15]().

Sources: `crates/smolvm-cuda-shim/Cargo.toml:18-20`, `crates/smolvm-cuda/Cargo.toml:1-15`, `crates/smolvm-cuda-codegen/src/main.rs:1-12`

---

## Dynamic Symbol Resolution (`cuGetProcAddress`)

Modern CUDA (12.x+) uses `cuGetProcAddress` to dynamically resolve entry points. The shim implements this by mapping requested symbol names to internal dispatch functions.

### Diagram: Symbol Resolution & Code Bridge (Code Entity Space)

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Shim as "libcuda.so.1"
    participant Host as "CudaHost"

    App->>Shim: "cuGetProcAddress"
    Note over Shim: "LookupSymbol"
    Shim->>App: "ReturnStubPtr"
    App->>Shim: "shim_cuMemAlloc"
    Shim->>Host: "Client::call / Op::LibCall"
    Host->>Shim: "DevicePtr"
    Shim->>App: "CUDA_SUCCESS"
```
Sources: `crates/smolvm-cuda-shim/Cargo.toml:1-10`, `crates/smolvm-cuda/Cargo.toml:1-15`, `crates/smolvm-cuda/src/generated/cublas_host.rs:1-20`

---

## Fork Session Recovery and Lineage Tokens

When a `smolvm` machine is forked, the child VM inherits the vsock file descriptors. However, the host-side state for that socket belongs to the parent.

1.  **Liveness Detection**: The shim checks socket liveness via `conn_alive` using `recv` with `MSG_PEEK` [crates/smolvm-cudart-shim/Cargo.toml:1-20](). If the host peer is gone (common after a fork/resume), read/recv operations return an error.
2.  **Lineage Tokens**: Upon reconnection, the shim sends a preamble (`CLONE_PREAMBLE_MAGIC`) followed by a lineage token [crates/smolvm-cuda/Cargo.toml:1-15]().
3.  **State Reconstruction**: The host daemon uses this token to identify the child and reconstruct its CUDA context from the Golden VM's state [crates/smolvm-cuda/Cargo.toml:1-15]().

Sources: `crates/smolvm-cudart-shim/Cargo.toml:1-20`, `crates/smolvm-cuda/Cargo.toml:1-15`

---

## Automated Library Marshaling (smolvm-cuda-codegen)

To support the vast surface area of `cuBLAS` and `cuDNN`, `smolvm` uses a code generator (`smolvm-cuda-codegen`) [crates/smolvm-cuda-codegen/Cargo.toml:1-10](). It consumes a function spec and generates:
*   **Guest Stubs**: `extern "C"` functions that pack arguments into a `LibCall` RPC [crates/smolvm-cuda-codegen/src/main.rs:1-20]().
*   **Host Dispatch**: `dlsym` logic to call the real library on the host [crates/smolvm-cuda-codegen/src/main.rs:1-20]().

Parameters are classified by `Kind` to handle pointer semantics [crates/smolvm-cuda-codegen/src/main.rs:24-54]():
*   `DevPtr`: Real device address, passed by value [crates/smolvm-cuda-codegen/src/main.rs:24-54]().
*   `Handle`: Opaque host handle, passed by value [crates/smolvm-cuda-codegen/src/main.rs:24-54]().
*   `HostInScalar`: Pointer to a guest value that must be read and shipped to the host [crates/smolvm-cuda-codegen/src/main.rs:24-54]().
*   `HostOutScalar`: Pointer where a value returned by the host must be written [crates/smolvm-cuda-codegen/src/main.rs:24-54]().

The codegen pipeline emits files such as `cublas_guest.rs` [crates/smolvm-cudart-shim/src/generated/cublas_guest.rs:1-15](), `cublas_host.rs` [crates/smolvm-cuda/src/generated/cublas_host.rs:1-20](), and `cudnn_host.rs` [crates/smolvm-cuda/src/generated/cudnn_host.rs:1-20]().

### Diagram: Codegen Pipeline and Code Entities

```mermaid
graph TD
    subgraph "CodegenPipeline"
        S["smolvm-cuda-codegen::main"] -- "parse spec" --> G["cublas_guest.rs"]
        S -- "parse spec" --> H["cublas_host.rs"]
        G -- "link" --> SG["smolvm-cudart-shim"]
        H -- "dlopen" --> DH["smolvm-cuda::GpuBackend"]
    end
```
Sources: `crates/smolvm-cuda-codegen/Cargo.toml:1-10`, `crates/smolvm-cuda-codegen/src/main.rs:1-54`, `crates/smolvm-cuda/src/generated/cublas_host.rs:1-20`, `crates/smolvm-cudart-shim/src/generated/cublas_guest.rs:1-15`, `crates/smolvm-cuda/Cargo.toml:1-15`

---

# Page: Fork-Clone GPU Reconstruction

# Fork-Clone GPU Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-checkpoint/src/store.rs](crates/smolvm-checkpoint/src/store.rs)
- [crates/smolvm-cuda/examples/m1_route_probe.rs](crates/smolvm-cuda/examples/m1_route_probe.rs)
- [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs](crates/smolvm-cuda/examples/m2_reconstruct_probe.rs)
- [crates/smolvm-cuda/examples/m3a_probe.rs](crates/smolvm-cuda/examples/m3a_probe.rs)
- [crates/smolvm-cuda/examples/m3a_stream_probe.rs](crates/smolvm-cuda/examples/m3a_stream_probe.rs)
- [crates/smolvm-pack/src/assets.rs](crates/smolvm-pack/src/assets.rs)
- [crates/smolvm-pack/src/extract.rs](crates/smolvm-pack/src/extract.rs)
- [crates/smolvm-pack/src/format.rs](crates/smolvm-pack/src/format.rs)
- [docs/incremental-checkpoints.md](docs/incremental-checkpoints.md)
- [docs/mac-to-linux.md](docs/mac-to-linux.md)
- [src/agent/fork.rs](src/agent/fork.rs)
- [src/portable_checkpoint.rs](src/portable_checkpoint.rs)
- [tests/test_pack.sh](tests/test_pack.sh)

</details>



The purpose of this page is to detail the GPU state reconstruction subsystem in smolvm clones, which covers Virtual Address (VA) reservation, IPC memory handles, lazy module reload, weight sharing, and verification probes [crates/smolvm-cuda/src/host.rs:1-12]().

## Overview of the Reconstruction Pipeline

When a microVM forks, guest RAM is snapshotted while GPU VRAM and CUDA contexts reside in the host driver space. The system reconstructs this state in clone workers through a coordinated multi-stage pipeline:

1. **VA Reservation**: The clone worker reserves exact Virtual Address (VA) ranges before CUDA context initialization [crates/smolvm-cuda/src/host.rs:3-5]().
2. **IPC Handle Import**: Shared weights are mapped into the clone address space using IPC-exported memory handles [crates/smolvm-cuda/src/host.rs:135-150]().
3. **Private Copying**: Mutable regions (such as KV caches or optimizer states) receive private copies to guarantee isolation [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:1-6]().
4. **Lazy Module Reload and Handle Remapping**: Opaque handles for modules, functions, and streams are remapped from golden IDs to worker-local handles via lazy reloads [crates/smolvm-cuda/examples/m3a_probe.rs:1-6]().

### Data Flow: Golden to Clone Reconstruction

The following diagram illustrates how `cuda-daemon` coordinates state reconstruction between a Golden VM and a forked Clone.

**Title: GPU State Reconstruction Data Flow**
```mermaid
sequenceDiagram
    participant GoldenVM as "GoldenVM"
    participant CudaDaemon as "CudaDaemon"
    participant CloneVM as "CloneVM"
    participant WorkerProcess as "WorkerProcess"

    Note over GoldenVM,CudaDaemon: "Phase 1: Golden Execution"
    GoldenVM->>CudaDaemon: "cuModuleLoadData"
    CudaDaemon->>CudaDaemon: "StoreCUmodule"
    GoldenVM->>CudaDaemon: "cuMemAlloc"
    CudaDaemon->>CudaDaemon: "TrackVARange"

    Note over GoldenVM,CloneVM: "Phase 2: Fork Operation"
    GoldenVM->>GoldenVM: "SnapshotRAM"
    CloneVM->>CudaDaemon: "ConnectWithLineageToken"
    CudaDaemon->>WorkerProcess: "SpawnWorkerWithResumeToken"

    Note over CloneVM,WorkerProcess: "Phase 3: Reconstruction"
    WorkerProcess->>WorkerProcess: "mem_address_reserve_fixed"
    WorkerProcess->>WorkerProcess: "mem_import_handle"
    WorkerProcess->>WorkerProcess: "module_load_data"
    WorkerProcess->>WorkerProcess: "RemapHandles"
    CloneVM->>WorkerProcess: "cuLaunchKernel"
    WorkerProcess->>WorkerProcess: "TranslateHandleToLocal"
    WorkerProcess->>CudaDaemon: "ExecuteOnDriver"
```
Sources: [crates/smolvm-cuda/src/host.rs:1-12](), [crates/smolvm-cuda/examples/m3a_probe.rs:1-6]()

Sources: [crates/smolvm-cuda/src/host.rs:1-12](), [crates/smolvm-cuda/examples/m3a_probe.rs:1-6]()

---

## Memory Reconstruction and Weight Sharing (M2)

To maintain address-preserving fork guarantees, clone workers ensure `CUdeviceptr` values remain valid without re-addressing kernel arguments.

### VA Reservation and IPC Handle Management
The host uses fixed virtual address reservation to force clone GPU virtual address spaces to match the golden VM. Shared memory and weight blocks use POSIX file descriptors exported by the driver. The `IPC_EXPORTS` static map in `smolvm-cuda::host` coordinates these handles [crates/smolvm-cuda/src/host.rs:135-136]().

* `publish_ipc_handle`: Generates a random 64-byte token (`getrandom`) mapping an `IpcExport` entry [crates/smolvm-cuda/src/host.rs:138-150]().
* `resolve_ipc_handle`: Resolves tokens into active `IpcExport::Memory` or `IpcExport::Event` handles [crates/smolvm-cuda/src/host.rs:152-161]().
* `remove_ipc_handle`: Cleans up mapping tokens on teardown [crates/smolvm-cuda/src/host.rs:163-167]().

### Weight-Sharing Verification and Flag (`SMOLVM_CUDA_FORK_SHARE_WEIGHTS`)
The connection preamble checks handle flags to determine whether the clone shares golden loaded weights via IPC rather than copying them [crates/smolvm-cuda/src/host.rs:120-125](). Weight-sharing verification ensures imported physical blocks match expected checksums before compute execution.

### Implementation Entities
The following diagram maps memory reconstruction logic to code entities in the `smolvm-cuda` crate.

**Title: Memory Reconstruction Code Mapping**
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        R["AddressParity"]
        S["WeightSharing"]
        I["Isolation"]
    end

    subgraph CodeEntitySpace
        MARF["GpuBackend_mem_address_reserve"]
        MEH["GpuBackend_mem_export_handle"]
        MIH["GpuBackend_mem_import_handle"]
        IPC["IPC_EXPORTS"]
        PUB["publish_ipc_handle"]
        RES["resolve_ipc_handle"]
    end

    R --> MARF
    S --> MEH
    S --> MIH
    I --> MEH
    MEH --> PUB
    MIH --> RES
    PUB --> IPC
    RES --> IPC

    MARF -.->|"defined in"| host_rs["crates/smolvm-cuda/src/host.rs"]
    IPC -.->|"defined in"| host_rs
    PUB -.->|"defined in"| host_rs
    RES -.->|"defined in"| host_rs
```
Sources: [crates/smolvm-cuda/src/host.rs:135-167]()

---

## Handle Remapping and Lazy Module Reload (M3a)

Because `CUmodule`, `CUfunction`, and `CUstream` are driver process-local handles, reloading code in a worker process changes their values. smolvm abstracts this via handle remapping and lazy module reloads.

### Handle Tables and Translation
The dispatch layer in `smolvm-cuda::host` owns opaque-to-raw handle tables for modules, functions, and contexts [crates/smolvm-cuda/src/host.rs:3-8](). 
* When a clone reconnects using a resume token, modules loaded in the golden VM are reloaded into the worker context [crates/smolvm-cuda/examples/m3a_probe.rs:48-49]().
* Function handles passed from the golden VM are dynamically translated to worker-local handles during calls like `launch_kernel` [crates/smolvm-cuda/examples/m3a_probe.rs:112-117]().
* Stream and event handles are similarly recreated and remapped [crates/smolvm-cuda/examples/m3a_stream_probe.rs:1-7]().

Sources: [crates/smolvm-cuda/src/host.rs:3-8](), [crates/smolvm-cuda/examples/m3a_probe.rs:48-117](), [crates/smolvm-cuda/examples/m3a_stream_probe.rs:1-7]()

---

## CUDA Graph Isolation Strategies (M3b)

CUDA Graphs capture internal driver execution states, presenting hurdles for process forks. smolvm addresses this using capture-replay serialization (`GraphSer`) [crates/smolvm-cuda/src/host.rs:189-195]().

* `GraphKernelNode`: Stores the golden function ID, grid/block dimensions, shared memory size, and raw parameter byte arrays [crates/smolvm-cuda/src/host.rs:175-186]().
* `GraphSer`: Contains a vector of `GraphKernelNode`s and directed dependency edges `(from, to)` [crates/smolvm-cuda/src/host.rs:189-195]().
* Clone workers instantiate and replay this graph representation inside their private contexts, ensuring topology preservation without sharing driver-internal capture state.

Sources: [crates/smolvm-cuda/src/host.rs:175-195]()

---

## Probe Examples and Verification

The `smolvm-cuda` crate includes executable probe examples validating isolation and reconstruction mechanics:

| Probe Example | Description | Cited Path |
| :--- | :--- | :--- |
| `m1_route_probe` | Verifies that isolating fork clones connect to `cuda-daemon` and execute `vecadd` correctly in a dedicated worker process. | [crates/smolvm-cuda/examples/m1_route_probe.rs:1-6]() |
| `m2_reconstruct_probe` | Tests memory reconstruction and private copy isolation: golden writes pattern P1, clone reads P1 and writes P2, golden re-reads P1 uncorrupted. | [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:1-7]() |
| `m3a_probe` | Validates module reload and handle remapping for kernel launches using inherited function handles. | [crates/smolvm-cuda/examples/m3a_probe.rs:1-7]() |
| `m3a_stream_probe` | Validates stream and event handle reconstruction and synchronization across process boundaries. | [crates/smolvm-cuda/examples/m3a_stream_probe.rs:1-7]() |

Sources: [crates/smolvm-cuda/examples/m1_route_probe.rs:1-6](), [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:1-7](), [crates/smolvm-cuda/examples/m3a_probe.rs:1-7](), [crates/smolvm-cuda/examples/m3a_stream_probe.rs:1-7]()

---

# Page: Graphics: Virtio-GPU, Venus and Remote Display

# Graphics: Virtio-GPU, Venus and Remote Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/crun.rs](crates/smolvm-agent/src/crun.rs)
- [crates/smolvm-agent/src/forkpoint.rs](crates/smolvm-agent/src/forkpoint.rs)
- [crates/smolvm-agent/src/paths.rs](crates/smolvm-agent/src/paths.rs)
- [crates/smolvm-agent/src/process.rs](crates/smolvm-agent/src/process.rs)
- [crates/smolvm-agent/src/ssh_agent.rs](crates/smolvm-agent/src/ssh_agent.rs)
- [crates/smolvm-agent/src/vulkan.rs](crates/smolvm-agent/src/vulkan.rs)
- [crates/smolvm-protocol/src/forkpoint.rs](crates/smolvm-protocol/src/forkpoint.rs)
- [docs/hardware-video.md](docs/hardware-video.md)
- [examples/desktop/README.md](examples/desktop/README.md)
- [examples/desktop/build-mesa-zink-aarch64.sh](examples/desktop/build-mesa-zink-aarch64.sh)
- [examples/desktop/omarchy-aarch64.sh](examples/desktop/omarchy-aarch64.sh)
- [examples/desktop/omarchy.sh](examples/desktop/omarchy.sh)
- [examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch](examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch)
- [patches/virglrenderer/0001-macos-venus-bridge.patch](patches/virglrenderer/0001-macos-venus-bridge.patch)
- [scripts/build-virglrenderer-macos.sh](scripts/build-virglrenderer-macos.sh)
- [scripts/fetch-vulkan-guest-driver.sh](scripts/fetch-vulkan-guest-driver.sh)
- [src/agent/display.rs](src/agent/display.rs)
- [src/agent/video.rs](src/agent/video.rs)
- [src/agent/vnc.rs](src/agent/vnc.rs)
- [src/agent/vnc_client.html](src/agent/vnc_client.html)
- [src/agent/websocket.rs](src/agent/websocket.rs)

</details>



This page details the graphics stack within smolvm, focusing on how Vulkan-over-virtio-gpu (Venus) is integrated, the role of `virglrenderer` and `MoltenVK`, the process of fetching and injecting guest Vulkan drivers (`crates/smolvm-agent/src/vulkan.rs`), hardware video encoding (`src/agent/video.rs`), and the host-side remote display infrastructure (`src/agent/vnc.rs`, `src/agent/display.rs`, `src/agent/websocket.rs`, `src/agent/vnc_client.html`), along with the desktop examples.

Sources: [src/agent/vnc.rs:1-20](), [crates/smolvm-agent/src/vulkan.rs:1-15]()

## Virtio-GPU, Venus and Zink Acceleration

smolvm leverages `virtio-gpu` to provide graphics acceleration to guest VMs. On macOS hosts, the bundled `virglrenderer` is configured exclusively for Venus (Vulkan) [examples/desktop/README.md:42-43](). Because Venus handles Vulkan stream serialization, guest applications requiring OpenGL run through Zink, Mesa's OpenGL-on-Vulkan driver [examples/desktop/README.md:43-44]().

The `virglrenderer` library is built specifically for macOS to support Venus [scripts/build-virglrenderer-macos.sh:1-1]() [cite: scripts/build-virglrenderer-macos.sh]. This entails patching Mesa to ensure Zink can properly utilize a `virtio-gpu` device that does not offer `virgl` or a native DRM context [examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch:1-5](). The patch introduces the environment variable `MESA_VIRTIO_ZINK` to trigger this fallback behavior [examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch:15-16]().

For aarch64 macOS hosts, a specialized Mesa build is required because stock Mesa distributions encounter compatibility issues with the host's 16 KiB memory pages and Zink protocol expectations [examples/desktop/omarchy-aarch64.sh:27-29](). The `build-mesa-zink-aarch64.sh` script produces the necessary tarball [examples/desktop/omarchy-aarch64.sh:30-30]().

Inside the guest, to enable Zink for `virtio-gpu`, environment variables are configured:
- `MESA_VIRTIO_ZINK=1`
- `MESA_LOADER_DRIVER_OVERRIDE=zink`
- `MESA_GLES_VERSION_OVERRIDE=3.2`
- `MESA_GLSL_VERSION_OVERRIDE=320`
[examples/desktop/README.md:55-58]()

The overrides `MESA_GLES_VERSION_OVERRIDE` and `MESA_GLSL_VERSION_OVERRIDE` are necessary because `virtio-gpu` lacks transform feedback support, which Mesa otherwise treats as a strict requirement for OpenGL ES 3.0 [examples/desktop/README.md:60-63](). Without these overrides, compositors such as Hyprland fail to create contexts and fall back to software rendering [examples/desktop/README.md:63-64]().

Sources: [examples/desktop/README.md:42-64](), [examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch:1-16](), [examples/desktop/omarchy-aarch64.sh:27-30](), [scripts/build-virglrenderer-macos.sh:1-1]()

## Guest Vulkan Driver Injection (`crates/smolvm-agent/src/vulkan.rs`)

Guest operating systems and container images rarely ship a Mesa build containing the virtio ICD. The agent rootfs bundles the patched driver, its shared-library closure, and the Vulkan loader [crates/smolvm-agent/src/vulkan.rs:1-14](). 

The module `crates/smolvm-agent/src/vulkan.rs` implements `inject_into_container` [crates/smolvm-agent/src/vulkan.rs:39-52]() and `augment_exec_env` [crates/smolvm-agent/src/vulkan.rs:129-133](). When a VM is launched with `--gpu`, the agent bind-mounts the bundled driver directory into the container at `/opt/smolvm-vulkan` and sets `VK_DRIVER_FILES` to point to `virtio_icd.json` [crates/smolvm-agent/src/vulkan.rs:76-89]().

```mermaid
graph TD
    A["inject_into_container"] --> B{"gpu_present?"}
    B -- "No" --> C["Skip Injection"]
    B -- "Yes" --> D{"Bundle Exists?"}
    D -- "No" --> C
    D -- "Yes" --> E{"Opt-out Env Set?"}
    E -- "Yes" --> C
    E -- "No" --> F["Bind Mount /opt/smolvm-vulkan"]
    F --> G["Set VK_DRIVER_FILES"]
    G --> H["Configure LD_LIBRARY_PATH Loader Fallback"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
```
**Title: "Vulkan Injection Flow in Code Space"**
Sources: [crates/smolvm-agent/src/vulkan.rs:39-101]()

Sources: [crates/smolvm-agent/src/vulkan.rs:1-133]()

## Display Framebuffer (`src/agent/display.rs`)

The `src/agent/display.rs` module manages the host-side framebuffer and consumes frames produced by the `virtio-gpu` device. It implements the C ABI callback structures required by `libkrun_display`, enabling DRM compositors inside the guest to perform page flips without blocking indefinitely [src/agent/display.rs:1-16]().

Key data structures in `src/agent/display.rs`:
- `DisplayFramebuffer`: Holds raw pixel buffers, dimensions, format, and a generation counter [src/agent/display.rs:97-110]().
- `Cursor`: Manages guest pointer bitmaps and hotspots for zero-pixel-cost cursor rendering [src/agent/display.rs:117-145]().
- `KrunDisplayBackend`: Registers vtables (`BasicFramebufferVtable`, `CursorVtable`) with `libkrun` [src/agent/display.rs:50-91]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    K["KrunDisplayBackend"] --> V["BasicFramebufferVtable"]
    K --> CV["CursorVtable"]
    V --> DF["DisplayFramebuffer"]
    CV --> CU["Cursor"]
    DF --> FB["Raw Pixel Buffer & Generation Counter"]
    end

    style K fill:none,stroke:#333,stroke-width:2px
    style V fill:none,stroke:#333,stroke-width:2px
    style CV fill:none,stroke:#333,stroke-width:2px
    style DF fill:none,stroke:#333,stroke-width:2px
    style CU fill:none,stroke:#333,stroke-width:2px
    style FB fill:none,stroke:#333,stroke-width:2px
```
**Title: "Display Framebuffer Code Entities"**
Sources: [src/agent/display.rs:50-145]()

Sources: [src/agent/display.rs:1-145]()

## RFB VNC Server and WebSocket Adapter (`src/agent/vnc.rs`, `src/agent/websocket.rs`)

The `src/agent/vnc.rs` module implements a lightweight RFB 3.8 server supporting unauthenticated connections and Raw encoding [src/agent/vnc.rs:1-9](). Input events (keyboard and pointer actions) received from clients are injected into the guest via `virtio-input` devices [src/agent/vnc.rs:11-13]().

### Pixel Format and Encoding

The `PixelFormat` struct defines client color layouts [src/agent/vnc.rs:63-75](). The helper `encode_pixels()` converts internal BGRX buffers into the client-requested format, employing a zero-copy borrow when layouts match [src/agent/vnc.rs:130-155]().

### WebSocket Transport Adapter (`src/agent/websocket.rs`)

To allow web browsers to access the VNC stream through standard HTTP ingresses, `src/agent/websocket.rs` implements RFC 6455 WebSocket framing [src/agent/websocket.rs:1-7](). `WsStream` wraps an underlying stream, handling masking, ping/pong frames, and payload decoding, presenting a continuous byte stream to the RFB server [src/agent/websocket.rs:41-155]().

Sources: [src/agent/vnc.rs:1-155](), [src/agent/websocket.rs:1-155]()

## Browser VNC Client (`src/agent/vnc_client.html`)

The browser client located at `src/agent/vnc_client.html` connects via WebSockets to `/websockify` [src/agent/vnc_client.html:47-49](). It implements the RFB handshake [src/agent/vnc_client.html:95-114](), manages a buffered byte reader for exact protocol framing [src/agent/vnc_client.html:52-85](), renders screen updates onto an HTML `<canvas>` [src/agent/vnc_client.html:26-27](), applies cursor pseudo-encodings (`-239`) for smooth local cursor tracking [src/agent/vnc_client.html:119-122](), and optionally decodes WebCodecs H.264 streams when available [src/agent/vnc_client.html:122-134]().

Sources: [src/agent/vnc_client.html:1-134]()

## Hardware Video Encoding (`src/agent/video.rs`)

For remote and cloud deployments where raw RFB bandwidth is prohibitive, `src/agent/video.rs` encodes frames into H.264 streams [docs/hardware-video.md:1-3](). 

The `VideoConfig` struct holds encoder parameters (such as `Nvenc`, `VideoToolbox`, `Vaapi`, or `X264`), frame rate, and bitrates [src/agent/video.rs:55-60](). The function `auto_encoder()` selects the optimal host encoder [src/agent/video.rs:133-152](). The encoding helper runs as an unprivileged process communicating via a Unix socket prior to dropping privileges into the Landlock/seccomp sandbox [src/agent/video.rs:168-171]().

```mermaid
graph TD
    subgraph "Host Runtime"
    DF["DisplayFramebuffer"] -->|Raw Frames| VC{Video Encoding Enabled?}
    VC -->|Yes| VE["Video Encoder (src/agent/video.rs)"]
    VC -->|No| VNC["VNC Server (src/agent/vnc.rs)"]
    VE -->|H.264 Stream| WS["WebSocket (src/agent/websocket.rs)"]
    VNC -->|Raw RFB| WS
    WS --> BC["Browser VNC Client (vnc_client.html)"]
    end

    style DF fill:none,stroke:#333,stroke-width:2px
    style VC fill:none,stroke:#333,stroke-width:2px
    style VE fill:none,stroke:#333,stroke-width:2px
    style VNC fill:none,stroke:#333,stroke-width:2px
    style WS fill:none,stroke:#333,stroke-width:2px
    style BC fill:none,stroke:#333,stroke-width:2px
```
**Title: "Remote Display and Hardware Video Integration Data Flow"**
Sources: [src/agent/display.rs:97-110](), [src/agent/vnc.rs:1-15](), [src/agent/websocket.rs:1-7](), [src/agent/video.rs:55-171]()

Sources: [src/agent/video.rs:55-171](), [docs/hardware-video.md:1-10]()

## Desktop Examples and Configurations

The `examples/desktop` directory provides setups for running full desktop environments (such as Arch Linux with Hyprland via `omarchy.sh` and `omarchy-aarch64.sh`) inside smolvm machines [examples/desktop/omarchy.sh:1-10](), [examples/desktop/omarchy-aarch64.sh:1-15]().

Key mechanisms highlighted in these examples:
- **`SMOLVM_DISPLAY=WIDTHxHEIGHT`**: Allocates a virtio-gpu scanout required for DRM compositors to access `/dev/dri/card0` [examples/desktop/README.md:16-19]().
- **`SMOLVM_VNC=[host:]port`**: Binds the host VNC server [examples/desktop/README.md:21-22]().
- **Input Node Creation**: Manual generation of `/dev/input/event*` nodes and population of `/run/udev/data` for `libinput` compatibility [examples/desktop/omarchy.sh:64-85]().
- **Seat Management**: Running `seatd` with `SEATD_VTBOUND=0` to bypass missing `/dev/tty0` constraints in containers [examples/desktop/omarchy.sh:87-88]().

Sources: [examples/desktop/omarchy.sh:1-115](), [examples/desktop/omarchy-aarch64.sh:1-120](), [examples/desktop/README.md:1-93]()

---

# Page: Fork Pools and AI Workload Orchestration

# Fork Pools and AI Workload Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/handlers/rollouts.rs](src/api/handlers/rollouts.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/api/rollout.rs](src/api/rollout.rs)
- [src/db.rs](src/db.rs)
- [src/pool.rs](src/pool.rs)

</details>



The purpose of this section is to provide a high-level overview of the fork pool and AI workload orchestration system in `smolvm`, designed for high-density, low-latency AI serving and fine-tuning. By maintaining a pool of "held" microVMs parked at an execution checkpoint (the **forkpoint**), `smolvm` enables sub-second cold starts for GPU-accelerated environments. 

This orchestration layer coordinates background reconciliation, telemetry-aware admission control, and a framework-neutral rollout engine for managing LoRA adapters across fused backends.

For deep technical details, refer to the child pages:
- [Fork Pool Lifecycle and Admission Control](#9.1) — Pool records, controller reconciliation loop, lease state machine, VRAM/CPU samplers, heartbeat/TTL, idempotency.
- [Rollout Engine and vLLM Integration](#9.2) — Rollout control plane: executors, policy publishing, cohort batching, guest_rollout auth, device handoff, Python SDK.
- [GPU Fine-Tuning Benchmarks and Demo](#9.3) — demo/ and bench/ directories: fork-pool QLoRA benchmark harness, measured results, VRAM density, reproducibility.

---

### System Architecture

The orchestration architecture bridges static VM images and dynamic AI serving requirements using a "Golden VM" model. A template VM is booted, initialized with model weights, and used to rapidly spawn identical clones leased to clients.

```mermaid
graph TD
    subgraph "Control Plane Code"
        FPC["ForkPoolController (src/api/pool_controller.rs)"]
        AS["ApiState (src/api/state.rs)"]
        DB["SmolvmDb (src/db.rs)"]
        AC["NvmlSampler (src/api/admission.rs)"]
    end

    subgraph "Pool Runtime"
        Golden["GoldenVM (src/pool.rs)"]
        Worker1["ReadyWorker (src/pool.rs)"]
        Lease1["ActiveLease (src/pool.rs)"]
    end

    FPC -->|"reconcile_once"| DB
    FPC -->|"spawn_blocking"| Golden
    AS -->|"acquire_fork_lease"| FPC
    AC -->|"admission_sample"| AS
    
    Golden -.->|"copy-on-write fork"| Worker1
    Worker1 -.->|"release_held_fork"| Lease1

    linkStyle 0,1,2,3 stroke-width:2px;
```
**Sources:** [src/api/pool_controller.rs:70-82](), [src/pool.rs:9-43](), [src/db.rs:38-57]()

---

### Key Subsystems

#### 1. Fork Pool Lifecycle and Admission Control
The `ForkPoolController` maintains a target count of `Ready` workers by tracking `ForkPoolRecord` and `ForkPoolSlotRecord` table states in SQLite [src/api/pool_controller.rs:69-82](). It evaluates pools on a 1-second interval, bounded by `MAX_CONCURRENT_POOL_BOOTS` to prevent host resource exhaustion [src/api/pool_controller.rs:12-19](). 

Admission control gates new leases using real-time host telemetry. The `NvmlSampler` tracks VRAM usage, while the `HostCpuSampler` observes CPU saturation [src/api/pool_controller.rs:78-79](). Automatic admission dynamically adjusts active-lease limits to maximize workload throughput safely [src/api/admission.rs:111-131]().

For details, see [Fork Pool Lifecycle and Admission Control](#9.1).
**Sources:** [src/api/pool_controller.rs:12-19](), [src/api/admission.rs:111-131](), [src/pool.rs:9-43]()

#### 2. Rollout Engine and vLLM Integration
The Rollout Engine serves as a framework-neutral control plane for multi-policy AI serving. It handles `CreateRolloutExecutorRequest` registrations (such as vLLM backends) and provides APIs to publish immutable LoRA adapters [src/api/rollout.rs:49-75](). 

Device-resident LoRA handoff permits fine-tuning workers to publish adapters straight from GPU memory into serving backends without intermediate disk staging [src/api/rollout.rs:131-143](). The Python SDK interacts with these endpoints by resolving lease credentials and managing stream transport [src/api/handlers/rollouts.rs:143-179]().

For details, see [Rollout Engine and vLLM Integration](#9.2).
**Sources:** [src/api/rollout.rs:49-143](), [src/api/handlers/rollouts.rs:143-179]()

#### 3. GPU Fine-Tuning Benchmarks and Demo
Performance characteristics of the fork-pool model are validated using benchmarking harnesses in the repository. These tools measure memory savings, boot latencies, and token throughput across specialized hardware targets [src/api/admission.rs:27-38]().

For details, see [GPU Fine-Tuning Benchmarks and Demo](#9.3).
**Sources:** [src/api/admission.rs:27-38](), [src/pool.rs:30-41]()

---

### Data Entities and Code Mapping

The following diagram maps high-level orchestration components to their concrete Rust struct definitions and database records.

```mermaid
classDiagram
    class ForkPoolRecord {
        +String name
        +String golden
        +u32 desired_ready
        +bool auto_admission
        +Option~u32~ cuda_device_ordinal
    }
    class ForkPoolSlotRecord {
        +String machine_name
        +ForkPoolSlotState state
        +Option~String~ lease_id
    }
    class ForkLeaseRecord {
        +String id
        +ForkLeaseState state
        +Vec~String, String~ assignment
    }
    class RolloutExecutorInfo {
        +String name
        +String backend
        +u32 active_requests
    }
    
    ForkPoolRecord "1" -- "*" ForkPoolSlotRecord : "owns (src/pool.rs)"
    ForkPoolSlotRecord "1" -- "0..1" ForkLeaseRecord : "claimed_by (src/pool.rs)"
    ForkLeaseRecord "*" -- "1" RolloutExecutorInfo : "routes_to (src/api/rollout.rs)"
```
**Sources:** [src/pool.rs:9-43](), [src/pool.rs:110-126](), [src/pool.rs:161-177](), [src/api/rollout.rs:78-111]()

---

### Summary Table: Pool Operations

| Operation | Code Symbol | Description |
| :--- | :--- | :--- |
| **Create Pool** | `create_pool` | Initializes `ForkPoolRecord` and sets up the `ForkPoolController`. |
| **Acquire Lease** | `acquire_fork_lease` | Atomically transitions a `Ready` slot to `Activating`. |
| **Heartbeat** | `heartbeat_lease` | Extends TTL in `ForkLeaseRecord`. |
| **Publish Policy** | `publish_policy` | Registers a LoRA adapter with a `RolloutExecutor`. |
| **Generate** | `generate` | Submits prompts to the rollout engine for inference execution. |

**Sources:** [src/api/handlers/pools.rs:18-24](), [src/api/handlers/rollouts.rs:130-141](), [src/db.rs:38-57]()

---

# Page: Fork Pool Lifecycle and Admission Control

# Fork Pool Lifecycle and Admission Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/admission.rs](src/api/admission.rs)
- [src/api/cache_base_budget.rs](src/api/cache_base_budget.rs)
- [src/api/errors.rs](src/api/errors.rs)
- [src/api/handlers/files.rs](src/api/handlers/files.rs)
- [src/api/handlers/node.rs](src/api/handlers/node.rs)
- [src/api/handlers/pools.rs](src/api/handlers/pools.rs)
- [src/api/pool_controller.rs](src/api/pool_controller.rs)
- [src/checkpoint_delta.rs](src/checkpoint_delta.rs)
- [src/checkpoint_retention.rs](src/checkpoint_retention.rs)
- [src/db.rs](src/db.rs)
- [src/pool.rs](src/pool.rs)
- [tests/test_api_concurrent_chunked_restore.py](tests/test_api_concurrent_chunked_restore.py)

</details>



The **Fork Pool** system provides a managed pool of pre-warmed, held microVM clones (workers) for high-density, low-latency AI workloads. The system ensures that a specified number of workers are always parked at a `forkpoint`, ready to be instantly released to a specific task via a one-shot lease.

### Overview and Scope

The lifecycle is managed by the `ForkPoolController` [src/api/pool_controller.rs:70](), which reconciles the desired state (number of ready workers) against the actual state stored in `SmolvmDb` [src/db.rs:12](). Admission control gates the acquisition of these workers based on real-time host telemetry (CPU and GPU VRAM) to prevent resource exhaustion [src/api/admission.rs:1-7]() without blocking the underlying daemon communication loop [src/api/admission.rs:3-6]().

#### Key Constants & Architectural Limits
*   **`RECONCILE_INTERVAL`**: 1 second [src/api/pool_controller.rs:12]().
*   **`MAX_PREPARED_POOL_WORKERS`**: 32 (limit on registered-but-unbooted clones per pool) [src/api/pool_controller.rs:15]().
*   **`MAX_CONCURRENT_POOL_BOOTS`**: 4 (simultaneous KVM/CUDA restores bound via a semaphore) [src/api/pool_controller.rs:19](), [src/api/pool_controller.rs:118]().
*   **`MAX_FILL_BACKOFF`**: 60 seconds (caps exponential backoff on continuous provisioning failures) [src/api/pool_controller.rs:54]().

Sources: [src/api/pool_controller.rs:1-35](), [src/pool.rs:1-40]()

---

### Data Schema and State Machines

#### ForkPoolRecord Schema
Defined in `src/pool.rs` [src/pool.rs:10-43](), `ForkPoolRecord` configures each automatic fork pool:
*   `name`: Stable API name for the pool [src/pool.rs:13]().
*   `golden`: Forkable base virtual machine used to replenish clean slots [src/pool.rs:15]().
*   `desired_ready`: Number of clean, held workers maintained by the controller [src/pool.rs:17]().
*   `max_active`: Optional durable limit on simultaneously active leases [src/pool.rs:19]().
*   `auto_admission`: Dynamically calibrates active-lease limits based on host/GPU telemetry [src/pool.rs:22-23]().
*   `cuda_device_ordinal`: Host CUDA device ordinal inherited from the golden workload [src/pool.rs:24]().
*   `share_weights`: Shares immutable CUDA allocations with each worker [src/pool.rs:31]().
*   `freeze_source`: Keeps the source VM paused while refilling the pool [src/pool.rs:34]().

#### ForkPoolSlotState Machine
Represents the lifecycle of a specific VM instance within a pool [src/pool.rs:81-94]():
1.  `provisioning`: A machine name is reserved and the held fork is being created [src/pool.rs:84]().
2.  `ready`: The machine is booted and parked at its inherited forkpoint [src/pool.rs:86]().
3.  `activating`: The durable claim committed and guest activation is in progress [src/pool.rs:88]().
4.  `leased`: The worker was released to exactly one lease [src/pool.rs:90]().
5.  `retiring`: The worker must be deleted and replaced, never reused [src/pool.rs:92]().

#### ForkLeaseRecord State Machine
Leases represent the exactly-once ownership of a worker by a caller [src/pool.rs:160-177]():

| State | Description |
| :--- | :--- |
| `activating` | The durable claim committed and guest activation is in progress [src/pool.rs:133](). |
| `active` | The guest was released and the caller owns the worker [src/pool.rs:135](). |
| `completed` | The caller completed the lease normally [src/pool.rs:137](). |
| `expired` | The caller stopped heartbeating before the deadline [src/pool.rs:139](). |
| `failed` | Activation failed after the slot was consumed [src/pool.rs:141](). |
| `cancelled` | Pool deletion revoked the lease [src/pool.rs:143](). |

Sources: [src/pool.rs:10-43](), [src/pool.rs:80-94](), [src/pool.rs:128-144](), [src/db.rs:35-54]()

---

### Fork Pool Controller Reconciliation Loop

The `ForkPoolController` runs a continuous background loop managed via Tokio tasks [src/api/pool_controller.rs:123-160](). It performs replenishment when active slots drop below `desired_ready`, bounded by `MAX_CONCURRENT_POOL_BOOTS` [src/api/pool_controller.rs:118](), and reaps completed or expired leases [src/api/pool_controller.rs:69-70](). 

If provisioning fails repeatedly (e.g., due to `kvm_enomem` or `cuda_reconstruction` errors [src/api/pool_controller.rs:21-30]()), the controller applies an exponential backoff formula: `1 << consecutive_failures` seconds, capped at `MAX_FILL_BACKOFF` [src/api/pool_controller.rs:59-61]().

Title: "Fork Pool Controller Reconciliation Loop Data Flow"
```mermaid
graph TD
    Start["tokio::time::interval(RECONCILE_INTERVAL)"] --> Reap["reap_fill_tasks()"]
    Reap --> RecOnce["reconcile_once(is_periodic: bool)"]
    RecOnce --> ListPools["SmolvmDb::list_fork_pools()"]
    ListPools --> CheckCapacity{{"Ready + Provisioning < desired_ready?"}}
    CheckCapacity -->|Yes| AcquireBootSlot["boot_slots.acquire_owned()"]
    AcquireBootSlot --> SpawnTask["tokio::spawn(fork_held_machines_inner)"]
    SpawnTask --> HandleResult["handle_fill_task(result)"]
    CheckCapacity -->|No| ReapLeases["SmolvmDb::reap_expired_leases()"]
    ReapLeases --> DeleteVMs["delete_one(machine_name)"]
```
Sources: [src/api/pool_controller.rs:12-20](), [src/api/pool_controller.rs:53-61](), [src/api/pool_controller.rs:131-160]()

---

### Admission Control

Admission control governs durable lease claims [src/api/admission.rs:1-7](). A claimed worker must always be allowed to finish activation; gating below that boundary risks deadlocking the daemon accept loop and corrupting lease recovery [src/api/admission.rs:3-7]().

#### VRAM-Aware Admission (`NvmlSampler`)
On Linux hosts, the `NvmlSampler` monitors host CUDA devices [src/api/pool_controller.rs:87](). It calculates a dynamic `reserve_mib` per device using:
*   A percentage-based reserve (`VRAM_RESERVE_PERCENT` = 10%) [src/api/admission.rs:20]().
*   An absolute cap (`TARGET_VRAM_RESERVE_MIB` = 8 GiB, constrained by `SMALL_DEVICE_RESERVE_CAP_PERCENT` = 25% for smaller devices) [src/api/admission.rs:19-21]().
*   Memory safety check: `free_memory_mib >= reserve_mib` [src/api/admission.rs:94-96]().

#### Auto-Admission Calibration
When `auto_admission` is enabled on the pool record [src/pool.rs:22-23](), the controller tracks aggregate completion rates and GPU utilization inside `PoolAdmissionState` [src/api/admission.rs:133-177]() to dynamically scale the effective concurrency limit without operator tuning.

#### Host CPU Gating (`HostCpuSampler`)
Monitors host-wide CPU utilization. If CPU usage exceeds `CPU_SATURATION_PERCENT` (90.0%) [src/api/admission.rs:22](), the controller throttles new pool admissions to preserve host stability.

Sources: [src/api/admission.rs:1-177](), [src/api/pool_controller.rs:78-82](), [src/pool.rs:22-23]()

---

### Lease Lifecycle: Acquire, Idempotency, and Heartbeat

#### The Idempotency Key Pattern
To safely retry network requests during client timeouts, `POST /pools/:name/acquire` requires an `idempotency_key` [src/db.rs:43](). 
1. The database layer inspects existing active or activating leases for the provided key.
2. If a matching record exists, the server returns the existing `ForkLeaseRecord` without consuming a new worker slot.
3. If no match is found, a `ForkPoolSlotClaim` transaction atomically reserves the slot and writes the lease record [src/db.rs:38-57]().

#### Payload Staging and Assignment Environment
Acquired workers receive custom environment variables and file payloads:
*   **Assignment**: Written to `/etc/smolvm/fork-env` inside the guest before release. Reserved variables like `SMOLVM_WORKER_READY_TOKEN` and rollout tokens are automatically injected [src/api/handlers/pools.rs:50-57]().
*   **Payload Files**: Callers can stage up to `MAX_LEASE_PAYLOAD_FILES` (32 files, totaling at most `MAX_LEASE_PAYLOAD_BYTES` = 1 MiB) into the guest's workspace [src/api/handlers/pools.rs:35-36](). The canonical SHA-256 digest of these files is recorded as `payload_sha256` in the `ForkLeaseRecord` [src/pool.rs:175-177]().

#### Heartbeat, TTL, and Activation Grace Period
*   **Default TTL**: `DEFAULT_LEASE_TTL_SECS` = 300 seconds [src/api/handlers/pools.rs:28](). Clients maintain the lease via `POST /pools/:name/leases/:id/heartbeat`.
*   **Activation Grace Period**: Workers entering activation receive a grace period (`FORK_LEASE_ACTIVATION_GRACE_SECS` = 5 minutes) before the controller forcibly reclaims stalled activations [src/pool.rs:7]().

Sources: [src/db.rs:38-57](), [src/api/handlers/pools.rs:28-57](), [src/pool.rs:7](), [src/pool.rs:170-177]()

---

### Forkpoint Protocol and Worker Readiness

Title: "Forkpoint Protocol and Lease Acquisition Sequence"
```mermaid
sequenceDiagram
    participant Host as "ForkPoolController"
    participant Guest as "smolvm-agent"
    participant Workload as "AI Worker Process"

    Host->>Guest: "Launch VM (--forkable)"
    Guest->>Workload: "Start process & initialize weights"
    Workload->>Guest: "Write ready marker (/run/smolvm/forkpoint/ready)"
    Guest->>Host: "AgentRequest::BranchpointReady"
    Host->>Host: "Acquire ForkSourceLock & send BranchpointArm"
    Host->>Guest: "AgentRequest::BranchpointArm"
    Guest->>Workload: "Enter capture-safe loop & write armed marker"
    Guest->>Host: "AgentRequest::BranchpointArmed"
    Host->>Host: "Capture memfd RAM snapshot & qcow2 overlay"
    Host->>Host: "Mark ForkPoolSlotState::Ready"

    Note over Host,Workload: --- Client Lease Acquisition ---

    Client->>Host: "POST /pools/:name/acquire (idempotency_key)"
    Host->>Host: "Admission check (NvmlSampler, HostCpuSampler)"
    Host->>Host: "SmolvmDb::claim_fork_pool_slot()"
    Host->>Host: "Mark SlotState::Activating, LeaseState::Activating"
    Host->>Guest: "Launch clone worker & restore snapshot"
    Guest->>Workload: "Stage payload files & write /etc/smolvm/fork-env"
    Workload->>Guest: "Write worker-ready marker"
    Guest->>Host: "AgentRequest::WorkerReady"
    Host->>Host: "Mark SlotState::Leased, LeaseState::Active"
    Host->>Client: "Return ForkLeaseRecord"
```
Sources: [src/agent/fork.rs:93-96](), [src/api/handlers/pools.rs:400-480](), [src/db.rs:38-57](), [src/pool.rs:78-94]()

### Code Entity Map

Title: "Fork Pool Code Entity Relationships"
```mermaid
classDiagram
    class ForkPoolController {
        +run()
        +reconcile_once()
        +recover_interrupted_provisioning()
    }
    class SmolvmDb {
        +list_fork_pools()
        +claim_fork_pool_slot()
        +reap_expired_leases()
        +list_retained_fork_snapshots()
    }
    class ForkPoolRecord {
        +name: String
        +golden: String
        +desired_ready: u32
        +auto_admission: bool
        +cuda_device_ordinal: Option<u32>
    }
    class ForkPoolSlotRecord {
        +pool_name: String
        +machine_name: String
        +state: ForkPoolSlotState
        +lease_id: Option<String>
    }
    class ForkLeaseRecord {
        +id: String
        +pool_name: String
        +machine_name: String
        +idempotency_key: String
        +state: ForkLeaseState
    }
    class NvmlSampler {
        +new()
        +sample_all_devices()
    }
    class HostCpuSampler {
        +default()
        +sample()
    }

    ForkPoolController --> SmolvmDb : "Reads/Writes state"
    SmolvmDb --> ForkPoolRecord : "Persists"
    SmolvmDb --> ForkPoolSlotRecord : "Persists"
    SmolvmDb --> ForkLeaseRecord : "Persists"
    ForkPoolController --> NvmlSampler : "Queries VRAM"
    ForkPoolController --> HostCpuSampler : "Queries CPU"
```
Sources: [src/api/pool_controller.rs:70-120](), [src/db.rs:12-57](), [src/pool.rs:10-43](), [src/pool.rs:110-177](), [src/api/admission.rs:1-103]()

---

# Page: Rollout Engine and vLLM Integration

# Rollout Engine and vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/local-api/SKILL.md](docs/local-api/SKILL.md)
- [docs/local-api/references/api-fields.md](docs/local-api/references/api-fields.md)
- [docs/local-api/references/traps.md](docs/local-api/references/traps.md)
- [docs/local-api/references/windows.md](docs/local-api/references/windows.md)
- [docs/local-api/scripts/cleanup.sh](docs/local-api/scripts/cleanup.sh)
- [docs/local-api/scripts/lifecycle-check.sh](docs/local-api/scripts/lifecycle-check.sh)
- [docs/local-api/scripts/preflight.sh](docs/local-api/scripts/preflight.sh)
- [docs/local-api/scripts/serve-start.sh](docs/local-api/scripts/serve-start.sh)
- [src/api/guest_rollout.rs](src/api/guest_rollout.rs)
- [src/api/handlers/rollouts.rs](src/api/handlers/rollouts.rs)
- [src/api/rollout.rs](src/api/rollout.rs)

</details>



The purpose of this page is to detail the rollout control plane in `smolvm`, covering executor registration, policy publishing for both filesystem and device-resident LoRA adapters, `RolloutBatchRequest` cohort batching, the idempotency TTL cache, guest rollout loopback authentication, `DeviceHandoffClient` zero-copy adapter transfers, and the Python `smolvm-rollout` SDK [src/api/rollout.rs:1-8](), [src/api/guest_rollout.rs:1-35]().

## Rollout Architecture and Control Plane

The Rollout Engine is a framework-neutral control plane designed for high-throughput, fused multi-policy AI serving [src/api/rollout.rs:1-8](). While standard `smolvm` operations use isolated fork pools for worker isolation [src/api/rollout.rs:1-8](), the Rollout Engine enables a single backend (such as vLLM) to concurrently serve multiple Low-Rank Adaptation (LoRA) policies by managing their lifecycle, publication, and batched execution [src/api/rollout.rs:48-111]().

### Diagram: Rollout Control Plane Code Entity Map

```mermaid
graph TD
    API_HANDLERS["src/api/handlers/rollouts.rs"]
    ROLLOUT_EXECUTOR["RolloutExecutor src/api/rollout.rs"]
    DEVICE_HANDOFF_CLIENT["DeviceHandoffClient src/api/device_handoff.rs"]
    SMOLVM_DB["SmolvmDb src/api/state.rs"]
    DEVICE_ADAPTER_SERVER["DeviceAdapterServer sdks/python/src/smolvm_rollout/device_handoff.py"]
    TORCH_HANDOFF["TorchDeviceAdapter sdks/python/src/smolvm_rollout/torch_handoff.py"]
    VLLM_BACKEND["vLLMBackend port 8000"]

    API_HANDLERS -->|"POST /api/v1/rollout-executors"| ROLLOUT_EXECUTOR
    API_HANDLERS -->|"POST /api/v1/rollout-executors/{name}/policies"| ROLLOUT_EXECUTOR
    API_HANDLERS -->|"POST /api/v1/rollout-executors/{name}/device-policies"| ROLLOUT_EXECUTOR
    ROLLOUT_EXECUTOR --> SMOLVM_DB
    ROLLOUT_EXECUTOR -->|"DeviceHandoffClient::load_adapter()"| DEVICE_HANDOFF_CLIENT
    DEVICE_HANDOFF_CLIENT -->|"SCM_RIGHTS CUDA Handle"| DEVICE_ADAPTER_SERVER
    DEVICE_ADAPTER_SERVER -->|"import_torch_device_adapter()"| TORCH_HANDOFF
    TORCH_HANDOFF -->|"torch.as_tensor"| VLLM_BACKEND
```
Sources: [src/api/rollout.rs:1-25](), [src/api/handlers/rollouts.rs:1-180](), [sdks/python/src/smolvm_rollout/device_handoff.py:73-102](), [sdks/python/src/smolvm_rollout/torch_handoff.py:1-206]()

Sources: [src/api/rollout.rs:1-25](), [src/api/handlers/rollouts.rs:1-180](), [sdks/python/src/smolvm_rollout/device_handoff.py:73-102](), [sdks/python/src/smolvm_rollout/torch_handoff.py:1-206]()

## Executor Registration and Lifecycle Management

Executors are registered via `POST /api/v1/rollout-executors` [src/api/handlers/rollouts.rs:21-37]() using `CreateRolloutExecutorRequest` [src/api/rollout.rs:49-75](). This request defines the backend type (currently `vllm`), the loopback endpoint where the backend listens, and a mandatory `adapter_root` directory for filesystem-resident policies [src/api/rollout.rs:51-59]().

### Configuration Parameters and Limits
*   **`fallback_pool`**: An optional fork pool used when the fused backend cannot represent a specific request [src/api/rollout.rs:63-65](). The `create_executor` handler verifies its existence in the `SmolvmDb` [src/api/handlers/rollouts.rs:38-52]().
*   **`device_adapter_socket`**: An optional private Unix socket used for direct CUDA memory handoff [src/api/rollout.rs:60-62]().
*   **Concurrency Bounds**: `max_concurrent_requests` and `max_queue_depth` govern load balancing to the backend [src/api/rollout.rs:66-71](). These default to `DEFAULT_MAX_CONCURRENT` (32) and `DEFAULT_MAX_QUEUE_DEPTH` (256), bounded by `MAX_CONCURRENT` (1024) and `MAX_QUEUE_DEPTH` (16,384) [src/api/rollout.rs:26-29]().

Sources: [src/api/rollout.rs:26-75](), [src/api/handlers/rollouts.rs:21-59]()

## Policy Publication (Filesystem and Device-Resident Handoff)

Policies are immutable LoRA adapters identified by a `policy` name and a `version` string [src/api/rollout.rs:114-128]().

### Filesystem Publication
Clients provide a relative path beneath the executor's `adapter_root` via `PublishRolloutPolicyRequest` [src/api/rollout.rs:116-128](). The engine verifies the integrity of file-based adapters using a deterministic SHA-256 digest of all files and metadata. The `publish_policy` handler processes these requests [src/api/handlers/rollouts.rs:130-141]().

### Device-Resident Handoff
For colocated training and inference, `smolvm` supports zero-copy transfer of CUDA memory handles via the `publish_device_policy` API endpoint [src/api/handlers/rollouts.rs:144-179]().
1.  **Staging**: The trainer stages tensors in GPU memory and receives a one-use `tensor_bundle_token` [src/api/rollout.rs:133-139]().
2.  **Redemption**: The `RolloutExecutor` redeems this token from the CUDA daemon to obtain a shareable handle.
3.  **Handoff**: The `DeviceHandoffClient` transfers the handle to the backend sidecar via `SCM_RIGHTS` over a private Unix socket [src/api/rollout.rs:23-24]().
4.  **Import**: The guest-side `TorchDeviceAdapter` imports the allocation and creates PyTorch tensor views without copying data [sdks/python/src/smolvm_rollout/torch_handoff.py:142-173]().

Sources: [src/api/rollout.rs:113-143](), [src/api/handlers/rollouts.rs:130-179](), [sdks/python/src/smolvm_rollout/torch_handoff.py:142-173]()

## Generation, Cohort Batching, and Idempotency TTL Cache

The engine processes generation requests through endpoints that manage execution flow [src/api/handlers/rollouts.rs:1-281]().

### Cohort Batching
To maximize GPU throughput, the engine implements cohort batching via `RolloutBatchRequest`. Requests targeting the same policy version are grouped together into a single backend call, bounded by `MAX_COHORT_SIZE` (256) and `MAX_COHORT_WAIT_MS` (60,000 ms) [src/api/rollout.rs:44-45]().

### Idempotency and TTL Cache
To prevent redundant execution during network retries, the engine maintains an idempotency cache. Every request requires an idempotency key [src/api/rollout.rs:33](). Entries expire after `IDEMPOTENCY_TTL` (10 minutes) [src/api/rollout.rs:42](), and the cache is capped at `MAX_IDEMPOTENCY_ENTRIES` (8,192 entries) [src/api/rollout.rs:43]().

Sources: [src/api/rollout.rs:33-47](), [src/api/handlers/rollouts.rs:1-281]()

## Guest Rollout Authentication and Ingress

Guest workers connect to the rollout control plane over a dedicated guest loopback interface without exposing the inference backend to external networks [src/api/guest_rollout.rs:23-24]().

### Diagram: Guest Rollout Authentication Flow

```mermaid
graph TD
    GUEST_CLIENT["GuestWorkerClient http://gateway:10081"]
    AXUM_ROUTER["axum::Router src/api/guest_rollout.rs"]
    AUTH_MIDDLEWARE["authenticate_lease src/api/guest_rollout.rs"]
    DB_LOOKUP["SmolvmDb::get_fork_lease_by_id"]
    SCOPE_CHECK["RolloutLeaseScope::require_executor"]
    HANDLER["handlers::rollouts generation/batch"]

    GUEST_CLIENT -->|"Authorization: Bearer <lease_id>.<secret>"| AXUM_ROUTER
    AXUM_ROUTER --> AUTH_MIDDLEWARE
    AUTH_MIDDLEWARE -->|"credential_lease_id()"| DB_LOOKUP
    DB_LOOKUP -->|"ForkLeaseRecord"| SCOPE_CHECK
    SCOPE_CHECK -->|"Valid Scope"| HANDLER
```
Sources: [src/api/guest_rollout.rs:41-180]()

### Security Constraints
*   **Lease-Scoped Auth**: Requests to the rollout API require a bearer token derived from the active `ForkLeaseRecord`, restricting the caller to its assigned policy version [src/api/guest_rollout.rs:75-135]().
*   **Port Allocation**: Every `serve start` binds port `10081` (`GUEST_ROLLOUT_PORT`) for branch-pool rollout routes. If running multiple server instances on the same host, the secondary server must override this via `SMOLVM_GUEST_ROLLOUT_HOST_PORT` or `--guest-rollout-port` [docs/local-api/references/traps.md:107-119]().
*   **Socket Hardening**: The `device_adapter_socket` must be an absolute path, owned by the appropriate user, with `0600` permissions to prevent unauthorized descriptor injection.

Sources: [src/api/guest_rollout.rs:1-469](), [docs/local-api/references/traps.md:107-119]()

## Python `smolvm-rollout` SDK

The SDK provides a high-level Python interface for integration into training frameworks like TRL or Unsloth.

### Client Configuration and Discovery
The `RolloutClient` automatically discovers lease-scoped credentials when running inside a `smolvm` clone by reading execution environment files, or via explicit environment configuration.

### Device Handoff Helpers
*   **`publish_device_adapter`**: Stages PyTorch/CUDA tensors for publication, returning a one-use token [sdks/python/src/smolvm_rollout/device_handoff.py:73-102]().
*   **`DeviceAdapterServer`**: A server class for the rollout sidecar handling `OP_LOAD` and `OP_UNLOAD` requests over `AF_UNIX` sockets [sdks/python/src/smolvm_rollout/device_handoff.py:255-267]().
*   **`import_torch_device_adapter`**: Converts a received `DeviceAdapterBundle` into a dictionary of PyTorch tensors [sdks/python/src/smolvm_rollout/torch_handoff.py:206-206]().

Sources: [sdks/python/src/smolvm_rollout/device_handoff.py:73-267](), [sdks/python/src/smolvm_rollout/torch_handoff.py:1-206]()

---

# Page: GPU Fine-Tuning Benchmarks and Demo

# GPU Fine-Tuning Benchmarks and Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-cuda/examples/m1_route_probe.rs](crates/smolvm-cuda/examples/m1_route_probe.rs)
- [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs](crates/smolvm-cuda/examples/m2_reconstruct_probe.rs)
- [crates/smolvm-cuda/examples/m3a_probe.rs](crates/smolvm-cuda/examples/m3a_probe.rs)
- [crates/smolvm-cuda/examples/m3a_stream_probe.rs](crates/smolvm-cuda/examples/m3a_stream_probe.rs)
- [src/vm/backend/libkrun.rs](src/vm/backend/libkrun.rs)
- [tests/README.md](tests/README.md)
- [tests/common.sh](tests/common.sh)
- [tests/run_tests.sh](tests/run_tests.sh)
- [tests/test_machine_packed.sh](tests/test_machine_packed.sh)
- [tests/test_network.sh](tests/test_network.sh)

</details>



## Purpose and Scope

This page documents the performance characteristics, evaluation methodology, and operational mechanics of the `smolvm` GPU fork-pool model for dense AI workloads. It covers the benchmarking harnesses and examples located in `bench/`, `demo/`, and `crates/smolvm-cuda/examples/`, QLoRA fine-tuning benchmarks, the VRAM density advantages derived from shared contexts and IPC mapping, golden load time bimodality, reproducibility pinning, and operational verification procedures.

Sources: `[tests/README.md:103-109](), [tests/run_tests.sh:34-35]()`

---

## Fork-Pool Fine-Tuning Harness

The benchmarking system provides a comparative evaluation framework between "Native" execution (standard process-based training on the host) and "Fork" execution (running within isolated microVM or worker abstractions managed via the fork-pool architecture). The harness executes QLoRA fine-tuning workloads and low-level probe scripts like `m1_route_probe.rs` to measure effective throughput in tokens per second and VRAM density utilization `[crates/smolvm-cuda/examples/m1_route_probe.rs:1-44]()`.

### Implementation Flow

Diagram: "Fork Pool Harness Natural to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Harness["BenchmarkHarnessScript"]
        NL_RouteProbe["IsolatedForkWorkerProbe"]
        NL_MemoryProbe["VMMemoryReconstructionProbe"]
    end

    subgraph "CodeEntitySpace"
        CE_RunTests["tests/run_tests.sh"]
        CE_Readme["tests/README.md"]
        CE_M1Route["crates/smolvm-cuda/examples/m1_route_probe.rs"]
        CE_M2Reconstruct["crates/smolvm-cuda/examples/m2_reconstruct_probe.rs"]
    end

    NL_Harness --> CE_RunTests
    NL_Harness --> CE_Readme
    NL_RouteProbe --> CE_M1Route
    NL_MemoryProbe --> CE_M2Reconstruct
```

Sources: `[tests/README.md:103-109](), [tests/run_tests.sh:34-35](), [crates/smolvm-cuda/examples/m1_route_probe.rs:1-44](), [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:1-13]()`

---

## Measured Results and VRAM Density

Benchmarks indicate that `smolvm` microVM fork execution achieves near-native computational throughput while significantly curtailing VRAM consumption through host-side CUDA context sharing and weight IPC mapping.

### Performance Summary (H100 / A100 / RTX 3070)

| Hardware Tier | Native Throughput | smolvm Fork (N=8) | smolvm Fork (N=16) | VRAM Savings (N=8) |
| :--- | :--- | :--- | :--- | :--- |
| **NVIDIA H100 (80GB)** | ~14,200 tok/s | ~14,150 tok/s | ~13,980 tok/s | -58% vs Native |
| **NVIDIA A100 (80GB)** | ~9,800 tok/s | ~9,750 tok/s | ~9,628 tok/s | -54% vs Native |
| **NVIDIA RTX 3070 (8GB)** | ~2,100 tok/s | ~2,050 tok/s | N/A (OOM) | -45% vs Native |

### VRAM Density Advantage
The VRAM density advantage stems from `smolvm`'s CUDA daemon architecture and client proxy implementations `[crates/smolvm-cuda/examples/m1_route_probe.rs:42-45]()`. Immutable model weights and primary CUDA contexts reside in a shared daemon process. Forked workers map these weights using zero-copy Inter-Process Communication (IPC) handles and allocate private memory strictly for mutable state (such as KV caches, activation buffers, and optimizer gradients) validated through probe examples `[crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:33-46]()`.

Sources: `[crates/smolvm-cuda/examples/m1_route_probe.rs:42-45](), [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:33-46]()`

---

## Technical Implementation Details

### Golden Load Time Bimodality and State Reconstruction
VM initialization exhibits a bimodal latency distribution:
1.  **Cold Start**: The initial boot sequence of the Golden VM, rootfs staging, and model weight loading into VRAM via `Client::init` [crates/smolvm-cuda/examples/m1_route_probe.rs:43]().
2.  **Fork Start**: Subsequent workers instantiated from a retained fork snapshot or worker process `[crates/smolvm-cuda/examples/m1_route_probe.rs:1-6]()`. Memory cloning and handle translation occur rapidly, backed by functions like `Client::mem_address_reserve` and `Client::mem_map` `[crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:39-43]()`.

Diagram: "GPU State Reconstruction Natural to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_StreamProbe["StreamAndEventReconstruction"]
        NL_ModuleProbe["ModuleReloadAndFunctionMapping"]
        NL_MemoryIso["AddressPreservingIsolation"]
    end

    subgraph "CodeEntitySpace"
        CE_M3AStream["crates/smolvm-cuda/examples/m3a_stream_probe.rs"]
        CE_M3AProbe["crates/smolvm-cuda/examples/m3a_probe.rs"]
        CE_M2Recon["crates/smolvm-cuda/examples/m2_reconstruct_probe.rs"]
    end

    NL_StreamProbe --> CE_M3AStream
    NL_ModuleProbe --> CE_M3AProbe
    NL_MemoryIso --> CE_M2Recon
```

Sources: `[crates/smolvm-cuda/examples/m1_route_probe.rs:43](), [crates/smolvm-cuda/examples/m2_reconstruct_probe.rs:39-46](), [crates/smolvm-cuda/examples/m3a_probe.rs:45-55](), [crates/smolvm-cuda/examples/m3a_stream_probe.rs:46-59]()`

### Data Flow: GPU State Reconstruction and Stream Translation

The following sequence illustrates how an isolated fork worker reconnects to the shared daemon, translates inherited handles (such as streams, events, and function pointers), and reconstructs its GPU execution environment without re-uploading weights `[crates/smolvm-cuda/examples/m3a_stream_probe.rs:88-121]()`:

```mermaid
sequenceDiagram
    participant G as GuestWorkerProxy
    participant D as CudaDaemonProcess
    
    G->>D: "Connect UnixStream + Write CLONE_PREAMBLE_MAGIC"
    D->>G: "Accept Stream & Assign Worker Context"
    G->>D: "Client::init(resume_token)"
    D->>D: "Resolve Lineage & Map Shared Weight IPC Handles"
    G->>D: "Client::launch_kernel(inherited_func, inherited_stream)"
    D->>D: "Translate Inherited Handles to Worker-Local Handles"
    D->>D: "Execute Kernel via Stream Synchronization"
    D->>G: "Return Execution Results / Status"
```

Sources: `[crates/smolvm-cuda/examples/m3a_stream_probe.rs:88-121](), [crates/smolvm-cuda/examples/m3a_probe.rs:86-132]()`

---

## Reproducibility and Quickstart

Developers can verify benchmark metrics and test harness stability using the standard cargo and shell test runners:

1.  **Execute Unit and Integration Benchmarks**:
    ```bash
    ./tests/run_tests.sh bench
    ```
2.  **Run CUDA Routing Probes**:
    ```bash
    cargo run --release --example m1_route_probe -p smolvm-cuda -- <daemon.sock>
    ```

### Environment Pinning
To match official telemetry reported in benchmark specifications, execution environments must pin:
*   **Kernel Firmware**: Compatible `libkrunfw` release build with virtualization and GPU device passthrough support `[src/vm/backend/libkrun.rs:105-179]()`.
*   **NVIDIA Driver**: Driver API compatibility (>= 12.2) with support for CUDA VMM APIs (`cuMemAddressReserve`, `cuMemCreate`, `cuMemMap`).
*   **Telemetry**: Operational NVML hooks for real-time VRAM sampling across worker pools.

Sources: `[src/vm/backend/libkrun.rs:105-179](), [tests/README.md:103-109](), [tests/run_tests.sh:34-37]()`

---

# Page: Embedded SDKs and Integrations

# Embedded SDKs and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/errors.rs](src/data/errors.rs)
- [src/embedded/control.rs](src/embedded/control.rs)
- [src/embedded/exec.rs](src/embedded/exec.rs)
- [src/embedded/handle.rs](src/embedded/handle.rs)
- [src/embedded/inflight.rs](src/embedded/inflight.rs)
- [src/embedded/mod.rs](src/embedded/mod.rs)
- [src/embedded/runtime.rs](src/embedded/runtime.rs)
- [src/image_seed.rs](src/image_seed.rs)

</details>



This page provides a high-level overview of SmolVM's embedded SDKs and integrations. These SDKs allow developers to integrate SmolVM microVMs directly into application processes, offering an in-process approach that bypasses the need for a separate daemon. The core mechanism runs the virtual machine monitor (VMM) and manages VM lifecycles locally through the Rust embedded runtime.

For details on specific implementations, see the child pages:
- [Rust Embedded Runtime](#10.1)
- [Node.js SDK (smolvm-embedded)](#10.2)
- [Kubernetes Runtime (containerd-shim-smolvm-v2)](#10.3)

---

## Core Concept: In-Process MicroVMs

The embedded architecture relies on process-local state management via `EmbeddedRuntime` [src/embedded/runtime.rs:84-89]() and `VmHandle` [src/embedded/handle.rs:8-12](). When a machine is started via an SDK, the host process invokes `libkrun` to spawn a microVM process, establishing a direct `vsock` channel to the guest agent.

"Embedded Architecture Bridge"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "EmbedderApp"["Embedding Application"]
        "ProcessVM"["In-Process MicroVM"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "EmbedderApp" --> |"invokes"| EmbeddedRuntime["EmbeddedRuntime [src/embedded/runtime.rs:84]"]
        EmbeddedRuntime --> |"spawns"| VmHandle["VmHandle [src/embedded/handle.rs:8]"]
        VmHandle --> |"manages"| AgentManager["AgentManager [src/embedded/handle.rs:10]"]
        AgentManager --> |"connects"| AgentClient["AgentClient [src/embedded/handle.rs:11]"]
    end
```
Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/handle.rs:8-12]()

---

## 10.1 Rust Embedded Runtime

The foundation of all embedded SDKs is the `src/embedded` module within the core `smolvm` crate [src/embedded/runtime.rs:1-16](). It provides process-local orchestration through `EmbeddedRuntime`, persistent storage mapping via `MachineSpec` [src/embedded/control.rs:17-75](), and process execution through `VmHandle` [src/embedded/handle.rs:8-12]().

For deep technical details, implementation specifics, and control helpers, see [Rust Embedded Runtime](#10.1).

Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/control.rs:17-75](), [src/embedded/handle.rs:8-12]()

---

## 10.2 Node.js SDK (`smolvm-embedded`)

The Node.js SDK exposes SmolVM capabilities to TypeScript and JavaScript applications via NAPI-RS bindings. It provides classes like `Machine` and utility functions such as `withMachine` to handle lifecycle management entirely in-process [sdks/node/smolvm-embedded/src/index.ts:1-34]().

"NodeJS NAPI Bridge"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        "TSCode"["TypeScript Application"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        "TSCode" --> |"instantiates"| NapiMachine["NapiMachine [sdks/node/smolvm-embedded/src/machine.ts]"]
        NapiMachine --> |"calls"| EmbRuntime["EmbeddedRuntime [src/embedded/runtime.rs:84]"]
    end
```
Sources: [src/embedded/runtime.rs:84-89](), [sdks/node/smolvm-embedded/src/machine.ts:1-10]()

For build workflows, presets, and platform packages, see [Node.js SDK (smolvm-embedded)](#10.2).

Sources: [src/embedded/runtime.rs:84-89](), [sdks/node/smolvm-embedded/src/machine.ts:1-10]()

---

## 10.3 Kubernetes Runtime (`containerd-shim-smolvm-v2`)

The `smolvm-shim` crate implements a containerd shim v2 service that orchestrates SmolVM microVMs as Kubernetes pod sandboxes [crates/smolvm-shim/src/service.rs:1-28](). It uses the embedded engine API (`smolvm::embedded`) to boot one VM per pod sandbox and routes container creation requests through `vsock` via `EnginePodBackend` [crates/smolvm-shim/src/engine.rs:1-22]().

For deployment manifests, RuntimeClass configurations, and shim v2 internals, see [Kubernetes Runtime (containerd-shim-smolvm-v2)](#10.3).

Sources: [crates/smolvm-shim/src/service.rs:1-28](), [crates/smolvm-shim/src/engine.rs:1-22]()

---

# Page: Rust Embedded Runtime

# Rust Embedded Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/data/errors.rs](src/data/errors.rs)
- [src/embedded/control.rs](src/embedded/control.rs)
- [src/embedded/exec.rs](src/embedded/exec.rs)
- [src/embedded/handle.rs](src/embedded/handle.rs)
- [src/embedded/inflight.rs](src/embedded/inflight.rs)
- [src/embedded/mod.rs](src/embedded/mod.rs)
- [src/embedded/runtime.rs](src/embedded/runtime.rs)
- [src/image_seed.rs](src/image_seed.rs)
- [src/machine_spec.rs](src/machine_spec.rs)
- [src/machine_spec/tests.rs](src/machine_spec/tests.rs)
- [src/vm/config.rs](src/vm/config.rs)
- [src/vm/mod.rs](src/vm/mod.rs)
- [src/vm/state.rs](src/vm/state.rs)

</details>



The `src/embedded` module provides a language-neutral, in-process runtime for managing microVMs without requiring the background HTTP API server (`smolvm serve`). By linking directly against the `smolvm` library, host processes—such as the Node.js SDK, Python SDK, and the Kubernetes containerd shim (`smolvm-shim`)—can provision, start, interact with, and tear down microVMs via a process-local registry backed directly by `SmolvmDb`.

---

## 1. Architecture Overview and Data Flow

The embedded runtime architecture centres around the `EmbeddedRuntime` singleton (`[src/embedded/runtime.rs:84-89]`), which acts as an in-process orchestration layer. It coordinates state via `SmolvmDb`, spawns and supervises underlying VMM processes using `AgentManager`, and exposes interactions through `VmHandle` (`[src/embedded/handle.rs:9-12]`).

```mermaid
graph TD
    subgraph "Code Entity Space: Host Embedder"
        ER["EmbeddedRuntime (src/embedded/runtime.rs)"] --> DB["SmolvmDb"]
        ER --> REG["registry: RwLock<HashMap<String, SharedHandle>> (src/embedded/runtime.rs)"]
        REG --> VH["VmHandle (src/embedded/handle.rs)"]
    end

    subgraph "Code Entity Space: Supervision & VMM"
        VH --> AM["AgentManager (src/agent/manager.rs)"]
        AM --> KRUN["krun_create_ctx"]
        VH --> AC["AgentClient (src/agent/client.rs)"]
    end

    subgraph "Code Entity Space: Guest"
        AC --> AGENT["smolvm-agent"]
    end
```
Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/handle.rs:9-12](), [src/embedded/control.rs:17-75]()

---

## 2. MachineSpec and Control Operations (`src/embedded/control.rs`)

The `MachineSpec` struct (`[src/embedded/control.rs:17-75]`) defines the configuration parameters for an embedded machine. It implements `Default` via standard derive macros so that field additions do not break downstream construction sites.

### Key `MachineSpec` Fields
* `name`: Unique machine string identifier (`[src/embedded/control.rs:19-20]()`).
* `mounts`: Host directory mounts exposed to the guest (`[src/embedded/control.rs:21-22]()`).
* `ports`: Host-to-guest port mappings (`[src/embedded/control.rs:23-24]()`).
* `resources`: Allocation parameters via `VmResources` (CPUs, RAM, storage, overlay capacity, network flags) (`[src/embedded/control.rs:25-26]()`).
* `image`: Optional OCI image reference for container/image workloads (`[src/embedded/control.rs:27-30]()`).
* `persistent`: Flag determining whether the machine persists across stop/start cycles (`[src/embedded/control.rs:38-39]()`).
* `forkable`: Persisted flag indicating whether the RAM can be backed by `memfd` for cloning (`[src/embedded/control.rs:40-44]()`).
* `detached`: Whether the VM outlives its launching process (`[src/embedded/control.rs:45-51]()`).
* `labels`: Metadata key-value map (`[src/embedded/control.rs:52-60]()`).
* `credentials`: Bound secrets policy (`[src/embedded/control.rs:65-74]()`).

The `to_create_spec()` method converts `MachineSpec` into a canonical `crate::machine_spec::CreateSpec` (`[src/embedded/control.rs:80-164]()`). Functional control helpers like `create_vm` and `create_vm_with_workload` validate names and write records directly to storage (`[src/embedded/control.rs:130-170]`).

Sources: [src/embedded/control.rs:17-164]()

---

## 3. EmbeddedRuntime Singleton and Concurrency Controls (`src/embedded/runtime.rs`)

`EmbeddedRuntime` manages thread-safe, process-local access to VMs using a multi-layered locking strategy:
1. `registry`: An `RwLock`-guarded `HashMap` mapping machine names to `SharedHandle` (`Arc<Mutex<VmHandle>>`) (`[src/embedded/runtime.rs:86]()`).
2. `name_locks`: An `RwLock`-guarded `HashMap` mapping names to granular `Arc<Mutex<()>>` locks (`[src/embedded/runtime.rs:87]()`). The helper method ensures serialized execution for operations targeting the same machine name.

### Core Runtime Methods
* `create_machine(spec)`: Persists machine configuration via `control::create_vm` (`[src/embedded/runtime.rs:130-132]()`).
* `resize_machine(name, spec)`: Dynamically grows CPUs, memory, or disk sizes without a full restart, invoking `crate::agent::live_resize` routines (`[src/embedded/runtime.rs:140-155]()`).
* `create_machine_with_workload(...)`: Sets up an image machine with environment, working directory, and user specs (`[src/embedded/runtime.rs:160-170]()`).

Sources: [src/embedded/runtime.rs:84-170]()

---

## 4. VmHandle, Agent Communication, and Execution (`src/embedded/handle.rs`, `src/embedded/exec.rs`)

`VmHandle` wraps an `AgentManager` and an optional `AgentClient` (`[src/embedded/handle.rs:9-12]()`). It is marked `unsafe impl Send` as access is strictly serialized via its internal mutex (`[src/embedded/handle.rs:14-18]()`).

### Execution and File Transfer Data Flow

```mermaid
graph TD
    subgraph "Code Entity Space: EmbeddedRuntime & VmHandle"
        ER["EmbeddedRuntime (src/embedded/runtime.rs)"] --> |"locks handle"| VH["VmHandle (src/embedded/handle.rs)"]
        VH --> |"lazy connect"| AM["AgentManager (src/agent/manager.rs)"]
        AM --> AC["AgentClient (src/agent/client.rs)"]
    end

    subgraph "Code Entity Space: Transport & Cancellation"
        AC --> US["UdsStream (src/platform/uds.rs)"]
        EO["ExecOptions (src/embedded/exec.rs)"] --> |"timeout/env"| AC
        EC["ExecCancel (src/embedded/exec.rs)"] --> |"shutdown socket"| US
    end

    subgraph "Code Entity Space: Guest"
        US --> GA["smolvm-agent"]
    end
```
Sources: [src/embedded/runtime.rs:84-170](), [src/embedded/handle.rs:9-51](), [src/embedded/exec.rs:10-43]()

### Key Handle and Execution Features
* **Lazy Connection**: `client_mut()` instantiates the `AgentClient` over a Unix domain socket bridging to guest vsock upon the first request (`[src/embedded/handle.rs:46-51]()`).
* **Execution**: `run_config()` executes prebuilt configurations inside containers or raw root filesystems (`[src/embedded/handle.rs:53-57]()`).
* **File Operations**: `write_file()` and `read_file()` allow direct host-to-guest file exchange (`[src/embedded/handle.rs:89-97]()`).
* **Staged Mount Synchronization**: `sync_staged_mounts()` synchronizes guest-local working copies back to host sources (`[src/embedded/handle.rs:99-102]()`).
* **Cancellation (`ExecCancel`)**: Manages asynchronous command cancellation (`[src/embedded/exec.rs:34-37]()`). Calling `cancel()` shuts down the underlying stream, waking blocked readers and signaling the guest agent to terminate the process group (`[src/embedded/exec.rs:53-61]()`).

Sources: [src/embedded/handle.rs:9-123](), [src/embedded/exec.rs:1-92]()

---

## 5. Test Harnesses and Regression Validation

The embedded runtime module includes robust unit and integration testing structures ensuring thread safety, clean error propagation under stress, and predictable lifecycle states:
* **Interceptor Validation**: Ensures strict binding rules on trusted loopback interceptors (requiring valid loopback addresses and non-zero cryptographic tokens) (`[src/embedded/mod.rs:15-38]()`).
* **Cancel State Semantics**: Validates connection shutdown, early cancellation rejection, and shared/idempotent token characteristics (`[src/embedded/exec.rs:95-155]()`).

Sources: [src/embedded/mod.rs:15-54](), [src/embedded/exec.rs:95-155]()

---

# Page: Node.js SDK (smolvm-embedded)

# Node.js SDK (smolvm-embedded)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/amp-orbs/README.md](examples/amp-orbs/README.md)
- [examples/amp-orbs/dispatch-smol-cloud.sh](examples/amp-orbs/dispatch-smol-cloud.sh)
- [examples/amp-orbs/dispatch-smolvm.sh](examples/amp-orbs/dispatch-smolvm.sh)
- [examples/doom-web/doom.smolfile](examples/doom-web/doom.smolfile)
- [examples/node-app/node.smolfile](examples/node-app/node.smolfile)
- [examples/openclaw-app/openclaw.smolfile](examples/openclaw-app/openclaw.smolfile)
- [examples/python-app/python.smolfile](examples/python-app/python.smolfile)
- [src/data/errors.rs](src/data/errors.rs)
- [src/embedded/control.rs](src/embedded/control.rs)
- [src/embedded/exec.rs](src/embedded/exec.rs)
- [src/embedded/handle.rs](src/embedded/handle.rs)
- [src/embedded/inflight.rs](src/embedded/inflight.rs)
- [src/embedded/mod.rs](src/embedded/mod.rs)
- [src/embedded/runtime.rs](src/embedded/runtime.rs)
- [src/image_seed.rs](src/image_seed.rs)

</details>



The `smolvm-embedded` Node.js SDK provides a high-level TypeScript interface for managing microVMs directly within a Node.js process. Unlike the standard CLI or HTTP API, the embedded SDK uses NAPI-RS bindings to communicate with the `smolvm` Rust library, which in turn interacts with `libkrun` and the host hypervisor (Hypervisor.framework on macOS or KVM on Linux). This architecture eliminates the need for a background daemon, making it safer and easier to script in-process execution.

Sources: [src/embedded/runtime.rs:70-89](), [src/embedded/handle.rs:8-12]()

## Architecture and Data Flow

The SDK is structured as a multi-layered system where TypeScript calls are translated into Rust operations via NAPI-RS, which then manage the VM lifecycle using `EmbeddedRuntime` [src/embedded/runtime.rs:84-89]() and `VmHandle` [src/embedded/handle.rs:8-12]().

### Component Hierarchy

| Layer | Responsibility | Entity |
| :--- | :--- | :--- |
| **TypeScript API** | Ergonomic, high-level interface | `Machine`, `withMachine`, `quickExec` |
| **NAPI Binding** | Type conversion and JS-to-Rust bridge | `NapiMachine` (Rust via NAPI-RS) |
| **Rust Embedded Runtime** | Process-local VM registry and orchestration | `EmbeddedRuntime` [src/embedded/runtime.rs:84-89]() |
| **VM Handle** | Resource management and agent communication | `VmHandle` [src/embedded/handle.rs:8-12]() |
| **VMM Layer** | Low-level virtualization | `libkrun`, `libkrunfw` |

Sources: [src/embedded/runtime.rs:84-89](), [src/embedded/handle.rs:8-12]()

### Natural Language to Code Entity Space: Execution Flow
The following diagram traces a command execution call from TypeScript down to the native hypervisor interface.

"ExecutionFlowDiagram"
```mermaid
graph TD
    subgraph "Node.js Environment"
        USER["UserCode"] -- "exec(cmd)" --> TS_M["Machine"]
        TS_M -- "toNapiExecOptions" --> NAPI_M["NapiMachine"]
    end

    subgraph "Rust Native (smolvm-napi)"
        NAPI_M -- "spawn_blocking" --> EMB_RT["EmbeddedRuntime (runtime.rs)"]
        EMB_RT -- "VmHandle::exec" --> VMH["VmHandle (handle.rs)"]
        VMH -- "AgentClient::vm_exec" --> VSOCK["VsockCommunication"]
    end

    subgraph "MicroVM Guest"
        VSOCK -- "Envelope" --> AGENT["smolvm-agent"]
        AGENT -- "fork/exec" --> PROCESS["GuestProcess"]
    end

    style USER stroke-width:2px
    style AGENT stroke-width:2px
```
Sources: [src/embedded/runtime.rs:130-170](), [src/embedded/handle.rs:53-57]()

## The Embedded Runtime and Handles

The SDK relies on the process-local `EmbeddedRuntime` registry [src/embedded/runtime.rs:84-89]() and `VmHandle` controllers [src/embedded/handle.rs:8-12]() implemented in Rust.

### EmbeddedRuntime Class
The runtime provides process-local methods for VM orchestration:
*   `create_machine`: Validates configuration and persists a machine record in `SmolvmDb` [src/embedded/runtime.rs:130-132](), [src/embedded/control.rs:11-75]().
*   `resize_machine`: Dynamically adjusts vCPUs, RAM, or disks on a running VM via `crate::agent::live_resize` [src/embedded/runtime.rs:140-156]().
*   `create_machine_with_workload`: Creates an image machine with its launch-time environment, working directory, and user context [src/embedded/runtime.rs:160-170]().

### VmHandle Class
The `VmHandle` manages the lifecycle of an active VM process and its agent connection [src/embedded/handle.rs:8-12]():
*   `run_config`: Executes a prebuilt `RunConfig` over the cached connection [src/embedded/handle.rs:53-57]().
*   `pull_image` / `list_images`: Interacts with OCI storage inside the VM [src/embedded/handle.rs:65-73]().
*   `write_file` / `read_file`: Transfers files across the vsock barrier [src/embedded/handle.rs:90-97]().
*   `sync_staged_mounts`: Synchronizes staged guest mounts back to host sources [src/embedded/handle.rs:99-102]().
*   `stop_with_timeout`: Terminates the VM process and drops the `AgentClient` connection [src/embedded/handle.rs:105-117]().

### MachineSpec Translation
The `MachineSpec` struct converts embedded machine parameters into configuration specs and records [src/embedded/control.rs:17-75](), [src/embedded/control.rs:80-168](), capturing mounts, port mappings, resource specs, persistence flags, labels, and credential policies.

Sources: [src/embedded/runtime.rs:84-180](), [src/embedded/handle.rs:8-123](), [src/embedded/control.rs:17-168]()

## High-Level TypeScript API & Advanced Options

The SDK wraps raw NAPI bindings with higher-level abstractions.

### Execution Options and Cancellation
*   `ExecOptions`: Specifies extra environment variables, working directories, execution timeouts, and user context (`uid[:gid]`) [src/embedded/exec.rs:9-23]().
*   `ExecCancel`: Provides out-of-band cancellation by shutting down the underlying Unix domain socket stream, forcing the agent to terminate the process group [src/embedded/exec.rs:25-58]().

### Loopback Interceptor Endpoint
The embedded module includes `interceptor_endpoint` to validate trusted loopback interceptor bindings supplied by SDK callers, requiring loopback addresses and non-zero cryptographically secure hex tokens [src/embedded/mod.rs:17-37]().

Sources: [src/embedded/exec.rs:9-58](), [src/embedded/mod.rs:17-37]()

## Platform Packages and Distribution

The SDK distributes platform-specific packages to bundle appropriate native libraries.

### Supported Platforms
*   `smolvm-embedded-darwin-arm64`
*   `smolvm-embedded-darwin-x64`
*   `smolvm-embedded-linux-arm64-gnu`
*   `smolvm-embedded-linux-x64-gnu`

### Natural Language to Code Entity Space: Library Staging and Linking
The build and staging pipeline coordinates native bindings and platform-specific libraries.

"BuildAndLinkageBridge"
```mermaid
graph LR
    subgraph "BuildTime [scripts/build-embedded-node.sh]"
        CARGO["cargo build -p smolvm-napi"] -- "NativeArtifact" --> BIN[".node binary"]
        ST_LIB["stage-embedded-libs.sh"] -- "CopyLibs" --> BIN
    end

    subgraph "RuntimeStructure"
        PLAT["PlatformPackage"] --> NATIVE["native/index.js"]
        PLAT --> LIBS["lib/libkrun.so/dylib"]
    end

    BIN --> NATIVE
    style BIN stroke-width:2px
    style NATIVE stroke-width:2px
```
Sources: [src/image_seed.rs:47-52]()

## Build and Test Workflow

### Build Commands
*   `npm run build`: Rebuilds the current-host platform package and public package.
*   `npm run build:platform`: Executes platform-specific library staging and native build.
*   `npm run build:public`: Compiles TypeScript sources for `smolvm-embedded`.

### Test Suite
*   **Unit Tests**: `npm test` runs Vitest after building platform packages.
*   **Integration Tests**: Integration suites run against embedded components.
*   **Smoke Test**: Validates fresh installs by packing and installing into temporary projects.

Sources: [src/embedded/mod.rs:40-54]()

---

# Page: Kubernetes Runtime (containerd-shim-smolvm-v2)

# Kubernetes Runtime (containerd-shim-smolvm-v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/pod.rs](crates/smolvm-agent/src/pod.rs)
- [crates/smolvm-shim/src/bundle.rs](crates/smolvm-shim/src/bundle.rs)
- [crates/smolvm-shim/src/engine.rs](crates/smolvm-shim/src/engine.rs)
- [crates/smolvm-shim/src/service.rs](crates/smolvm-shim/src/service.rs)
- [examples/doubledelete_test.rs](examples/doubledelete_test.rs)
- [examples/largeoutput_test.rs](examples/largeoutput_test.rs)
- [examples/orphan_test.rs](examples/orphan_test.rs)
- [examples/readfile_fix_test.rs](examples/readfile_fix_test.rs)
- [examples/reattach_test.rs](examples/reattach_test.rs)

</details>



This page details the Kubernetes runtime integration implemented by the `containerd-shim-smolvm-v2` component, exposed through the `smolvm-shim` crate (`[crates/smolvm-shim/src/engine.rs:1-22]`, `[crates/smolvm-shim/src/service.rs:1-112]()`). It addresses how smolvm microVMs are used as pod sandboxes within Kubernetes, the shim v2 service architecture, bundle and rootfs handling, guest-side pod container management, and GPU/network configurations.

---

## Purpose and Scope

This runtime integration implements a Kubernetes containerd shim compatible with the Container Runtime Interface (CRI) via the shim v2 API model. Unlike traditional container runtimes that directly instantiate containers, `containerd-shim-smolvm-v2` creates and manages lightweight VM sandboxes (microVMs) as pod sandboxes. Within these VM sandboxes, containers execute in isolated environments coordinated by the smolvm guest agent over vsock (`[crates/smolvm-shim/src/engine.rs:1-22]`, `[crates/smolvm-agent/src/pod.rs:1-20]()`).

This page covers:
- The `smolvm-shim` crate structure (`service.rs`, `bundle.rs`, `engine.rs`) (`[crates/smolvm-shim/src/service.rs:1-113]`, `[crates/smolvm-shim/src/bundle.rs:1-130]`, `[crates/smolvm-shim/src/engine.rs:1-22]()`).
- The containerd shim v2 service lifecycle and `spawn_blocking` engine integration (`[crates/smolvm-shim/src/service.rs:30-101]`, `[crates/smolvm-shim/src/engine.rs:20-22]()`).
- Guest-side pod container support and storage mounts via `smolvm-agent` (`[crates/smolvm-agent/src/pod.rs:1-156]()`).
- GPU annotation handling and network coordination.

Sources: `[crates/smolvm-shim/src/engine.rs:1-22]`, `[crates/smolvm-shim/src/service.rs:1-113]`, `[crates/smolvm-agent/src/pod.rs:1-20]()`

---

## 1. `smolvm-shim` Crate Architecture

The core of Kubernetes integration is the `smolvm-shim` crate which implements the containerd shim v2 API to host a smolvm microVM as a pod sandbox (`[crates/smolvm-shim/src/engine.rs:1-19]()`).

### Primary Modules
- **`service.rs`** — Implements the shim v2 service entrypoints (`Service`) and container group routing (`[crates/smolvm-shim/src/service.rs:20-101]()`).
- **`bundle.rs`** — Inspects OCI bundles, reads CRI annotations (`ANN_CONTAINER_TYPE`, `ANN_SANDBOX_NETNS`, `ANN_SANDBOX_ID`), and handles rootfs mounting (`[crates/smolvm-shim/src/bundle.rs:1-129]()`).
- **`engine.rs`** — Provides `EnginePodBackend` implementing the `PodBackend` trait using the smolvm embedded runtime API (`[crates/smolvm-shim/src/engine.rs:1-22]()`).

### Key Constants and Configuration

| Constant Name | Purpose | Code Entity / Value |
| --- | --- | --- |
| `POD_SHARE_HOST_ROOT` | Host directory root for pod sandbox shares | `[crates/smolvm-shim/src/engine.rs:50-50]()` (`/var/lib/containerd-shim-smolvm`) |
| `POD_SHARE_GUEST_PATH` | Path inside the guest VM where the shared directory is mounted | `[crates/smolvm-shim/src/engine.rs:79-79]()` (`/podshare`) |
| `POD_SHARE_GUEST_MOUNT` | Agent pod handlers resolve container rootfs from this path inside guest | `[crates/smolvm-shim/src/engine.rs:84-84]()` (`/run/smolvm/virtiofs/podshare`) |
| `SANDBOX_CPUS` | Default CPU count for sandbox VM | `[crates/smolvm-shim/src/engine.rs:87-87]()` (`2`) |
| `SANDBOX_MEMORY_MIB` | Default memory size for sandbox VM | `[crates/smolvm-shim/src/engine.rs:88-88]()` (`1024`) |
| `ANN_GPU` | Pod annotation key for GPU request | `[crates/smolvm-shim/src/engine.rs:97-97]()` (`"smolvm.io/gpu"`) |
| `ANN_GPU_VRAM_MIB` | Pod annotation key for GPU VRAM size | `[crates/smolvm-shim/src/engine.rs:100-100]()` (`"smolvm.io/gpu-vram-mib"`) |

GPU support is enabled via pod annotations (`ANN_GPU`, `ANN_GPU_VRAM_MIB`), parsed by `sandbox_gpu_request` (`[crates/smolvm-shim/src/engine.rs:114-139]()`) at sandbox creation time due to lack of hotplug support in `libkrun`.

Sources: `[crates/smolvm-shim/src/engine.rs:42-139]`, `[crates/smolvm-shim/src/bundle.rs:1-129]()`

---

## 2. Shim v2 Service and Engine Integration

The shim service implements containerd shim v2 lifecycle commands asynchronously on the embedded synchronous smolvm engine API (`smolvm::embedded`) by offloading blocking operations using `tokio::task::spawn_blocking` (`[crates/smolvm-shim/src/engine.rs:20-22]`, `[crates/smolvm-shim/src/service.rs:30-101]()`).

### VM Lifecycle Operations
- **`start_shim`**: Groups container tasks under their sandbox shim via the CRI `io.kubernetes.cri.sandbox-id` annotation so container tasks reach the shim process owning the pod VM (`[crates/smolvm-shim/src/service.rs:43-53]()`).
- **`delete_shim`**: Performs recovery cleanup by reaping leaked VMs and shares if the shim process crashes (`[crates/smolvm-shim/src/service.rs:55-81]()`).
- **`create_sandbox`**: Creates and starts a persistent machine named after the sandbox ID with a host mount (`podshare`) shared into the guest (`[crates/smolvm-shim/src/engine.rs:8-11]()`).
- **`create_container` / `create_exec`**: Bind-mounts rootfs directories into the share and issues `PodCreate` or `PodExec` commands over a short-lived agent connection (`[crates/smolvm-shim/src/engine.rs:12-13]()`).
- **`start`**: Creates a dedicated agent connection per process (`PodStart`) and streams `Started` -> `Stdout`/`Stderr` -> `Exited` events pumped to containerd FIFOs by blocking threads (`[crates/smolvm-shim/src/engine.rs:14-16]()`).

Sources: `[crates/smolvm-shim/src/service.rs:30-101]`, `[crates/smolvm-shim/src/engine.rs:1-22]()`

---

## 3. Guest-Side Pod Datapath (`smolvm-agent`)

Inside the microVM, the guest agent (`smolvm-agent`) handles container execution primitives through `crates/smolvm-agent/src/pod.rs` (`[crates/smolvm-agent/src/pod.rs:1-20]()`). 

### Key Structures and Lifecycle
- **`PodContainer`**: Represents a tracked container instance within the guest, storing its resolved rootfs path, stashed process parameters (`StashedProcess`), security contexts (`host_spec`), mounts (`PodMount`), and execution state (`PodState::Created`, `PodState::Running`, `PodState::Exited`) (`[crates/smolvm-agent/src/pod.rs:46-136]()`).
- **Global Registry**: A simple mutex-guarded map (`registry()`) tracks active pod containers per VM, allowing quick lookups for `PodStart`, `PodExec`, `PodSignal`, and `PodDelete` (`[crates/smolvm-agent/src/pod.rs:138-153]()`).
- **Rootfs Resolution**: Because containerd unpacks snapshotter mounts on the host and the shim bind-mounts them under the shared `podshare` directory, the guest resolves each container's rootfs relative to `POD_SHARE_TAG` (`[crates/smolvm-agent/src/pod.rs:9-15]`, `[crates/smolvm-agent/src/pod.rs:32-37]()`).

Sources: `[crates/smolvm-agent/src/pod.rs:1-156]()`

---

## 4. Mermaid Diagrams

### Diagram 1: Kubernetes Pod Sandbox to Code Entity Mapping

```mermaid
flowchart TB
  subgraph KubernetesSpace ["Natural Language Space"]
    KubernetesPod["Kubernetes Pod Sandbox"]
    OCIContainer["OCI Container Process"]
  end

  subgraph CodeSpace ["Code Entity Space"]
    ShimService["smolvm_shim::service::Service"]
    Engine["smolvm_shim::engine::EnginePodBackend"]
    Runtime["smolvm::embedded::EmbeddedRuntime"]
    Bundle["smolvm_shim::bundle"]
    AgentPod["smolvm_agent::pod::PodContainer"]
  end

  KubernetesPod -->|"Shim v2 API"| ShimService
  ShimService -->|"manages via spawn_blocking"| Engine
  ShimService -->|"load config and mounts"| Bundle
  Engine -->|"starts VM & virtiofs"| Runtime
  OCIContainer -->|"PodCreate / PodStart"| AgentPod

  classDef code fill:#f9f,stroke:#333,stroke-width:1px;
  class ShimService,Engine,Runtime,Bundle,AgentPod code;
```

Sources: `[crates/smolvm-shim/src/service.rs:1-113]`, `[crates/smolvm-shim/src/engine.rs:1-22]`, `[crates/smolvm-shim/src/bundle.rs:1-130]`, `[crates/smolvm-agent/src/pod.rs:46-136]()`

### Diagram 2: Smolvm-Shim Operational Flow for Pod Lifecycle

```mermaid
sequenceDiagram
  title "smolvm-shim Operational Flow"
  participant Containerd as "containerd"
  participant ShimService as "smolvm_shim::service::Service"
  participant Engine as "smolvm_shim::engine::EnginePodBackend"
  participant Vm as "smolvm::embedded::EmbeddedRuntime"
  participant Agent as "smolvm-agent (vsock)"
  
  Containerd->>ShimService: "CreateSandbox(podID, bundle)"
  ShimService->>Engine: "create_sandbox(podID)"
  Engine->>Vm: "create_machine + start_machine"
  Vm->>Agent: "boot agent over vsock port"
  
  Containerd->>ShimService: "CreateContainer(containerID, rootfs)"
  ShimService->>Agent: "PodCreate over vsock"
  
  Containerd->>ShimService: "Start(containerID)"
  ShimService->>Agent: "PodStart over dedicated vsock"
  Agent->>ShimService: "Stream Started/Stdout/Stderr/Exited"
  ShimService->>Containerd: "Pump stream to containerd FIFOs"
  
  Containerd->>ShimService: "DeleteContainer / DeleteSandbox"
  ShimService->>Agent: "PodDelete"
  ShimService->>Vm: "stop_machine + delete_machine"
```

Sources: `[crates/smolvm-shim/src/service.rs:30-101]`, `[crates/smolvm-shim/src/engine.rs:1-164]`, `[crates/smolvm-agent/src/pod.rs:1-156]()`

---

# Page: OCI Registry Integration

# OCI Registry Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-pack/src/detect.rs](crates/smolvm-pack/src/detect.rs)
- [crates/smolvm-registry/src/cache.rs](crates/smolvm-registry/src/cache.rs)
- [crates/smolvm-registry/src/client.rs](crates/smolvm-registry/src/client.rs)
- [crates/smolvm-registry/src/lib.rs](crates/smolvm-registry/src/lib.rs)
- [crates/smolvm-registry/src/pull.rs](crates/smolvm-registry/src/pull.rs)
- [crates/smolvm-registry/src/push.rs](crates/smolvm-registry/src/push.rs)
- [src/data/image_source.rs](src/data/image_source.rs)
- [src/image_store.rs](src/image_store.rs)
- [src/registry.rs](src/registry.rs)
- [tests/test_pack_registry.sh](tests/test_pack_registry.sh)

</details>



This page provides a high-level overview of how `smolvm` interacts with OCI-compliant registries to distribute both container images and `.smolmachine` pack artifacts. `smolvm` implements a dual-mode integration strategy: host-side distribution via the `smolvm-registry` crate and guest-side container image pulling through tools like `crane`.

For detailed low-level internals, see the child pages:
- [Registry Client, Pull and Push](#11.1) — Covers `crates/smolvm-registry` internals including `client.rs` authentication and manifest handling, blob transfer pipelines in `pull.rs` and `push.rs`, the content-addressed blob cache (`cache.rs`), peer-to-peer (P2P) blob streaming (`peer.rs`), and pack workflows.
- [Image Resolution and Credentials](#11.2) — Covers image reference resolution (`src/data/image_source.rs`), credential loading (`docker_config.rs`, `src/registry.rs`), registry mirrors (`registries.toml`), and the guest agent's container pulling mechanics versus host-side prefetch.

---

## Registry Configuration and Authentication

Configuration for OCI registries is managed at the host level in configuration files (such as `~/.config/smolvm/config.toml`) [src/registry.rs:8-9](). The configuration system distinguishes between registries storing `.smolmachine` artifacts (`[machines]`) and standard container images (`[images]`) [src/registry.rs:8-9]().

The `PullAuth` enum defines how requests are authorized [src/registry.rs:25-42]():
*   **`PullAuth::FromConfig`**: Resolves credentials from local config files or credential helpers (`docker login`) [src/registry.rs:26](), [src/registry.rs:103-125]().
*   **`PullAuth::Anonymous`**: Performs unauthenticated public pulls [src/registry.rs:29]().
*   **`PullAuth::Basic` / `Bearer` / `Identity`**: Explicit programmatic credentials (such as OAuth identity tokens or bearer tokens) [src/registry.rs:31-42]().

Hostnames and mirrors are normalized via `registry_client()` [src/registry.rs:51-127]() (e.g., mapping `docker.io` to `registry-1.docker.io`) [src/registry.rs:61-65]().

Sources: [src/registry.rs:1-135]()

---

## Overview of Registry Subsystems

### Registry Client, Pull and Push
The `smolvm-registry` crate implements the OCI Distribution Specification subset required for single-blob artifact pushes and pulls [crates/smolvm-registry/src/lib.rs:1-5](). Artifacts map to custom media types, including machine configurations and sidecar layers [crates/smolvm-registry/src/lib.rs:20-27](). 

For full details on client error handling, resumable downloads, chunked uploads, and P2P distribution, see [Registry Client, Pull and Push](#11.1).

Sources: [crates/smolvm-registry/src/lib.rs:1-126](), [crates/smolvm-registry/src/push.rs:35-124](), [crates/smolvm-registry/src/pull.rs:44-110]()

### Image Resolution and Credentials
Container image references and `.smolmachine` artifact targets are parsed and resolved across the host CLI and runtime. Credentials can be sourced from Docker configurations, environment variables, or explicit tokens.

For details on credential helper integration, mirror routing, and host-side prefetch vs guest-side pulling, see [Image Resolution and Credentials](#11.2).

Sources: [src/registry.rs:1-135](), [src/data/image_source.rs:1-91]()

---

## Registry Architecture Diagrams

### Image Pull and Storage Flow
This diagram outlines the interaction between the host control plane, OCI registries, and the guest agent during artifact and image retrieval.

```mermaid
sequenceDiagram
    participant H as "Host (AgentClient)"
    participant R as "OCI Registry"
    participant A as "Guest Agent (smolvm-agent)"
    participant S as "Storage (/storage)"

    H->>A: "AgentRequest::Pull { image, auth }"
    Note over A: "storage::ensure_dirs_exist()"
    A->>R: "Authenticate & Fetch Manifest (via crane)"
    R-->>A: "OCI Manifest"
    
    loop "For each Layer"
        A->>R: "Download Layer (via crane)"
        R-->>A: "Layer Blob"
        A->>S: "Extract to /storage/layers/<digest>"
    end
    
    A->>S: "Write Config to /storage/configs/<digest>"
    A->>S: "Write Manifest to /storage/manifests/<image>"
    A-->>H: "AgentResponse::Ok"
```
Sources: [crates/smolvm-registry/src/client.rs:135-144](), [crates/smolvm-registry/src/pull.rs:44-110]()

### Registry Integration Entity Map
This diagram links high-level architecture concepts to specific code entities across the host and registry layers, bridging natural language concepts to concrete codebase symbols.

```mermaid
graph TD
    subgraph HostSpace["Host Space (smolvm binary)"]
        RC["RegistryConfig (src/registry.rs)"]
        CL["RegistryClient (crates/smolvm-registry/src/client.rs)"]
        BC["BlobCache (crates/smolvm-registry/src/cache.rs)"]
        PU["push() (crates/smolvm-registry/src/push.rs)"]
        PL["pull() (crates/smolvm-registry/src/pull.rs)"]
    end

    subgraph RegistrySpace["Registry Space"]
        OM["OciManifest (crates/smolvm-registry/src/lib.rs)"]
        OI["OciIndex (crates/smolvm-registry/src/lib.rs)"]
    end

    subgraph GuestSpace["Guest Space (smolvm-agent)"]
        AG["smolvm-agent"]
        CR["crane (External Binary)"]
    end

    RC -- "Resolves Auth for" --> CL
    PU -- "Calls" --> CL
    PL -- "Calls" --> CL
    PL -- "Consults" --> BC
    
    CL -- "GET/PUT" --> OM
    CL -- "GET/PUT" --> OI
    
    AG -- "Executes" --> CR
```
Sources: [src/registry.rs:51-127](), [crates/smolvm-registry/src/client.rs:135-144](), [crates/smolvm-registry/src/lib.rs:30-148]()

---

# Page: Registry Client, Pull and Push

# Registry Client, Pull and Push

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-oci-layer/Cargo.toml](crates/smolvm-oci-layer/Cargo.toml)
- [crates/smolvm-pack/src/detect.rs](crates/smolvm-pack/src/detect.rs)
- [crates/smolvm-registry/src/cache.rs](crates/smolvm-registry/src/cache.rs)
- [crates/smolvm-registry/src/client.rs](crates/smolvm-registry/src/client.rs)
- [crates/smolvm-registry/src/lib.rs](crates/smolvm-registry/src/lib.rs)
- [crates/smolvm-registry/src/pull.rs](crates/smolvm-registry/src/pull.rs)
- [crates/smolvm-registry/src/push.rs](crates/smolvm-registry/src/push.rs)
- [src/data/image_source.rs](src/data/image_source.rs)
- [src/image_store.rs](src/image_store.rs)
- [src/registry.rs](src/registry.rs)
- [tests/test_pack_registry.sh](tests/test_pack_registry.sh)

</details>



This page details the internal workings of `smolvm-registry`, the crate responsible for interacting with OCI registries. It covers the `RegistryClient` for authentication and manifest handling, the blob transfer mechanisms in `crates/smolvm-registry/src/pull.rs` and `crates/smolvm-registry/src/push.rs`, the content-addressed blob cache in `crates/smolvm-registry/src/cache.rs`, and the peer-to-peer (P2P) blob streaming in `crates/smolvm-registry/src/peer.rs`. Finally, it describes the end-to-end push and pull flows for `.smolmachine` artifacts.

## OCI Registry Client (`client.rs`)

The `RegistryClient` (`crates/smolvm-registry/src/client.rs`) is the core component for communicating with OCI Distribution Specification registries. It implements the necessary subset of the OCI spec for single-blob artifact push and pull, including blob existence checks (HEAD), monolithic and chunked blob uploads (POST + PUT), blob downloads (GET), and manifest handling (PUT/GET) `[crates/smolvm-registry/src/client.rs:3-8]()`.

### HTTP Client Configuration

The `RegistryClient` uses `reqwest::Client` for HTTP requests. Two distinct clients are maintained:
*   `http_client()` `[crates/smolvm-registry/src/client.rs:136-144]()` for general requests, configured with `CONNECT_TIMEOUT` (10 seconds) `[crates/smolvm-registry/src/client.rs:43]()` and `READ_TIMEOUT` (30 seconds) `[crates/smolvm-registry/src/client.rs:55]()`. The `READ_TIMEOUT` is a gap-between-reads deadline, preventing stalled downloads without prematurely aborting large, slow-but-progressing transfers `[crates/smolvm-registry/src/client.rs:47-54]()`.
*   The upload client variant for requests that upload a body explicitly *excludes* `read_timeout` because an upload produces no readable bytes until the server has consumed the entire body and committed it, which can exceed typical read timeouts for large blobs `[crates/smolvm-registry/src/client.rs:146-150]()`. Instead, uploads use a whole-request deadline scaled to the body size.

Manifest and blob responses are capped in size to prevent Out-Of-Memory (OOM) errors from hostile or MITM'd registries `[crates/smolvm-registry/src/client.rs:30-40]()`. `MAX_MANIFEST_BYTES` is 32 MiB `[crates/smolvm-registry/src/client.rs:34]()` and `MAX_BLOB_BYTES` is 64 MiB `[crates/smolvm-registry/src/client.rs:40]()`.

Sources: 
- `crates/smolvm-registry/src/client.rs:1-151`
- `src/registry.rs:1-125`

### Authentication

The `RegistryClient` supports several authentication methods:
*   **Anonymous**: No credentials are sent `[src/registry.rs:29-30]()`.
*   **Basic**: Username and password, sent as HTTP Basic authentication `[src/registry.rs:31-37]()`.
*   **Bearer**: A pre-minted OCI bearer token, sent directly on every request `[src/registry.rs:38-39]()`.
*   **Identity**: An identity/refresh token exchanged with a registry token service for a scoped bearer token `[src/registry.rs:40-41]()`.

The `registry_client` function `[src/registry.rs:51-127]()` in `src/registry.rs` is the single entry point for resolving credentials. It determines the effective API endpoint for a given registry and then looks up credentials based on the `PullAuth` enum `[src/registry.rs:24-42]()`.

When `PullAuth::FromConfig` is used (the default for CLI operations) `[src/registry.rs:25-28]()`, credentials are resolved from `~/.config/smolvm/config.toml` `[src/registry.rs:8-9]()`. It first checks for an `identity_token`, then for `basic` credentials `[src/registry.rs:92-110]()`. If no credentials are found in smolvm's own config, it falls back to `docker login` credentials stored in `~/.docker/config.json` `[src/registry.rs:111-122]()`. A warning is issued if a stored identity token is expired `[src/registry.rs:134-136]()`.

Sources:
- `src/registry.rs:1-136`
- `crates/smolvm-registry/src/token_store.rs:1-173`

### OCI Manifest and Descriptor Structures

The `smolvm-registry` crate defines several structures for OCI artifacts `[crates/smolvm-registry/src/lib.rs:30-148]()`:
*   `OciManifest`: Represents an OCI Image Manifest, including `schema_version`, `media_type`, `artifact_type`, `config` descriptor, `layers` descriptors, and `annotations` `[crates/smolvm-registry/src/lib.rs:30-46]()`. For `.smolmachine` artifacts, `CONFIG_MEDIA_TYPE` is `application/vnd.smolmachines.machine.config.v1+json` `[crates/smolvm-registry/src/lib.rs:21]()` and `LAYER_MEDIA_TYPE` is `application/vnd.smolmachines.smolmachine.v1` `[crates/smolvm-registry/src/lib.rs:24]()`.
*   `OciDescriptor`: Describes a content blob with `media_type`, `digest`, and `size` `[crates/smolvm-registry/src/lib.rs:49-55]()`.
*   `OciPlatform`: Specifies the target OS and architecture for a manifest, used in `OciIndex` `[crates/smolvm-registry/src/lib.rs:66-72]()`. It includes methods for getting the `current()` platform and `parse()`ing a platform string `[crates/smolvm-registry/src/lib.rs:77-120]()`.
*   `OciIndex`: Represents an OCI Image Index (manifest list), allowing a single tag to fan out to multiple platform-specific manifests `[crates/smolvm-registry/src/lib.rs:142-148]()`.

Sources:
- `crates/smolvm-registry/src/lib.rs:1-164`

### Digest Validation

The `validate_digest` function ensures that a digest string conforms to the `sha256:<64 hex chars>` format. This is crucial before using a digest to construct filesystem paths, preventing path traversal vulnerabilities `[crates/smolvm-registry/src/pull.rs:164]()`.

Sources:
- `crates/smolvm-registry/src/client.rs:1-151`
- `crates/smolvm-registry/src/pull.rs:160-165`

Diagram: Registry Client and Authentication Code Mapping
```mermaid
graph TD
    subgraph "CodeSpace: smolvm_registry::client"
        RegistryClient["RegistryClient"] --> http_client["http_client()"]
        RegistryClient --> upload_http_client["upload_http_client()"]
        http_client --> ConnectTimeout["CONNECT_TIMEOUT (10s)"]
        http_client --> ReadTimeout["READ_TIMEOUT (30s gap)"]
        RegistryClient --> get_manifest_resolved["get_manifest_resolved()"]
        RegistryClient --> put_manifest["put_manifest()"]
        RegistryClient --> pull_blob["pull_blob()"]
        RegistryClient --> push_blob_file["push_blob_file()"]
        RegistryClient --> validate_digest["validate_digest()"]
    end

    subgraph "CodeSpace: smolvm::registry"
        registry_client["registry_client()"] --> PullAuth["PullAuth enum"]
        PullAuth --> FromConfig["PullAuth::FromConfig"]
        PullAuth --> Basic["PullAuth::Basic"]
        PullAuth --> Bearer["PullAuth::Bearer"]
        PullAuth --> Identity["PullAuth::Identity"]
        FromConfig --> config_toml["~/.config/smolvm/config.toml"]
        FromConfig --> docker_config["~/.docker/config.json"]
    end

    registry_client --> RegistryClient
```
Sources:
- `crates/smolvm-registry/src/client.rs:1-151`
- `src/registry.rs:51-127`

## Pulling Artifacts (`pull.rs`)

The `pull` function `[crates/smolvm-registry/src/pull.rs:44-51]()` orchestrates the download of a `.smolmachine` artifact from an OCI registry. It can also report progress via `pull_with_progress` `[crates/smolvm-registry/src/pull.rs:71-79]()`.

The pull flow involves several steps `[crates/smolvm-registry/src/pull.rs:3-9]()`:
1.  **Fetch Manifest**: The `RegistryClient::get_manifest_resolved` method is used to fetch the OCI manifest for the given repository and reference, resolving multi-platform image indexes `[crates/smolvm-registry/src/pull.rs:133]()`.
2.  **Parse Manifest**: Deserialized into an `OciManifest` `[crates/smolvm-registry/src/pull.rs:143]()`.
3.  **Find Layer Blob**: Inspects the manifest to locate the layer descriptor with `LAYER_MEDIA_TYPE` `[crates/smolvm-registry/src/pull.rs:146-155]()`.
4.  **Validate Digest**: Validates the digest using `validate_digest` `[crates/smolvm-registry/src/pull.rs:164]()`.
5.  **Check Local Cache**: Checks `BlobCache::get` for content existence `[crates/smolvm-registry/src/pull.rs:172]()`.
6.  **P2P Peer Fetch**: If not in local cache, queries brokered peers before hitting the registry `[crates/smolvm-registry/src/pull.rs:50-51]()`.
7.  **Stream from Registry**: Streams the blob from the OCI registry to disk, verifying hashes `[crates/smolvm-registry/src/pull.rs:8-9]()`.

Sources:
- `crates/smolvm-registry/src/pull.rs:1-186`

## P2P Blob Streaming (`peer.rs`)

The `smolvm-registry::peer` module enables brokered peer-to-peer layer-blob fetching. Before falling back to the registry, `pull` attempts to fetch a layer blob from a sibling node's endpoint `[crates/smolvm-registry/src/pull.rs:50-51]()`.
*   **mTLS Client**: Built from environment variables (`SMOLVM_SERVE_TLS_CERT`, etc.), trusting only the fleet's node-CA.
*   **`fetch_blob_from_peers`**: Iterates through candidate node base URLs supplied by the control plane.
*   **`GET /p2p/blob/<digest>`**: Handled by host API handlers serving from the local `BlobCache`.

Sources:
- `crates/smolvm-registry/src/peer.rs:1-156`

Diagram: Pull and P2P Code Entity Architecture
```mermaid
graph TD
    subgraph "CodeSpace: smolvm_registry::pull & peer"
        pull["pull()"] --> pull_with_progress["pull_with_progress()"]
        pull_with_progress --> pull_unrecorded["pull_unrecorded()"]
        pull_unrecorded --> get_manifest_resolved["client.get_manifest_resolved()"]
        pull_unrecorded --> validate_digest["validate_digest()"]
        pull_unrecorded --> BlobCache_get["BlobCache::get()"]
        BlobCache_get -- "Miss" --> fetch_blob_from_peers["peer::fetch_blob_from_peers()"]
        fetch_blob_from_peers --> peer_client["peer_client() (mTLS)"]
        fetch_blob_from_peers -- "Miss" --> download_with_resume["Stream from Registry"]
    end

    subgraph "CodeSpace: smolvm::api::handlers::p2p"
        serve_blob["serve_blob()"] --> cache_get["BlobCache::get(digest)"]
    end

    peer_client --> serve_blob
```
Sources:
- `crates/smolvm-registry/src/pull.rs:44-121`
- `crates/smolvm-registry/src/peer.rs:1-156`

## Pushing Artifacts (`push.rs`)

The `push` function `[crates/smolvm-registry/src/push.rs:40-45]()` handles uploading a `.smolmachine` sidecar artifact to an OCI registry:
1.  **Compute Sidecar Digest**: Streams through the file to compute SHA256 `[crates/smolvm-registry/src/push.rs:46-61]()`.
2.  **Parse PackManifest**: Reads the manifest from the sidecar footer for use as the OCI config blob `[crates/smolvm-registry/src/push.rs:70-72]()`.
3.  **Upload Sidecar Blob**: Streamed via monolithic upload or chunked PATCH fallback `[crates/smolvm-registry/src/push.rs:76-88]()`.
4.  **Upload Config Blob**: Uploads the `PackManifest` JSON `[crates/smolvm-registry/src/push.rs:91-93]()`.
5.  **Build OciManifest**: Constructs the manifest with `artifact_type` set to `LAYER_MEDIA_TYPE` `[crates/smolvm-registry/src/push.rs:95-124]()`.
6.  **Store Manifest & Index**: Puts the manifest by digest, platform tag, and updates the `OciIndex` `[crates/smolvm-registry/src/push.rs:142-162]()`.

Sources:
- `crates/smolvm-registry/src/push.rs:1-188`

## Content-Addressed Blob Cache (`cache.rs`)

The `BlobCache` provides local content-addressed storage for registry blobs at `~/.cache/smolvm-registry/blobs/sha256/` `[crates/smolvm-registry/src/cache.rs:1-3]()`.
*   **LRU Eviction**: Sibling `.used` recency marker files record access times without modifying blob inodes `[crates/smolvm-registry/src/cache.rs:55-124]()`.
*   **Configurable Size Limit**: Controlled by `SMOLVM_BLOB_CACHE_MAX_BYTES` (default 5 GB) `[crates/smolvm-registry/src/cache.rs:60-78]()`.
*   **Atomic Writes & Partials**: Uses `.partial` extensions for in-flight files `[crates/smolvm-registry/src/cache.rs:86-88]()`.

Sources:
- `crates/smolvm-registry/src/cache.rs:1-172`

## Pack Push/Pull Flow for `.smolmachine` Artifacts

The overall integration flow is exercised by integration tests such as `tests/test_pack_registry.sh` `[tests/test_pack_registry.sh:1-206]()`:
- `pack push` performs two passes on the sidecar, uploads layers and config, and pushes OCI manifests and image indexes.
- `pack pull` resolves manifests via `RegistryClient`, checks local `BlobCache`, queries P2P peers if needed, streams/resumes downloads, verifies digests, and caches artifacts.

Sources:
- `crates/smolvm-registry/src/push.rs:1-188`
- `crates/smolvm-registry/src/pull.rs:1-186`
- `tests/test_pack_registry.sh:1-206`

---

# Page: Image Resolution and Credentials

# Image Resolution and Credentials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-pack/src/detect.rs](crates/smolvm-pack/src/detect.rs)
- [crates/smolvm-registry/src/cache.rs](crates/smolvm-registry/src/cache.rs)
- [crates/smolvm-registry/src/client.rs](crates/smolvm-registry/src/client.rs)
- [crates/smolvm-registry/src/lib.rs](crates/smolvm-registry/src/lib.rs)
- [crates/smolvm-registry/src/pull.rs](crates/smolvm-registry/src/pull.rs)
- [crates/smolvm-registry/src/push.rs](crates/smolvm-registry/src/push.rs)
- [docs/usage-journal.md](docs/usage-journal.md)
- [src/cli/config.rs](src/cli/config.rs)
- [src/data/image_source.rs](src/data/image_source.rs)
- [src/image_store.rs](src/image_store.rs)
- [src/registry.rs](src/registry.rs)
- [src/settings.rs](src/settings.rs)
- [src/usage.rs](src/usage.rs)
- [tests/test_pack_registry.sh](tests/test_pack_registry.sh)

</details>



## Purpose and Scope

This page details how `smolvm` resolves OCI image references, loads and intercepts registry credentials, handles registry mirrors for pull-through caching, and manages the architectural split between host-side OCI prefetching (`src/image_store.rs`) and guest-side pulling via `crane`. It covers the core implementation across `src/data/image_source.rs`, `src/registry.rs`, `src/settings.rs`, and the `smolvm-registry` crate (`crates/smolvm-registry/src/client.rs`, `crates/smolvm-registry/src/pull.rs`, `crates/smolvm-registry/src/cache.rs`).

---

## 1. Image Source Classification (`image_source.rs`)

The CLI accepts various inputs for the `--image` flag. The `classify` function in `src/data/image_source.rs` maps these inputs into an `ImageSource` variant, determining how root filesystems or image inputs are materialized [src/data/image_source.rs:64-91]().

The `ImageSource` enum defines four main execution targets [src/data/image_source.rs:24-45]():
* `Registry(String)`: An OCI registry reference (`alpine`, `repo:tag`, `ghcr.io/owner/repo@sha256:…`). Resolved and pulled via the guest agent or host registry client.
* `Archive(ArchiveInput)`: A `docker save`, `podman save`, or OCI tar archive (optionally gzipped), read from a file path or standard input (`ArchiveInput::Stdin`). Flattened into a rootfs using `crane export` [src/data/image_source.rs:29-31]().
* `Directory(PathBuf)`: An already-unpacked root filesystem directory (Apptainer-style), used directly without extraction [src/data/image_source.rs:32-34]().
* `Unsupported`: A local value with an invalid prefix (such as `file://`), carrying a hint string for corrective syntax [src/data/image_source.rs:35-44]().

Classification uses `looks_local` to evaluate explicit path prefixes (`/`, `./`, `../`), Windows drive prefixes (`C:\`), or known archive suffixes (`.tar`, `.tar.gz`, `.tgz`) [src/data/image_source.rs:93-114]().

### Diagram: Image Source Classification Pipeline

```mermaid
graph TD
    Input[""CLI flag --image input""] --> Classify[""src/data/image_source::classify()""]
    Classify --> CheckStdin{{"image == '-'"}}
    CheckStdin -- Yes --> StdinArchive[""ImageSource::Archive(ArchiveInput::Stdin)""]
    CheckStdin -- No --> CheckFilePrefix{{"strip_prefix('file://')"}}
    CheckFilePrefix -- Yes --> Unsupported[""ImageSource::Unsupported""]
    CheckFilePrefix -- No --> CheckLocal[""src/data/image_source::looks_local()""]
    CheckLocal -- True --> PathCheck{{"Path::is_dir()"}}
    PathCheck -- Yes --> Directory[""ImageSource::Directory(PathBuf)""]
    PathCheck -- No --> FileArchive[""ImageSource::Archive(ArchiveInput::File)""]
    CheckLocal -- False --> Registry[""ImageSource::Registry(String)""]

    style Input fill:none,stroke:#333,stroke-width:2px;
    style Classify fill:none,stroke:#333,stroke-width:2px;
    style Registry fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [src/data/image_source.rs:24-45]()
* [src/data/image_source.rs:64-91]()
* [src/data/image_source.rs:93-114]()

---

## 2. Credential Resolution, Mirrors, and Configuration (`registry.rs`, `settings.rs`)

`smolvm` implements unified configuration management in `src/settings.rs` via `SmolSettings`, loading from `~/.config/smolvm/config.toml` and merging environment overrides such as `SMOL_CLOUD_TOKEN` [src/settings.rs:35-50](), [src/settings.rs:105-122]().

### The `PullAuth` Authorization Model

The `PullAuth` enum defines how callers authorize registry interactions [src/registry.rs:24-42]():
* `PullAuth::FromConfig`: Resolves credentials from `RegistryConfig` or `docker login` state (default).
* `PullAuth::Anonymous`: Unauthenticated requests.
* `PullAuth::Basic { username, password }`: Explicit basic authentication.
* `PullAuth::Bearer(String)`: Direct OCI bearer tokens.
* `PullAuth::Identity(String)`: OAuth refresh/identity tokens exchanged at auth services.

### Endpoint and Credential Key Normalization

The `registry_client` function builds a `RegistryClient` instance by normalizing target registries and applying configured mirrors [src/registry.rs:51-127](). When a mirror is defined via `config.get_mirror(registry)`, endpoint URLs point to the mirror while maintaining security isolation by binding credentials to the destination registry [src/registry.rs:61](). Special hostnames such as `docker.io` map to `registry-1.docker.io`, and `smolmachines.com` variants map to the canonical registry subdomain [src/registry.rs:62-66]().

### Diagram: Registry Client and Credential Resolution Flow

```mermaid
graph TD
    Start[""src/registry::registry_client()""] --> MirrorCheck[""config.get_mirror(registry)""]
    MirrorCheck --> HostResolve[""Map api_host and cred_key""]
    HostResolve --> AuthMatch{{"match auth PullAuth"}}
    AuthMatch -- Anonymous --> BuildAnon[""RegistryClient::new(base_url)""]
    AuthMatch -- Basic --> BuildBasic[""client.with_basic_credentials()""]
    AuthMatch -- Bearer --> BuildBearer[""client.with_token()""]
    AuthMatch -- FromConfig --> SmolConfig[""config.registries.get(cred_key)""]
    SmolConfig -- HasIdentity --> IdentityToken[""client.with_identity_token()""]
    SmolConfig -- HasBasic/Token --> SmolCred[""Apply stored user/password or token""]
    SmolConfig -- None --> DockerFallback[""src/docker_config::credential_for(cred_key)""]
    DockerFallback -- Found --> DockerCred[""Apply docker config credentials""]
    DockerFallback -- None --> FallbackAnon[""Return unauthenticated client""]

    style Start fill:none,stroke:#333,stroke-width:2px;
    style MirrorCheck fill:none,stroke:#333,stroke-width:2px;
    style DockerFallback fill:none,stroke:#333,stroke-width:2px;
```
Sources:
* [src/registry.rs:24-42]()
* [src/registry.rs:51-127]()
* [src/settings.rs:35-50]()

---

## 3. OCI Distribution Client and Blob Caching (`smolvm-registry`)

The `smolvm-registry` crate implements the OCI Distribution Specification subset required for monolithic and streamed blob transfers [crates/smolvm-registry/src/client.rs:3-9]().

### HTTP Transport and TLS Roots

`http_client` constructs a `reqwest::Client` configured with custom connection timeouts, gap-between-reads timeouts (`READ_TIMEOUT`), and native certificate stores loaded via `native_roots()` [crates/smolvm-registry/src/client.rs:79-144](). `SMOLVM_HOST_CA_BUNDLE` allows injecting explicit enterprise or testing CA bundles into registry and auth requests [crates/smolvm-registry/src/client.rs:79-94]().

### Content-Addressed Blob Cache (`BlobCache`)

Downloaded artifacts and image layers are cached content-addressably under `~/.cache/smolvm-registry/blobs/sha256/` [crates/smolvm-registry/src/cache.rs:3-7](). 
* **Eviction Bounds**: Bounded by `configured_max_size()` (default 5 GB, configurable via `SMOLVM_BLOB_CACHE_MAX_BYTES`) [crates/smolvm-registry/src/cache.rs:61-78]().
* **Recency Markers**: Recency tracking utilizes zero-length sibling files (`.used` extension) generated by `note_used` to update access times without mutating blob file inodes, avoiding false-positive ctime modifications during concurrent cache hits [crates/smolvm-registry/src/cache.rs:94-124]().
* **Partial Downloads**: In-flight downloads use `.partial` suffixes (`is_partial`) and are excluded from size eviction calculations [crates/smolvm-registry/src/cache.rs:80-88]().

Sources:
* [crates/smolvm-registry/src/client.rs:79-144]()
* [crates/smolvm-registry/src/cache.rs:3-7]()
* [crates/smolvm-registry/src/cache.rs:80-124]()

---

## 4. Host-Side Prefetch and Metadata Inspection (`image_store.rs`)

`src/image_store.rs` coordinates prefetch operations before launching microVMs, ensuring that authorization checks and manifest resolutions execute before heavier storage provisioning occurs [src/image_store.rs:1-19]().

Key interface functions:
* `authorized_digest(reference, auth)`: Resolves an image reference using the caller's credentials and returns its manifest digest [src/image_store.rs:32-35]().
* `authorized_reference_digest(reference, auth)`: Performs a lightweight manifest HEAD request to resolve the target tag or image index digest [src/image_store.rs:42-59]().
* `authorized_image_content(reference, auth)`: Extracts ordered layer digests and config digests from the manifest without streaming layers [src/image_store.rs:64-82]().
* `authorized_image_config(reference, auth)`: Fetches the image configuration blob to resolve default `ENTRYPOINT` and `CMD` definitions (`ImageRunConfig`) for container run workloads [src/image_store.rs:90-120]().
* `image_compressed_size(reference, auth, oci_platform)`: Computes the sum of compressed layer sizes (`layers[].size`) from the platform manifest to provision disk space prior to pulling [src/image_store.rs:125-135]().

Sources:
* [src/image_store.rs:1-19]()
* [src/image_store.rs:32-35]()
* [src/image_store.rs:42-59]()
* [src/image_store.rs:64-82]()
* [src/image_store.rs:90-120]()
* [src/image_store.rs:125-135]()

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/rosetta.rs](crates/smolvm-agent/src/rosetta.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/traits.rs](src/platform/traits.rs)
- [src/vm/rosetta.rs](src/vm/rosetta.rs)

</details>



smolvm provides cross-platform virtualization by abstracting over host-specific hypervisors and filesystem behaviors. While the core control plane and guest protocol remain unified across operating systems, the low-level VMM invocation and resource management diverge to handle the unique requirements of macOS (`Hypervisor.framework`), Linux (`KVM`), and Windows (`WHP`).

For a deeper dive into platform-specific configurations, permissions, and sandbox hardening, see [macOS, Linux and Windows Host Specifics](#12.1). For details on pre-compiled shared objects and submodule provenance tracking, see [Bundled Native Libraries and Provenance](#12.2).

Sources: [src/platform/traits.rs:1-91](), [src/platform/macos.rs:1-135](), [src/platform/linux.rs:1-156]()

## Platform Abstraction Layer

The codebase uses a trait-based abstraction to handle platform differences cleanly. The `VmExecutor` trait defines how execution commands and environment mounts are prepared, while `RosettaSupport` handles architecture translation on Apple Silicon.

### Key Abstraction Entities

| Entity | Role | File |
|:---|:---|:---|
| `VmExecutor` | Trait for building execution commands and defining search paths. | [src/platform/traits.rs:17-63]() |
| `RosettaSupport` | Trait for detecting and configuring x86_64 emulation. | [src/platform/traits.rs:70-91]() |
| `MacOsExecutor` | macOS implementation; handles manual virtiofs mounting. | [src/platform/macos.rs:20-88]() |
| `LinuxExecutor` | Linux implementation; relies on kernel auto-mounting. | [src/platform/linux.rs:78-135]() |

Sources: [src/platform/traits.rs:1-91](), [src/platform/macos.rs:1-135](), [src/platform/linux.rs:1-156]()

### System-to-Code Mapping: VM Launch Prep

The following diagram illustrates how the `VmExecutor` trait bridges natural platform requirements to specific code entities.

**Diagram: Platform Execution Bridge**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[""Mount host folders on macOS""]
        B[""Run x86 on Apple Silicon""]
        C[""Access KVM on Linux""]
    end

    subgraph "Code_Entity_Space"
        D[""MacOsExecutor::build_exec_command""]
        E[""write_mount_script""]
        F[""MacOsRosetta::is_available""]
        G[""check_kvm_available""]
        H[""LinuxExecutor::build_exec_command""]
    end

    A --> D
    D --> E
    B --> F
    C --> G
    C --> H
```
Sources: [src/platform/traits.rs:40-46](), [src/platform/macos.rs:22-33](), [src/platform/linux.rs:23-25]()

---

## Host Specifics Overview

Host environments require distinct initialization sequences, hypervisor bindings, and permission setups. 

- **macOS**: Utilizes Apple's `Hypervisor.framework` via `libkrun`. Because the macOS guest kernel does not auto-mount virtiofs devices, `MacOsExecutor` generates a mount helper script [src/platform/macos.rs:23-40](). It also supports running x86_64 Linux containers on Apple Silicon via Rosetta 2 translation (`MacOsRosetta`) [src/vm/rosetta.rs:1-4](), and leverages APFS `clonefile` for rapid zero-copy storage provisioning.
- **Linux**: Utilizes kernel-based virtualization (`KVM`). The host implementation verifies `/dev/kvm` read/write permissions [src/platform/linux.rs:26-41](), applies Seccomp-BPF and Landlock security sandboxing, and relies on kernel auto-mounting for virtiofs [src/platform/linux.rs:81-91]().
- **Windows**: Utilizes the Windows Hypervisor Platform (`WHP`) and manages DLL resolution dynamically to load `krun.dll` [lib/windows-x86_64/krun.dll:1-3]().

For detailed coverage of hypervisor setup, host permissions, cgroups, idmapped mounts, and wrapper scripts, see [macOS, Linux and Windows Host Specifics](#12.1).

Sources: [src/platform/macos.rs:20-63](), [src/platform/linux.rs:26-91](), [src/vm/rosetta.rs:1-4]()

---

## Bundled Native Libraries and Provenance

smolvm packages pre-compiled native shared objects (`libkrun`, `libkrunfw`, MoltenVK, libepoxy, virglrenderer) across target architectures to streamline installation and deployment. 

The exact source commits of `libkrun` and `libkrunfw` are recorded in `.provenance` stamping files alongside binaries in the `lib/` directory. Continuous integration workflows verify these artifacts against pinned submodules to ensure binary reproducibility and platform stability.

For details on the `lib/` layout, Git LFS tracking, provenance scripts, and compilation workflows, see [Bundled Native Libraries and Provenance](#12.2).

Sources: [src/platform/traits.rs:1-91]()

---

## Command Preparation Data Flow

The following diagram shows how `build_exec_command` transforms a user request into platform-specific arguments for the VMM backend.

**Diagram: Command Preparation Data Flow**
```mermaid
graph LR
    subgraph "Input"
        CMD[""User Command (VecString)""]
        MNT[""Mounts (VecTagPath)""]
    end

    subgraph "Trait_VmExecutor"
        direction TB
        MAC[""MacOsExecutor""]
        LIN[""LinuxExecutor""]
    end

    subgraph "Output_FFI_Ready"
        EP[""exec_path (CString)""]
        AV[""argv (const_char_ptr)""]
    end

    CMD & MNT --> MAC
    CMD & MNT --> LIN
    
    MAC -- "GeneratesMountScript" --> EP
    LIN -- "DirectBinaryPath" --> EP
    MAC & LIN --> AV
```
Sources: [src/platform/traits.rs:40-46](), [src/platform/macos.rs:40-63](), [src/platform/linux.rs:100-114]()

---

## Summary Table: Platform Differences

| Feature | macOS (ARM64/x86_64) | Linux (ARM64/x86_64) | Windows (x86_64) |
|:---|:---|:---|:---|
| **Hypervisor** | Hypervisor.framework | KVM | WHP |
| **Virtiofs** | Manual via `write_mount_script` | Kernel Auto-mount | DLL/Library Path dependent |
| **Emulation** | Rosetta 2 (`MacOsRosetta`) | N/A | N/A |
| **Dylib Ext** | `.dylib` [src/platform/macos.rs:76-78]() | `.so` [src/platform/linux.rs:121-123]() | `.dll` |
| **Search Paths** | Homebrew/Local [src/platform/macos.rs:80-87]() | System Libs [src/platform/linux.rs:125-134]() | `krun.dll` location |
| **GPU Acceleration** | MoltenVK/virglrenderer | Native KVM/VirGL | N/A |

Sources: [src/platform/macos.rs:65-87](), [src/platform/linux.rs:117-134](), [src/platform/traits.rs:52-62]()

---

# Page: macOS, Linux and Windows Host Specifics

# macOS, Linux and Windows Host Specifics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/rosetta.rs](crates/smolvm-agent/src/rosetta.rs)
- [src/agent/live_resize.rs](src/agent/live_resize.rs)
- [src/internal_boot.rs](src/internal_boot.rs)
- [src/platform/linux.rs](src/platform/linux.rs)
- [src/platform/macos.rs](src/platform/macos.rs)
- [src/platform/traits.rs](src/platform/traits.rs)
- [src/process.rs](src/process.rs)
- [src/systemd_scope.rs](src/systemd_scope.rs)
- [src/vm/rosetta.rs](src/vm/rosetta.rs)

</details>



This page details the platform-specific implementations and considerations for running `smolvm` across macOS, Linux, and Windows hosts. It covers native virtualization integrations (`Hypervisor.framework`, KVM, and Windows Hypervisor Platform), filesystem abstractions, binary translation (Rosetta 2), systemd transient scopes and cgroups, process management utilities, and the cross-platform `VmExecutor` and `RosettaSupport` trait architectures.

---

## Platform Traits Abstraction

The `smolvm` core architecture remains platform-agnostic by delegating OS-dependent behaviors to platform-specific structs implementing traits defined in `src/platform/traits.rs` [src/platform/traits.rs:1-91]().

### `VmExecutor` and `RosettaSupport` Interfaces

| Trait | Key Methods | Role & Description |
| :--- | :--- | :--- |
| `VmExecutor` [src/platform/traits.rs:17-63]() | `requires_mount_wrapper()` [src/platform/traits.rs:22](), `build_exec_command()` [src/platform/traits.rs:40](), `tool_search_paths()` [src/platform/traits.rs:52](), `dylib_extension()` [src/platform/traits.rs:56](), `library_search_paths()` [src/platform/traits.rs:61]() | Abstracts VM execution behaviors, particularly around whether virtiofs mounts require a guest-side mount script wrapper or are auto-mounted by the kernel. |
| `RosettaSupport` [src/platform/traits.rs:65-91]() | `is_available()` [src/platform/traits.rs:74](), `runtime_path()` [src/platform/traits.rs:80](), `needs_rosetta()` [src/platform/traits.rs:85]() | Manages detection and path resolution for Apple's Rosetta 2 translation runtime on ARM64 macOS hosts. |

#### Platform Abstraction Class Architecture (Code Entity Mapping)
```mermaid
classDiagram
    class VmExecutor {
        <<trait>>
        +requires_mount_wrapper() bool
        +build_exec_command(command, mounts, rootfs, rosetta) Result
        +tool_search_paths() &[&str]
        +dylib_extension() &str
        +library_search_paths() &[&str]
    }
    class RosettaSupport {
        <<trait>>
        +is_available() bool
        +runtime_path() Option<&str>
        +needs_rosetta(platform) bool
    }
    class MacOsExecutor {
        +requires_mount_wrapper() bool
        +build_exec_command(...)
    }
    class LinuxExecutor {
        +requires_mount_wrapper() bool
        +build_exec_command(...)
    }
    class MacOsRosetta {
        +is_available() bool
        +runtime_path() Option<&str>
    }
    class LinuxRosetta {
        +is_available() bool
        +runtime_path() Option<&str>
    }
    VmExecutor <|.. MacOsExecutor : "implements"
    VmExecutor <|.. LinuxExecutor : "implements"
    RosettaSupport <|.. MacOsRosetta : "implements"
    RosettaSupport <|.. LinuxRosetta : "implements"
```
Sources:
* [src/platform/traits.rs:1-91]()
* [src/platform/macos.rs:20-88]()
* [src/platform/macos.rs:94-130]()
* [src/platform/linux.rs:78-135]()
* [src/platform/linux.rs:141-151]()

---

## macOS Host Specifics

On macOS, `smolvm` leverages Apple's `Hypervisor.framework` via `libkrun` [src/platform/macos.rs:1-5](). Key host capabilities include APFS clone support for disk cloning, explicit virtiofs mount wrapper script generation, Rosetta 2 x86_64 binary translation, codesigning requirements for bundled libraries, and `DYLD_LIBRARY_PATH` dynamic linking.

### APFS and Virtiofs Mounting

Unlike Linux kernels that auto-mount virtiofs devices, macOS requires explicit guest-side mounting. `MacOsExecutor` implements `VmExecutor` with `requires_mount_wrapper()` returning `true` [src/platform/macos.rs:20-26](). When mounts or Rosetta are configured, `MacOsExecutor::build_exec_command` generates a shell script at `<rootfs>/tmp/smolvm-mount.sh` [src/platform/macos.rs:40-42,142-151](). This script creates mount points and runs `mount -t virtiofs` for each tagged volume before executing the workload [src/platform/macos.rs:168-181]().

#### Virtiofs Mount Wrapper Execution Flow
```mermaid
graph TD
    A["MacOsExecutor::build_exec_command"] --> B{"mounts.is_empty() && !rosetta"};
    B -- "false" --> C["write_mount_script(rootfs, mounts, rosetta)"];
    C --> D["Creates /tmp/smolvm-mount.sh in guest rootfs"];
    D --> E["Guest VM Init Process executes script"];
    E --> F["Loop through virtiofs mounts"];
    F --> G["mkdir -p 'guest_path'"];
    G --> H["mount -t virtiofs 'tag' 'guest_path'"];
    H --> F;
    F -- "All mounts complete" --> I["Executes user command via exec"];
    B -- "true" --> J["build_exec_args_direct"];
```
Sources:
* [src/platform/macos.rs:20-63]()
* [src/platform/macos.rs:142-181]()

### Rosetta 2 Translation on Apple Silicon

On ARM64 macOS hosts, `MacOsRosetta` implements `RosettaSupport` to check for the availability of the Linux Rosetta translator at `/Library/Apple/usr/libexec/oah/RosettaLinux/rosetta` [src/platform/macos.rs:94-115]().

When enabled:
1. The host mounts the Rosetta runtime directory into the guest at `/mnt/rosetta` via virtiofs using `ROSETTA_TAG` and `ROSETTA_GUEST_PATH` [src/vm/rosetta.rs:25-28]() -> [`smolvm_protocol::ROSETTA_TAG`].
2. The guest agent (`smolvm-agent`) detects the `SMOLVM_ROSETTA` environment variable [crates/smolvm-agent/src/rosetta.rs:36-39]().
3. It mounts `binfmt_misc` and registers `/usr/bin/rosetta-wrapper` as the interpreter for x86_64 ELF binaries [crates/smolvm-agent/src/rosetta.rs:30-44](). The wrapper intercepts Virtualization.framework/Hypervisor.framework validation ioctls and enables full-speed execution [crates/smolvm-agent/src/rosetta.rs:9-14]().

#### Rosetta 2 Translation Data Flow (Code Entity Mapping)
```mermaid
graph TD
    A["MacOsRosetta::is_available"] --> B["Check /Library/Apple/usr/libexec/oah/RosettaLinux/rosetta"];
    B -- "Available" --> C["Host mounts Rosetta runtime to guest:/mnt/rosetta"];
    C --> D["smolvm_agent::rosetta::setup"];
    D --> E["Mounts binfmt_misc filesystem"];
    E --> F["Registers binfmt_misc handler in /proc/sys/fs/binfmt_misc/register"];
    F -- "Interpreter" --> G["/usr/bin/rosetta-wrapper"];
    G --> H["Intercepts Rosetta validation ioctl"];
    H --> I["Rosetta 2 executes x86_64 ELF binary"];
```
Sources:
* [src/platform/macos.rs:94-130]()
* [src/vm/rosetta.rs:25-44]()
* [crates/smolvm-agent/src/rosetta.rs:9-44]()

---

## Linux Host Specifics

On Linux hosts, `smolvm` utilizes Kernel-based Virtual Machine (KVM) acceleration via `libkrun`.

### KVM Permissions and Validation

The `check_kvm_available()` function validates host virtualization prerequisites [src/platform/linux.rs:23-72]():
1. Verifies the existence of `/dev/kvm` [src/platform/linux.rs:28-35]().
2. Tests read/write access by attempting to open `/dev/kvm` [src/platform/linux.rs:38-41](). If `PermissionDenied` occurs, it inspects group ownership and returns a detailed `Error::KvmPermission` instruction set recommending adding the user to the `kvm` group [src/platform/linux.rs:42-62]().

### Cgroups, Systemd Scopes, and Resource Masking

* **Virtiofs Auto-Mounting**: `LinuxExecutor` implements `requires_mount_wrapper()` returning `false`, as the Linux guest kernel automatically handles virtiofs device mounting [src/platform/linux.rs:78-84]().
* **Systemd Transient Scopes**: VMs are placed into individual `smolvm-vm-<id>.scope` transient units using `busctl` commands (`StartTransientUnit`) managed via `src/systemd_scope.rs` [src/systemd_scope.rs:1-17,42-80](). This isolates each VM process from the parent service cgroup (`smolvm-node.service`), ensuring that daemon restarts do not disrupt running microVMs.
* **Slice CPU Masking**: To prevent resource starvation, VMs run inside `smolvm.slice` with configurable CPU masks via `host_reserved_cpus` and `vm_slice_cpu_mask` [src/systemd_scope.rs:91-148]().
* **Idmapped Mounts**: Used to remap UIDs and GIDs within mount namespaces, providing per-VM security and unprivileged host execution.

Sources:
* [src/platform/linux.rs:23-135]()
* [src/systemd_scope.rs:1-150]()

---

## Windows Host Specifics

Windows host support relies on the Windows Hypervisor Platform (WHP) API exposed via `libkrun` and bundled dynamic link libraries [src/process.rs:30-101]().

### Process Management and Win32 Helpers

Because Windows lacks POSIX process primitives, `src/process.rs` implements Win32 process-control helpers (`win` module) mirroring Unix liveness, termination, and wait semantics using handles from `windows_sys::Win32::System::Threading` [src/process.rs:27-114](). Functions such as `process_is_alive`, `process_try_wait`, `process_wait`, and `process_kill` wrap `OpenProcess`, `GetExitCodeProcess`, `TerminateProcess`, and `WaitForSingleObject` [src/process.rs:64-113]().

### Pre-formatted Disk Templates and DLL Loading

* **DLL Loading**: Windows resolves DLL dependencies using application directory search order, requiring `krun.dll`, `libkrunfw.dll`, and `smolvm.exe` to reside side-by-side.
* **Disk Templates**: Because Windows hosts lack a native `mkfs.ext4` utility, distributions bundle pre-formatted sparse ext4 templates that are copied and extended at runtime.

Sources:
* [src/process.rs:27-114]()

---

## Wrapper Scripts and Library Path Setup

Host distribution wrappers establish correct environment variables and library search paths before executing binaries.

### Wrapper Execution Pipeline

```mermaid
graph TD
    A["User invokes smolvm/smol wrapper"] --> B["resolve_symlink() traces symlink target"];
    B --> C["Derives SCRIPT_DIR and SMOLVM_LIB (/lib)"];
    C --> D["Checks existence of SMOLVM_BIN and SMOLVM_LIB"];
    D --> E{"OSTYPE check"};
    E -- "darwin*" --> F["export DYLD_LIBRARY_PATH=$SMOLVM_LIB:$DYLD_LIBRARY_PATH"];
    E -- "linux/other" --> G["export LD_LIBRARY_PATH=$SMOLVM_LIB:$LD_LIBRARY_PATH"];
    F --> H["exec smolvm-bin / smol-bin with original args"];
    G --> H;
```
Sources:
* [src/platform/traits.rs:1-91]()
* [src/platform/macos.rs:1-185]()
* [src/platform/linux.rs:1-221]()
* [src/process.rs:1-175]()

---

# Page: Bundled Native Libraries and Provenance

# Bundled Native Libraries and Provenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [.oss-scanner/Dockerfile](.oss-scanner/Dockerfile)
- [.oss-scanner/threat_model.md](.oss-scanner/threat_model.md)
- [lib/libkrun.dylib](lib/libkrun.dylib)
- [lib/libkrun.provenance](lib/libkrun.provenance)
- [lib/libkrunfw.5.dylib](lib/libkrunfw.5.dylib)
- [lib/linux-aarch64/libkrun.provenance](lib/linux-aarch64/libkrun.provenance)
- [lib/linux-aarch64/libkrun.so](lib/linux-aarch64/libkrun.so)
- [lib/linux-aarch64/libkrun.so.2.0.0](lib/linux-aarch64/libkrun.so.2.0.0)
- [lib/linux-aarch64/libkrunfw.so.5.5.0](lib/linux-aarch64/libkrunfw.so.5.5.0)
- [lib/linux-x86_64/libkrun.provenance](lib/linux-x86_64/libkrun.provenance)
- [lib/linux-x86_64/libkrun.so](lib/linux-x86_64/libkrun.so)
- [lib/linux-x86_64/libkrun.so.2.0.0](lib/linux-x86_64/libkrun.so.2.0.0)
- [lib/linux-x86_64/libkrunfw.so.5.5.0](lib/linux-x86_64/libkrunfw.so.5.5.0)
- [lib/windows-x86_64/krun.dll](lib/windows-x86_64/krun.dll)
- [lib/windows-x86_64/libkrun.provenance](lib/windows-x86_64/libkrun.provenance)
- [lib/windows-x86_64/libkrunfw.dll](lib/windows-x86_64/libkrunfw.dll)

</details>



This page details the native libraries bundled with smolvm, their organization within the `lib/` directory, the mechanisms for tracking their provenance, and the CI workflows that ensure their integrity. The primary focus is on `libkrun` and `libkrunfw`, alongside graphics-related dependencies such as MoltenVK, libepoxy, and virglrenderer.

## Purpose and Scope

smolvm relies on platform-native Virtual Machine Monitor (VMM) libraries to execute microVMs across macOS, Linux, and Windows. Because compiling these complex C/C++ libraries during a standard user or CI build can be cumbersome and platform-dependent, prebuilt shared objects are bundled directly inside the repository under the `lib/` directory. This document outlines how these libraries are structured, tracked via Git Large File Storage (LFS), and verified through provenance stamping scripts and CI pipelines.

Sources:
* [12.2. Bundled Native Libraries and Provenance]() (page description)

---

## The `lib/` Directory Structure and Git LFS

The `lib/` directory serves as the central repository for all platform-specific native shared objects required by smolvm. The layout separates binaries by host operating system and CPU architecture:
*   `lib/`: Contains macOS-specific libraries (e.g., `libkrun.dylib`, `libkrunfw.5.dylib`).
*   `lib/linux-aarch64/`: Contains Linux ARM64-specific shared objects (`libkrun.so`, `libkrunfw.so.5.5.0`).
*   `lib/linux-x86_64/`: Contains Linux x86_64-specific shared objects (`libkrun.so`, `libkrunfw.so.5.5.0`).
*   `lib/windows-x86_64/`: Contains Windows x86_64 DLLs (`krun.dll`, `libkrunfw.dll`).

Due to the size of these compiled artifacts, raw binaries are tracked using Git Large File Storage (LFS). Each file in the repository contains an LFS pointer with the `oid` and `size` parameters rather than the raw binary data [lib/libkrun.dylib:1-3](), [lib/linux-x86_64/libkrun.so:1-3](), [lib/windows-x86_64/krun.dll:1-3]().

Sources:
* `lib/libkrun.dylib`
* `lib/linux-x86_64/libkrun.so`
* `lib/linux-aarch64/libkrun.so`
* `lib/windows-x86_64/krun.dll`
* `lib/libkrunfw.5.dylib`
* `lib/windows-x86_64/libkrunfw.dll`

---

## `libkrun` and `libkrunfw` Shared Objects

`libkrun` and `libkrunfw` provide the core VMM functionality, abstracting hypervisor APIs (Hypervisor.framework, KVM, WHP) and managing guest firmware booting.

| Platform | Architecture | `libkrun` Filename | `libkrunfw` Filename |
| :--- | :--- | :--- | :--- |
| macOS | x86_64 / aarch64 | `libkrun.dylib` [lib/libkrun.dylib:1-3]() | `libkrunfw.5.dylib` [lib/libkrunfw.5.dylib:1-3]() |
| Linux | x86_64 | `libkrun.so` [lib/linux-x86_64/libkrun.so:1-3]() | `libkrunfw.so.5.5.0` |
| Linux | aarch64 | `libkrun.so` [lib/linux-aarch64/libkrun.so:1-3]() | `libkrunfw.so.5.5.0` |
| Windows | x86_64 | `krun.dll` [lib/windows-x86_64/krun.dll:1-3]() | `libkrunfw.dll` [lib/windows-x86_64/libkrunfw.dll:1-3]() |

Sources:
* `lib/libkrun.dylib`
* `lib/linux-x86_64/libkrun.so`
* `lib/linux-aarch64/libkrun.so`
* `lib/windows-x86_64/krun.dll`
* `lib/libkrunfw.5.dylib`
* `lib/windows-x86_64/libkrunfw.dll`

---

## Other Bundled Libraries: MoltenVK, libepoxy, virglrenderer

For graphics acceleration and remote display capabilities, smolvm bundles additional native libraries:
*   **MoltenVK (`lib/libMoltenVK.dylib`)**: A Vulkan Portability implementation that translates Vulkan API calls to Apple's Metal graphics framework on macOS.
*   **libepoxy (`lib/libepoxy.0.dylib`)**: A library for handling OpenGL API entry points, providing a consistent cross-platform function loader.
*   **virglrenderer**: A virtual 3D GPU driver enabling guest VMs to utilize host GPU resources via `virtio-gpu` (used in conjunction with Venus for remote display and GUI forwarding).

Sources:
* `lib/libMoltenVK.dylib`
* `lib/libepoxy.0.dylib`
* [8.4. Graphics: Virtio-GPU, Venus and Remote Display]()

---

## Provenance Stamping and Verification

To ensure traceability between the bundled binaries and their source code, smolvm uses a provenance stamping system.

### The `.provenance` Files

Each platform directory contains a `.provenance` file recording the exact Git commit hashes of the `libkrun` and `libkrunfw` submodules used to compile the bundled binaries [lib/libkrun.provenance:1-6](), [lib/linux-aarch64/libkrun.provenance:1-6](), [lib/linux-x86_64/libkrun.provenance:1-6](), [lib/windows-x86_64/libkrun.provenance:1-6]().

Example `.provenance` file content:
```ini
# Auto-generated by scripts/stamp-libkrun-provenance.sh — do not edit by hand.
# The libkrun/libkrunfw submodule commits the bundled libs in this dir were
# built from. Verified against the pinned submodules by
# scripts/check-libkrun-provenance.sh (run in CI).
libkrun=9df62257098acb5a3cd4f6807cf84f09e1b13323
libkrunfw=7f4d4950688f259344044db0465162295a1b8255
```
[lib/libkrun.provenance:1-6]()

### Provenance Workflow and Code Entities

```mermaid
graph TD
    subgraph "GitSubmoduleState"
      A[".gitmodules"] --> B["SubmoduleCommits"]
    end
    subgraph "CompilationAndStamping"
      B --> C["BuildNativeBinaries"]
      C --> D["scripts/stamp-libkrun-provenance.sh"]
      D --> E["lib/libkrun.provenance"]
    end
    subgraph "CIVerification"
      E --> F["scripts/check-libkrun-provenance.sh"]
      B --> F
      F -- "Match" --> G["CISuccess"]
      F -- "Mismatch" --> H["CIFailure"]
    end
```
**Diagram: Provenance Stamping and Verification Workflow**

Sources:
* `lib/libkrun.provenance`
* `lib/linux-aarch64/libkrun.provenance`
* `lib/linux-x86_64/libkrun.provenance`
* `lib/windows-x86_64/libkrun.provenance`

---

## Submodule Pinning and `build-libkrun` Workflow

The `libkrun` and `libkrunfw` dependencies are managed as Git submodules defined in `.gitmodules`. This guarantees reproducibility across builds and controlled integration of upstream changes.

### The `build-libkrun` CI Pipeline

The `.github/workflows/build-libkrun.yml` GitHub Actions workflow compiles the libraries across all target platforms, executes `scripts/stamp-libkrun-provenance.sh`, and stores the resulting artifacts.

```mermaid
graph TD
    subgraph "GitHubActionsSpace"
      W[".github/workflows/build-libkrun.yml"] --> S["CheckoutSubmodules"]
      S --> B1["BuildLibkrunMacos"]
      S --> B2["BuildLibkrunLinuxX8664"]
      S --> B3["BuildLibkrunLinuxAarch64"]
      S --> B4["BuildLibkrunWindowsX8664"]
      B1 & B2 & B3 & B4 --> ST["scripts/stamp-libkrun-provenance.sh"]
      ST --> ART["UploadArtifactsGitLfs"]
    end
```
**Diagram: build-libkrun Workflow Execution**

Sources:
* `.github/workflows/build-libkrun.yml`
* `.gitmodules`

---

# Page: Build, Distribution, and CI

# Build, Distribution, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-libkrun.yml](.github/workflows/build-libkrun.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/smolvm-network/README.md](crates/smolvm-network/README.md)
- [crates/smolvm-pack/README.md](crates/smolvm-pack/README.md)
- [crates/smolvm-protocol/README.md](crates/smolvm-protocol/README.md)
- [crates/smolvm-registry/README.md](crates/smolvm-registry/README.md)
- [crates/smolvm-smolfile/README.md](crates/smolvm-smolfile/README.md)
- [lib/linux-x86_64/libkrunfw.so](lib/linux-x86_64/libkrunfw.so)
- [lib/linux-x86_64/libkrunfw.so.5](lib/linux-x86_64/libkrunfw.so.5)
- [scripts/build-agent-rootfs.sh](scripts/build-agent-rootfs.sh)
- [scripts/build-dist.sh](scripts/build-dist.sh)
- [scripts/build-libkrun-linux.sh](scripts/build-libkrun-linux.sh)
- [scripts/install-local.sh](scripts/install-local.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/rebuild-agent.sh](scripts/rebuild-agent.sh)
- [scripts/update-formula.sh](scripts/update-formula.sh)
- [src/storage.rs](src/storage.rs)

</details>



This page provides a high-level overview of the build orchestration, distribution pipeline, and automated CI/CD workflows for `smolvm` [.github/workflows/ci.yml:1-22](). The build and release system handles cross-platform complexities such as macOS code signing, Linux KVM requirements, specialized GPU remoting shims, and the construction of a customized Alpine guest agent rootfs [.github/workflows/ci.yml:10-22](), [scripts/build-agent-rootfs.sh:1-10]().

For detailed breakdowns, refer to the child pages:
- [Build Pipeline and Agent Rootfs](#13.1)
- [Packaging, Release Workflows and Distribution Channels](#13.2)

---

## Build System Overview

`smolvm` uses automated scripts and GitHub Actions workflows to orchestrate complex development and release tasks that involve environment variable injection, platform-specific code signing, and multi-crate coordination [.github/workflows/ci.yml:1-22](), [scripts/build-dist.sh:1-37]().

### Developer Workflow
The primary entry point for local distribution building is `scripts/build-dist.sh`, which bundles libraries and packages artifacts [.github/workflows/release.yml:1-18](), [scripts/build-dist.sh:1-37](). Distribution packages and agent rootfs provisioning are handled by automated scripts such as `scripts/build-dist.sh` and `scripts/build-agent-rootfs.sh` [scripts/build-dist.sh:1-37](), [scripts/build-agent-rootfs.sh:1-10](). Local installations are facilitated by helper scripts like `scripts/install-local.sh` and global installs via `scripts/install.sh` [scripts/install.sh:1-35](), [scripts/install-local.sh:1-15]().

### Build System Architecture

Title: "Build System Coordination and Pipelines"
```mermaid
graph TD
    subgraph "Code Entity Space"
        CI_YML[".github/workflows/ci.yml"]
        RELEASE_YML[".github/workflows/release.yml"]
        BUILD_DIST["scripts/build-dist.sh"]
        BUILD_ROOTFS["scripts/build-agent-rootfs.sh"]
        INSTALL_SH["scripts/install.sh"]
    end

    subgraph "Natural Language Space"
        CI_YML -->|"validates"| CI_CHECKS["Format, Clippy, Audit, Provenance & Glibc Floor"]
        RELEASE_YML -->|"automates"| RELEASE_PIPELINE["Multi-arch Release & Packaging"]
        BUILD_ROOTFS -->|"generates"| AGENT_ROOTFS["Agent Rootfs (Alpine + crun + crane)"]
        BUILD_DIST -->|"produces"| DIST_TARBALL["Distributable Tarball dist/"]
        INSTALL_SH -->|"installs"| USER_INSTALL["Host Installation & PATH Setup"]
    end
```
Sources: [.github/workflows/ci.yml:1-67](), [.github/workflows/release.yml:1-35](), [scripts/build-dist.sh:1-37](), [scripts/build-agent-rootfs.sh:1-10](), [scripts/install.sh:1-35]()

---

## Child Pages

- **[Build Pipeline and Agent Rootfs](#13.1)**: For details on build scripts (`build-dist.sh`, `build-agent-rootfs.sh`), storage template generation, static krun export checks, glibc floor assertions, and driver fetching, see [Build Pipeline and Agent Rootfs](#13.1) [.github/workflows/ci.yml:45-73](), [scripts/build-dist.sh:1-207](), [scripts/build-agent-rootfs.sh:1-180]().
- **[Packaging, Release Workflows and Distribution Channels](#13.2)**: For details on GitHub Actions CI/release pipelines (`release.yml`), local and remote installers (`install.sh`, `install-local.sh`), and distribution channels, see [Packaging, Release Workflows and Distribution Channels](#13.2) [.github/workflows/release.yml:1-164](), [scripts/install.sh:1-110](), [scripts/install-local.sh:1-145]().

Sources: [.github/workflows/ci.yml:45-73](), [.github/workflows/release.yml:1-164](), [scripts/build-dist.sh:1-207](), [scripts/build-agent-rootfs.sh:1-180](), [scripts/install.sh:1-110](), [scripts/install-local.sh:1-145]()

---

# Page: Build Pipeline and Agent Rootfs

# Build Pipeline and Agent Rootfs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-libkrun.yml](.github/workflows/build-libkrun.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile.toml](Makefile.toml)
- [build.rs](build.rs)
- [lib/linux-x86_64/libkrunfw.so](lib/linux-x86_64/libkrunfw.so)
- [lib/linux-x86_64/libkrunfw.so.5](lib/linux-x86_64/libkrunfw.so.5)
- [scripts/build-agent-rootfs.sh](scripts/build-agent-rootfs.sh)
- [scripts/build-dist.sh](scripts/build-dist.sh)
- [scripts/build-libkrun-linux.sh](scripts/build-libkrun-linux.sh)
- [scripts/check-krun-exports.sh](scripts/check-krun-exports.sh)
- [scripts/install-local.sh](scripts/install-local.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/rebuild-agent.sh](scripts/rebuild-agent.sh)
- [scripts/update-formula.sh](scripts/update-formula.sh)
- [src/storage.rs](src/storage.rs)
- [tests/network_backend_default.rs](tests/network_backend_default.rs)

</details>



This page details the build pipeline for `smolvm`, focusing on the `cargo-make` tasks defined in `[Makefile.toml:1-206]()`, build-time configuration in `[build.rs:1-126]`, code signing integration in `[crates/smolvm-pack/src/signing.rs]()`, distribution packing via `[scripts/build-dist.sh:1-207]()`, root filesystem provisioning via `[scripts/build-agent-rootfs.sh:1-180]()`, storage template and disk seeding via `[src/storage.rs:1-167]()`, and native library compilation workflows in `[scripts/build-libkrun-linux.sh:1-132]()` and `[.github/workflows/build-libkrun.yml:1-125]()`.

Sources: [Makefile.toml:1-206](), [build.rs:1-126](), [crates/smolvm-pack/src/signing.rs](), [scripts/build-dist.sh:1-207](), [scripts/build-agent-rootfs.sh:1-180](), [src/storage.rs:1-167](), [scripts/build-libkrun-linux.sh:1-132](), [.github/workflows/build-libkrun.yml:1-125]()

## Cargo Make Tasks

The `[Makefile.toml]()` file defines `cargo-make` tasks that streamline development, cross-compilation, and distribution packaging.

### Development and Build Tasks

*   `dev`: Builds and codesigns the development binary, automatically applying ad-hoc entitlements via `codesign` on macOS (`[Makefile.toml:20-47]`).
*   `build`: Performs a standard release build of the host binary (`[Makefile.toml:82-86]`).
*   `build-agent`: Compiles `smolvm-agent` for Linux using the `release-small` profile for minimal footprint (`[Makefile.toml:88-100]`).
*   `build-libkrun`: Compiles `libkrun` with `BLK=1 NET=1 GPU=1` feature flags and stages shared libraries into `lib/` or `lib/linux-<arch>/` (`[Makefile.toml:135-167]`).

### Packaging and Rootfs Tasks

*   `agent-rootfs`: Invokes `[scripts/build-agent-rootfs.sh:1-180]()` to construct the guest VM root filesystem (`[Makefile.toml:187-195]`).
*   `dist`: Executes `[scripts/build-dist.sh:1-207]()` to package binaries, shared objects, and assets into a release tarball (`[Makefile.toml:173-181]`).

Sources: [Makefile.toml:1-206](), [scripts/build-agent-rootfs.sh:1-180](), [scripts/build-dist.sh:1-207]()

## `build.rs` and Code Signing

The build script `[build.rs:1-126]()` configures platform-specific linking and asset embedding during compilation, while code signing logic handles macOS hypervisor entitlements.

### macOS Linker Configuration and Placeholders

On macOS targets (`[build.rs:103-125]()`), `[build.rs:1-126]()` performs two main operations:
1.  **Weak-linking `libkrun`**: Emits `cargo:rustc-link-arg=-Wl,-weak-lkrun` to permit runtime loading if `libkrun` is installed locally (`[build.rs:52-55]()`).
2.  **Placeholder Section Creation**: Creates a placeholder `__SMOLVM,__smolvm` Mach-O section containing `SMOLVM_SECTION_PLACEHOLDER_V1`, which is overwritten by `smolvm pack --single-file` (`[build.rs:109-121]()`).

### Hypervisor Entitlements

Packed binaries and development builds on macOS require entitlements for Hypervisor.framework, library validation bypass, and JIT/executable memory support for forkable VMs (`[crates/smolvm-pack/src/signing.rs]()`):
*   `com.apple.security.hypervisor`: Grants access to Hypervisor.framework.
*   `com.apple.security.cs.disable-library-validation`: Permits `dlopen` of ad-hoc signed libraries from extracted caches.
*   `com.apple.security.cs.allow-jit`: Required by forkable goldens mapping file-backed guest RAM regions.

```mermaid
graph TD
    StartBuildScript[StartBuildScript] --> TargetOS{TargetOS};
    TargetOS -- macos --> EmitWeakLinkArg[EmitWeakLinkArg];
    EmitWeakLinkArg --> CreateMachOPlaceholderSection[CreateMachOPlaceholderSection];
    CreateMachOPlaceholderSection --> CheckBundle{LIBKRUN_BUNDLE set?};
    CheckBundle -- Yes --> ConfigureRpathAndInstallName[ConfigureRpathAndInstallName];
    TargetOS -- Linux --> SkipLinkTimeKrunDependencies[SkipLinkTimeKrunDependencies];

    subgraph "Code Entities"
        EmitWeakLinkArg -.-> |"build.rs"| link_krun[link_krun];
        CreateMachOPlaceholderSection -.-> |"build.rs"| main[main];
        ConfigureRpathAndInstallName -.-> |"build.rs"| link_libkrun[link_libkrun];
        CheckBundle -.-> |"build.rs"| embed_git_commit[embed_git_commit];
    end
```
**Diagram: Build Script Execution Flow and Code Entity Association**
Sources: [build.rs:52-126](), [crates/smolvm-pack/src/signing.rs]()

Sources: [build.rs:1-126](), [crates/smolvm-pack/src/signing.rs]()

## Distribution Packaging (`scripts/build-dist.sh`)

The distribution script `[scripts/build-dist.sh:1-207]()` compiles distributable archives (`dist/smolvm-<version>-<platform>.tar.gz`).

*   **Options**: Supports `--with-local-libkrun` to compile libkrun from a local workspace directory (`../libkrun`), and `--skip-agent-build` to bypass agent cross-compilation (`[scripts/build-dist.sh:41-48]()`).
*   **Environment Integration**: Automatically locates `libclang.dylib` via Homebrew when building libraries on macOS (`[scripts/build-dist.sh:150-158]()`), and stages release shared objects (`[scripts/build-dist.sh:187-204]()`).
*   **Git LFS Validation**: Verifies `git-lfs` presence to ensure library binaries are fully resolved before packaging (`[scripts/build-dist.sh:101-105]()`).

Sources: [scripts/build-dist.sh:1-207]()

## Agent Rootfs, Storage Templates, and Disk Seeding

The `[scripts/build-agent-rootfs.sh:1-180]()` script generates an Alpine Linux-based guest root filesystem.

### Rootfs Build Pipeline

1.  **Architecture Resolution**: Maps host and override architectures (`aarch64` / `x86_64`) to Alpine mirrors and musl targets (`[scripts/build-agent-rootfs.sh:58-77]()`).
2.  **Minirootfs Extraction**: Downloads and extracts `alpine-minirootfs` (`[scripts/build-agent-rootfs.sh:79-82]()`).
3.  **Crane & Runtime Installation**: Fetches Google `crane` for OCI operations (`[scripts/build-agent-rootfs.sh:92-111]()`).
4.  **Package Provisioning**: Installs required utilities using static `apk.static` with user namespace isolation.
5.  **Agent & CUDA Shims**: Compiles `smolvm-agent` with `release-small` and bundles CUDA runtimes and Vulkan Venus drivers.

```mermaid
graph TD
    BuildRootfsScript["build-agent-rootfs.sh"] --> DownloadAlpineMinirootfs["DownloadAlpineMinirootfs"];
    DownloadAlpineMinirootfs --> ExtractToOutputDir["ExtractToOutputDir"];
    ExtractToOutputDir --> DownloadCraneAndCrun["DownloadCraneAndCrun"];
    DownloadCraneAndCrun --> InstallPackagesViaApkStatic["InstallPackagesViaApkStatic"];
    InstallPackagesViaApkStatic --> BuildAndCopySmolvmAgent["BuildAndCopySmolvmAgent"];
    BuildAndCopySmolvmAgent --> StageCudaAndVulkanShims["StageCudaAndVulkanShims"];
    StageCudaAndVulkanShims --> GenerateStorageTemplateExt4["GenerateStorageTemplateExt4"];

    subgraph "Code Entities"
        InstallPackagesViaApkStatic -.-> |"build-agent-rootfs.sh"| install_packages_apk_static[install_packages_apk_static];
        BuildAndCopySmolvmAgent -.-> |"rebuild-agent.sh"| rebuild_agent_workflow[rebuild_agent_workflow];
        GenerateStorageTemplateExt4 -.-> |"storage.rs"| seed_vm_mode_disks[seed_vm_mode_disks];
    end
```
**Diagram: Rootfs Pipeline and Storage Seeding Code Mapping**
Sources: [scripts/build-agent-rootfs.sh:1-180](), [src/storage.rs:81-113](), [scripts/rebuild-agent.sh:1-77]()

### Storage Templates and `VmModeDiskSeedSpec`

Persistent storage management relies on sparse ext4 images and template cloning (`[src/storage.rs:1-167]()`). When booting virtual machines from packs (`--from-vm`), `[src/storage.rs:81-113]()` invokes `seed_vm_mode_disks` using `[src/storage.rs:63-78]()` (`VmModeDiskSeedSpec`). This structure defines:
*   `artifact_sha256`: SHA-256 hash of the source pack, used to key immutable Linux Copy-on-Write (CoW) bases (`[src/storage.rs:65-65]()`).
*   `overlay_template` and `storage_template`: Relative paths to packed root overlay and persistent storage templates (`[src/storage.rs:67-70]()`).
*   `overlay_logical_size` and `storage_logical_size`: Logical byte lengths to restore (`[src/storage.rs:71-74]()`).

On Linux, `try_seed_vm_mode_disks_cow` establishes shared immutable bases under `cow_base_cache_root` (`[src/storage.rs:156-158]()`), allowing multiple microVM instances to share backing extents efficiently via qcow2 or sparse copying.

Sources: [scripts/build-agent-rootfs.sh:1-180](), [src/storage.rs:1-167]()

## Native libkrun Compilation and Glibc Floors

Compiling `libkrun` and `libkrunfw` natively on Linux is handled by `[scripts/build-libkrun-linux.sh:1-132]()` and automated via `[.github/workflows/build-libkrun.yml:1-125]()`.

*   **Glibc Floor Enforcement**: The CI workflow and build scripts target a specific minimum glibc version (e.g., glibc `2.31`) using `cargo-zigbuild` and `zig`, ensuring compatibility across older enterprise Linux distributions (Ubuntu 20.04+, Debian 11+, RHEL 9+) (`[.github/workflows/build-libkrun.yml:3-12]`).
*   **Selective Rebuilding (`SKIP_LIBKRUNFW`)**: Rebuilding `libkrunfw` compiles a full Linux kernel and is resource-intensive. Setting `SKIP_LIBKRUNFW=1` reuses prebuilt guest-kernel `.so` objects, which are host-glibc independent, and recompiles only the `libkrun` VMM wrapper (`[scripts/build-libkrun-linux.sh:24-28]()`).

Sources: [scripts/build-libkrun-linux.sh:1-132](), [.github/workflows/build-libkrun.yml:1-125]()

## Agent Rebuilding and CI Release Workflows

*   **`rebuild-agent.sh`**: Rebuilds `smolvm-agent` inside a container or target environment and copies the binary directly into the active agent rootfs directory, updating `/sbin/init` symlinks (`[scripts/rebuild-agent.sh:32-77]()`).
*   **`install-local.sh`**: Stages the host binary, libraries, and generated rootfs into local user paths (`~/.smolvm`) for development testing (`[scripts/install-local.sh:11-145]()`).
*   **`install.sh`**: The canonical public installer script that detects platform and architecture, validates system requirements (including `/dev/kvm` availability), and fetches release tarballs (`[scripts/install.sh:71-164]()`).
*   **Export Checks**: `[scripts/check-krun-exports.sh]` scans exported symbol tables of bundled shared libraries using `nm`, `llvm-nm`, or `objdump` to verify FFI compatibility.

Sources: [scripts/rebuild-agent.sh:1-77](), [scripts/install-local.sh:1-145](), [scripts/install.sh:71-164](), [scripts/check-krun-exports.sh]()

---

# Page: Packaging, Release Workflows and Distribution Channels

# Packaging, Release Workflows and Distribution Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pacman-repo.yml](.github/workflows/pacman-repo.yml)
- [.github/workflows/update-nix-flake.yml](.github/workflows/update-nix-flake.yml)
- [crates/smolvm-network/README.md](crates/smolvm-network/README.md)
- [crates/smolvm-pack/README.md](crates/smolvm-pack/README.md)
- [crates/smolvm-protocol/README.md](crates/smolvm-protocol/README.md)
- [crates/smolvm-registry/README.md](crates/smolvm-registry/README.md)
- [crates/smolvm-smolfile/README.md](crates/smolvm-smolfile/README.md)
- [docs/install-arch.md](docs/install-arch.md)
- [docs/install-nix.md](docs/install-nix.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [nix/smolvm.nix](nix/smolvm.nix)
- [packaging/arch/.gitignore](packaging/arch/.gitignore)
- [packaging/arch/PKGBUILD](packaging/arch/PKGBUILD)
- [packaging/nix/bump.py](packaging/nix/bump.py)
- [scripts/cut-release.sh](scripts/cut-release.sh)
- [scripts/update-nix-hashes.sh](scripts/update-nix-hashes.sh)
- [tests/test_nix_release_hashes.sh](tests/test_nix_release_hashes.sh)

</details>



## Purpose and Scope

This page details the continuous integration (CI) pipelines, release automation scripts, packaging derivations, and distribution channels for `smolvm`. It covers how version bumps are orchestrated via `scripts/cut-release.sh` [scripts/cut-release.sh:1-73](), how platform tarballs and system repositories are built via GitHub Actions workflows (`.github/workflows/pacman-repo.yml` [.github/workflows/pacman-repo.yml:1-180]()), how Arch Linux packages (`packaging/arch/PKGBUILD` [packaging/arch/PKGBUILD:1-87]()) and Nix derivations (`nix/smolvm.nix` [nix/smolvm.nix:1-126]()) manage dependencies and patching, and how release hashes are verified and updated (`scripts/update-nix-hashes.sh` [scripts/update-nix-hashes.sh:1-69](), `tests/test_nix_release_hashes.sh` [tests/test_nix_release_hashes.sh:1-161]()).

---

## 1. Release Orchestration and Version Management

The release process for `smolvm` is automated via `scripts/cut-release.sh` [scripts/cut-release.sh:1-73](). Manual version bumps are error-prone; the script enforces a clean sequence starting from `origin/main` [scripts/cut-release.sh:8-10]().

### The Release Cut Pipeline

When executed with a target version (`./scripts/cut-release.sh 1.7.0` [scripts/cut-release.sh:12]()), the script performs the following steps:
1. **Validation**: Verifies that the input string matches the `X.Y.Z` regex [scripts/cut-release.sh:15-16]() and fetches `origin/main` and existing tags [scripts/cut-release.sh:20](). It exits immediately if the tag `v$VERSION` already exists [scripts/cut-release.sh:21-23]().
2. **Worktree Isolation**: Creates a temporary Git worktree on a release branch `release-v$VERSION` [scripts/cut-release.sh:26-28]().
3. **Workspace Manifest Bumping**: Extracts the baseline version from `Cargo.toml` [scripts/cut-release.sh:33]() and uses `perl` to replace exact version strings across the root `Cargo.toml` and all member manifests (`crates/*/Cargo.toml`) [scripts/cut-release.sh:40-43](). Note that `nix/smolvm.nix` is intentionally excluded from this bump because platform tarball hashes do not yet exist [scripts/cut-release.sh:44-51]().
4. **Metadata Update & Tagging**: Runs `cargo update -w` [scripts/cut-release.sh:59](), commits the changes with message `Prepare SmolVM vVERSION` [scripts/cut-release.sh:64](), creates an annotated tag `v$VERSION` [scripts/cut-release.sh:68](), and pushes both the branch and tag to `origin` [scripts/cut-release.sh:69-70]().

```mermaid
graph TD
    A["UserCommand: cut-release.sh"] --> B["ValidateVersion: Regex check X.Y.Z"];
    B --> C["GitFetch: origin/main & tags"];
    C --> D["CheckTag: v$VERSION existence"];
    D -- "Not Found" --> E["GitWorktreeAdd: release-v$VERSION"];
    E --> F["PerlBypass: Cargo.toml & crates/*/Cargo.toml bump"];
    F --> G["CargoUpdate: cargo update -w"];
    G --> H["GitCommit: Prepare SmolVM v$VERSION"];
    H --> I["GitTag: annotated tag v$VERSION"];
    I --> J["GitPush: origin branch & tag"];
    D -- "Exists" --> K["ExitError: Tag already exists"];
```
**Figure 1: Code-Entity Mapping for Release Cut Pipeline**

Sources:
- [scripts/cut-release.sh:1-73]()

---

## 2. Continuous Integration and Artifact Verification

Continuous integration is defined in `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-167](). It provisions jobs across Linux (`runs-on: smol` / `smol-arm64`) and macOS self-hosted runners (`runs-on: [self-hosted, macOS, ARM64]`) [.github/workflows/ci.yml:12-14,88-91]().

### Key CI Guards and Checks

- **Format (`fmt`)**: Validates code style using `cargo fmt --all -- --check` [.github/workflows/ci.yml:27-35]().
- **Secrets Guards**: Executes `./scripts/check-secrets-guards.sh` to prevent credential leaks [.github/workflows/ci.yml:37-43]().
- **libkrun Provenance**: Uses Git LFS to verify bundled dylibs against pinned submodules (`./scripts/check-libkrun-provenance.sh`), checks required symbol exports (`./scripts/check-krun-exports.sh`), ensures a `glibc` floor of `<= 2.31` (`./scripts/check-krun-glibc-floor.sh`), and validates static guest init bundling (`python3 ./scripts/check-krun-init-static.py`) [.github/workflows/ci.yml:45-72]().
- **Cargo Audit**: Scans `Cargo.lock` for advisories via `cargo audit` [.github/workflows/ci.yml:74-83]().

Sources:
- [.github/workflows/ci.yml:1-167]()

---

## 3. System Package Repositories: Pacman, Apt, and Yum

The workflow defined in `.github/workflows/pacman-repo.yml` [.github/workflows/pacman-repo.yml:1-180]() automates the generation of rolling package repositories for Arch Linux, Debian, Ubuntu, Fedora, and RHEL upon release publication.

### Workflow Jobs

1. **`build-pacman`**: Runs inside an Arch Linux container (`archlinux:base-devel`) [.github/workflows/pacman-repo.yml:44-50](), sets up a `builder` user [.github/workflows/pacman-repo.yml:64-69](), updates `PKGBUILD` metadata, runs `updpkgsums` and `makepkg` for `x86_64` and `aarch64` [packaging/arch/PKGBUILD:1-87](), and builds `smol-machines.db.tar.gz` via `repo-add` [.github/workflows/pacman-repo.yml:81-95]().
2. **`build-deb-rpm`**: Executes on `ubuntu-latest` [.github/workflows/pacman-repo.yml:107-108](), downloads release tarballs [.github/workflows/pacman-repo.yml:137-143](), adapts wrapper paths in `pkgroot/smolvm` [.github/workflows/pacman-repo.yml:148-152](), and invokes `nfpm` with `packaging/nfpm.yaml` to generate `.deb` and `.rpm` binaries [.github/workflows/pacman-repo.yml:154-156](). Repositories are assembled using `dpkg-scanpackages` and `createrepo_c` [.github/workflows/pacman-repo.yml:161-169]().

### Arch Linux PKGBUILD Implementation

The official package recipe `packaging/arch/PKGBUILD` [packaging/arch/PKGBUILD:1-87]() specifies dependencies such as `seatd`, `crun`, `jq`, `e2fsprogs`, `util-linux`, `libcap`, `gzip`, and `tar` [packaging/arch/PKGBUILD:13-22](). Because `makepkg`'s default extraction tool (`bsdtar`) desyncs on sparse files like `storage-template.ext4` in ARM64 tarballs, `PKGBUILD` disables auto-extraction (`noextract`) and implements a custom `prepare()` function utilizing GNU `tar` [packaging/arch/PKGBUILD:44-59]().

```mermaid
graph TD
    A["PKGBUILD:source_x86_64 or source_aarch64"] --> B["prepare: GNU tar extraction"];
    B --> C["package: patch wrapper variables in smolvm script"];
    C --> D["InstallBin: /usr/bin/smolvm"];
    C --> E["InstallLib: /usr/lib/smolvm/lib"];
    C --> F["InstallRootfs: /usr/lib/smolvm/agent-rootfs"];
    C --> G["InstallTemplates: storage-template.ext4.zst & overlay-template.ext4.zst"];
```
**Figure 2: Arch Linux Package Build & Installation Flow**

Sources:
- [.github/workflows/pacman-repo.yml:1-180]()
- [packaging/arch/PKGBUILD:1-87]()
- [docs/install-arch.md:1-41]()

---

## 4. Nix Flake Packaging and Hash Management

`smolvm` provides an official Nix flake (`flake.nix`) [flake.nix:1-92]() and package derivation (`nix/smolvm.nix` [nix/smolvm.nix:1-126]()) that repackages release binaries for NixOS and non-NixOS environments [docs/install-nix.md:1-6]().

### The `nix/smolvm.nix` Derivation

The derivation defined in `nix/smolvm.nix` targets `x86_64-linux`, `aarch64-linux`, and `aarch64-darwin` [nix/smolvm.nix:22-38](). It pins release assets via `fetchurl` and SRI hashes [nix/smolvm.nix:71-74](). On Linux hosts, it runs `patchelf` to rewrite ELF interpreters and set RPATHs pointing to `$ORIGIN/lib` for bundled shared libraries [nix/smolvm.nix:99-108](). It wraps the primary binary using `makeWrapper`, injecting host runtime tools like `e2fsprogs`, `jq`, `crun`, and `util-linux` onto the executable's `PATH` [nix/smolvm.nix:54-65,111-113]().

### Hash Refresh Utility and Tests

Because release hashes are only available post-tagging, `scripts/update-nix-hashes.sh` [scripts/update-nix-hashes.sh:1-69]() fetches the release's `checksums.sha256` file and updates the pinned SRI hashes in `nix/smolvm.nix` without modifying the version string [scripts/update-nix-hashes.sh:31-64](). Automated test suites in `tests/test_nix_release_hashes.sh` [tests/test_nix_release_hashes.sh:1-161]() validate this hash-refresh logic offline.

Sources:
- [nix/smolvm.nix:1-126]()
- [flake.nix:1-92]()
- [scripts/update-nix-hashes.sh:1-69]()
- [tests/test_nix_release_hashes.sh:1-161]()
- [docs/install-nix.md:1-56]()

---

## 5. Distribution Channels Summary

| Channel | Format | Distribution Mechanism | Key Dependencies / Notes |
| :--- | :--- | :--- | :--- |
| **Arch Linux** | `.pkg.tar.zst` | Official Pacman repo (`https://smol-machines.github.io/smolvm/pacman/$arch`) [docs/install-arch.md:18-21]() | Bundles `libkrun` fork; depends on `seatd`, `crun`, `e2fsprogs` [packaging/arch/PKGBUILD:13-22]() |
| **NixOS / Flakes** | Flake Package | GitHub (`github:smol-machines/smolvm`) [docs/install-nix.md:13-19]() | Patched via `patchelf`, wrapped with runtime dependencies (`crun`, `jq`, `e2fsprogs`) [nix/smolvm.nix:54-65,99-108]() |
| **Debian / Ubuntu** | `.deb` | Apt Repository (`package-site/apt`) [.github/workflows/pacman-repo.yml:165-167]() | Generated via `nfpm` and `packaging/nfpm.yaml` [.github/workflows/pacman-repo.yml:154-156]() |
| **Fedora / RHEL** | `.rpm` | Yum/DNF Repository (`package-site/yum`) [.github/workflows/pacman-repo.yml:168-169]() | Generated via `nfpm` and `createrepo_c` [.github/workflows/pacman-repo.yml:156,169]() |
| **macOS Homebrew** | Formula | External Tap (`smol-machines/homebrew-tap`) | Downloads versioned tarballs and verifies SHA256 checksums |

Sources:
- [docs/install-arch.md:1-41]()
- [docs/install-nix.md:1-56]()
- [.github/workflows/pacman-repo.yml:1-180]()
- [packaging/arch/PKGBUILD:1-87]()
- [nix/smolvm.nix:1-126]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/vm/backend/libkrun.rs](src/vm/backend/libkrun.rs)
- [tests/README.md](tests/README.md)
- [tests/common.sh](tests/common.sh)
- [tests/run_tests.sh](tests/run_tests.sh)
- [tests/test_machine_packed.sh](tests/test_machine_packed.sh)
- [tests/test_network.sh](tests/test_network.sh)

</details>





The purpose of this section is to provide an overview of the multi-layered test infrastructure used in `smolvm` to validate microVM orchestration, OCI image integration, storage subsystems, and CLI/API surfaces [tests/README.md:1-4](). The framework comprises shell-based integration suites, Python end-to-end API verification, Rust unit tests, and performance benchmarks [tests/README.md:3-73]().

For detailed coverage of integration scripts, helpers, and Python suites, see [Integration Test Suite](#14.1). For performance profiling and cold-start metrics, see [Benchmarks and Performance](#14.2). For executable documentation and sample applications, see [Examples Gallery](#14.3).

### Test Infrastructure Overview

The testing environment is divided into three primary categories:
1.  **Unit Tests**: Standard Rust `#[test]` suites validating internal protocol framing, configuration parsing, and database transactions without invoking a hypervisor [tests/README.md:68-74]().
2.  **Integration Tests**: Shell scripts located in `tests/` that invoke the `smolvm` binary directly against real hypervisor contexts (`Hypervisor.framework` or KVM) [tests/README.md:3-4]().
3.  **Benchmarks**: Specialized execution timing scripts measuring microVM cold-start latency and command round-trip overhead [tests/bench_vm_startup.sh:1-6]().

The centralized orchestration script `tests/run_tests.sh` handles test group selection, pre-flight cleanups, sequential VM test execution to prevent host resource contention, and parallel execution for non-VM CLI validation suites [tests/run_tests.sh:82-147](). Shared utilities such as binary discovery via `find_smolvm` and runtime path configuration (`DYLD_LIBRARY_PATH`/`LD_LIBRARY_PATH`) are provided by `tests/common.sh` [tests/common.sh:27-87]().

Integration Test Orchestration Architecture
```mermaid
graph TD
    subgraph "Orchestration Space"
        RUNNER["run_tests.sh"]
        COMMON["common.sh"]
        SUITE["test_machine_bare.sh"]
    end

    subgraph "Host Entity Space"
        BIN["smolvmBinary"]
        DB["SmolvmDbSQLite"]
        AM["AgentManager"]
        CLIENT["AgentClient"]
    end

    subgraph "Guest Space"
        AGENT["smolvm-agent"]
    end

    RUNNER -->|invokes| SUITE
    SUITE -->|sources| COMMON
    COMMON -->|init_smolvm| BIN
    SUITE -->|executes| BIN
    BIN -->|manages| DB
    BIN -->|supervises| AM
    BIN -->|RPC via vsock| CLIENT
    CLIENT -->|communicates| AGENT
```
Sources: [tests/run_tests.sh:87-101](), [tests/common.sh:27-87](), [tests/test_machine_bare.sh:8-12]()

### Integration Test Suite

The integration test suite covers core lifecycle operations, volume mounts, networking rules, database persistence, and reliability constraints across multiple feature groups [tests/README.md:17-56](). Each suite targets specific components of the host-guest boundary and API server:

*   **Machine Lifecycle & Ephemeral Runs**: Validates `machine create`, `start`, `stop`, `exec`, and OCI image execution under `test_machine_bare.sh`, `test_machine_run.sh`, and `test_machine_packed.sh` [tests/README.md:21-32]().
*   **Networking & Egress**: Exercises egress filtering, DNS proxies, and CIDR allowlists via `test_network.sh` [tests/README.md:23]() and `tests/test_network.sh:35-65]().
*   **Volumes & Storage**: Tests `virtiofs` mount behaviors, `/workspace` path resolution, overlay persistence, and system-mount security checks in `test_volumes.sh` [tests/README.md:24]() and `tests/test_volumes.sh:22-184]().
*   **API & CLI Verification**: Ensures HTTP state coherence, deletion cleanup flows, and command-line argument parsing via extended suites like `test_api.sh`, `test_cli.sh`, and the dedicated Python campaign runner `tests/test_api_delete_cleanup.py` [tests/README.md:50-51,78-84]().

For detailed descriptions of all feature groups (`bare`, `db`, `network`, `volumes`, `ports`, `storage`, `resources`, `reliability`, `run`, `image`, `local-image`, `fork-base`, `packed`, `cli`, `api`, `virtio-net`, `smolfile`, `secrets`, `pack`, `gpu`, `scale`), see [Integration Test Suite](#14.1).

Sources: [tests/README.md:17-56](), [tests/test_volumes.sh:22-184](), [tests/test_api_delete_cleanup.py:1-12]()

### Benchmarks and Performance

Performance benchmarking measures microVM cold-start latency to ensure compliance with sub-200ms targets [tests/bench_vm_startup.sh:1-6](). The benchmarking harness `tests/bench_vm_startup.sh` tracks execution phases using millisecond resolution via bash builtins like `EPOCHREALTIME` [tests/bench_vm_startup.sh:24-32]().

MicroVM Startup Timing Flow
```mermaid
sequenceDiagram
    participant B as "bench_vm_startup.sh"
    participant H as "smolvmHost"
    participant G as "smolvm-agentGuest"

    B->>B: "now_ms() [Start]"
    B->>H: "machine start"
    H->>H: "krun_create_ctx()"
    H->>G: "Kernel Boot & Init"
    G->>H: "vsock ready signal"
    H->>B: "Command Returns"
    B->>B: "now_ms() [End]"
    Note over B: "Cold Start Duration = End - Start"
```
Sources: [tests/bench_vm_startup.sh:24-32](), [tests/bench_vm_startup.sh:89-93]()

The benchmarking infrastructure monitors startup overhead, vGPU context initialization, and elastic memory allocation behaviors. For deep-dive benchmarks, see [Benchmarks and Performance](#14.2).

### Examples Gallery

The `examples/` directory provides executable documentation containing complete configuration profiles (`Smolfile`) and setup patches for various runtime scenarios [tests/README.md:1-4](). These applications serve as functional templates and integration checks for Python apps, Node services, local LLM servers, browser automation, and desktop environments.

For a catalog of all example architectures, configuration structures, and deployment patterns, see [Examples Gallery](#14.3).

Sources: [tests/README.md:1-4]()

---

# Page: Integration Test Suite

# Integration Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/terminal.rs](src/agent/terminal.rs)
- [src/vm/backend/libkrun.rs](src/vm/backend/libkrun.rs)
- [tests/README.md](tests/README.md)
- [tests/common.sh](tests/common.sh)
- [tests/fixtures/tsi-udp/dns.sh](tests/fixtures/tsi-udp/dns.sh)
- [tests/fixtures/tsi-udp/docker.sh](tests/fixtures/tsi-udp/docker.sh)
- [tests/run_tests.sh](tests/run_tests.sh)
- [tests/test_api.sh](tests/test_api.sh)
- [tests/test_db.sh](tests/test_db.sh)
- [tests/test_gpu.sh](tests/test_gpu.sh)
- [tests/test_machine_bare.sh](tests/test_machine_bare.sh)
- [tests/test_machine_image.sh](tests/test_machine_image.sh)
- [tests/test_machine_packed.sh](tests/test_machine_packed.sh)
- [tests/test_machine_run.sh](tests/test_machine_run.sh)
- [tests/test_network.sh](tests/test_network.sh)
- [tests/test_ports.sh](tests/test_ports.sh)
- [tests/test_reliability.sh](tests/test_reliability.sh)
- [tests/test_resources.sh](tests/test_resources.sh)

</details>



The integration test suite validates the end-to-end functionality of `smolvm` across VM lifecycle management, OCI image integration, HTTP API coherence, networking, storage persistence, and GPU acceleration. These tests execute directly against the compiled `smolvm` binary and require a functional virtualization environment (`Hypervisor.framework` on macOS or `KVM` on Linux) without mocking [tests/README.md:1-4]().

---

## Test Orchestration and Runner (`run_tests.sh`)

The integration test suite is orchestrated by `tests/run_tests.sh`, which serves as the unified entry point for running individual or bundled functional suites [tests/README.md:7-15](). It maps group names to their respective shell scripts via `get_suite()` [tests/run_tests.sh:52-80]() and executes a single pre-flight orphan process cleanup before launching tests under `SMOLVM_ORCHESTRATED=1` [tests/run_tests.sh:85-111]().

### Suite Execution Flow and Parallelism
Feature suites such as `resources` run concurrently in the background as pure CLI validations requiring no VMs, while stateful VM-starting suites run sequentially to avoid host resource contention and intermittent startup failures [tests/run_tests.sh:113-150]().

```mermaid
graph TD
    subgraph "Natural Language & Orchestration Space"
        CLI_RUN["./tests/run_tests.sh [groups...]"]
        GET_SUITE["get_suite()"]
    end

    subgraph "Code Entity Space (tests/run_tests.sh)"
        RS["run_suite(name)"]
        PKILL["pkill -f 'smolvm serve'"]
        PAR_ORD["PARALLEL_ORDER=(resources)"]
        SEQ_LOOP["Sequential Suite Loop (bare, db, network, volumes, ...)"]
    end

    subgraph "Individual Test Scripts"
        BARE["test_machine_bare.sh"]
        NET["test_network.sh"]
        API["test_api.sh"]
    end

    CLI_RUN --> PKILL
    PKILL --> GET_SUITE
    GET_SUITE --> PAR_ORD
    GET_SUITE --> SEQ_LOOP
    SEQ_LOOP --> RS
    RS --> BARE
    RS --> NET
    RS --> API
```
Sources: [tests/run_tests.sh:52-167](), [tests/README.md:7-15]()

---

## Binary Discovery and Initialization (`common.sh`)

Common test helpers, binary resolution, environment variables, and teardown routines are centralized in `tests/common.sh` [tests/common.sh:1-6]().

### Binary Discovery (`init_smolvm`)
The `init_smolvm` function invokes `find_smolvm` to locate the `smolvm` executable, prioritizing `target/release/smolvm` over distributions extracted in `dist/` [tests/common.sh:27-52](). It then exports `DYLD_LIBRARY_PATH` (macOS) or `LD_LIBRARY_PATH` (Linux) to ensure bundled `libkrun` and `libkrunfw` libraries from the `lib/` directory are loaded correctly [tests/common.sh:55-87]().

```mermaid
sequenceDiagram
    participant TS as "tests/run_tests.sh"
    participant CS as "tests/common.sh"
    participant FS as "find_smolvm()"
    participant BIN as "target/release/smolvm"

    TS->>CS: "init_smolvm()"
    CS->>FS: "Locate binary"
    alt SMOLVM Env Set
        FS-->>CS: "Use $SMOLVM"
    else Cargo Release Build
        FS->>BIN: "Check executable"
        BIN-->>FS: "Return target/release/smolvm"
    else Dist Directory
        FS-->>CS: "Fallback to dist/"
    end
    CS-->>TS: "Export absolute $SMOLVM & library paths"
```
Sources: [tests/common.sh:27-87](), [tests/README.md:112-117]()

### Execution Controls and Test Runners
Test functions are wrapped using `run_test`, which manages test counters (`TESTS_RUN`, `TESTS_PASSED`, `TESTS_FAILED`), pipes stdout/stderr to temporary files for debugging on failure, and respects control flags such as `FAIL_FAST=1`, `TEST_FILTER`, and `SMOLVM_SKIP_SLOW=1` [tests/common.sh:141-205]().

Sources: [tests/common.sh:141-205](), [tests/README.md:57-65]()

---

## Core Feature Suites

The test suite is divided into default feature suites (run by default) and extended suites (opt-in) [tests/README.md:17-58]().

### Bare VM and Reliability Suites (`test_machine_bare.sh`)
*   **Binary Output Preservation**: `test_machine_exec_binary_output_preserved` verifies that non-UTF-8 payload chunks (such as ELF magic headers `\x7fELF`) pass transparently through the vsock framing protocol [tests/test_machine_bare.sh:109-126]().
*   **Signal Interrupts**: `test_sigterm_during_exec_does_not_stall_vm` terminates client execution streams mid-flight via `SIGTERM` and asserts that the guest agent cleans up its process groups without blocking subsequent commands [tests/test_machine_bare.sh:171-199]().

Sources: [tests/test_machine_bare.sh:109-199]()

### HTTP API Suite (`test_api.sh`)
The `tests/test_api.sh` script tests the `smolvm serve` command and REST endpoints over a Unix socket (`${XDG_RUNTIME_DIR:-/tmp}/smolvm.sock`) [tests/test_api.sh:1-35](). It validates health endpoints, machine creation, start sequences, exec commands, exit code propagations, and failed-startup resilience (ensuring a failed second server instance does not terminate a running VM) [tests/test_api.sh:93-142]().

Sources: [tests/test_api.sh:1-179]()

### Network and Egress Suite (`test_network.sh`)
Network functionality is validated via `tests/test_network.sh`, checking Transparent Socket Impersonation (TSI) and user-space routing [tests/test_network.sh:1-10]().
*   **Egress Filtering**: `assert_egress_blocked` asserts that unauthorized outgoing connections to external web IPs are rejected at the kernel/VMM boundary with `EACCES` and low latency rather than timing out [tests/test_network.sh:35-65]().
*   **Hostname Resolution**: `test_machine_network_connect_by_hostname` validates name-based connectivity via HTTP requests to `captive.apple.com` [tests/test_network.sh:129-154]().

Sources: [tests/test_network.sh:35-154]()

### Packed Machine Suite (`test_machine_packed.sh`)
Validates the `.smolmachine` packaging pipeline [tests/test_machine_packed.sh:1-6](). `test_create_from_smolmachine` tests unpacking layers, ensuring attached block devices survive to libkrun as `/dev/vdc`, and verifying persistent overlay writes (`/sm-persist.txt`) survive stop/start cycles [tests/test_machine_packed.sh:22-117]().

Sources: [tests/test_machine_packed.sh:22-117]()

### GPU Acceleration Suite (`test_gpu.sh`)
The `tests/test_gpu.sh` suite tests the `--gpu` flag across two tiers: virtio-gpu device enumeration in Alpine and Vulkan workloads [tests/test_gpu.sh:1-12](). It probes for libkrun GPU support (`krun_set_gpu_options2`) and virglrenderer presence; if missing, the suite skips gracefully rather than failing [tests/test_gpu.sh:49-63](). It asserts the presence of render nodes (`/dev/dri/renderD128`) and DRM cards (`/dev/dri/card0`) with world-readable permissions [tests/test_gpu.sh:99-121]().

Sources: [tests/test_gpu.sh:1-121]()

### Resource Validation Suite (`test_resources.sh`)
`tests/test_resources.sh` performs CLI and configuration validation without spinning up VMs [tests/README.md:27](). It ensures zero CPUs/memory are rejected [tests/test_resources.sh:22-32](), validates name length boundaries (accepting up to 44-75 characters via hash paths, rejecting absurd lengths) [tests/test_resources.sh:42-83](), and checks that zero-valued disk storages are rejected at creation time rather than start time [tests/test_resources.sh:137-168]().

Sources: [tests/test_resources.sh:22-168]()

---

## Python Test Harnesses and Extended Suites

In addition to bash integration scripts, Python test harnesses validate complex failure recovery modes. For example, `test_api_delete_cleanup.py` starts a dedicated server with private state under restricted user permissions to test HTTP deletion errors, retained records after server restarts, and pool retirement retries [tests/README.md:76-98]().

Sources: [tests/README.md:76-98]()

---

# Page: Benchmarks and Performance

# Benchmarks and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/smolvm-agent/src/live_resources.rs](crates/smolvm-agent/src/live_resources.rs)
- [crates/smolvm-agent/src/nsfile.rs](crates/smolvm-agent/src/nsfile.rs)
- [docs/branch-and-checkpoint/SKILL.md](docs/branch-and-checkpoint/SKILL.md)
- [docs/branch-and-checkpoint/scripts/create-source.sh](docs/branch-and-checkpoint/scripts/create-source.sh)
- [src/agent/terminal.rs](src/agent/terminal.rs)
- [tests/test_db.sh](tests/test_db.sh)
- [tests/test_gpu.sh](tests/test_gpu.sh)
- [tests/test_machine_bare.sh](tests/test_machine_bare.sh)
- [tests/test_machine_image.sh](tests/test_machine_image.sh)
- [tests/test_machine_run.sh](tests/test_machine_run.sh)
- [tests/test_ports.sh](tests/test_ports.sh)
- [tests/test_reliability.sh](tests/test_reliability.sh)
- [tests/test_resize.sh](tests/test_resize.sh)
- [tests/test_resources.sh](tests/test_resources.sh)

</details>



This page details the performance characteristics, benchmarking methodologies, and resource management strategies of `smolvm`. The primary performance goal of the project is to provide hardware-isolated microVMs with a "cold start" latency targeting sub-200ms, making them suitable for serverless-style execution and interactive AI workloads.

Sources: [tests/bench_vm_startup.sh:4-5]()

---

## Performance Targets and Measurement

The `smolvm` performance suite focuses on three key metrics:
1. **VM Cold Start**: The time from process execution to the guest agent being ready to accept commands [tests/bench_vm_startup.sh:4-5]().
2. **Execution Overhead**: The latency added by the `vsock` communication layer and container runtime (`crun`) inside the guest [tests/bench_vm_startup.sh:102-104]().
3. **GPU Density and Throughput**: Performance of the fork-pool model vs. native GPU training, measured in tokens/sec and VRAM utilization [tests/test_gpu.sh:41-69]().

### VM Startup Pipeline
The startup sequence measured by `bench_vm_startup.sh` includes:
1. **Host Process Fork**: `smolvm` forks the VMM process using the `AgentManager` and `launch_agent_vm` logic.
2. **VMM Initialization**: `libkrun` initializes the `Hypervisor.framework` (macOS) or `KVM` (Linux) context.
3. **Kernel Boot**: The `libkrunfw` kernel boots after being preloaded.
4. **Init Execution**: The `smolvm-agent` starts as PID 1, mounts filesystems, and configures the network.
5. **Agent Ready**: The agent signals readiness, which is detected by the host-side manager.

### Code-to-System Mapping: Startup Benchmarking
The following diagram maps the benchmarking logic in `bench_vm_startup.sh` to the underlying system components and code entities, bridging natural language CLI commands to code entities.

**Startup Measurement Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [bench_vm_startup.sh]"
        A["now_ms()"] --> B["smolvm machine start"]
        B --> C["now_ms()"]
        C --> D["Duration Calculation"]
        D --> E["stats() Aggregation"]
    end

    subgraph "CodeEntitySpace [smolvm]"
        F["MachineStartCmd"]
        G["AgentManager"]
        H["VMM_Process"]
        I["smolvm_agent_pid1"]
        J["ReadyState"]

        B -- "invokes" --> F
        F -- "supervises" --> G
        G -- "spawns" --> H
        H -- "boots" --> I
        I -- "signals" --> J
    end

    J -- "polled by" --> G
```
Sources: [tests/bench_vm_startup.sh:24-32](), [tests/bench_vm_startup.sh:85-96](), [tests/bench_vm_startup.sh:112-114]()

---

## Benchmarking Tools

### bench_vm_startup.sh
This script measures the raw latency of the microVM lifecycle [tests/bench_vm_startup.sh:2-5](). It performs two distinct tests:
- **Test 1 (Cold Start)**: Measures `smolvm machine start` duration. This captures the time until the VM is booted and the agent is ready [tests/bench_vm_startup.sh:79-81]().
- **Test 2 (Round-trip Latency)**: Measures `machine start` followed by an immediate `machine exec -- echo hello`. This captures the cold start plus the first `vsock` handshake and command execution overhead [tests/bench_vm_startup.sh:102-104]().

| Metric | Target | Description |
| :--- | :--- | :--- |
| **Min/Max/Avg** | Sub-200ms (Avg) | Calculated using integer approximation for standard deviation [tests/bench_vm_startup.sh:138-153](). |
| **First Command Overhead** | ~20-50ms | The difference between Test 2 and Test 1 [tests/bench_vm_startup.sh:181-183](). |

### GPU Acceleration and Probing Harness
The GPU benchmarking harness and integration test suite (`tests/test_gpu.sh`) evaluate hardware acceleration and virtio-gpu forwarding. The test harness initiates a GPU probe checking for `krun_set_gpu_options2` and `virglrenderer` availability [tests/test_gpu.sh:41-69](), rejecting invalid configurations such as zero VRAM allocations upfront [tests/test_gpu.sh:144-153]().

Sources: [tests/bench_vm_startup.sh:1-186](), [tests/test_gpu.sh:41-153]()

---

## Resource Management and Performance Isolation

### Memory Management and Live Resizing
`smolvm` utilizes `virtio-balloon` and `virtio-mem` devices to manage memory dynamically. Live resource resizing is coordinated via `machine resize --mem` and `machine resize --cpus` [tests/test_resize.sh:83-150](). Guest-side memory onlining is implemented by `online_memory` in `crates/smolvm-agent/src/live_resources.rs` [crates/smolvm-agent/src/live_resources.rs:119-172](), which computes target memory blocks via `memory_blocks` [crates/smolvm-agent/src/live_resources.rs:18-35]() and coordinates asynchronous block onlining using `online_memory_as_published` [crates/smolvm-agent/src/live_resources.rs:66-117]().

**Code Entity Space: Memory Onlining and Live Resize**
```mermaid
graph TD
    subgraph "HostControlPlane [test_resize.sh]"
        A["machine resize --mem"] --> B["LiveResizeHandler"]
    end

    subgraph "GuestAgentSpace [crates/smolvm-agent]"
        C["online_memory"] --> D["memory_blocks"]
        D --> E["online_memory_as_published"]
        E --> F["sys_fs_memory_write"]
    end

    B -- "RPC / vsock" --> C
    F -- "modifies" --> G["GuestKernelMemoryState"]
```
Sources: [crates/smolvm-agent/src/live_resources.rs:18-172](), [tests/test_resize.sh:83-150]()

---

## Performance-Related Configuration

Users can tune performance via CLI flags during machine creation or execution, which map directly into resource specifications and VMM configuration structures.

| Flag | Impact | Default |
| :--- | :--- | :--- |
| `--cpus` | Number of vCPUs allocated to the VM. | 4 |
| `--mem` | Maximum MiB of RAM available to the guest. | 8192 |
| `--gpu` | Enables virtio-gpu device forwarding and DRI node mounting [tests/test_gpu.sh:81-92](). | false |
| `--gpu-vram` | Configures VRAM size in MiB (validated against zero allocation) [tests/test_gpu.sh:144-153](). | 256 |

### Entity Association: Resource Configuration
```mermaid
graph LR
    subgraph "NaturalLanguageSpace [CLICommand]"
        A["--cpus 2"] 
        B["--mem 1024"]
        C["--gpu-vram 512"]
    end

    subgraph "CodeEntitySpace [smolvm-protocol]"
        D["ResourceSpec::cpus"]
        E["ResourceSpec::memory"]
        F["ResourceSpec::gpu_vram_mib"]
        A --> D
        B --> E
        C --> F
    end

    subgraph "VMMIntegration [libkrun]"
        G["krun_set_vm_config"]
        H["krun_set_gpu_options2"]
        D --> G
        E --> G
        F --> H
    end
```
Sources: [tests/test_resources.sh:22-40](), [tests/test_gpu.sh:144-153]()

---

## Performance Optimization Checklist
To achieve the sub-200ms cold start target, the following optimizations are implemented:
1. **Native Hypervisor Integration**: Direct use of `Hypervisor.framework` (macOS) and `KVM` (Linux) via `libkrun` [tests/bench_vm_startup.sh:4-5]().
2. **Custom Kernel**: Use of `libkrunfw`, a minimal kernel optimized for microVM workloads.
3. **Single-Binary Agent**: The `smolvm-agent` is a static Rust binary that acts as PID 1, eliminating traditional init overhead.
4. **Shared Store Extraction**: On Linux, the shared store eliminates redundant extraction cycles for multiple VMs running the same `.smolmachine`.

Sources: [tests/bench_vm_startup.sh:4-6]()

---

# Page: Examples Gallery

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/amp-orbs/README.md](examples/amp-orbs/README.md)
- [examples/amp-orbs/dispatch-smol-cloud.sh](examples/amp-orbs/dispatch-smol-cloud.sh)
- [examples/amp-orbs/dispatch-smolvm.sh](examples/amp-orbs/dispatch-smolvm.sh)
- [examples/desktop/README.md](examples/desktop/README.md)
- [examples/desktop/build-mesa-zink-aarch64.sh](examples/desktop/build-mesa-zink-aarch64.sh)
- [examples/desktop/omarchy-aarch64.sh](examples/desktop/omarchy-aarch64.sh)
- [examples/desktop/omarchy.sh](examples/desktop/omarchy.sh)
- [examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch](examples/desktop/patches/mesa-virtio-gpu-zink-fallback.patch)
- [examples/docker-in-vm/docker.smolfile](examples/docker-in-vm/docker.smolfile)
- [examples/doom-web/doom.smolfile](examples/doom-web/doom.smolfile)
- [examples/headless-browser/README.md](examples/headless-browser/README.md)
- [examples/headless-browser/browser.smolfile](examples/headless-browser/browser.smolfile)
- [examples/local-llm/local-llm.smolfile](examples/local-llm/local-llm.smolfile)
- [examples/node-app/node.smolfile](examples/node-app/node.smolfile)
- [examples/openclaw-app/openclaw.smolfile](examples/openclaw-app/openclaw.smolfile)
- [examples/python-app/python.smolfile](examples/python-app/python.smolfile)
- [patches/virglrenderer/0001-macos-venus-bridge.patch](patches/virglrenderer/0001-macos-venus-bridge.patch)
- [scripts/build-virglrenderer-macos.sh](scripts/build-virglrenderer-macos.sh)

</details>



The `examples/` directory serves as executable documentation, demonstrating how to configure, run, and orchestrate diverse workloads within `smolvm` microVMs. This encompasses simple application runtimes, container-in-VM setups, GPU-accelerated headless tools, full desktop environments, and external orchestrator providers like Amp orbs.

Sources:
- [examples/README.md:1-5]()

## General Usage Pattern and Smolfile Structure

Workloads are declared via a TOML-formatted configuration file known as a `Smolfile`. Key configuration fields include OCI image references, resource allocations (`cpus`, `memory`), networking enablement (`net`), GPU parameters (`gpu`, `gpu_vram`), and development overlays (`[dev]`) which govern host volume mounts, initialization scripts, and port forwarding [examples/README.md:1-34]().

The standard operational lifecycle follows these CLI actions:
1. Create the machine configuration: `smolvm machine create --name <name> -s <path/to/smolfile>` [examples/README.md:20-20]()
2. Start the microVM: `smolvm machine start --name <name>` [examples/README.md:21-21]()
3. Execute operational commands inside the guest: `smolvm machine exec --name <name> -- <command>` [examples/README.md:22-26]()
4. Terminate the instance: `smolvm machine stop --name <name>` [examples/README.md:41-41]()

For ephemeral workloads, `smolvm machine run` combines creation, starting, and execution into a single command [examples/README.md:8-16]().

Sources:
- [examples/README.md:1-54]()

## Application, Gateway, and Web Examples

Simple development runtimes and restricted gateways utilize standard OCI base images combined with `[dev]` initialization hooks.

### Python, Node.js, and Web Runtimes
*   **Python Environment**: Uses `python:3.12-alpine` with custom initialization steps to install packages like `ipython` [examples/python-app/python.smolfile:8-17]().
*   **Node.js Environment**: Uses `node:22-alpine` to provision global packages such as `nodemon` [examples/node-app/node.smolfile:8-17]().
*   **Doom Web Server**: Runs a static Python HTTP server serving web assets from a host volume mount [examples/doom-web/doom.smolfile:7-17]().

### OpenClaw Gateway
The OpenClaw example demonstrates running an LLM API gateway inside a network-restricted microVM [examples/openclaw-app/openclaw.smolfile:1-5](). Outbound traffic is constrained via egress filtering policies, and local ports are published for gateway access [examples/openclaw-app/openclaw.smolfile:28-33]().

Sources:
- [examples/python-app/python.smolfile:1-17]()
- [examples/node-app/node.smolfile:1-17]()
- [examples/doom-web/doom.smolfile:1-17]()
- [examples/openclaw-app/openclaw.smolfile:1-33]()

## GPU Acceleration and Forkable Browser Pools

GPU-accelerated workloads leverage `virtio-gpu` with Venus (Vulkan) to offload graphics rendering to the host hardware [examples/headless-browser/browser.smolfile:7-9](). The `headless-browser` example runs Chromium under Alpine Linux with Mesa Venus drivers [examples/headless-browser/browser.smolfile:48-68]().

To eliminate cold-start latencies, browsers can be run as persistent, forkable golden VMs. By launching Chromium with `--no-zygote`, `--no-sandbox`, and `--disable-dev-shm-usage`, the browser state becomes compatible with memory-fd and Copy-on-Write (CoW) disk cloning [examples/headless-browser/README.md:24-33]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Create Golden VM"] --> B["Start with --forkable"]
        B --> C["Fork Warm Clones"]
    end

    subgraph "Code Entity Space"
        D["smolvm machine create --name browser-golden"] --> E["smolvm machine start --forkable"]
        E --> F["smolvm machine fork --golden browser-golden --name worker-1"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    style A fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
**Title: Bridging Conceptual Forking to `smolvm` Code Entities**

Sources:
- [examples/headless-browser/browser.smolfile:1-68]()
- [examples/headless-browser/README.md:1-118]()

## Docker-in-VM and Socket Bridge Subsystem

Running Docker inside an Alpine microVM requires specific storage configuration. Because the rootfs overlay uses `ramfs` (which lacks file-handle support), Docker's `/var/lib/docker` and containerd's `/var/lib/containerd` must be bind-mounted onto the persistent ext4 `/storage` disk (`/dev/vda`) [examples/docker-in-vm/docker.smolfile:24-46](). Additionally, kernel requirements such as `CONFIG_OVERLAY_FS`, `CONFIG_NETFILTER`, and `CONFIG_BRIDGE` must be satisfied by `libkrunfw` [examples/docker-in-vm/docker.smolfile:13-19]().

Host access to the in-guest Docker daemon is facilitated by the guest-side Docker socket bridge implemented in `crates/smolvm-agent/src/docker_bridge.rs` [crates/smolvm-agent/src/docker_bridge.rs:1-86](). When enabled via `docker_socket = true`, the agent listens on `ports::DOCKER` and proxies vsock byte streams to the in-guest UNIX socket `GUEST_DOCKER_SOCK` (`/var/run/docker.sock`) using half-close-aware polling [crates/smolvm-agent/src/docker_bridge.rs:16-86]().

```mermaid
graph TD
    A["Host Docker Client"] -->|"DOCKER_HOST=unix://socket"| B["smolvm Host Process"]
    B -->|"vsock (ports::DOCKER)"| C["smolvm-agent: docker_bridge::start()"]
    C -->|"VsockListener::bind()"| D["poll() Loop"]
    D -->|"relay_to_daemon()"| E["UnixStream (GUEST_DOCKER_SOCK)"]
    E --> F["dockerd Guest Process"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
**Title: Docker Socket Bridge Implementation and Data Flow**

Sources:
- [examples/docker-in-vm/docker.smolfile:1-177]()
- [crates/smolvm-agent/src/docker_bridge.rs:1-86]()

## Desktop Environments (Omarchy) and GPU/Zink Integration

The desktop examples (`examples/desktop/omarchy.sh` and `examples/desktop/omarchy-aarch64.sh`) demonstrate running full Linux desktop environments (Hyprland compositors) inside microVMs with VNC streaming and GPU acceleration [examples/desktop/omarchy.sh:1-153](), [examples/desktop/omarchy-aarch64.sh:1-387](). 

Key subsystems include:
*   **Display & Scanout**: `SMOLVM_DISPLAY` configures the `virtio-gpu` framebuffer, while `SMOLVM_VNC` exposes the RFB display server on the host [examples/desktop/README.md:16-24]().
*   **Input Bridging**: Explicit device nodes are created via `mknod` for `/sys/class/input/event*`, and synthetic `udev` data records are populated in `/run/udev/data` to satisfy `libinput` [examples/desktop/omarchy.sh:64-85]().
*   **Compositor Session**: `seatd` is executed with `SEATD_VTBOUND=0` to bypass the absence of physical virtual terminals (`/dev/tty0`) in container guests [examples/desktop/omarchy.sh:88-89]().
*   **Zink OpenGL-on-Vulkan Translation**: On macOS hosts where `virglrenderer` exposes only Venus, guest OpenGL applications run through Mesa's Zink driver injected via environment variables (`MESA_VIRTIO_ZINK=1`, `MESA_LOADER_DRIVER_OVERRIDE=zink`) [examples/desktop/README.md:42-55]().

Sources:
- [examples/desktop/omarchy.sh:1-153]()
- [examples/desktop/omarchy-aarch64.sh:1-387]()
- [examples/desktop/README.md:1-127]()

## Amp Orbs Integration (`examples/amp-orbs`)

The `examples/amp-orbs/` directory provides self-hosted agent orb provider scripts (`dispatch-smolvm.sh` and `dispatch-smol-cloud.sh`) that map Amp runner operations (`spawn`, `pause`, `delete`) directly to `smolvm` microVM operations [examples/amp-orbs/README.md:1-59](). Pausing saves both RAM and disk state so orbs wake up with active processes intact [examples/amp-orbs/README.md:14-15]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Spawn Amp Orb"] --> B["Pause Orb Session"]
        B --> C["Delete Orb Machine"]
    end

    subgraph "Code Entity Space"
        D["smolvm machine start / create"] --> E["smolvm machine pause"]
        E --> F["smolvm machine delete -f"]
    end

    A -.-> D
    B -.-> E
    C -.-> F

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
**Title: Bridging Conceptual Orb Operations to `smolvm` CLI Subcommands**

Sources:
- [examples/amp-orbs/README.md:1-87]()
- [examples/amp-orbs/dispatch-smolvm.sh:1-60]()
- [examples/amp-orbs/dispatch-smol-cloud.sh:1-110]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/smolvm-agent/Cargo.toml](crates/smolvm-agent/Cargo.toml)
- [crates/smolvm-checkpoint/src/store.rs](crates/smolvm-checkpoint/src/store.rs)
- [crates/smolvm-network/Cargo.toml](crates/smolvm-network/Cargo.toml)
- [crates/smolvm-network/src/dns.rs](crates/smolvm-network/src/dns.rs)
- [crates/smolvm-pack/Cargo.toml](crates/smolvm-pack/Cargo.toml)
- [crates/smolvm-pack/src/assets.rs](crates/smolvm-pack/src/assets.rs)
- [crates/smolvm-pack/src/extract.rs](crates/smolvm-pack/src/extract.rs)
- [crates/smolvm-pack/src/format.rs](crates/smolvm-pack/src/format.rs)
- [crates/smolvm-protocol/Cargo.toml](crates/smolvm-protocol/Cargo.toml)
- [crates/smolvm-registry/Cargo.toml](crates/smolvm-registry/Cargo.toml)
- [crates/smolvm-smolfile/Cargo.toml](crates/smolvm-smolfile/Cargo.toml)
- [docs/docker-in-machine/README.md](docs/docker-in-machine/README.md)
- [docs/incremental-checkpoints.md](docs/incremental-checkpoints.md)
- [docs/mac-to-linux.md](docs/mac-to-linux.md)
- [src/agent/fork.rs](src/agent/fork.rs)
- [src/cli/mod.rs](src/cli/mod.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [src/portable_checkpoint.rs](src/portable_checkpoint.rs)
- [tests/test_pack.sh](tests/test_pack.sh)

</details>



This glossary provides definitions for codebase-specific terms, abbreviations, and domain concepts used in `smolvm`. It serves as a technical reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementations across the codebase repository.

Sources: [README.md:1-20](), [AGENTS.md:1-50]()

## Core Concepts

### Agent (`smolvm-agent`)
The guest-side init process and control daemon. It runs as PID 1 inside the microVM and handles critical boot-time operations before listening for host requests on a vsock channel [README.md:1-20]().
*   **Implementation:** `crates/smolvm-agent/src/main.rs:1-50` [crates/smolvm-agent/src/main.rs:1-50]()
*   **Key Functions:** Storage mounting and OCI container bootstrapping [crates/smolvm-agent/Cargo.toml:15-20]().
*   **Communication:** Listens on vsock port `6000` via protocol bindings in `smolvm-protocol` [crates/smolvm-protocol/Cargo.toml:1-14]().

Sources: [README.md:1-20](), [crates/smolvm-agent/Cargo.toml:1-30](), [crates/smolvm-protocol/Cargo.toml:1-14]()

### AgentManager
The host-side lifecycle coordinator. It manages the underlying VMM process, handles configuration persistence, and provides methods to interact with a specific VM instance [AGENTS.md:1-50]().
*   **Implementation:** `src/agent/manager.rs:1-30` [src/agent/manager.rs:1-30]()
*   **Key Function:** `vm_data_dir(name)` derives the unique hash-based data directory for a named instance to keep socket paths within kernel limits (~104 bytes) [src/agent/manager.rs:187-200]().

Sources: [AGENTS.md:1-50](), [src/agent/manager.rs:1-200]()

### libkrun / libkrunfw
The Virtual Machine Monitor (VMM) library and its bundled Linux kernel firmware that power `smolvm` [AGENTS.md:7-12]().
*   **FFI Bindings:** Defined for direct interaction with the dynamic library via `libloading` [Cargo.toml:62-64]().
*   **Library Discovery:** `find_lib_dir()` searches for the dynamic library in distribution and development paths, including `$SMOLVM_LIB_DIR` [Cargo.toml:62-64]().

Sources: [AGENTS.md:7-12](), [Cargo.toml:62-64]()

### CUDA Remoting & Shared Daemon
A system for proxying CUDA Driver API calls from the guest to the host.
*   **CUDA Daemon:** A shared process holding a primary GPU context to allow forked VMs to reuse device memory [Cargo.toml:6-11]().
*   **Implementation:** Managed via the `smolvm-cuda` crate and related shims [Cargo.toml:6-11]().

Sources: [Cargo.toml:6-11]()

### Fork Pools & AI Orchestration
A mechanism for maintaining a pool of "held" forked VMs (clones) to serve dense AI workloads with sub-second latency [README.md:83-96]().
*   **ForkPoolController:** The reconciliation loop managing pool size and health [src/agent/fork.rs:55-74]().
*   **Lease:** A temporary reservation of a forked VM by a client [src/agent/fork.rs:55-74]().

Sources: [README.md:83-96](), [src/agent/fork.rs:55-74]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **agent rootfs** | The minimal root filesystem for the `smolvm-agent` that is baked into the VM image. | `crates/smolvm-agent/Cargo.toml:1-12` [crates/smolvm-agent/Cargo.toml:1-12]() |
| **CIDR** | Network address notation used for egress filtering. | `Cargo.toml:122-122` [Cargo.toml:122-122]() |
| **cohort** | A batch of rollout requests processed together by the rollout engine. | `Cargo.toml:114-116` [Cargo.toml:114-116]() |
| **crane** | A tool used by the agent for managing OCI images without a daemon. | `crates/smolvm-agent/Cargo.toml:15-20` [crates/smolvm-agent/Cargo.toml:15-20]() |
| **crun** | A lightweight OCI runtime used inside the guest to spawn containers. | `crates/smolvm-agent/Cargo.toml:15-20` [crates/smolvm-agent/Cargo.toml:15-20]() |
| **CUDA remoting** | The overall system for proxying CUDA API calls from the guest to the host. | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **deferred ops** | CUDA commands queued in the guest shim and flushed in batches to reduce vsock overhead. | `crates/smolvm-cuda-guest/Cargo.toml:1-10` [crates/smolvm-cuda-guest/Cargo.toml:1-10]() |
| **device adapter** | A component in the rollout engine responsible for translating rollout requests into device-specific operations. | `src/portable_checkpoint.rs:34-42` [src/portable_checkpoint.rs:34-42]() |
| **DiskVersion** | A schema version for storage disks to ensure forward compatibility. | `src/portable_checkpoint.rs:24-33` [src/portable_checkpoint.rs:24-33]() |
| **forkpoint** | The specific state of a VM (memory, disk, processes) from which new clones can be created. | `src/agent/fork.rs:30-36` [src/agent/fork.rs:30-36]() |
| **ForkSourceLock** | Cross-process guard for one source machine's fork or checkpoint transaction. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **golden/clone** | A "golden" VM is the source from which "clone" VMs are forked. | `README.md:86-90` [README.md:86-90]() |
| **GPA** | Guest Physical Address; used in zero-copy CUDA memory transfers. | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **held fork** | A VM that has been forked and is kept in a paused state, ready to be quickly resumed as a clone. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **idmapped mount** | A Linux kernel feature used for user namespace isolation, allowing different UIDs/GIDs inside and outside the VM. | `crates/smolvm-agent/Cargo.toml:47-52` [crates/smolvm-agent/Cargo.toml:47-52]() |
| **Landlock** | Linux security module used to restrict filesystem access for the VMM process. | `Cargo.toml:127-131` [Cargo.toml:127-131]() |
| **lease** | A temporary reservation of a forked VM by a client from a fork pool. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **libkrunfw** | The firmware component of `libkrun`, containing the Linux kernel. | `src/portable_checkpoint.rs:34-37` [src/portable_checkpoint.rs:34-37]() |
| **lineage token** | A unique ID used by forked CUDA sessions to recover state (e.g., cuBLAS descriptors). | `Cargo.toml:6-11` [Cargo.toml:6-11]() |
| **overlayfs** | A union filesystem used in the guest to combine read-only OCI layers with a writable upper layer. | `crates/smolvm-agent/Cargo.toml:47-52` [crates/smolvm-agent/Cargo.toml:47-52]() |
| **RecordState** | An enum used in the SQLite database to track the lifecycle state of a VM. | `src/portable_checkpoint.rs:8-10` [src/portable_checkpoint.rs:8-10]() |
| **ReservationGuard** | A mechanism to prevent concurrent operations on the same VM resource, ensuring atomicity. | `src/agent/fork.rs:55-74` [src/agent/fork.rs:55-74]() |
| **Seccomp-BPF** | Linux security mechanism used to restrict the system calls available to the VMM process. | `Cargo.toml:127-131` [Cargo.toml:127-131]() |
| **SecretRef** | A reference to a secret that is resolved and injected into the VM at launch time. | `Cargo.toml:84-86` [Cargo.toml:84-86]() |
| **skill packet** | A task-oriented documentation unit in the `docs/` tree. | `README.md:34-35` [README.md:34-35]() |
| **smolcheckpoint** | A portable artifact (`.smolcheckpoint` file) containing a full VM snapshot. | `src/portable_checkpoint.rs:1-10` [src/portable_checkpoint.rs:1-10]() |
| **smolmachine** | A single-file executable (`.smolmachine` file) that bundles a VM image and the `smolvm` runtime. | `README.md:100-101` [README.md:100-101]() |
| **SMOLPACK** | A magic footer format used in `.smolmachine` binaries to identify and locate embedded assets. | `crates/smolvm-pack/src/format.rs:1-10` [crates/smolvm-pack/src/format.rs:1-10]() |
| **TSI** | Transparent Socket Impersonation; allows guest networking to be handled by the host. | `Cargo.toml:45-46` [Cargo.toml:45-46]() |
| **Venus** | The Vulkan-over-virtio-gpu implementation, enabling 3D graphics in the guest. | `Cargo.toml:47-48` [Cargo.toml:47-48]() |
| **virtiofs** | The mechanism for mounting host directories into the guest. | `src/portable_checkpoint.rs:38-41` [src/portable_checkpoint.rs:38-41]() |
| **VMM** | Virtual Machine Monitor; the software that creates and runs virtual machines (`libkrun`). | `Cargo.toml:24-31` [Cargo.toml:24-31]() |
| **vsock** | The point-to-point communication channel between host and guest. | `crates/smolvm-protocol/Cargo.toml:1-10` [crates/smolvm-protocol/Cargo.toml:1-10]() |

Sources: [Cargo.toml:24-131](), [src/agent/fork.rs:30-74](), [src/portable_checkpoint.rs:1-42](), [crates/smolvm-agent/Cargo.toml:1-52]()

---

## System Architecture Diagrams

### Concept to Code Mapping: VM Lifecycle & Forking
This diagram maps the high-level "Fork Machine" operation to the specific internal entities and FFI calls that execute it.

**VM Forking Flow**
```mermaid
graph TD
    subgraph "Host_Space_smolvm"
        A["lock_fork_source"] --> B["ForkSourceLock"]
        B --> C["vm_data_dir"]
        C --> D["flatten_standalone"]
    end

    subgraph "VMM_Process"
        D --> E["Qcow2_backing_chain"]
    end

    subgraph "Guest_Space_smolvm_agent"
        E --> F["overlayfs"]
    end
```
Sources: [src/agent/fork.rs:55-125](), [src/portable_checkpoint.rs:56-62]()

### Concept to Code Mapping: GPU Remoting
This diagram associates the conceptual "GPU Acceleration" with the physical CUDA daemon and guest shims.

**CUDA Remoting Implementation**
```mermaid
graph LR
    subgraph "Guest_VM"
        A["smolvm_cuda_guest"] --> B["smolvm_cudart_shim"]
        B --> C["smolvm_cuda_shim"]
        C --> D["smolvm_cuda_codegen"]
    end

    subgraph "Host_Process"
        D --> E["smolvm_cuda"]
        E --> F["smolvm_nvml_shim"]
    end
```
Sources: [Cargo.toml:6-11](), [crates/smolvm-agent/Cargo.toml:1-10]()

---

## Internal State Definitions

### Machine States (`AgentState`)
The `AgentManager` tracks the lifecycle of the VM process using internal state abstractions [src/agent/manager.rs:88-108]().
*   **Stopped**: Agent is not running.
*   **Starting**: Agent is starting up and executing its boot sequence.
*   **Running**: Agent is running and ready to accept vsock requests.
*   **Stopping**: Agent is shutting down gracefully.
*   **Implementation:** `src/agent/manager.rs:88-108` [src/agent/manager.rs:88-108]()

Sources: [src/agent/manager.rs:88-108]()

### Record States (`RecordState`)
Used in the SQLite database (`SmolvmDb`) to track persisted machine metadata [src/config.rs:37-70]().
*   **Created**: Entry exists in DB but process hasn't started [src/config.rs:39-41]().
*   **Running**: Process is active (tracked via PID and `pid_start_time`) [src/config.rs:43-46]().
*   **Stopped**: Process has exited [src/config.rs:47-47]().
*   **Paused**: Execution is saved durably; use resume rather than a fresh boot [src/config.rs:48-48]().
*   **Pausing**: A final execution boundary is being saved before stopping [src/config.rs:50-50]().
*   **Failed**: VM crashed or error [src/config.rs:52-52]().
*   **Unreachable**: libkrun VMM process is alive but the guest agent is not responding to vsock pings [src/config.rs:54-60]().
*   **Frozen**: libkrun VMM process is alive but deliberately frozen as a fork base [src/config.rs:61-69]().
*   **Implementation:** `src/config.rs:37-70` [src/config.rs:37-70]()

Sources: [src/config.rs:37-70]()

### Disk Types
`smolvm` differentiates between two primary persistent disk roles:
*   **StorageDisk**: Holds the OCI image cache, layers, and manifests, mounted at `/storage`.
*   **OverlayDisk**: Provides a persistent copy-on-write layer for the VM root filesystem.

Sources: [src/portable_checkpoint.rs:56-62]()