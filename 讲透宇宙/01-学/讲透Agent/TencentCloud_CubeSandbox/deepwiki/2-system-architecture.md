<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 2 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template.go)
- [CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/architecture/overview.md](docs/architecture/overview.md)
- [docs/guide/bare-metal-deploy.md](docs/guide/bare-metal-deploy.md)
- [docs/guide/introduction.md](docs/guide/introduction.md)
- [docs/guide/pvm-deploy.md](docs/guide/pvm-deploy.md)
- [docs/guide/quickstart.md](docs/guide/quickstart.md)
- [docs/guide/roadmap.md](docs/guide/roadmap.md)
- [docs/guide/snapshot-rollback-clone.md](docs/guide/snapshot-rollback-clone.md)
- [docs/guide/templates.md](docs/guide/templates.md)
- [docs/guide/tutorials/template-from-image.md](docs/guide/tutorials/template-from-image.md)
- [docs/zh/architecture/overview.md](docs/zh/architecture/overview.md)
- [docs/zh/guide/bare-metal-deploy.md](docs/zh/guide/bare-metal-deploy.md)
- [docs/zh/guide/introduction.md](docs/zh/guide/introduction.md)
- [docs/zh/guide/pvm-deploy.md](docs/zh/guide/pvm-deploy.md)
- [docs/zh/guide/quickstart.md](docs/zh/guide/quickstart.md)
- [docs/zh/guide/roadmap.md](docs/zh/guide/roadmap.md)
- [docs/zh/guide/snapshot-rollback-clone.md](docs/zh/guide/snapshot-rollback-clone.md)
- [docs/zh/guide/templates.md](docs/zh/guide/templates.md)
- [docs/zh/guide/tutorials/template-from-image.md](docs/zh/guide/tutorials/template-from-image.md)

</details>



CubeSandbox is a high-performance, secure sandbox system designed for running untrusted code with hardware-level isolation. Its multi-layered architecture spans from an E2B-compatible REST API gateway down to KVM-accelerated MicroVMs, achieving sub-60ms cold start times with extremely low memory overhead (<5MB per instance) [README.md:45-45]().

---

## Component Overview

CubeSandbox is organized into three primary architectural planes:

1. **Management Plane**: Includes the **CubeAPI**, **CubeMaster**, and **CubeOps** services. It handles user-facing API requests, authentication, global scheduling, and cluster-wide resource management. CubeOps specifically manages node-level metrics and administrative tasks [README.md:63-66]().

2. **Node Plane**: Runs on each compute node to manage sandbox lifecycles, networking, and local image management. It contains **Cubelet** (the per-node sandbox agent), the embedded **network-agent**, and **CubeProxy** for TLS termination and request routing [docs/guide/quickstart.md:192-197]().

3. **Sandbox Plane**: The isolated execution environment inside lightweight KVM MicroVMs, composed of **CubeShim** (containerd shim bridge), a forked **Cloud Hypervisor** managing the virtual machine lifecycle and devices, and the in-guest **cube-agent (init daemon)** managing container processes and networking inside each MicroVM [README.md:45-45]().

---

## Request Flow and Code Entity Mapping

The typical control-flow for creating and running a sandbox is illustrated below, explicitly citing code entities for clear mapping from system concept to implementation:

**Diagram: Request Flow & Code Entity Mapping**

```mermaid
graph TD
    subgraph ManagementPlane
        User["User / E2B SDK caller"]
        API["CubeAPI REST Server"]
        CM["CubeMaster Scheduler"]
        SC["Scheduler Component"]
    end

    subgraph NodePlane
        CLT["Cubelet Agent"]
        CBRI["Cubelet cbri Plugin"]
        NA["network-agent"]
    end

    subgraph SandboxPlane
        CS["CubeShim (containerd Shim v2)"]
        HV["Cloud Hypervisor (VMM)"]
        KERN["Guest Kernel (vmlinux)"]
        AGT["cube-agent (init daemon)"]
        ENVD["envd Service in VM"]
    end

    User -->|HTTP POST /sandbox/create| API
    API -->|gRPC CreateSandbox RPC| CM
    CM -->|Schedule request| SC
    SC -->|gRPC CreateSandbox RPC| CLT
    CLT -->|Invoke CreateSandbox (cbri)| CBRI
    CLT -->|EnsureNetwork RPC| NA

    CBRI -->|Start container (shim.Create)| CS
    CS -->|Start MicroVM| HV
    HV -->|Boot guest kernel| KERN
    KERN -->|Start PID 1| AGT
    AGT -->|Launch envd process| ENVD
```

This sequence depicts how a user’s REST API call propagates through CubeAPI to CubeMaster’s scheduler, then to Cubelet on a chosen node to initiate sandbox creation. Cubelet’s container runtime interface (`cbri`) interfaces with CubeShim which launches a MicroVM managed by the Cloud Hypervisor. Inside the VM, `cube-agent` acts as the init system and runs the user environment service `envd`.

**Sources:**  
- [README.md:45-45]()  
- [docs/guide/quickstart.md:192-197]()  
- [docs/guide/lifecycle.md:7-49]()

---

## Layered Subsystems Overview

### [CubeAPI — E2B-Compatible REST Gateway](#2.1)

CubeAPI is a Rust-based REST gateway built on the `axum` framework, providing an HTTPS endpoint fully compatible with the E2B SDK interfaces. It manages request authentication, rate limiting, logging, and maps high-level API requests into internal CubeMaster RPC calls.

- **Key code entities:** `SandboxService` handles CubeMaster client calls; routing logic is defined in `routes.rs`.
- For a deep technical dive, see [CubeAPI — E2B-Compatible REST Gateway](#2.1).

### [CubeMaster — Orchestration Scheduler](#2.2)

CubeMaster, written in Go, is the cluster-wide orchestrator responsible for scheduling sandboxes across nodes. It maintains node metadata, cluster state, and lifecycle of sandbox templates and instances. It integrates the template center (OCI-to-rootfs image pipeline) and provides the `cubemastercli` management CLI.

- **Key components:** `TemplateCenter` managing templates; sandbox service handling lifecycle RPCs.
- Detailed architecture is covered at [CubeMaster — Orchestration Scheduler](#2.2).

### [Cubelet — Node-Local Sandbox Agent](#2.3)

Running on each compute node, Cubelet manages sandbox lifecycles locally by orchestrating container runtime plugins, storage layering, networking setup, and snapshot management. It plugs in container runtimes via `cbri`, supports containerd integration (`chi` plugin), and manages persistent volumes.

- **Key entities:** `Controller` manages lifecycle; `VolumePlugin` framework supports extensible storage backends.
- Full details found in [Cubelet — Node-Local Sandbox Agent](#2.3).

### [CubeShim — containerd Shim v2 Bridge](#2.4)

CubeShim, implemented in Rust, is the containerd shim that bridges between containerd’s standard APIs and CubeSandbox’s KVM MicroVM runtime. It manages container lifecycle, snapshot and rollback, and communicates with the in-guest `cube-agent` over ttrpc via vsock.

- **Responsibilities:** Shim v2 API implementation; ttrpc communication layer; snapshot support.
- See [CubeShim — containerd Shim v2 Bridge](#2.4) for comprehensive details.

### [Hypervisor — KVM MicroVM Manager](#2.5)

CubeSandbox uses a custom fork of the Cloud Hypervisor (in Rust) for VM management. It controls CPU and memory allocation, PCI and ACPI emulation, virtio device models for networking/block/console, VM migration, and provides virtiofsd support for file sharing. It integrates with PVM for nested virtualization on cloud VMs that do not expose native KVM [docs/guide/quickstart.md:163-169]().

- **Key crates:** `vmm`, `hypervisor`, and related device drivers.
- Deep dive available at [Hypervisor — KVM MicroVM Manager](#2.5).

### [cube-agent — In-Guest Init Daemon](#2.6)

Inside each MicroVM, the Rust-based `cube-agent` acts as PID 1, providing ttrpc services over vsock for container lifecycle, file mounts, networking, and telemetry. It leverages `rustjail` and OCI standards for container management and boots the user-facing `envd` service inside the sandbox.

- **Core roles:** init system, shim communication endpoint, container runtime orchestration.
- Explore in detail at [cube-agent — In-Guest Init Daemon](#2.6).

### [Web Dashboard](#2.7)

The Web Dashboard provides a modern UI built with Vite, React, TypeScript, and Tailwind CSS. It interacts with CubeAPI for managing sandboxes, nodes, templates, and viewing observability data. Features include role-based routes, command palettes, localization, and real-time data fetching with TanStack Query.

- **Stack:** React + TypeScript + Tailwind with API clients.
- For internal structure and usage, see [Web Dashboard](#2.7).

---

## System Integration Matrix

| From       | To          | Protocol         | Implementation       |
|------------|-------------|------------------|----------------------|
| User/SDK   | CubeAPI     | HTTPS REST       | Rust (Axum)          |
| CubeAPI    | CubeMaster  | gRPC             | Rust / Go            |
| CubeMaster | Cubelet     | gRPC             | Go / protobuf        |
| Cubelet    | network-agent | gRPC           | Go / protobuf        |
| Cubelet    | CubeShim    | containerd Shim v2 API / TTRPC | Rust / Go |
| CubeShim   | cube-agent  | TTRPC over vsock | Rust                 |

---

## Component Interaction Diagram

```mermaid
graph LR
    subgraph ControlPlane
        CM["CubeMaster (Go)"]
        API["CubeAPI (Rust/Axum)"]
        Ops["CubeOps (Go)"]
    end

    subgraph ComputeNode
        CLT["Cubelet (Go)"]
        NA["network-agent (Go)"]
        CPX["CubeProxy (nginx + Lua)"]
        CS["CubeShim (Rust)"]
    end

    subgraph MicroVM_KVM
        AGT["cube-agent (Rust)"]
        HV["Hypervisor (Cloud Hypervisor Fork)"]
        KERN["Guest Kernel (vmlinux)"]
        ENVD["envd Service"]
    end

    API -->|gRPC| CM
    CM -->|gRPC| CLT
    CLT -->|gRPC| NA
    CLT -->|containerd Shim v2 API / ttrpc| CS
    CS -->|vsock TTRPC| AGT
    AGT -->|launch| ENVD
    CS --> HV
    HV --> KERN
    CPX --> CLT
```

 This diagram highlights the cluster control plane services on the left, node-local agents in the center, and the sandbox VM components on the right.

---

## Summary

CubeSandbox offers a vertically integrated secure sandbox system comprising:

- A **highly compatible and secure REST API frontend (CubeAPI)**.
- A **cluster scheduler and template manager (CubeMaster)** that oversees sandbox creation, placement, and lifecycle at scale.
- A **node-local sandbox manager (Cubelet)** that interfaces with container runtimes, manages storage plugins, networking, and snapshotting.
- A **containerd shim bridge (CubeShim)** to interface with KVM MicroVM lifecycles.
- A **custom Cloud Hypervisor based MicroVM manager** that implements lightweight, efficient hardware virtualization.
- An **in-guest init agent (cube-agent)** that manages container processes and environment setup inside the VM.
- An **operational web UI dashboard** for cluster observability and management.

This layered separation enables CubeSandbox to maintain fast startup latencies (~60ms), hardware isolation with low resource overhead, and compatibility with existing E2B SDKs and tooling.

For in-depth technical details on any layer, see the dedicated child pages linked below:

- [CubeAPI — E2B-Compatible REST Gateway](#2.1)  
- [CubeMaster — Orchestration Scheduler](#2.2)  
- [Cubelet — Node-Local Sandbox Agent](#2.3)  
- [CubeShim — containerd Shim v2 Bridge](#2.4)  
- [Hypervisor — KVM MicroVM Manager](#2.5)   
- [cube-agent — In-Guest Init Daemon](#2.6)  
- [Web Dashboard](#2.7)  

---

**Sources:**  
- [README.md:45-171]()  
- [docs/guide/quickstart.md:163-197]()  
- [docs/guide/lifecycle.md:7-49]()  
- [docs/guide/tutorials/template-from-image.md:27-53]()

---

