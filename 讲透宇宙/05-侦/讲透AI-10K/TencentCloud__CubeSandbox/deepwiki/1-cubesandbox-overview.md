<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 1 CubeSandbox Overview · fetched 2026-11-19 -->

# CubeSandbox Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/.vitepress/config.mjs](docs/.vitepress/config.mjs)
- [docs/.vitepress/theme/Layout.vue](docs/.vitepress/theme/Layout.vue)
- [docs/.vitepress/theme/components/HomeFeatures.vue](docs/.vitepress/theme/components/HomeFeatures.vue)
- [docs/.vitepress/theme/components/HomeLogo3D.vue](docs/.vitepress/theme/components/HomeLogo3D.vue)
- [docs/.vitepress/theme/components/home-logo/buildLogo.js](docs/.vitepress/theme/components/home-logo/buildLogo.js)
- [docs/.vitepress/theme/components/home-logo/buildParticles.js](docs/.vitepress/theme/components/home-logo/buildParticles.js)
- [docs/.vitepress/theme/components/home-logo/createScene.js](docs/.vitepress/theme/components/home-logo/createScene.js)
- [docs/.vitepress/theme/components/home-logo/motion.js](docs/.vitepress/theme/components/home-logo/motion.js)
- [docs/.vitepress/theme/home.css](docs/.vitepress/theme/home.css)
- [docs/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md](docs/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md)
- [docs/blog/posts/2026-08-20-lenovo-cloud-agent.md](docs/blog/posts/2026-08-20-lenovo-cloud-agent.md)
- [docs/blog/posts/2026-08-28-cubesandbox-v0.7.0-release.md](docs/blog/posts/2026-08-28-cubesandbox-v0.7.0-release.md)
- [docs/blog/posts/2026-08-28-horizon-insights.md](docs/blog/posts/2026-08-28-horizon-insights.md)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/01-agent-execution-flow.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/01-agent-execution-flow.jpg)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/02-das-distribution.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/02-das-distribution.jpg)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/03-cubeegress-credential.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/03-cubeegress-credential.jpg)
- [docs/guide/bare-metal-deploy.md](docs/guide/bare-metal-deploy.md)
- [docs/guide/introduction.md](docs/guide/introduction.md)
- [docs/guide/pvm-deploy.md](docs/guide/pvm-deploy.md)
- [docs/guide/quickstart.md](docs/guide/quickstart.md)
- [docs/guide/roadmap.md](docs/guide/roadmap.md)
- [docs/guide/usecases/horizon-insights.md](docs/guide/usecases/horizon-insights.md)
- [docs/guide/usecases/index.md](docs/guide/usecases/index.md)
- [docs/index.md](docs/index.md)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/tests/home-logo-motion.test.mjs](docs/tests/home-logo-motion.test.mjs)
- [docs/zh/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md](docs/zh/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md)
- [docs/zh/blog/posts/2026-08-20-lenovo-cloud-agent.md](docs/zh/blog/posts/2026-08-20-lenovo-cloud-agent.md)
- [docs/zh/blog/posts/2026-08-28-horizon-insights.md](docs/zh/blog/posts/2026-08-28-horizon-insights.md)
- [docs/zh/guide/bare-metal-deploy.md](docs/zh/guide/bare-metal-deploy.md)
- [docs/zh/guide/introduction.md](docs/zh/guide/introduction.md)
- [docs/zh/guide/pvm-deploy.md](docs/zh/guide/pvm-deploy.md)
- [docs/zh/guide/quickstart.md](docs/zh/guide/quickstart.md)
- [docs/zh/guide/roadmap.md](docs/zh/guide/roadmap.md)
- [docs/zh/guide/usecases/index.md](docs/zh/guide/usecases/index.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



CubeSandbox is a high-performance, secure, and E2B-compatible sandbox orchestration system purpose-built for running untrusted code and AI Agent workloads at scale. It leverages KVM-based MicroVMs combined with an eBPF-powered networking stack to deliver strong hardware isolation while maintaining the speed and flexibility traditionally associated with containers. The system can create a fully hardware-isolated, serviceable sandbox in under 60 milliseconds with less than 5MB memory overhead [README.md:43-46]().

Designed for deployment from a single node to large multi-node clusters, CubeSandbox is validated at scale within Tencent Cloud production environments. It achieves sub-100ms P95 latencies for sandbox creation even under high-concurrency conditions, making it ideal for real-time AI workloads demanding rapid sandbox spin-up [README.md:143-146]().

---

## Key Advantages

- **Ultra-fast Startup (Sub-60ms)**  
  By employing resource pool pre-warming and snapshot cloning mechanisms, CubeSandbox skips traditional guest OS cold boot costs to achieve blazing-fast sandbox startup times [README.md:143-145]().

- **Hardware-Level Isolation**  
  Each sandbox runs inside a dedicated micro-virtual machine (MicroVM) with its own full guest OS kernel, preventing container escape risks inherent to shared-kernel container technologies [README.md:148-151]().

- **E2B SDK Compatibility**  
  CubeSandbox is fully compatible with the E2B SDK interface standard. This allows seamless migration from E2B Cloud simply by changing an environment variable, with zero application code modifications [README.md:153-156]().

- **High Density and Resource Efficiency**  
  Utilizing the `CubeCoW` copy-on-write snapshot engine combined with kernel sharing technologies, CubeSandbox achieves per-sandbox overheads below 5MB, enabling thousands of concurrent sandboxes on a single physical host [README.md:160-162]().

- **Rich State Management**  
  Supports snapshots, cloning, and rollbacks with hundred-millisecond granularity, enabling AI agents to fork execution paths or revert to prior states instantly [README.md:170-172]().

- **Auto-Pause and Auto-Resume**  
  Idle sandboxes are automatically paused to minimize resource consumption and can be resumed transparently on-demand within milliseconds [README.md:92-93]().

---

## Layered Architecture

CubeSandbox is architected with a layered modular design spanning from external client APIs down to the isolation hardware level.

```mermaid
graph TD
    subgraph External_Interface
        SDK[SDK Client] -->|HTTP/REST| CubeAPI[CubeAPI (Rust/Axum)]
        WebUI[Web Dashboard] -->|Proxy| CubeAPI
    end

    subgraph Control_Plane
        CubeAPI -->|CubeMaster Client| CubeMaster[CubeMaster (Go)]
        CubeMaster -->|gRPC (cubebox.proto)| Cubelet[Cubelet (Go)]
    end

    subgraph Data_Plane
        Cubelet -->|cbri, chi Plugins| CubeShim[CubeShim (Rust)]
        CubeShim -->|containerd Shim v2| Hypervisor[Hypervisor (Rust)]
        Hypervisor -->|KVM MicroVM| CubeAgent[cube-agent (Rust)]
    end

    subgraph Networking
        Cubelet -->|gRPC| NetAgent[Network Agent (Go)]
        NetAgent -->|BPF Map| CubeVS[CubeVS (eBPF Data Plane)]
        CubeProxy[CubeProxy (Nginx + Lua)] -->|Routing| CubeAgent
    end
```

### System Components and Code Entities

| Component     | Language | Role                                  | Key Code Entities / Packages                     |
|---------------|----------|-------------------------------------|-------------------------------------------------|
| CubeAPI       | Rust     | RESTful Gateway, E2B-compatible API | `routes.rs`, `state.rs`, `auth` middleware      |
| CubeMaster    | Go       | Cluster scheduler and orchestration | `templatecenter/`, `cubemastercli`, `cubebox.proto` |
| Cubelet       | Go       | Node-local sandbox lifecycle agent  | `cbri/`, `chi/` plugins, `BoltDB` store, `cubecli`  |
| CubeShim      | Rust     | containerd shim v2 bridge            | `containerd-shim-cube-rs`, `ttrpc` proto        |
| Hypervisor    | Rust     | MicroVM manager (KVM)                | `vmm/`, `virtio-devices/`, `virtiofsd/`         |
| cube-agent    | Rust     | In-guest init daemon (PID 1)         | `rustjail/OCI`, `vsock-exporter`, `cube/` crate |
| CubeVS        | C / Go   | eBPF-based networking dataplane     | `mvmtap.bpf.c`, `nodenic.bpf.c`, `localgw.bpf.c`|
| CubeProxy     | Lua      | Reverse proxy and TLS termination    | Host routing and TLS modules                      |

Sources: [README.md:43-51](), [docs/zh/index.md:13-27]()

---

## Core Sandbox Lifecycle Flow

The typical flow for sandbox creation and execution follows these steps, showcasing the interplay between client SDKs, orchestration layers, and the underlying guest runtime:

```mermaid
sequenceDiagram
    participant SDK as "E2B SDK"
    participant API as "CubeAPI (Rust)"
    participant MASTER as "CubeMaster (Go)"
    participant LET as "Cubelet (Go)"
    participant AGENT as "cube-agent (Rust)"

    SDK->>API: POST /sandboxes (CreateSandbox)
    Note right of API: Authentication and routing logic
    API->>MASTER: gRPC: CreateSandbox (cubebox.proto)
    Note over MASTER: Node scheduling and resource allocation
    MASTER->>LET: gRPC: CreateSandbox
    Note over LET: Snapshot clone using CubeCoW engine
    LET->>AGENT: ttrpc: CreateContainer (via CubeShim)
    Note right of AGENT: Guest agent initializes container via OCI runtime
    AGENT-->>SDK: Sandbox Ready (~<60ms startup)
```

This design ensures rapid sandbox instantiation with hardware-level isolation and full serviceability from the moment of creation.

Sources: [README.md:143-146](), [docs/guide/lifecycle.md:35-49]()

---

## Documentation Navigation and Next Steps

This overview page links into a structured wiki with detailed pages covering all aspects of CubeSandbox:

### Deployment & Onboarding
- **[Getting Started & Deployment](#1.1)**  
  Covers system prerequisites (Linux with KVM, Go, Rust), one-click installation, bare-metal and multi-node cluster setups, PVM deployment for unsupported nested virtualization, HTTPS and domain configurations, detailed config files, builder image management, Kubernetes Helm charts, and Tencent Cloud Terraform provisioning.

- **[Contributing & Community](#1.2)**  
  Provides contribution guidelines, coding standards (Go and Rust), AI-generated code policy, issue templates, ownership rules, as well as community interaction channels, automated code review pipelines with Claude, docs site structure, changelog, and blog.

### System Architecture Deep Dives
- **CubeAPI** (Rust/Axum) — REST gateway with E2B API support, authentication, rate limiting, routing, and OpenAPI specifications.
- **CubeMaster** (Go) — Orchestration scheduler with cluster management, node metadata, sandboxes lifecycle management, and CLI tools.
- **Cubelet** (Go) — Node-agent handling the sandbox lifecycle, plugin system for runtimes and snapshots, storage/backend integration.
- **CubeShim** (Rust) — Bridges containerd shim v2 API to KVM MicroVMs.
- **Hypervisor** (Rust) — Cloud Hypervisor fork for VM management.
- **cube-agent** (Rust) — Init daemon inside each MicroVM managing the container runtime and telemetry.
- **Networking Components** — CubeVS (eBPF dataplane), CubeProxy (reverse proxy and TLS termination), CubeEgress (L7 egress enforcement).

### Operations and Infrastructure
- CI pipelines, Docker image builds, one-click deployment strategies, Kubernetes and cloud provisioning, shared libraries (CubeLog, CubeDB), CoW storage (cubecow), and cross-node snapshot storage (CubeS3lvol).

### SDK, Examples & Templates
- SDKs for Python, Go, and Node.js with full lifecycle and e2b compatibility.
- Real-world example projects including browser automation and AI agent integration.
- Template management, sandbox lifecycle, snapshots, volumes, and persistent storage.
- End-to-end testing framework for SDK compatibility.

### Glossary
- Definitions of all CubeSandbox-specific terms, abbreviations, and code entities with code references.

For details on deployment, see **[Getting Started & Deployment](#1.1)**. For community and contribution workflows, see **[Contributing & Community](#1.2)**.

---

Sources:
- [README.md:43-161]()
- [docs/index.md:1-28]()
- [docs/guide/quickstart.md:1-45]()
- [docs/guide/lifecycle.md:7-49]()

---

