<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 1 Overview · fetched 2026-11-16 -->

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

