# Page: CubeSandbox Overview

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

# Page: Getting Started & Deployment

# Getting Started & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/kubernetes-chart-check.yml](.github/workflows/kubernetes-chart-check.yml)
- [CubeEgress/Makefile](CubeEgress/Makefile)
- [CubeProxy/Makefile](CubeProxy/Makefile)
- [configs/kernel-oc9.aarch64.config](configs/kernel-oc9.aarch64.config)
- [configs/kernel-oc9.x86_64.config](configs/kernel-oc9.x86_64.config)
- [cube-lifecycle-manager/Makefile](cube-lifecycle-manager/Makefile)
- [cube-lifecycle-manager/README.md](cube-lifecycle-manager/README.md)
- [deploy/kubernetes/chart/README.md](deploy/kubernetes/chart/README.md)
- [deploy/kubernetes/chart/files/cube-master/conf.yaml](deploy/kubernetes/chart/files/cube-master/conf.yaml)
- [deploy/kubernetes/chart/runtime-values.example.yaml](deploy/kubernetes/chart/runtime-values.example.yaml)
- [deploy/kubernetes/chart/scripts/test-helm-test-guards.sh](deploy/kubernetes/chart/scripts/test-helm-test-guards.sh)
- [deploy/kubernetes/chart/scripts/test-redis-db-guard.sh](deploy/kubernetes/chart/scripts/test-redis-db-guard.sh)
- [deploy/kubernetes/chart/templates/_helpers.tpl](deploy/kubernetes/chart/templates/_helpers.tpl)
- [deploy/kubernetes/chart/templates/lifecycle-manager.yaml](deploy/kubernetes/chart/templates/lifecycle-manager.yaml)
- [deploy/kubernetes/chart/templates/mysql.yaml](deploy/kubernetes/chart/templates/mysql.yaml)
- [deploy/kubernetes/chart/templates/ops.yaml](deploy/kubernetes/chart/templates/ops.yaml)
- [deploy/kubernetes/chart/templates/proxy.yaml](deploy/kubernetes/chart/templates/proxy.yaml)
- [deploy/kubernetes/chart/templates/secret.yaml](deploy/kubernetes/chart/templates/secret.yaml)
- [deploy/kubernetes/chart/templates/tests/node-health.yaml](deploy/kubernetes/chart/templates/tests/node-health.yaml)
- [deploy/kubernetes/chart/templates/validate.yaml](deploy/kubernetes/chart/templates/validate.yaml)
- [deploy/kubernetes/chart/values.yaml](deploy/kubernetes/chart/values.yaml)
- [deploy/kubernetes/images/README.md](deploy/kubernetes/images/README.md)
- [deploy/kubernetes/images/build-cube-images.sh](deploy/kubernetes/images/build-cube-images.sh)
- [deploy/one-click/README.md](deploy/one-click/README.md)
- [deploy/one-click/README_zh.md](deploy/one-click/README_zh.md)
- [deploy/one-click/build-agent-ext4.sh](deploy/one-click/build-agent-ext4.sh)
- [deploy/one-click/build-guest-image.sh](deploy/one-click/build-guest-image.sh)
- [deploy/one-click/build-release-bundle.sh](deploy/one-click/build-release-bundle.sh)
- [deploy/one-click/env.example](deploy/one-click/env.example)
- [deploy/one-click/install.sh](deploy/one-click/install.sh)
- [deploy/one-click/lib/common.sh](deploy/one-click/lib/common.sh)
- [deploy/one-click/scripts/one-click/quickcheck.sh](deploy/one-click/scripts/one-click/quickcheck.sh)
- [deploy/one-click/scripts/one-click/up-cube-lifecycle-manager.sh](deploy/one-click/scripts/one-click/up-cube-lifecycle-manager.sh)
- [deploy/one-click/scripts/one-click/up-cube-proxy.sh](deploy/one-click/scripts/one-click/up-cube-proxy.sh)
- [deploy/one-click/scripts/one-click/up-support.sh](deploy/one-click/scripts/one-click/up-support.sh)
- [deploy/one-click/scripts/systemd/cube-egress-start.sh](deploy/one-click/scripts/systemd/cube-egress-start.sh)
- [deploy/one-click/scripts/systemd/mysql-postcheck.sh](deploy/one-click/scripts/systemd/mysql-postcheck.sh)
- [deploy/one-click/systemd/cube-sandbox-s3lvol.service](deploy/one-click/systemd/cube-sandbox-s3lvol.service)
- [deploy/one-click/terraform/tencentcloud/build_images.sh](deploy/one-click/terraform/tencentcloud/build_images.sh)
- [deploy/one-click/terraform/tencentcloud/create.sh](deploy/one-click/terraform/tencentcloud/create.sh)
- [deploy/one-click/terraform/tencentcloud/env.example](deploy/one-click/terraform/tencentcloud/env.example)
- [deploy/one-click/terraform/tencentcloud/variables.tf](deploy/one-click/terraform/tencentcloud/variables.tf)
- [deploy/one-click/tests/test_env_merge.sh](deploy/one-click/tests/test_env_merge.sh)
- [deploy/one-click/tests/test_external_postgres.sh](deploy/one-click/tests/test_external_postgres.sh)
- [deploy/one-click/tests/test_install_mode.sh](deploy/one-click/tests/test_install_mode.sh)
- [deploy/one-click/tests/test_package_layout.sh](deploy/one-click/tests/test_package_layout.sh)
- [deploy/one-click/tests/test_runtime_file_safety.sh](deploy/one-click/tests/test_runtime_file_safety.sh)
- [deploy/one-click/tests/test_toggle_inputs.sh](deploy/one-click/tests/test_toggle_inputs.sh)
- [deploy/pvm/configs/pvm_guest](deploy/pvm/configs/pvm_guest)
- [deploy/pvm/configs/pvm_host](deploy/pvm/configs/pvm_host)
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [docs/guide/cubemaster-scheduler-config.md](docs/guide/cubemaster-scheduler-config.md)
- [docs/guide/kubernetes/faq.md](docs/guide/kubernetes/faq.md)
- [docs/guide/kubernetes/upgrade.md](docs/guide/kubernetes/upgrade.md)
- [docs/guide/multi-node-deploy.md](docs/guide/multi-node-deploy.md)
- [docs/guide/self-build-deploy.md](docs/guide/self-build-deploy.md)
- [docs/guide/tencentcloud-terraform-deploy.md](docs/guide/tencentcloud-terraform-deploy.md)
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [docs/zh/guide/cubemaster-scheduler-config.md](docs/zh/guide/cubemaster-scheduler-config.md)
- [docs/zh/guide/kubernetes/faq.md](docs/zh/guide/kubernetes/faq.md)
- [docs/zh/guide/kubernetes/upgrade.md](docs/zh/guide/kubernetes/upgrade.md)
- [docs/zh/guide/multi-node-deploy.md](docs/zh/guide/multi-node-deploy.md)
- [docs/zh/guide/self-build-deploy.md](docs/zh/guide/self-build-deploy.md)
- [docs/zh/guide/tencentcloud-terraform-deploy.md](docs/zh/guide/tencentcloud-terraform-deploy.md)
- [examples/snapshot-rollback-clone/bench_clone_concurrency.py](examples/snapshot-rollback-clone/bench_clone_concurrency.py)
- [examples/snapshot-rollback-clone/bench_create_concurrency.py](examples/snapshot-rollback-clone/bench_create_concurrency.py)
- [examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py](examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py)
- [examples/snapshot-rollback-clone/bench_rollback_concurrency.py](examples/snapshot-rollback-clone/bench_rollback_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_concurrency.py](examples/snapshot-rollback-clone/bench_snapshot_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_dirty.py](examples/snapshot-rollback-clone/bench_snapshot_dirty.py)

</details>



This page provides a comprehensive technical guide for setting up and deploying CubeSandbox. It covers hardware and software prerequisites, the automated one-click installation process, multi-node cluster configuration, PVM deployment for cloud VMs that lack nested virtualization, HTTPS/domain setup, configuration files, the builder Docker image, Kubernetes Helm chart, and Tencent Cloud Terraform deployer.

---

## Prerequisites

CubeSandbox relies heavily on hardware-assisted virtualization and modern container technologies, so ensuring the correct base environment is essential for a successful deployment.

### Hardware & Operating System Requirements

- **CPU Architecture**: x86_64 platform with virtualization extensions (Intel VT-x or AMD-V) implemented in hardware.
- **Memory**: Minimum 8 GB RAM recommended for stable service operation.
- **Storage**:
  - The host directory `/data/cubelet` **must reside on an XFS filesystem** to enable Copy-on-Write (CoW) snapshot capabilities using the `cubecow` reflink storage engine.
- **Operating System**:
  - Recommended: OpenCloudOS 9 (RPM-based, default XFS, production-ready).
  - Supported: Ubuntu 20.04, 22.04, 24.04 (manual XFS setup required).
  - Requirements: Linux OS with `systemd` and Docker/containerd container runtime support.
- **Virtualization Device**: The system must support and expose `/dev/kvm` (KVM). If `/dev/kvm` is inaccessible (e.g., on some cloud providers), PVM (see below) is required.

### Software Toolchains

- **Go** is required for building Go-based components: CubeMaster, Cubelet, and network-agent.
- **Rust** is required for Rust-based binaries: CubeAPI, containerd-shim-cube-rs, cube-agent, hypervisor.
- **Docker** is required for dependency containers such as MySQL, Redis, and MinIO during one-click install.
- **Node.js and npm** are required on the build host to build the Web Dashboard frontend.

Sources: [deploy/one-click/README.md:40-45](), [deploy/one-click/env.example:52-59](), [deploy/one-click/install.sh:134-138]().

---

## Builder Docker Image

To guarantee a consistent and reproducible build environment, CubeSandbox provides a unified **builder Docker image**. This hermetic environment compiles all required components using pinned Go and Rust toolchains.

### Build Pipeline and Artifact Flow

```mermaid
flowchart TD
    subgraph "Source_Code_Level"
        SRC_GO["Go Source: CubeMaster, Cubelet, network-agent"]
        SRC_RUST["Rust Source: CubeAPI, containerd-shim-cube-rs, cube-agent"]
    end

    subgraph "Builder_Docker_Image [deploy/one-click/build-release-bundle-builder.sh]"
        GO_BUILD["Go Build Process"]
        RUST_BUILD["Cargo Build Process"]
    end

    subgraph "Compiled_Binaries"
        BIN_API["cube-api (Rust/Axum server)"]
        BIN_MASTER["cubemaster (Go orchestration scheduler)"]
        BIN_LET["cubelet (Go node agent)"]
        BIN_SHIM["containerd-shim-cube-rs (Rust shim v2 bridge)"]
        BIN_AGENT["cube-agent (Rust in-VM daemon)"]
        BIN_RUNTIME["cube-runtime"]
    end

    SRC_GO --> GO_BUILD
    SRC_RUST --> RUST_BUILD
    GO_BUILD --> BIN_MASTER & BIN_LET
    RUST_BUILD --> BIN_API & BIN_SHIM & BIN_AGENT & BIN_RUNTIME
```

- The entrypoint `build-release-bundle-builder.sh` performs containerized builds for Go and Rust projects.
- Artifacts are output into `deploy/one-click/.work/prebuilt/`.
- The release bundle generation then uses these binaries to assemble the full install package.

Sources: [deploy/one-click/README.md:7-14](), [deploy/one-click/build-release-bundle-builder.sh:1-20]().

---

## One-Click Deployment

CubeSandbox supports a fully automated, one-click installation system capable of deploying single-node or multi-node clusters via systemd and Docker Compose.

### Installation Flow

```mermaid
sequenceDiagram
  participant User
  participant Installer["install.sh / install-compute.sh"]
  participant Systemd
  participant Docker
  participant LocalFS["Local Filesystem"]
  
  User->>Installer: Run install script (copy env, set variables)
  Installer->>LocalFS: Read/write config files from configs/single-node/
  Installer->>Docker: Deploy dependency containers (MySQL, Redis, MinIO)
  Installer->>Systemd: Configure and start systemd units (cubemaster, cubelet, etc.)
  Installer->>LocalFS: Deploy guest assets (kernel 'vmlinux', agent image)
  Installer->>User: Indicate status and health-check result
```

- **Role selection:** The `install.sh` script defaults to a control node (includes API, Master, Proxy, DB containers), while `install-compute.sh` installs a compute-only node running `cubelet` [deploy/one-click/install.sh:57-58]().

- **Environment variables:** Users customize `.env` prior to install to specify IP addresses, database passwords, MinIO enablement, component images, and deployment roles [deploy/one-click/env.example:4-125]().

- **Dependency containers:** MySQL and Redis are deployed as Docker containers by default unless external services are configured [deploy/one-click/install.sh:66-122]().

- **Systemd management:** Core CubeSandbox services run as systemd units for robustness and auto-restart [deploy/one-click/README.md:150-154]().

- **Configuration files:** Configuration mappings installed on target machines directly place files into component-native locations like `CubeMaster/conf.yaml` and `Cubelet/config/` [deploy/one-click/README.md:155-161]().

### Configuration Mapping Example

| Configuration Source                 | Target Location                   | Description                                    |
|------------------------------------|---------------------------------|------------------------------------------------|
| `configs/single-node/cubemaster.yaml` | `CubeMaster/conf.yaml`           | CubeMaster main config, including cluster defaults and scheduler parameters |
| `Cubelet/config/*.toml`            | `Cubelet/config/`                | Node-local agent configuration                  |
| `.one-click.env`                   | Environment variables for APIs   | Includes database, proxy, and Redis credentials |

Sources: [deploy/one-click/install.sh:1-175](), [deploy/one-click/README.md:155-175]().

---

## Multi-Node Cluster Deployment (Tencent Cloud Terraform)

For large-scale or production deployments, CubeSandbox provides a fully managed Terraform automation for Tencent Cloud featuring a hybrid architecture of managed Kubernetes and CVM PVM compute nodes.

### Architecture Overview

```mermaid
graph LR
    subgraph "Control_Plane [Kubernetes / TKE Cluster]"
        CUBE_API["cube-api (Rust/Axum REST API)"]
        CUBE_MASTER["cube-master (Go Scheduler)"]
        CUBE_OPS["cube-ops (Go Admin Backend)"]
        CUBE_PROXY["cube-proxy (Nginx + Lua Proxy)"]
        CUBE_WEBUI["cube-webui (React + Nginx)"]
    end

    subgraph "Compute_Nodes [Tencent CVM with PVM]"
        CUBELET["cubelet (Go Node Agent)"]
        CUBE_EGRESS["cube-egress (OpenResty proxy)"]
    end

    subgraph "Cloud_Infrastructure"
        CLB["Cloud Load Balancer (CLB)"]
        MYSQL["Cloud MySQL 8.0 Service"]
        REDIS["Cloud Redis 7.0 Service"]
        NAT["NAT Gateway + Elastic IP"]
        TCR["Tencent Cloud Container Registry"]
    end

    CLB --> CUBE_API
    CLB --> CUBE_PROXY

    CUBE_API --> CUBE_MASTER
    CUBE_MASTER --> MYSQL
    CUBE_MASTER --> CUBELET
    CUBELET --> CUBE_EGRESS
    CUBELET --> NAT
```

- The **Terraform deployer** (`terraform/tencentcloud/create.sh`) automates provisioning and configuration:
  - Creates TKE-managed Kubernetes cluster for control plane components.
  - Launches compute nodes as CVM instances running Cubelet and PVM kernel.
  - Configures Cloud MySQL and Redis services for persistence and caching.
  - Automatically uploads and deploys required container images and configurations.

- Authentication and environment variables for Tencent Cloud SDK, paths, and versions are managed securely [deploy/one-click/terraform/tencentcloud/create.sh:1-175]().

Sources: [docs/guide/tencentcloud-terraform-deploy.md:10-60](), [deploy/one-click/terraform/tencentcloud/create.sh:1-175]().

---

## PVM Deployment for Cloud VMs Without `/dev/kvm`

### Introduction

Certain cloud VM environments restrict direct hardware virtualization access (`/dev/kvm`), which disables KVM-based VM creation. CubeSandbox supports PVM (Page Table-based Virtual Machine) to run MicroVM sandboxes using an adapted kernel and hypervisor.

### Configuration Steps

1. **Prepare PVM Host Kernel:**
   - Place the `vmlinux-pvm` kernel under `assets/kernel-artifacts/` or specify it via `ONE_CLICK_CUBE_KERNEL_PVM_VMLINUX` environment variable.
2. **Enable PVM in Installer:**
   - Set environment variable `CUBE_PVM_ENABLE=1` during installation.
   - This causes the installer to symlink `cube-kernel-scf/vmlinux` to the PVM kernel `vmlinux-pvm`.
3. **Deploy using One-Click Installer:**
   - Run `install.sh` or `install-compute.sh` with `CUBE_PVM_ENABLE=1` set explicitly.
4. **PVM Host Node:**
   - The specialized PVM host kernel is installed and initialized before Cubelet runs.

Sources: [deploy/one-click/README.md:40-68](), [deploy/one-click/env.example:30-32]().

---

## HTTPS and Domain Configuration

CubeSandbox's domain routing and HTTPS support are handled primarily by the `cube-proxy` component, built on Nginx and Lua.

### Domain Routing Mechanism

- CubeProxy routes traffic based on the HTTP `Host` header, using a format:

  ```
  <port>-<sandbox_id>.<domain>
  ```

- For example: `8080-sandbox123.cube.app` routes traffic to sandbox with ID `sandbox123` on port `8080`.

- This dynamic extraction and routing are implemented in the Lua logic embedded in CubeProxy [deploy/one-click/scripts/one-click/up-cube-proxy.sh:74-92](). It acts as the ingress layer for both HTTP and gRPC requests.

### HTTPS Certificate Management

- By default, the one-click installer uses `mkcert`, a local CA utility, to generate trusted certificates for development and internal traffic [deploy/one-click/scripts/one-click/up-cube-proxy.sh:114-117]().

- Production usage should provide standard TLS certificates via the environment variables:
  - `CUBE_PROXY_SSL_CERT`
  - `CUBE_PROXY_SSL_KEY`

- CubeProxy listens on default HTTPS (443) and HTTP (80) ports, configurable via install-time variables.

Sources: [deploy/one-click/scripts/one-click/up-cube-proxy.sh:15-130]().

---

## Kubernetes Helm Chart

CubeSandbox supports containerized deployment on Kubernetes clusters, including Tencent Kubernetes Engine (TKE), via a Helm chart.

### Chart Structure and Usage

- Located under `deploy/kubernetes/chart/`, the Helm chart includes:
  - Deployment manifests for control-plane services (cubemaster, cube-api, cube-ops, cube-proxy, etc.).
  - DaemonSets for compute-plane nodes (`cube-node` Big Pod including cubelet and init containers).
  - Bootstrap DaemonSets for installing PVM kernel and preparing host environment.
  - ConfigMaps, Secrets, and Service definitions for networking and storage.

### Key Configurations

- `values.yaml` controls:
  - Image repositories and tags for each component.
  - Node placement and tolerations for control-plane vs compute nodes.
  - StorageClass provisioning options.
  - PVM host kernel bootstrap enablement and node selectors.

- The chart expects operators to appropriately label nodes for control, compute, and PVM roles per CubeSandbox conventions [deploy/kubernetes/chart/README.md:30-150]().

### Image Build and Management

- Images are built via scripts in `deploy/kubernetes/images/` and pushed to CubeSandbox registries.
- Multi-arch support is built into the image build pipelines.

Sources: [deploy/kubernetes/chart/README.md:1-100](), [deploy/kubernetes/images/README.md:1-40]().

---

## Summary of Key Deployment Artifacts

| Artifact                     | Path / Location                                | Role / Description                                              |
|------------------------------|-----------------------------------------------|----------------------------------------------------------------|
| One-Click Installer (Control) | `deploy/one-click/install.sh`                  | Installs control-plane node with API, Master, Proxy, DB        |
| One-Click Installer (Compute) | `deploy/one-click/install-compute.sh`          | Installs compute-only node with Cubelet agent                   |
| Configuration Template        | `deploy/one-click/env.example`                  | Environment variables template for deployment                   |
| Default Runtime Config        | `configs/single-node/cubemaster.yaml`          | Cluster config file for CubeMaster                              |
| Builder Docker Image          | `deploy/one-click/Dockerfile.builder` and scripts | Builds all CubeSandbox binaries in a hermetic container        |
| Guest Kernel (KVM)            | `cube-kernel-scf/vmlinux`                       | Kernel used for KVM MicroVMs                                    |
| Guest Kernel (PVM)            | `cube-kernel-scf/vmlinux-pvm`                   | Kernel for PVM (cloud VM) MicroVM                               |
| Kubernetes Helm Chart         | `deploy/kubernetes/chart/`                       | Kubernetes manifests and Helm chart for full cluster deployment |
| Terraform Tencent Cloud Deployer | `deploy/one-click/terraform/tencentcloud/`     | Terraform + scripts to provision Tencent Cloud infrastructure  |
| CubeProxy Configuration       | `deploy/one-click/cubeproxy/`                    | Compose templates, nginx conf, and certificates for cube-proxy |

Sources: [deploy/one-click/README.md:1-162](), [deploy/kubernetes/chart/README.md:1-150](), [deploy/one-click/terraform/tencentcloud/create.sh:1-175]().

---

# Diagrams Linking Deployment Concepts to Code Entities

```mermaid
graph TD
  subgraph "One-Click Installer Scripts and Components"
    INSTALL_SH["install.sh"]
    INSTALL_COMPUTE_SH["install-compute.sh"]
    ENV_EXAMPLE[".env (env.example)"]
    SYS_D["systemd units"]
    DOCKER_COMPOSE["Docker Compose"]
    CONF_CUBEMASTER["configs/single-node/cubemaster.yaml"]
    CONF_CUBELET["Cubelet/config/*"]
    BIN_CUBELET["cubelet (Go)"]
    BIN_CUBEMASTER["cubemaster (Go)"]
    BIN_CUBE_API["cube-api (Rust)"]
  end

  ENV_EXAMPLE --> INSTALL_SH
  INSTALL_SH --> SYS_D
  INSTALL_SH --> DOCKER_COMPOSE
  SYS_D --> BIN_CUBELET
  SYS_D --> BIN_CUBEMASTER
  DOCKER_COMPOSE --> BIN_CUBE_API
  CONF_CUBEMASTER --> BIN_CUBEMASTER
  CONF_CUBELET --> BIN_CUBELET
```

```mermaid
graph LR
  subgraph "Tencent Cloud Deployment"
    TERRAFORM_CREATE["terraform/tencentcloud/create.sh"]
    TKE_CLUSTER["TKE Kubernetes Cluster"]
    CVM_NODES["CVM Compute Nodes with PVM"]
    CLOUD_DB["Cloud MySQL & Redis"]
    LOAD_BALANCER["Cloud Load Balancer (CLB)"]
  end

  TERRAFORM_CREATE --> TKE_CLUSTER
  TERRAFORM_CREATE --> CVM_NODES
  TKE_CLUSTER --> LOAD_BALANCER
  LOAD_BALANCER --> "cube-api + cube-proxy"
  TKE_CLUSTER --> CLOUD_DB
  CVM_NODES --> CLOUD_DB
  CVM_NODES --> "cubelet + cube-egress"
```

---

# References

- [deploy/one-click/install.sh:1-175]()
- [deploy/one-click/README.md:1-162]()
- [deploy/one-click/env.example:1-125]()
- [deploy/one-click/scripts/one-click/up-cube-proxy.sh:1-129]()
- [deploy/kubernetes/chart/README.md:1-150]()
- [deploy/kubernetes/images/README.md:1-40]()
- [deploy/one-click/terraform/tencentcloud/create.sh:1-175]()
- [docs/guide/tencentcloud-terraform-deploy.md:10-60]()

This completes the "Getting Started & Deployment" page for CubeSandbox.

---

# Page: Contributing & Community

# Contributing & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/code-quality-reviewer.md](.claude/agents/code-quality-reviewer.md)
- [.claude/agents/cube-project-reviewer.md](.claude/agents/cube-project-reviewer.md)
- [.claude/agents/documentation-accuracy-reviewer.md](.claude/agents/documentation-accuracy-reviewer.md)
- [.claude/agents/performance-reviewer.md](.claude/agents/performance-reviewer.md)
- [.claude/agents/security-code-reviewer.md](.claude/agents/security-code-reviewer.md)
- [.claude/agents/test-coverage-reviewer.md](.claude/agents/test-coverage-reviewer.md)
- [.claude/commands/check-issue-duplicate.md](.claude/commands/check-issue-duplicate.md)
- [.claude/commands/label-issue.md](.claude/commands/label-issue.md)
- [.claude/commands/review-pr.md](.claude/commands/review-pr.md)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/good_first_issue.md](.github/ISSUE_TEMPLATE/good_first_issue.md)
- [.github/workflows/claude-response.yml](.github/workflows/claude-response.yml)
- [.github/workflows/code-review.yml](.github/workflows/code-review.yml)
- [.github/workflows/duplicate-issues.yml](.github/workflows/duplicate-issues.yml)
- [.github/workflows/issue-triage.yml](.github/workflows/issue-triage.yml)
- [docs/.vitepress/quality-status-source.js](docs/.vitepress/quality-status-source.js)
- [docs/.vitepress/theme/QualityStatusPage.vue](docs/.vitepress/theme/QualityStatusPage.vue)
- [docs/.vitepress/theme/index.js](docs/.vitepress/theme/index.js)
- [docs/changelog/index.md](docs/changelog/index.md)
- [docs/changelog/v0.5.0.md](docs/changelog/v0.5.0.md)
- [docs/changelog/v0.7.0.md](docs/changelog/v0.7.0.md)
- [docs/changelog/v0.7.1.md](docs/changelog/v0.7.1.md)
- [docs/guide/quality-status.md](docs/guide/quality-status.md)
- [docs/quality-status.data.js](docs/quality-status.data.js)
- [docs/tests/quality-status-source.test.mjs](docs/tests/quality-status-source.test.mjs)
- [docs/zh/changelog/index.md](docs/zh/changelog/index.md)
- [docs/zh/changelog/v0.5.0.md](docs/zh/changelog/v0.5.0.md)
- [docs/zh/changelog/v0.7.0.md](docs/zh/changelog/v0.7.0.md)
- [docs/zh/changelog/v0.7.1.md](docs/zh/changelog/v0.7.1.md)
- [docs/zh/guide/quality-status.md](docs/zh/guide/quality-status.md)
- [scripts/gh.sh](scripts/gh.sh)

</details>



This page outlines the contribution workflow, code style guidelines, AI-generated code policy, issue templates, CODEOWNERS, and community links for CubeSandbox. It guides contributors on how to effectively engage with the project and maintain high technical standards across Go and Rust codebases, as well as documentation and tooling.

---

## Contribution Workflow

CubeSandbox employs a fork-and-pull-request development model enhanced by automated triage and AI-assisted review workflows. Contributors are encouraged to write clear, focused commits that thoroughly describe the purpose and impact of each change along with any issue references.

### Development Lifecycle Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User identifies bug or feature"] --> B["Open GitHub Issue"]
        B --> C{"Issue Triage Automation"}
        C -- "Auto-labeling via claude-code-action" --> D["Label: good-first-issue"]
        D --> E["Maintainer Review"]
    end

    subgraph "Code Entity Space"
        F["Fork & branch repository"] --> G["Local development and testing"]
        G --> H["Open Pull Request"]
        H --> I{"PR Auto Review (.github/workflows/code-review.yml)"}
        I --> J["Human peer review"]
        J -- "DCO check failure" --> G
        J -- "Approved" --> K["Merge to main branch"]
    end

    E -.-> F
```

This workflow connects user issue reporting to automated labeling and initial review, then to local development and pull-request submission, where an AI-powered automated review runs first, followed by human peer review before merging. The cycle promotes quality assurance and speedy response while preserving human oversight.

**Sources:** [CONTRIBUTING.md:84-92](), [.github/workflows/issue-triage.yml:1-38](), [.github/workflows/code-review.yml:1-73]()

---

## Issue Templates & Automated Triage

CubeSandbox enforces structured and informative issue reporting via multiple standardized GitHub Issue templates to ensure clarity, reproducibility, and effective triage:

- **Bug Report Template:** Requests detailed environment and repro info including Host OS, KVM module status, deployment mode (e.g., single-node, cluster), and clearly identifying the subsystem impacted (e.g., `CubeAPI`, `Cubelet`, `CubeShim`) to route issues correctly [.github/ISSUE_TEMPLATE/bug_report.md:1-24]().

- **Feature Request Template:** Guides the user to explain the motivation, desired API or SDK changes, and expected outcome for a new feature or improvement [.github/ISSUE_TEMPLATE/feature_request.md:1-28]().

- **Good First Issue Template:** Marks beginner-friendly tasks with pointers to related code sections to onboard newcomers easily [.github/ISSUE_TEMPLATE/good_first_issue.md:30-68]().

### Automated Issue Triage with AI

Upon new issue creation, a GitHub Actions workflow triggers a `claude-code-action` that:

1. Validates the issue structure and content.
2. Enforces the use of natural English language.
3. Detects verbose AI-generated content to maintain issue quality.
4. Applies appropriate labels automatically (e.g., `needs:compliance`) if issues deviate from standards.

These automated checks help maintain repository hygiene and speed up the process of issue assignment to maintainers.

**Sources:** [.github/ISSUE_TEMPLATE/bug_report.md:1-24](), [.github/ISSUE_TEMPLATE/feature_request.md:1-28](), [.github/ISSUE_TEMPLATE/good_first_issue.md:30-68](), [.github/workflows/issue-triage.yml:1-38](), [.claude/commands/check-issue-duplicate.md:42-57](), [.claude/commands/check-issue-duplicate.md:101-103]()

---

## Code Style Guidelines

Maintaining consistent code style across CubeSandbox's multi-language codebase ensures code quality, readability, and easier reviews.

| Language | Style Tools & Conventions | Main Components |
| :------- | :------------------------ | :-------------- |
| **Go**  | `gofmt` enforced, idiomatic Go conventions | `CubeMaster`, `Cubelet`, `CubeOps`, `CubeNet` |
| **Rust** | `rustfmt`, `clippy` linting | `CubeAPI`, `CubeShim`, `agent`, `hypervisor`, `cubecow` |
| **Web (TypeScript)** | linter + formatter for Vite + React + Tailwind projects | `web/` dashboard UI |
| **Protobuf** | Generated bindings from `.proto` files | Shared API modules in Cubelet and CubeMaster |

Consistent style is enforced automatically by CI workflows and supported by developer tooling recommended for each language.

**Sources:** [CONTRIBUTING.md:136-140](), [Makefile:133-136]() 

---

## AI-Generated Code Policy

CubeSandbox encourages responsible AI-assisted development with the following strict policies:

- **No AI Signed-Off-by:** AI-generated or AI-assisted commits must not carry the Developer Certificate of Origin (DCO) `Signed-off-by` tag to ensure legal responsibility remains with the human contributor [CONTRIBUTING.md:159-160]().

- **Human Review Required:** All AI-generated code must be thoroughly reviewed by a human contributor who must certify and sign the DCO for the changes, ensuring compliance with licensing and project standards [CONTRIBUTING.md:161-165]().

This policy enhances legal clarity and encourages higher quality in AI-augmented contributions.

**Sources:** [CONTRIBUTING.md:159-165](), [CONTRIBUTING.md:117-133]()

---

## Issue and Pull Request Automation Using Claude AI

CubeSandbox integrates sophisticated Claude-based AI workflows to automate issue triage and pull request review:

1. **Issue Triage & Labeling:** On issue creation, the `issue-triage.yml` workflow uses Claude AI to auto-apply labels and classify issues based on their content and compliance [`.github/workflows/issue-triage.yml:1-38`]().

2. **Duplicate Issue Detection:** A separate workflow checks for potential duplicate issues using a Claude-powered command that queries the repository issues and labels duplicates [`.github/workflows/duplicate-issues.yml:1-39`]().

3. **Pull Request Auto-Review:** The `code-review.yml` workflow runs on pull requests, clones the trusted base branch (never checkout the PR code directly), prefetches PR meta and diff data, and uses Claude AI to produce an inline review with suggestions, writing the review via a restricted `gh.sh` script to prevent arbitrary code execution [`.github/workflows/code-review.yml:1-143`]().

4. **Interactive Bot Assistance:** Contributors can invoke the CubeBot via a `/cubebot` command in PR comments or issues, handled by the `claude-response.yml` workflow that enables interactive AI responses and follow-up commands [`.github/workflows/claude-response.yml:13-55`]().

### Security Model of AI Workflows

- The PR review workflow uses `pull_request_target` to access secrets safely.
- It only checks out the base branch to prevent execution of malicious PR code.
- Commands with write permissions are narrowly restricted in the `scripts/gh.sh` wrapper.
- The workflows are designed to never run arbitrary code from contributors inside CI runners.

**Sources:** [`.github/workflows/code-review.yml:1-143`](), [`.github/workflows/issue-triage.yml:1-38`](), [`.github/workflows/claude-response.yml:13-55`](), [scripts/gh.sh:1-205]()

---

## CODEOWNERS for Module Ownership

The `.github/CODEOWNERS` file statically assigns maintainers to code paths, ensuring relevant experts review changes per module. The file supports last-match-wins logic and covers all major subsystems:

```mermaid
graph LR
    subgraph "Maintainers"
      M1["@fslongjin"]
      M2["@ls-ggg"]
      M3["@chenhengqi"]
      M4["@up2wing"]
      M5["@tinklone"]
      M6["@lkml-likexu"]
    end

    subgraph "Subsystems"
      S1["/CubeNet/ & /CubeEgress/"] --- M3
      S2["/CubeShim/ & /agent/"] --- M2
      S3["/Cubelet/ & /CubeMaster/"] --- M1 & M2 & M3
      S4["/hypervisor/"] --- M4
      S5["/sdk/ & /examples/"] --- M5
      S6["ARM Platform (*aarch64*)"] --- M6
    end
```

This explicit mapping facilitates efficient PR reviews and maintainability.

**Sources:** [.github/CODEOWNERS:1-54]()

---

## Documentation Site Structure & Contributions

CubeSandbox uses VitePress for its documentation site with a customized theme extending the default VitePress theme:

- Custom Vue components like `BlogIndex`, `ContributorsWall`, and `QualityStatusPage` enhance user experience on the docs site [docs/.vitepress/theme/index.js:1-22]().

- The site includes a comprehensive changelog and blog system, documenting new releases and key development milestones in both English and Chinese locales [docs/changelog/index.md:1-23](), [docs/zh/changelog/index.md:1-23]().

- Contributors are encouraged to maintain bilingual documentation adhering to kebab-case file naming and to contribute via PRs following the same review policies.

**Sources:** [docs/.vitepress/theme/index.js:1-22](), [docs/changelog/index.md:1-23](), [docs/zh/changelog/index.md:1-23]()

---

## Changelog and Blog

The changelog provides detailed release notes with versioned markdown files tracking new features, enhancements, and fixes:

| Version | Release Date |
|---------|--------------|
| v0.7.1  | 2026.09.11   |
| v0.7.0  | 2026.08.28   |
| v0.6.0  | 2026.07.24   |
| v0.5.1  | 2026.07.10   |

These are accessible both in English and Chinese, capturing community contributions and important technical details [docs/changelog/index.md:5-23](), [docs/zh/changelog/index.md:5-23]().

**Sources:** [docs/changelog/index.md:1-23](), [docs/zh/changelog/index.md:1-23]()

---

## Summary Diagram: Contribution Flow from Intent to Code Entities

This final diagram bridges the concepts of natural language issue reporting and AI interaction to the core code entity space embodied by builds and code repositories.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Issue["GitHub Issue\n(.github/ISSUE_TEMPLATE/*.md)"]
        Review["AI Review Comment\n(scripts/gh.sh)"]
    end

    subgraph "Code Entity Space"
        Triage["issue-triage.yml"]
        Builder["make builder-image\n(docker/Dockerfile.builder)"]
        Components["CubeMaster, Cubelet,\nCubeAPI, CubeShim"]
        DCO["DCO Signed-off-by\n(git commit -s)"]
    end

    Issue --> Triage
    Triage --> Builder
    Builder --> Components
    Components --> DCO
    DCO --> Review
    Review --> Components
```

This flowchart illustrates how user-level natural language inputs (issues, reviews) are processed through automated triage and builds, transitioning into the actual code components, controlled by human-reviewed commits with verified DCOs before final integration.

**Sources:** [CONTRIBUTING.md](), [.github/workflows/issue-triage.yml](), [.github/workflows/code-review.yml](), [docker/Dockerfile.builder:1-188](), [scripts/gh.sh:1-205]()

---

# End of Page "1.2 Contributing & Community"

---

# Page: System Architecture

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

# Page: CubeAPI — E2B-Compatible REST Gateway

# CubeAPI — E2B-Compatible REST Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeAPI/Cargo.lock](CubeAPI/Cargo.lock)
- [CubeAPI/Cargo.toml](CubeAPI/Cargo.toml)
- [CubeAPI/src/cubemaster/mod.rs](CubeAPI/src/cubemaster/mod.rs)
- [CubeAPI/src/handlers/sandboxes.rs](CubeAPI/src/handlers/sandboxes.rs)
- [CubeAPI/src/handlers/snapshots.rs](CubeAPI/src/handlers/snapshots.rs)
- [CubeAPI/src/handlers/volumes.rs](CubeAPI/src/handlers/volumes.rs)
- [CubeAPI/src/main.rs](CubeAPI/src/main.rs)
- [CubeAPI/src/models/mod.rs](CubeAPI/src/models/mod.rs)
- [CubeAPI/src/openapi.rs](CubeAPI/src/openapi.rs)
- [CubeAPI/src/routes.rs](CubeAPI/src/routes.rs)
- [CubeAPI/src/services/sandboxes.rs](CubeAPI/src/services/sandboxes.rs)
- [CubeAPI/src/services/snapshots.rs](CubeAPI/src/services/snapshots.rs)
- [CubeAPI/src/services/templates.rs](CubeAPI/src/services/templates.rs)
- [CubeMaster/cmd/cubemastercli/commands/cubebox/snapshot.go](CubeMaster/cmd/cubemastercli/commands/cubebox/snapshot.go)
- [CubeMaster/pkg/base/db/models/snapshot.go](CubeMaster/pkg/base/db/models/snapshot.go)
- [docs/guide/digital-assistant.md](docs/guide/digital-assistant.md)
- [docs/zh/guide/digital-assistant.md](docs/zh/guide/digital-assistant.md)
- [openapi.yml](openapi.yml)
- [sdk/go/template.go](sdk/go/template.go)
- [sdk/node/src/template.ts](sdk/node/src/template.ts)
- [sdk/node/test/template.test.ts](sdk/node/test/template.test.ts)
- [sdk/python/cubesandbox/_template.py](sdk/python/cubesandbox/_template.py)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/components/CommandPalette.tsx](web/src/components/CommandPalette.tsx)
- [web/src/components/Rail.tsx](web/src/components/Rail.tsx)
- [web/src/components/agents/AgentSettingsDialog.tsx](web/src/components/agents/AgentSettingsDialog.tsx)
- [web/src/data/templateStore.ts](web/src/data/templateStore.ts)
- [web/src/hooks/useGlobalHotkeys.ts](web/src/hooks/useGlobalHotkeys.ts)
- [web/src/i18n/index.ts](web/src/i18n/index.ts)
- [web/src/locales/en/agentHub.json](web/src/locales/en/agentHub.json)
- [web/src/locales/en/nav.json](web/src/locales/en/nav.json)
- [web/src/locales/zh/agentHub.json](web/src/locales/zh/agentHub.json)
- [web/src/locales/zh/nav.json](web/src/locales/zh/nav.json)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/mocks/handlers/index.ts](web/src/mocks/handlers/index.ts)
- [web/src/pages/AgentHub.tsx](web/src/pages/AgentHub.tsx)
- [web/src/vite-env.d.ts](web/src/vite-env.d.ts)
- [web/vite.config.ts](web/vite.config.ts)

</details>



CubeAPI is a high-performance REST gateway implemented in Rust using the [Axum](https://github.com/tokio-rs/axum) framework. It provides a fully E2B-compatible API interface that bridges external SDKs (such as Python and JavaScript E2B SDKs) and the internal CubeSandbox orchestration system, primarily by communicating with the **CubeMaster** backend.

---

## 1. Overview and Architecture

CubeAPI serves as the primary entry point for all developer-facing API calls managing microVM sandboxes. Its responsibilities include authentication, rate limiting, request routing, state management, and forwarding requests to CubeMaster, the orchestrator of sandbox lifecycle operations.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "CubeAPI (Rust/Axum)"
        direction TB
        main_rs["main.rs"]
        routes_rs["routes.rs"]

        subgraph Middleware["Middleware Stack"]
            auth_mw["middleware/auth.rs: unified_auth"]
            rate_limit["middleware/rate_limit.rs"]
            logging["middleware/logging.rs"]
        end

        subgraph Handlers["Handlers Layer"]
            sandboxes_handler["handlers/sandboxes.rs"]
            templates_handler["handlers/templates.rs"]
            volumes_handler["handlers/volumes.rs"]
            snapshots_handler["handlers/snapshots.rs"]
        end

        subgraph StateClient["State & Client"]
            app_state["state.rs: AppState"]
            sandbox_svc["services/sandboxes.rs: SandboxService"]
            template_svc["services/templates.rs: TemplateService"]
            cubemaster_client["cubemaster/mod.rs: CubeMasterClient"]
            logger["logging.rs: CubeLogger"]
        end

        main_rs --> routes_rs
        routes_rs --> auth_mw
        auth_mw --> rate_limit
        rate_limit --> logging

        logging --> sandboxes_handler
        logging --> templates_handler
        logging --> volumes_handler
        logging --> snapshots_handler

        sandboxes_handler --> sandbox_svc
        templates_handler --> template_svc
        sandbox_svc --> cubemaster_client
        template_svc --> cubemaster_client

        app_state -- "Shared state + clients" --> sandboxes_handler
        app_state -- "Shared state + clients" --> templates_handler
        app_state -- "Shared state + clients" --> volumes_handler
        app_state -- "Shared state + clients" --> snapshots_handler

        logger -- "Log sink" --> sandboxes_handler
        logger -- "Log sink" --> templates_handler
    end

    cubemaster_client -- REST API --> CubeMaster["CubeMaster (Go Orchestrator)"]
```

This architecture ensures clean separation:
- **Middleware Stack:** handles authentication, rate limiting, and request logging.
- **Handlers:** implement REST endpoints as defined in the E2B-compatible OpenAPI spec.
- **Services:** abstract business logic, state validation, and translation between API types and Cubemaster wire format.
- **CubeMaster Client:** centralized typed HTTP client calling CubeMaster endpoints.

**Sources:**  
[CubeAPI/src/handlers/sandboxes.rs:5-22](), [CubeAPI/src/cubemaster/mod.rs:38-200](), [CubeAPI/src/state.rs:1-25](), [CubeAPI/src/routes.rs]()

---

## 2. Supported E2B-Compatible Endpoints

CubeAPI implements the E2B OpenAPI specification defined in `openapi.yml`, serving a variety of sandbox lifecycle, template, snapshot, and volume management endpoints [openapi.yml:5-230]().

### Key Supported Endpoints

| HTTP Method | Path                         | Description                    | Service Layer Function                   |
|-------------|------------------------------|-------------------------------|-----------------------------------------|
| GET         | `/sandboxes`                 | List active sandboxes          | `SandboxService::list()` [sandboxes.rs:85-116]()   |
| POST        | `/sandboxes`                 | Create a new sandbox           | `SandboxService::create_sandbox()` [sandboxes.rs:155-245]() |
| GET         | `/sandboxes/{id}`            | Get sandbox detail             | `SandboxService::get_sandbox()` [sandboxes.rs:118-154]()    |
| DELETE      | `/sandboxes/{id}`            | Delete sandbox                | `SandboxService::kill_sandbox()` (implied)                 |
| POST        | `/sandboxes/{id}/connect`    | Connect to running sandbox     | `SandboxService::connect_sandbox()` (not shown)            |
| GET         | `/sandboxes/{id}/logs`       | Fetch sandbox logs             | `SandboxService::get_sandbox_logs()` (not shown)           |
| POST        | `/templates`                 | Build new template             | `TemplateService::create_template()` [templates.rs:128-171]() |
| GET         | `/templates/{id}`            | Get template details           | `TemplateService::get_template()` [templates.rs:53-68]()   |
| DELETE      | `/templates/{id}`            | Delete template                | `TemplateService::delete_template()` [templates.rs:189-239]() |
| POST        | `/snapshots`                 | Create sandbox snapshot        | Handler `create_snapshot` [handlers/snapshots.rs:33-53]()  |
| GET         | `/snapshots`                 | List snapshots                 | Handler `list_snapshots` [handlers/snapshots.rs:66-96]()   |
| POST        | `/snapshots/{id}/rollback`  | Rollback sandbox snapshot      | Handler `rollback_sandbox` [handlers/snapshots.rs:124-149]() |
| GET         | `/volumes`                   | List persistent volumes        | Handler `list_volumes` (not shown)                        |
| POST        | `/volumes`                   | Create volume                  | Handler `create_volume` (not shown)                       |

### Sandbox Creation Flow

When a client issues a `POST /sandboxes` request, the following steps occur in `SandboxService::create_sandbox`:

1. **Input Validation:**
   - The request is parsed into the internal `NewSandbox` model.
   - The `env_vars` map is validated against forbidden environment variable names such as `LD_PRELOAD`, `PATH`, `PYTHONPATH` to prevent injection of unsafe runtime runtime overrides [services/sandboxes.rs:41-63,171-173]().
   - Volume mount names are checked to ensure uniqueness [services/sandboxes.rs:174-176]().

2. **Network Configuration:**
   - A `CubeNetworkConfig` structure is constructed to enforce egress rules and internet access permissions.
   - This handles both legacy `allow_internet_access` flags and modern `network` policy objects [services/sandboxes.rs:195-196]().

3. **Lifecycle Flags Mapping:**
   - The `lifecycle` object and legacy `auto_pause`/`auto_resume` fields are normalized into internal structs managing sandbox auto-pause and auto-resume behavior [services/sandboxes.rs:198-202]().

4. **Volume Mounts:**
   - The list of requested `SandboxVolumeMount`s is translated into the CubeMaster protocol format for volume attachment during sandbox creation [services/sandboxes.rs:207-224]().

5. **Composition of Create Request:**
   - The above parts are assembled into a `CreateSandboxRequest` object suitable for sending to CubeMaster via `CubeMasterClient::create_sandbox()` [cubemaster/mod.rs:60-73]().

6. **API Result Handling:**
   - Errors from CubeMaster are parsed and mapped into proper API error responses.
   - On success, full sandbox representation is returned to the client.

**Sources:**  
[CubeAPI/src/services/sandboxes.rs:155-245](), [CubeAPI/src/models/mod.rs:30-63,182-187](), [CubeAPI/src/cubemaster/mod.rs:60-73](), [openapi.yml:15-230]()

---

## 3. Authentication & Middleware Stack

CubeAPI's authentication is implemented via a unified middleware supporting multiple modes to satisfy various deployment and security scenarios:

- **API Key Authentication:**
  - The middleware reads `X-API-Key` headers and matches them against a configured static key.
  - Valid keys allow request progression.

- **Bearer Token (JWT) Authentication:**
  - Supports HTTP Bearer authentication with JWT tokens.
  - Documented in OpenAPI security schemes [openapi.rs:27-46]().

- **External Auth Callback:**
  - Optionally, requests are proxied to an external `auth_callback_url` with details about path, method, and provided token for fine-grained validation and policy enforcement.
  - This supports integrations with external identity providers or authorization services.

- **Rate Limiting Middleware:**
  - A separate middleware layer applies per-client rate limiting strategies (details in `middleware/rate_limit.rs`, not shown in excerpt).

- **Logging Middleware:**
  - All requests pass through logging middleware which captures request timing, status codes, and correlation IDs for observability.

The middleware stack is applied in `routes.rs` and enforced at all public API routes, ensuring consistent authentication and throttling.

**Sources:**  
[CubeAPI/src/openapi.rs:27-46](), [CubeAPI/src/routes.rs](), inferred from architecture

---

## 4. State Management & CubeMaster Client Module

### The `AppState` Shared Context

Central to CubeAPI operation is the `AppState` struct, which bundles shared dependencies and clients for use by all handlers:

```rust
pub struct AppState {
    pub cubemaster: CubeMasterClient,
    pub sandbox_service: SandboxService,
    pub template_service: TemplateService,
    pub logger: ArcLogger,
}
```

This state object is injected into request handlers by Axum and provides access to:

- **CubeMasterClient:** the HTTP client proxy for CubeMaster's RESTful backend [cubemaster/mod.rs:42-46]().

- **Service Layers:** 
  - `SandboxService` wraps sandbox-related business logic.
  - `TemplateService` wraps template-related business logic.

- **Logger:** an asynchronous multi-destination logging handle for structured event emission.

### CubeMasterClient Implementation Highlights

`CubeMasterClient` is a lightweight wrapper around `reqwest::Client`. It exposes typed async methods for:

- `create_sandbox(req: &CreateSandboxRequest)`: POST `/cube/sandbox`
- `delete_sandbox(req: &DeleteSandboxRequest)`: DELETE `/cube/sandbox`
- `list_sandboxes(req: &ListSandboxRequest)`: POST `/cube/sandbox/list`
- `get_sandbox(sandbox_id, instance_type)`: GET `/cube/sandbox/info`
- `update_sandbox(req: &SandboxUpdateRequest)`: POST `/cube/sandbox/update` (for pause/resume)
- `refresh_sandbox(req: &SandboxRefreshRequest)`: POST `/cube/sandbox/refresh`
- `update_sandbox_network(req: &SandboxNetworkRequest)`: POST `/cube/sandbox/network`

These methods serialize the request objects as JSON, send an HTTP request to CubeMaster, and deserialize responses into typed Rust structs, returning errors when appropriate.

This client abstraction keeps CubeAPI's service layer decoupled from the underlying HTTP mechanics.

**Sources:**  
[CubeAPI/src/state.rs:1-25](), [CubeAPI/src/cubemaster/mod.rs:38-200]()

---

## 5. Logging Subsystem

CubeAPI employs a logging subsystem built on top of `tracing` that supports:

- **Structured Logging with Context:**
  - Logs include request IDs, correlation IDs, timestamps, and contextual metadata.
  
- **Multi-Destination Output:**
  - Logs are routed to console, files, or central logging systems.

- **Integration in Middleware:**
  - The logging middleware emits request and response lifecycle events.
  - Internal service operations log relevant lifecycle state changes.

The logging interface is exposed as an `ArcLogger` stored in the shared AppState for use in services and handlers.

**Sources:**  
Inferred from architecture and logging mentions; no direct code excerpt provided.

---

## 6. OpenAPI Specification and Route Declaration

The fully documented CubeAPI OpenAPI 3.1 specification is generated via `utoipa` macros inside `openapi.rs`. It lists:

- All E2B-compatible REST paths with tags and operation IDs.
- Request and response JSON schemas for sandboxes, templates, volumes, snapshots, and error types.
- Security schemes supporting API-Key and Bearer tokens.
- Tags categorizing endpoints by functional area.

Example of the generated security schemes:

```rust
impl Modify for SecurityAddon {
    fn modify(&self, openapi: &mut utoipa::openapi::OpenApi) {
        let components = openapi.components.get_or_insert_with(Default::default);
        components.add_security_scheme(
            "bearerAuth",
            SecurityScheme::Http(
                HttpBuilder::new()
                    .scheme(HttpAuthScheme::Bearer)
                    .bearer_format("JWT")
                    .build(),
            ),
        );
        components.add_security_scheme(
            "apiKeyAuth",
            SecurityScheme::ApiKey(ApiKey::Header(ApiKeyValue::new("X-API-Key"))),
        );
    }
}
```

Routes are wired up in `routes.rs`, linking HTTP verbs and paths to handler functions. Handlers invoke the underlying service layers for business logic.

**Sources:**  
[CubeAPI/src/openapi.rs:7-179](), [CubeAPI/src/routes.rs]()

---

## 7. CubeMaster Client Module

The CubeMaster client module (`cubemaster/mod.rs`) functions as a typed HTTP client that CubeAPI services use to communicate with CubeMaster. It manages:

- Request ID generation to correlate distributed tracing.
- Encoding of complex request parameters (e.g., sandbox creation, update, snapshot operations).
- Decoding and error mapping for CubeMaster responses.

The client currently supports all existing CubeMaster sandbox lifecycle APIs and placeholders for upcoming extensions including snapshot, timeout, refresh, and network updates.

Example async call for sandbox creation:

```rust
pub async fn create_sandbox(
    &self,
    req: &CreateSandboxRequest,
) -> Result<CreateSandboxResponse, CubeMasterError> {
    let url = format!("{}/cube/sandbox", self.base_url);
    let resp = self
        .inner
        .post(&url)
        .json(req)
        .send()
        .await
        .map_err(CubeMasterError::Http)?;
    parse_response(resp).await
}
```

**Sources:**  
[CubeAPI/src/cubemaster/mod.rs:40-142]()

---

## 8. Code Entity Mapping Diagrams

### CubeAPI System Components to Code Entities

```mermaid
graph TD
    REST_Gateway["REST Gateway (CubeAPI)"]
    Rust_Axum_App["CubeAPI (Rust / Axum)"]

    REST_Gateway --> Rust_Axum_App

    Rust_Axum_App --> routes_rs["routes.rs"]
    routes_rs --> auth_middleware["middleware/auth.rs: unified_auth"]
    routes_rs --> rate_limiting["middleware/rate_limit.rs"]
    routes_rs --> logging_middleware["middleware/logging.rs"]

    routes_rs --> handlers["handlers (sandboxes.rs, templates.rs, volumes.rs, snapshots.rs)"]

    handlers --> sandbox_srv["services/sandboxes.rs: SandboxService"]
    handlers --> template_srv["services/templates.rs: TemplateService"]

    sandbox_srv --> cubemaster_client["cubemaster/mod.rs: CubeMasterClient"]
    template_srv --> cubemaster_client

    cubemaster_client --> CubeMaster["CubeMaster (Go Orchestrator)"]
    Rust_Axum_App --> AppState["state.rs: AppState"]
    Rust_Axum_App --> Logger["logging.rs: ArcLogger"]
```

---

### Request Data Flow for Sandbox Creation

```mermaid
graph LR
    Client["E2B SDK / CLI Request"]
    JSON_NewSandbox["NewSandbox Model (models/mod.rs)"]
    SandboxService["SandboxService::create_sandbox (services/sandboxes.rs)"]
    CubeMasterClient["CubeMasterClient::create_sandbox (cubemaster/mod.rs)"]
    CubeMaster_API["CubeMaster API (/cube/sandbox POST)"]

    Client --> JSON_NewSandbox
    JSON_NewSandbox --> SandboxService
    SandboxService --> CubeMasterClient
    CubeMasterClient --> CubeMaster_API
```

These diagrams illustrate how CubeAPI's Rust code entities map to system components and how an external API call is transformed internally until dispatched as a CubeMaster backend request.

**Sources:**  
[CubeAPI/src/models/mod.rs:30-60,182-187](), [CubeAPI/src/services/sandboxes.rs:155-245](), [CubeAPI/src/cubemaster/mod.rs:40-142](), [CubeAPI/src/routes.rs]()

---

# Summary

CubeAPI is a robust and performant RESTful gateway that exposes a fully E2B-compatible sandbox API surface. It leverages extensible Rust/Axum middleware for authentication and logging, translates E2B API shapes into CubeMaster backend calls, supports sandbox lifecycle, template management, snapshots, and volume operations, and automatically generates OpenAPI specs for client and dashboard consumption.

Its modular design cleanly separates API routing, middleware, business logic, and backend communication, facilitating maintainability and scalability while integrating seamlessly with the CubeSandbox orchestrator ecosystem.

**Sources Summary:**  
- [CubeAPI/src/handlers/sandboxes.rs:1-245]()  
- [CubeAPI/src/services/sandboxes.rs:1-245]()  
- [CubeAPI/src/services/templates.rs:20-104]()  
- [CubeAPI/src/cubemaster/mod.rs:35-190]()  
- [CubeAPI/src/models/mod.rs:10-196]()  
- [CubeAPI/src/openapi.rs:1-179]()  
- [CubeAPI/src/handlers/snapshots.rs:1-149]()  
- [CubeAPI/src/routes.rs]()

---

# Page: CubeMaster — Orchestration Scheduler

# CubeMaster — Orchestration Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/gen-ca.sh](CubeEgress/gen-ca.sh)
- [CubeMaster/.gitignore](CubeMaster/.gitignore)
- [CubeMaster/cmd/cubemaster/app/main.go](CubeMaster/cmd/cubemaster/app/main.go)
- [CubeMaster/conf.yaml](CubeMaster/conf.yaml)
- [CubeMaster/go.mod](CubeMaster/go.mod)
- [CubeMaster/go.sum](CubeMaster/go.sum)
- [CubeMaster/integration/mock_init.go](CubeMaster/integration/mock_init.go)
- [CubeMaster/pkg/base/config/config.go](CubeMaster/pkg/base/config/config.go)
- [CubeMaster/pkg/base/config/config_test.go](CubeMaster/pkg/base/config/config_test.go)
- [CubeMaster/pkg/base/constants/constants.go](CubeMaster/pkg/base/constants/constants.go)
- [CubeMaster/pkg/base/db/db.go](CubeMaster/pkg/base/db/db.go)
- [CubeMaster/pkg/base/db/db_test.go](CubeMaster/pkg/base/db/db_test.go)
- [CubeMaster/pkg/base/db/postgres_testutil_test.go](CubeMaster/pkg/base/db/postgres_testutil_test.go)
- [CubeMaster/pkg/base/node/node.go](CubeMaster/pkg/base/node/node.go)
- [CubeMaster/pkg/base/node/node_test.go](CubeMaster/pkg/base/node/node_test.go)
- [CubeMaster/pkg/base/nodehealth/health.go](CubeMaster/pkg/base/nodehealth/health.go)
- [CubeMaster/pkg/cubelet/actions.go](CubeMaster/pkg/cubelet/actions.go)
- [CubeMaster/pkg/cubelet/actions_test.go](CubeMaster/pkg/cubelet/actions_test.go)
- [CubeMaster/pkg/instancecache/metadata.go](CubeMaster/pkg/instancecache/metadata.go)
- [CubeMaster/pkg/localcache/db_cache.go](CubeMaster/pkg/localcache/db_cache.go)
- [CubeMaster/pkg/localcache/export.go](CubeMaster/pkg/localcache/export.go)
- [CubeMaster/pkg/localcache/export_test.go](CubeMaster/pkg/localcache/export_test.go)
- [CubeMaster/pkg/localcache/node_cache.go](CubeMaster/pkg/localcache/node_cache.go)
- [CubeMaster/pkg/localcache/node_cache_test.go](CubeMaster/pkg/localcache/node_cache_test.go)
- [CubeMaster/pkg/localcache/redis_cache.go](CubeMaster/pkg/localcache/redis_cache.go)
- [CubeMaster/pkg/nodemeta/service.go](CubeMaster/pkg/nodemeta/service.go)
- [CubeMaster/pkg/scheduler/affinity/nodeaffinity.go](CubeMaster/pkg/scheduler/affinity/nodeaffinity.go)
- [CubeMaster/pkg/selector/backofffilter/backofffilter.go](CubeMaster/pkg/selector/backofffilter/backofffilter.go)
- [CubeMaster/pkg/selector/filter/cpufilter.go](CubeMaster/pkg/selector/filter/cpufilter.go)
- [CubeMaster/pkg/selector/filter/memfilter.go](CubeMaster/pkg/selector/filter/memfilter.go)
- [CubeMaster/pkg/selector/prefilter/prefilter.go](CubeMaster/pkg/selector/prefilter/prefilter.go)
- [CubeMaster/pkg/selector/prefilter/prefilter_test.go](CubeMaster/pkg/selector/prefilter/prefilter_test.go)
- [CubeMaster/pkg/selector/score/realtimescore.go](CubeMaster/pkg/selector/score/realtimescore.go)
- [CubeMaster/pkg/selector/score/utils.go](CubeMaster/pkg/selector/score/utils.go)
- [CubeMaster/pkg/server/routing_bench_test.go](CubeMaster/pkg/server/routing_bench_test.go)
- [CubeMaster/pkg/server/server.go](CubeMaster/pkg/server/server.go)
- [CubeMaster/pkg/server/server_test.go](CubeMaster/pkg/server/server_test.go)
- [CubeMaster/pkg/service/httpservice/common/gin_response.go](CubeMaster/pkg/service/httpservice/common/gin_response.go)
- [CubeMaster/pkg/service/httpservice/common/gin_response_test.go](CubeMaster/pkg/service/httpservice/common/gin_response_test.go)
- [CubeMaster/pkg/service/httpservice/common/res.go](CubeMaster/pkg/service/httpservice/common/res.go)
- [CubeMaster/pkg/service/httpservice/cube/affinityutil.go](CubeMaster/pkg/service/httpservice/cube/affinityutil.go)
- [CubeMaster/pkg/service/httpservice/cube/affinityutil_test.go](CubeMaster/pkg/service/httpservice/cube/affinityutil_test.go)
- [CubeMaster/pkg/service/httpservice/cube/ca_download.go](CubeMaster/pkg/service/httpservice/cube/ca_download.go)
- [CubeMaster/pkg/service/httpservice/cube/exec.go](CubeMaster/pkg/service/httpservice/cube/exec.go)
- [CubeMaster/pkg/service/httpservice/cube/sandboxutil_test.go](CubeMaster/pkg/service/httpservice/cube/sandboxutil_test.go)
- [CubeMaster/pkg/service/sandbox/sandbox_info.go](CubeMaster/pkg/service/sandbox/sandbox_info.go)
- [CubeMaster/pkg/service/sandbox/sandbox_list.go](CubeMaster/pkg/service/sandbox/sandbox_list.go)
- [CubeMaster/pkg/service/sandbox/sandbox_remove.go](CubeMaster/pkg/service/sandbox/sandbox_remove.go)
- [CubeMaster/pkg/service/sandbox/sandbox_remove_test.go](CubeMaster/pkg/service/sandbox/sandbox_remove_test.go)
- [CubeMaster/pkg/service/sandbox/sandbox_timeout.go](CubeMaster/pkg/service/sandbox/sandbox_timeout.go)
- [CubeMaster/pkg/service/sandbox/sandbox_timeout_test.go](CubeMaster/pkg/service/sandbox/sandbox_timeout_test.go)
- [CubeMaster/pkg/service/sandbox/sandbox_update.go](CubeMaster/pkg/service/sandbox/sandbox_update.go)
- [CubeMaster/pkg/service/sandbox/sandbox_update_timeout_test.go](CubeMaster/pkg/service/sandbox/sandbox_update_timeout_test.go)
- [CubeMaster/pkg/service/sandbox/types/types.go](CubeMaster/pkg/service/sandbox/types/types.go)
- [CubeMaster/pkg/templatecenter/artifact_gc.go](CubeMaster/pkg/templatecenter/artifact_gc.go)
- [CubeMaster/pkg/templatecenter/artifact_gc_mysql_test.go](CubeMaster/pkg/templatecenter/artifact_gc_mysql_test.go)
- [CubeMaster/pkg/templatecenter/artifact_gc_test.go](CubeMaster/pkg/templatecenter/artifact_gc_test.go)
- [CubeMaster/pkg/templatecenter/postgres_testutil_test.go](CubeMaster/pkg/templatecenter/postgres_testutil_test.go)
- [CubeMaster/pkg/templatecenter/store_postgres_test.go](CubeMaster/pkg/templatecenter/store_postgres_test.go)
- [CubeOps/internal/store/db.go](CubeOps/internal/store/db.go)
- [configs/single-node/cubemaster.yaml](configs/single-node/cubemaster.yaml)
- [deploy/one-click/scripts/systemd/cube-egress-prepare.sh](deploy/one-click/scripts/systemd/cube-egress-prepare.sh)
- [docs/guide/service-management.md](docs/guide/service-management.md)
- [docs/zh/guide/service-management.md](docs/zh/guide/service-management.md)
- [tests/e2e/sdk_compat/adapters/base.py](tests/e2e/sdk_compat/adapters/base.py)
- [tests/e2e/sdk_compat/adapters/cubesandbox_adapter.py](tests/e2e/sdk_compat/adapters/cubesandbox_adapter.py)
- [tests/e2e/sdk_compat/adapters/e2b_adapter.py](tests/e2e/sdk_compat/adapters/e2b_adapter.py)
- [tests/e2e/sdk_compat/adapters/tracing_adapter.py](tests/e2e/sdk_compat/adapters/tracing_adapter.py)

</details>



CubeMaster is the central control plane of the CubeSandbox cluster, implemented in Go. It orchestrates cluster-wide sandbox scheduling, node metadata management, instance/local cache upkeep, and template lifecycle control. CubeMaster exposes gRPC and HTTP APIs (based on protobuf definitions such as `cubebox.proto`, `images.proto`, and `errorcode.proto`) to the CubeAPI REST gateway and administrative clients like `cubemastercli`. It also manages database migrations through CubeDB and coordinates with related backend services like CubeOps.

---

## System Overview

CubeMaster serves as the "brain" for the compute cluster, making global scheduling decisions by evaluating node metadata and resource availability, managing sandbox lifecycle operations, and coordinating the Template Center that builds and distributes sandbox filesystem images. It communicates with Cubelet nodes (per-node agents) for lifecycle control and collects metrics and health data via the `nodemeta` package.

Its principal responsibilities include:

- **Cluster Scheduling:** Selecting optimal nodes to create sandboxes based on resource availability, hard/soft affinity, and filters [docs/guide/cubemaster-scheduler-config.md:39-48]().
- **Node Metadata Management:** Maintaining fresh in-memory snapshots of node labels, resource capacities, versions, health, image cache, and templates [CubeMaster/pkg/nodemeta/service.go:21-215]().
- **Instance & Local Cache:** Caching instance and node data to accelerate decision-making and reduce latency [CubeMaster/cmd/cubemaster/app/main.go:185-198]().
- **Sandbox Services:** Orchestrating sandbox creation, update (including pause/resume), deletion, commit, rollback, and timeout management [CubeMaster/pkg/service/sandbox/sandbox_update.go:24-109](), [CubeMaster/pkg/service/sandbox/sandbox_timeout.go:18-139]().
- **Template Center:** Managing sandbox templates including creation from OCI images, build jobs, distribution to nodes, caching, and replica management [CubeMaster/pkg/templatecenter/template_image.go:95-181]().
- **HTTP Server & Routes:** Providing HTTP API endpoints routed via the Gin web framework [CubeMaster/pkg/server/server.go:30-166]().
- **gRPC/Protobuf Definitions:** Implementing services declared in `.proto` files for CubeBox and image services.
- **Admin CLI:** The `cubemastercli` command-line tool for template and sandbox management [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:1-174]().
- **CubeDB Migrations:** Running and managing database schema migrations with tamper detection and cluster session locking [CubeMaster/cmd/cubemaster/app/main.go:144-150]().

---

## CubeMaster Component Interaction Diagram: Natural Language ⇔ Code Entities

```mermaid
graph TB
    subgraph "CubeMaster (Go)"
        CMGR["cubebox.CubeboxMgrServer"]
        TC["templatecenter.TemplateCenter"]
        NM["nodemeta.service"]
        LCache["localcache.Cache"]
        SService["service.sandbox"]
        CLI["cubemastercli CLI"]
        APIHTTP["httpservice.cube HTTP handlers"]
        DB["CubeDB Migration Engine"]
    end

    subgraph "CubeOps (Go)"
        OpsAPI["Admin/Ops API"]
        AgentHub["agenthub.service"]
    end

    subgraph "External"
        CubeAPI["CubeAPI (Rust/Axum)"]
        Cubelet["Cubelet (Go gRPC)"]
    end

    CubeAPI -- "HTTP REST API Calls" --> APIHTTP
    APIHTTP -- "calls CreateSandbox, DeleteSandbox, etc." --> CMGR
    CMGR -- "Node selection, affinity filtering" --> NM
    CMGR -- "Template operations" --> TC
    CMGR -- "Cache queries" --> LCache
    CMGR -- "Sandbox lifecycle ops" --> SService
    TC -- "Image/Artifact management" --> Cubelet
    NM -- "Heartbeat & status updates" --> Cubelet
    CLI -- "Admin commands (tpl create, redo)" --> APIHTTP
    DB -- "Schema Sync" --> OpsAPI
```

**Sources:** `[CubeMaster/pkg/nodemeta/service.go:21-160]()`, `[CubeMaster/pkg/templatecenter/template_image.go:95-181]()`, `[CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:1-174]()`, `[CubeMaster/cmd/cubemaster/app/main.go:129-217]()`, `[CubeOps/README.md:1-25]()`

---

## Detailed Module Descriptions

### 1. Cluster-level Scheduling and Node Metadata Management

CubeMaster uses the `nodemeta` package to maintain an up-to-date, clustered snapshot of node metadata. This includes node labels, health, resource capacities (CPU, memory), installed components and versions, and local template caches. The metadata is aggregated from Cubelet heartbeats and CubeOps node loader APIs. This metadata is essential for the scheduling decisions executed by the cluster scheduler.

The scheduling process evaluates node suitability for sandbox creation requests (`CreateCubeSandboxReq`) using a multi-stage pipeline of selectors and filters. These include CPU, memory, template locality, and realtime creation count filters, among others, configured through the scheduler filter list [docs/guide/cubemaster-scheduler-config.md:39-87]().

| Key Node Metadata Types | Description                                              | Reference                          |
|------------------------|----------------------------------------------------------|----------------------------------|
| `CandidateNode`        | Represents a node matching host fact constraints.        | [CubeMaster/pkg/nodemeta/service.go:156-160]() |
| `HostFacts`            | Hardware facts such as CPUID hash and kernel release.    | [CubeMaster/pkg/nodemeta/service.go:130-153]() |
| `ComponentVersion`     | Component versions recorded per node.                    | [CubeMaster/pkg/nodemeta/service.go:21-27]()   |

**Sources:** `[CubeMaster/pkg/nodemeta/service.go:1-215]()`, `[docs/guide/cubemaster-scheduler-config.md:39-87]()`

---

### 2. Template Center: Template Lifecycle and Image Job Orchestration

The Template Center manages sandbox filesystem templates, typically built from OCI images or snapshots. It handles multi-node replica distribution, job orchestration for pulling and building images, and artifact caching.

Key features:

- **Template Creation:** `SubmitTemplateFromImage()` validates and normalizes user requests, registers the image job metadata, and initiates pulling/building of the template [CubeMaster/pkg/templatecenter/template_image.go:95-117]().
- **Normalization & Validation:** Ensures OCI image references, resource limits, and network policies conform to constraints, such as automatic denial of open internet if certain denylists are configured [CubeMaster/pkg/templatecenter/template_image_test.go:34-207]().
- **Job Records:** Each `TemplateImageJob` tracks state (`PENDING`, `READY`, `FAILED`) and phase (`PULLING`, `BUILDING`, `DISTRIBUTING`) [CubeMaster/pkg/templatecenter/template_image.go:50-69]().
- **Redo and Retry:** Allows retrying failed build jobs, leveraging existing partial artifacts when possible via `SubmitRedoTemplateFromImage()` [CubeMaster/pkg/templatecenter/redo.go:223-237]().
- **Rootfs Artifact Streaming:** Uses direct streaming of container exports into ext4 images with loop mounts, avoiding intermediate directory overhead [CubeMaster/pkg/templatecenter/image/disk.go:45-127]().

**Template Image Build Job State Transitions:**

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> PULLING : Start OCI pull
    PULLING --> BUILDING : Image pulled
    BUILDING --> DISTRIBUTING : Artifact built
    DISTRIBUTING --> READY : Replicas distributed
    DISTRIBUTING --> FAILED : Error encountered
    READY --> [*]
    FAILED --> REDO : Admin triggers redo
    REDO --> PULLING
```

**Sources:** `[CubeMaster/pkg/templatecenter/template_image.go:50-181]()`, `[CubeMaster/pkg/templatecenter/store.go:40-74]()`, `[CubeMaster/pkg/templatecenter/redo.go:220-237]()`, `[CubeMaster/pkg/templatecenter/image/disk.go:20-170]()`

---

### 3. Node Instance and Local Cache

CubeMaster employs instance (`instancecache`) and local (`localcache`) caches to accelerate state reads, limit redundant database/Redis queries, and maintain an authoritative in-memory state for active sandboxes and nodes. These caches are synchronized with CubeOps node data or fallback to the internal database if CubeOps is not configured [CubeMaster/cmd/cubemaster/app/main.go:185-198]().

This caching layer is critical in reducing request latency during scheduling and lifecycle operations.

**Sources:** `[CubeMaster/cmd/cubemaster/app/main.go:185-198]()`, `[CubeMaster/pkg/localcache/node_cache.go:20-97]()` (not shown but implied)

---

### 4. Sandbox Service: Lifecycle and Timeout Management

The sandbox service module handles lifecycle operations for sandboxes through handlers such as create, update (pause/resume), delete, commit, rollback, and timeout adjustments.

- **Update Requests:** Support for pause/resume lifecycle states, guarded by sandbox-specific distributed locks to avoid concurrent conflicts [CubeMaster/pkg/service/sandbox/sandbox_update.go:40-110]().
- **Timeout Management:** Implements the `SetTimeout` and `Refresh` HTTP endpoints for idle timeout control with special support for `NeverTimeout` (-1 sentinel) [CubeMaster/pkg/service/sandbox/sandbox_timeout.go:18-139]().

The lifecycle locking and timeout metadata integration allow robust and consistent sandbox state transitions coordinated across cluster nodes.

**Sources:** `[CubeMaster/pkg/service/sandbox/sandbox_update.go:14-143]()`, `[CubeMaster/pkg/service/sandbox/sandbox_timeout.go:1-139]()`

---

### 5. HTTP Server and API Routes

CubeMaster uses the Gin web framework to expose HTTP APIs. It registers routes for:

- Cube service endpoints (`/cube/...`), implementing the sandbox and template management APIs.
- Internal template callback routes used by CubeTemplateCenter for build status reporting.
- Notification and internal APIs for system events [CubeMaster/pkg/server/server.go:34-166]().

Middlewares include request logging, authentication checks (optional), and panic recovery.

**Sources:** `[CubeMaster/pkg/server/server.go:34-166]()`

---

### 6. gRPC and Protobuf API Definitions

CubeMaster implements gRPC services according to protobuf contracts defined in:

- `cubebox.proto` — Sandbox lifecycle and management.
- `images.proto` — Image and template related operations.
- `errorcode.proto` — Standardized error codes.

These definitions formalize the interface between CubeMaster and clients like CubeAPI and Cubelet.

---

### 7. Administrative CLI: cubemastercli

The `cubemastercli` tool provides command-line access to CubeMaster administrative functions. Important commands include:

| Command                | Functionality                             | Reference                                        |
|------------------------|------------------------------------------|-------------------------------------------------|
| `tpl create-from-image`| Initiate template build from an OCI image| [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:160-174]()            |
| `tpl redo`             | Retry failed template builds             | [CubeMaster/pkg/templatecenter/redo.go:223-237]()           |
| `sandbox preview`      | Preview resolved sandbox JSON spec       | [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:110-120]()            |
| `tpl commit`           | Create template from a running sandbox   | [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:89-94]()              |

**Sources:** `[CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:1-174]()`,  `[CubeMaster/pkg/templatecenter/redo.go:220-237]()`

---

### 8. CubeDB Migrations and Integration

CubeMaster integrates with CubeDB, an internal Go-based migration engine built on top of `goose`. Migration features include:

- **Cluster-wide Migration Locking:** Uses database advisory locks (e.g., MySQL `GET_LOCK`) to serialize migrations safely in a multi-instance environment [CubeMaster/cmd/cubemaster/app/main.go:144-150]().
- **Tamper Detection:** Fingerprint verification of migration files prevents accidental changes after migrations were applied.
- **Soft Delete Purging:** Scheduled background purger for hard-deleting tombstoned (soft-deleted) database records [CubeMaster/cmd/cubemaster/app/main.go:158-182]().

**Sources:** `[CubeMaster/cmd/cubemaster/app/main.go:144-182]()`, `[CubeDB/migrate/migrate.go:5-143]()` (not shown but referenced)

---

## Configuration Overview (conf.yaml)

CubeMaster is configured via a YAML file (`cubemaster.yaml` or `conf.yaml`) specifying critical operational parameters.

Key configuration sections:

| Section              | Description                                                 | Reference                         |
|----------------------|-------------------------------------------------------------|----------------------------------|
| `common`             | HTTP server port/bind, CubeOps API address, sync intervals  | [CubeMaster/pkg/base/config/config.go:62-83]() |
| `cubelet_conf`       | gRPC settings to communicate with Cubelets, timeouts       | [CubeMaster/pkg/base/config/config.go:36-36]() |
| `instance_db_config` | MySQL/Postgres DB connection settings for instance metadata | [CubeMaster/pkg/base/config/config.go:130-143]() |
| `redis`              | Redis connection and key expiry settings                    | [CubeMaster/pkg/base/config/config.go:80-113]() |
| `scheduler`          | Scheduler filters and priorities configuration              | [docs/guide/cubemaster-scheduler-config.md:50-87]() |
| `volume_plugins`     | External storage plugins (binary or gRPC)                   | [CubeMaster/pkg/base/config/config.go:51-59]() |

The `cubemaster.yaml` shipped with one-click deployment contains reasonable default values and enables integration with CubeOps and CubeTemplateCenter.

**Sources:** `[CubeMaster/pkg/base/config/config.go:30-150]()`, `[configs/single-node/cubemaster.yaml:1-124]()`, `[CubeMaster/conf.yaml:1-98]()`

---

## Summary Diagram: CubeMaster Modules and Their Code Entities

```mermaid
graph LR
    subgraph "CubeMaster (cubemaster)"
        APP["app (main.go)"]
        TM["templatecenter (template_image.go)"]
        NM["nodemeta (service.go)"]
        SCHED["scheduler (scheduler.go)"]
        SANDBOX["sandbox service (sandbox_update.go, sandbox_timeout.go)"]
        APIHTTP["httpservice.cube (server.go)"]
        CLI["cubemastercli CLI"]
    end

    subgraph "Infrastructure"
        CDB["CubeDB migrations (migrate.go)"]
        CLOG["CubeLog (logging)"]
        LCache["localcache / instancecache"]
    end

    APP -- "Initialize components & migrations" --> CDB
    APP -- "Start HTTP Server & APIs" --> APIHTTP
    APIHTTP -- "Invoke templates & sandbox services" --> TM & SANDBOX
    APIHTTP -- "Schedule & Node queries" --> NM & SCHED
    SANDBOX -- "Cache state" --> LCache
    TM -- "Logs events" --> CLOG
    CLI -- "Admin commands" --> APIHTTP
```

**Sources:** `[CubeMaster/cmd/cubemaster/app/main.go:120-220]()`, `[CubeMaster/pkg/nodemeta/service.go:21-215]()`, `[CubeMaster/pkg/templatecenter/template_image.go:90-181]()`, `[CubeMaster/pkg/service/sandbox/sandbox_update.go:24-109]()`, `[CubeMaster/pkg/service/sandbox/sandbox_timeout.go:18-139]()`, `[CubeMaster/pkg/server/server.go:34-166]()`

---

## Related Child Pages

For more details on important CubeMaster subsystems, see:

- [Template Center & Image Build Pipeline](#2.2.1) — Discusses the templatecenter package, standalone CubeTemplateCenter service, image job lifecycle, artifact caching, and template commit workflows.
- [CubeOps — Admin & Ops Backend](#2.2.2) — Covers the CubeOps service managing nodes, auth, warehouse/store layers, configuration, and dashboard support.

---

## References

- Node Metadata Service: `[CubeMaster/pkg/nodemeta/service.go:1-215]()`
- Template Job Orchestration: `[CubeMaster/pkg/templatecenter/template_image.go:1-181]()`
- Sandbox Lifecycle and Timeout: `[CubeMaster/pkg/service/sandbox/sandbox_update.go:1-143]()`, `[CubeMaster/pkg/service/sandbox/sandbox_timeout.go:1-139]()`
- HTTP Server and Routing: `[CubeMaster/pkg/server/server.go:1-166]()`
- CubeMaster Main Entry & Initialization: `[CubeMaster/cmd/cubemaster/app/main.go:1-217]()`
- CLI Template Commands: `[CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:1-174]()`
- Configuration Details: `[CubeMaster/pkg/base/config/config.go:1-150]()`, `[configs/single-node/cubemaster.yaml:1-124]()`
- CubeDB Migrations and Tombstone Purging: `[CubeMaster/cmd/cubemaster/app/main.go:144-182]()`
- Scheduler configuration guide: `[docs/guide/cubemaster-scheduler-config.md:1-87]()`

---

# Page: Template Center & Image Build Pipeline

# Template Center & Image Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/cmd/cubemastercli/commands/cubebox/template_watch.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template_watch.go)
- [CubeMaster/pkg/base/db/models/snapshot_runtime_ref.go](CubeMaster/pkg/base/db/models/snapshot_runtime_ref.go)
- [CubeMaster/pkg/base/db/models/template_image.go](CubeMaster/pkg/base/db/models/template_image.go)
- [CubeMaster/pkg/localcache/template_locality.go](CubeMaster/pkg/localcache/template_locality.go)
- [CubeMaster/pkg/service/httpservice/cube/cube.go](CubeMaster/pkg/service/httpservice/cube/cube.go)
- [CubeMaster/pkg/service/httpservice/cube/routes.go](CubeMaster/pkg/service/httpservice/cube/routes.go)
- [CubeMaster/pkg/service/httpservice/cube/routes_test.go](CubeMaster/pkg/service/httpservice/cube/routes_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot.go](CubeMaster/pkg/service/httpservice/cube/snapshot.go)
- [CubeMaster/pkg/service/httpservice/cube/template.go](CubeMaster/pkg/service/httpservice/cube/template.go)
- [CubeMaster/pkg/service/httpservice/cube/template_commit.go](CubeMaster/pkg/service/httpservice/cube/template_commit.go)
- [CubeMaster/pkg/service/httpservice/cube/template_commit_test.go](CubeMaster/pkg/service/httpservice/cube/template_commit_test.go)
- [CubeMaster/pkg/service/httpservice/cube/template_from_image.go](CubeMaster/pkg/service/httpservice/cube/template_from_image.go)
- [CubeMaster/pkg/service/httpservice/cube/template_from_image_baseurl_test.go](CubeMaster/pkg/service/httpservice/cube/template_from_image_baseurl_test.go)
- [CubeMaster/pkg/service/httpservice/cube/template_test.go](CubeMaster/pkg/service/httpservice/cube/template_test.go)
- [CubeMaster/pkg/templatecenter/artifact_build.go](CubeMaster/pkg/templatecenter/artifact_build.go)
- [CubeMaster/pkg/templatecenter/artifact_cleanup.go](CubeMaster/pkg/templatecenter/artifact_cleanup.go)
- [CubeMaster/pkg/templatecenter/cache.go](CubeMaster/pkg/templatecenter/cache.go)
- [CubeMaster/pkg/templatecenter/cache_query_test.go](CubeMaster/pkg/templatecenter/cache_query_test.go)
- [CubeMaster/pkg/templatecenter/distribution.go](CubeMaster/pkg/templatecenter/distribution.go)
- [CubeMaster/pkg/templatecenter/fingerprint.go](CubeMaster/pkg/templatecenter/fingerprint.go)
- [CubeMaster/pkg/templatecenter/image_job_runner.go](CubeMaster/pkg/templatecenter/image_job_runner.go)
- [CubeMaster/pkg/templatecenter/job_constants.go](CubeMaster/pkg/templatecenter/job_constants.go)
- [CubeMaster/pkg/templatecenter/job_repo.go](CubeMaster/pkg/templatecenter/job_repo.go)
- [CubeMaster/pkg/templatecenter/redo.go](CubeMaster/pkg/templatecenter/redo.go)
- [CubeMaster/pkg/templatecenter/request_validation.go](CubeMaster/pkg/templatecenter/request_validation.go)
- [CubeMaster/pkg/templatecenter/snapshot_runtime_ref.go](CubeMaster/pkg/templatecenter/snapshot_runtime_ref.go)
- [CubeMaster/pkg/templatecenter/snapshot_runtime_ref_test.go](CubeMaster/pkg/templatecenter/snapshot_runtime_ref_test.go)
- [CubeMaster/pkg/templatecenter/store.go](CubeMaster/pkg/templatecenter/store.go)
- [CubeMaster/pkg/templatecenter/store_alias_docker_test.go](CubeMaster/pkg/templatecenter/store_alias_docker_test.go)
- [CubeMaster/pkg/templatecenter/store_test.go](CubeMaster/pkg/templatecenter/store_test.go)
- [CubeMaster/pkg/templatecenter/template_commit.go](CubeMaster/pkg/templatecenter/template_commit.go)
- [CubeMaster/pkg/templatecenter/template_commit_test.go](CubeMaster/pkg/templatecenter/template_commit_test.go)
- [CubeMaster/pkg/templatecenter/template_image.go](CubeMaster/pkg/templatecenter/template_image.go)
- [CubeMaster/pkg/templatecenter/template_image_test.go](CubeMaster/pkg/templatecenter/template_image_test.go)
- [CubeMaster/pkg/templatecenter/template_request.go](CubeMaster/pkg/templatecenter/template_request.go)
- [Cubelet/services/cubebox/check.go](Cubelet/services/cubebox/check.go)
- [Cubelet/services/cubebox/check_test.go](Cubelet/services/cubebox/check_test.go)
- [docs/guide/troubleshooting/templates.md](docs/guide/troubleshooting/templates.md)
- [docs/zh/guide/troubleshooting/templates.md](docs/zh/guide/troubleshooting/templates.md)

</details>



This section provides an in-depth technical overview of the **Template Center** implementation in CubeMaster and the standalone CubeTemplateCenter service. It covers the comprehensive template lifecycle management from template definitions, aliases, image build jobs, redo logic, artifact building, distribution and garbage collection (GC), replica management, caching, and the snapshot-based template commit from running sandboxes.

---

## Purpose and Scope

The Template Center is a core CubeMaster subsystem dedicated to managing sandbox templates and their lifecycle. Templates in CubeSandbox represent reusable sandbox root filesystem images that can be rapidly instantiated for sandbox creation, enabling sub-100ms boot times. 

The Template Center package (`pkg/templatecenter`) in CubeMaster together with the standalone CubeTemplateCenter service handle:

- Definitions of templates and their versions
- Alias management for human-friendly naming and reference
- Creation and tracking of long-running asynchronous image build jobs
- Redo logic for retrying failed template builds
- Root filesystem artifact building, distribution to nodes, and GC of unused artifacts
- Management of per-node replicas, tracking their status and compatibility
- Caching of template requests and information for efficient access
- Template commit functionality to persist state snapshots from running sandboxes into new templates

This page documents the internal data flow, key functions, core domain types, and subsystem modules involved in orchestrating these complex interactions.

---

## Architecture Overview

The Template Center serves as an orchestration and control-plane layer operating atop the node-level Cubelet agents that execute sandbox sandboxes. It manages persistent state in a SQL database (via GORM models) and dispatches work via jobs that build and distribute read-only template rootfs images. It maintains replica records per node to track template readiness and issues retries or garbage collection as needed.

The CubeTemplateCenter service is a dedicated, independent service responsible for executing the actual image build pipeline asynchronously and reporting status via callbacks. CubeMaster mainly orchestrates and records build jobs on the master side.

### Core Concepts and Data Flow

```mermaid
flowchart TD
  A["CreateTemplateFromImageReq"] --> B["normalizeTemplateImageRequest"]
  B --> C["SubmitTemplateFromImageWithoutBuild"]
  C --> D["Persist template image job record (PENDING)"]
  D --> E["Dispatch build job to CubeTemplateCenter service (remote)"]
  E --> F["CubeTemplateCenter: Pull OCI image, build ext4 artifact"]
  F --> G["RootfsArtifact ready"]
  G --> H["finishTemplateImageJobAfterArtifact"]
  H --> I["Distribute artifact to Cubelet nodes"]
  I --> J["Create per-node template replicas"]
  J --> K["Update template definition with replicas"]
  K --> L["Alias claim & status aggregation"]
  L --> M["Job records updated to READY"]
```

- User submits a request to create a template from an OCI image.
- Request is normalized to defaults, validated, and assigned a generated template ID.
- A template image job record is persisted with PENDING and phase "pulling".
- The job is forwarded to CubeTemplateCenter for actual image pulling and building.
- When the artifact (ext4 rootfs) is built successfully, the job runner distributes it to nodes.
- Template replica records are created on each node.
- Template definitions are updated with the new replica information.
- The alias for the template is claimed if applicable and overall template status aggregated.
- The job record is updated as READY, completing the build lifecycle.

---

## Template Requests: Normalization and Validation

Template requests for building from images are represented by data types such as `CreateTemplateFromImageReq` and variants. The normalization function `normalizeTemplateImageRequest` enforces:

- Setting default instance type (`cubebox`) and network type (`tap`)
- Trimming and validating the input image reference format
- Rejecting unsupported backend storage settings
- Generating a new template ID prefixed with `tpl-` if omitted
- Deduplicating and sorting exposed ports
- Normalizing or dropping ivshmem flags

This prevents invalid or incomplete requests early and ensures consistent internal representation.

---

## Template Image Build Jobs

Templates are built via asynchronous image jobs tracked by `TemplateImageJob` records in the database, with important fields:

- `JobID`: unique ID for the build job
- `TemplateID`: ID of the template being built
- `RequestID`: client request trace ID
- `AttemptNo`: sequence of build attempts to allow retries
- `Status` and `Phase`: track job lifecycle (e.g., PENDING, PULLING, BUILDING_EXT4, DISTRIBUTING)
- `ArtifactID`: ID of the rootfs artifact when built
- `RequestJSON`: snapshot of the normalized request for reproducibility

Functions:

- `SubmitTemplateFromImage` persists the initial job in PENDING state but does **not** start a local build.
- The job is forwarded externally to CubeTemplateCenter to perform image pulling and building.
- After build completion, `finishTemplateImageJobAfterArtifact` handles distribution and marking replicas.

**Retry & Redo Logic**

Template image jobs support redo semantics allowing either selective retry of failed nodes or full rebuilds:

- `RedoTemplateFromImageReq` allows specifying:
  - `FailedOnly`: redo only replicas that failed to build/distribute
  - `DistributionScope`: target specific nodes by ID or IP

- The system determines a resume phase on redo (e.g. `BUILDING_EXT4`, `DISTRIBUTING`, `SNAPSHOTTING`) based on last known job phase and replica states and avoids rebuilding fully ready artifacts unless necessary.

---

## Template Definition and Replicas

A `TemplateInfo` persists the canonical specification of a template:

- Metadata like `TemplateID`, `InstanceType`, version, display name
- Status (`READY`, `FAILED`, etc.)
- List of `ReplicaStatus` entries representing the distributed copies of the template on nodes
- Extra metadata such as stored image info, origin sandbox, and build job ID

Each `ReplicaStatus` tracks a node-local copy of the template artifact with:

- Node ID and IP
- Instance type and spec string
- Current build status and phase (e.g. distributing, ready, failed)
- Artifact ID on that node
- Versioning and compatibility status for runtime dependencies

The Template Center ensures replicas are created, monitored, cleaned up, and retried if stale or missing.

---

## Artifact Build, Distribution, and Garbage Collection

The rootfs artifact produced by the build is stored typically as an ext4 image file with metadata. Key parts:

- CubeTemplateCenter constructs the artifact remotely and reports it as ready.
- Master `finishTemplateImageJobAfterArtifact` distributes the artifact to nodes within the distribution scope.
- Per-node Cubelet agents receive and locally cache these rootfs artifacts for fast sandbox boots.
- The system tracks distribution success and failure counts, failing the job if no nodes end up ready.
- When templates become obsolete or deleted, the Template Center triggers garbage collection to remove unused artifacts and associated replicas.

---

## Template Aliases Management

Templates can be assigned human-readable aliases for easy user reference. The alias system enforces:

- Aliases only allowed for canonical templates (not snapshots)
- Alias uniqueness ensured by DB unique index
- Alias set, transferred, or cleared via `SetTemplateAlias` API
- Errors handled cleanly, with clear user feedback for conflicts or invalid alias usage

The alias is stored in the template definition and used by the client REST API for lookups.

---

## Template Commit from Running Sandbox

Beyond static image builds, CubeMaster supports committing a running sandbox’s current state as a new template snapshot to preserve changes:

- The HTTP handler `/cube/sandbox/commit` handles requests to commit a sandbox snapshot.
- It normalizes the request and generates a new template ID.
- Based on sandbox ID, the system resolves host node and IP via cache or direct queries.
- Submits a template commit job by calling `SubmitTemplateCommit`.
- Commits include optional overrides to control instance/network type or annotations.
- The commit job proceeds similarly to a standard template from image build job.

This enables workflows where users iteratively develop inside sandboxes and persist baseline images as templates.

---

## Key Functions and Classes

| Function / Type                            | Role / Responsibility                                           | Location (lines)                     |
|------------------------------------------|-----------------------------------------------------------------|------------------------------------|
| `normalizeTemplateImageRequest`          | Sanitizes and normalizes incoming template create requests       | `template_image_test.go:33-160`     |
| `SubmitTemplateFromImage`                 | Persists job in DB and initiates remote build                   | `template_image.go:95-161`           |
| `finishTemplateImageJobAfterArtifact`    | Handles distribution of built artifact, replica creation, status aggregation | `image_job_runner.go:60-157`          |
| `normalizeRedoTemplateImageRequest`      | Validates and clones redo requests                              | `redo.go:22-37`                     |
| `determineRedoResumePhase`                | Computes resume phase for redo jobs                             | `redo.go:109-132`                   |
| `TemplateInfo`                           | Core template metadata, including replicas                      | `store.go:131-157`                   |
| `ReplicaStatus`                          | Per-node replica state and diagnostic information               | `store.go:104-129`                   |
| `SetTemplateAlias`                       | API to set/clear aliases on templates                           | `template.go:108-151`                |
| HTTP handler `/cube/sandbox/commit`       | Handles committing sandbox snapshots as templates               | `template_commit.go:57-166`          |

---

## Data Model Summary (Simplified)

| Entity               | Key Fields                                | Description                             |
|----------------------|-------------------------------------------|---------------------------------------|
| `TemplateImageJob`    | JobID, TemplateID, RequestID, Status, Phase, AttemptNo, ArtifactID, RequestJSON | Represents a build job lifecycle       |
| `TemplateInfo`        | TemplateID, Status, Version, Replicas, JobID, CreatedAt, Alias | Metadata for a template                |
| `ReplicaStatus`       | NodeID, Status, Phase, ArtifactID, ErrorMessage, CompatStatus | Tracks template replica on a node     |

---

## Process Flow Diagram: Template Image Build and Distribution

```mermaid
flowchart LR
  subgraph Client Side
    Req[("CreateTemplateFromImageReq")]
  end

  subgraph Master Side (CubeMaster)
    NReq["normalizeTemplateImageRequest"]
    Submit["SubmitTemplateFromImageWithoutBuild"]
    PersistJob["Persist TemplateImageJob (PENDING)"]
    UpdateJob["Update Job Status"]
    Distribute["finishTemplateImageJobAfterArtifact"]
    CreateReplicas["CreateTemplateReplicasOnNodes"]
    Finalize["Finalize Template (claim alias, update status)"]
  end

  subgraph Build Service (CubeTemplateCenter)
    Build["Pull OCI Image & Build ext4 Artifact"]
  end

  subgraph Cubelet Nodes
    ReceiveArtifact["Receive Rootfs Artifact"]
    CacheArtifact["Cache Artifact Locally"]
    ReportStatus["Report Replica Status"]
  end

  Req --> NReq --> Submit --> PersistJob --> Build 

  Build -->|Artifact Ready| Distribute
  Distribute --> CreateReplicas --> Finalize
  CreateReplicas --> ReceiveArtifact --> CacheArtifact --> ReportStatus --> UpdateJob --> Finalize
```

---

## Component Interaction: Template Commit from Sandbox Flow

```mermaid
flowchart TD
  Client["User submits commit request"]
  HTTPHandler["/cube/sandbox/commit handler"]
  ResolveHost["Resolve sandbox host node & IP"]
  SubmitCommit["templatecenter.SubmitTemplateCommit"]

  CommitJob["Template Commit Build Job"]
  BuildService["CubeTemplateCenter (build service)"]
  DistributeArtifacts["Distribute commit artifacts"]
  UpdateReplicas["Update Replica Records"]

  Client --> HTTPHandler --> ResolveHost --> SubmitCommit --> CommitJob --> BuildService --> DistributeArtifacts --> UpdateReplicas
```

---

## Caching and Performance

The Template Center utilizes caching layers (e.g., `localcache`) to track sandbox host mappings, node health, and template requests:

- Cached sandbox and node metadata reduce DB queries for lookup
- Cached image job pull progress tracks build status for clients
- Normalization caches enable stable lookup of stored template requests

These caches enable responsive API handling and smooth coordination between components.

---

## Error Handling and Edge Cases

- Errors like duplicate templates, invalid aliases, missing templates, or attempts in progress map to explicit error constants and codes (`ErrDuplicateTemplate`, `ErrTemplateAttemptInProgress`, etc.).
- Build job retry/redos respect existing attempts and phases, avoiding rebuild loops.
- Distribution failure differentiates zero expected target nodes vs all nodes failing.
- Template commit API sanitizes internal errors and auto-generates IDs to ensure consistent state.

---

## Related Troubleshooting Notes

- Custom template builds may timeout due to HTTP probe misconfigurations or nested virtualization pitfalls.
- Template image build failures often relate to insufficient disk space during OCI image unpacking.
- Network CIDR conflicts between host LAN and sandbox IP range can cause template creation timeout errors.

---

# References and Sources

- Template Image Request Normalization and Tests: `CubeMaster/pkg/templatecenter/template_image_test.go:33-202`  
- Template Image Job Submission and Normalization: `CubeMaster/pkg/templatecenter/template_image.go:95-161`  
- Redo Logic and Target Resolution: `CubeMaster/pkg/templatecenter/redo.go:22-216`  
- Template Info and Replica Data Structures: `CubeMaster/pkg/templatecenter/store.go:94-157`  
- Image Job Runner - Distribution and Replicas Creation: `CubeMaster/pkg/templatecenter/image_job_runner.go:45-157`  
- HTTP Handlers for Template Commit and Template API: `CubeMaster/pkg/service/httpservice/cube/template_commit.go:57-166`, `CubeMaster/pkg/service/httpservice/cube/template.go:23-152`  
- Template and Commit Tests for validation and expected behavior:  
  - `CubeMaster/pkg/templatecenter/template_image_test.go`  
  - `CubeMaster/pkg/service/httpservice/cube/template_commit_test.go`  
- Templates Troubleshooting Guide (English and Chinese):  
  - `docs/guide/troubleshooting/templates.md`  
  - `docs/zh/guide/troubleshooting/templates.md`  

---

This completes the technical documentation for the Template Center and Image Build Pipeline in CubeSandbox.

---

# Page: CubeOps — Admin & Ops Backend

# 2.2.2 CubeOps — Admin & Ops Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/docker/Dockerfile.cubemastercli](CubeMaster/docker/Dockerfile.cubemastercli)
- [CubeOps/Dockerfile](CubeOps/Dockerfile)
- [CubeOps/Dockerfile.dockerignore](CubeOps/Dockerfile.dockerignore)
- [CubeOps/Makefile](CubeOps/Makefile)
- [CubeOps/README.md](CubeOps/README.md)
- [CubeOps/cmd/cubeops/main.go](CubeOps/cmd/cubeops/main.go)
- [CubeOps/cmd/cubeopscli/app/app_test.go](CubeOps/cmd/cubeopscli/app/app_test.go)
- [CubeOps/cmd/cubeopscli/app/main.go](CubeOps/cmd/cubeopscli/app/main.go)
- [CubeOps/cmd/cubeopscli/commands/version/version.go](CubeOps/cmd/cubeopscli/commands/version/version.go)
- [CubeOps/cmd/cubeopscli/commands/version/version_test.go](CubeOps/cmd/cubeopscli/commands/version/version_test.go)
- [CubeOps/config.example.yaml](CubeOps/config.example.yaml)
- [CubeOps/go.mod](CubeOps/go.mod)
- [CubeOps/go.sum](CubeOps/go.sum)
- [CubeOps/internal/config/config.go](CubeOps/internal/config/config.go)
- [CubeOps/internal/config/config_test.go](CubeOps/internal/config/config_test.go)
- [CubeOps/internal/handler/config.go](CubeOps/internal/handler/config.go)
- [CubeOps/internal/handler/store.go](CubeOps/internal/handler/store.go)
- [CubeOps/internal/handler/store_ratelimit.go](CubeOps/internal/handler/store_ratelimit.go)
- [CubeOps/internal/handler/store_test.go](CubeOps/internal/handler/store_test.go)
- [CubeOps/internal/logging/logging.go](CubeOps/internal/logging/logging.go)
- [CubeOps/internal/nodemanagement/nodemetric/redis_metric.go](CubeOps/internal/nodemanagement/nodemetric/redis_metric.go)
- [CubeOps/internal/nodemanagement/nodemetric/redis_metric_test.go](CubeOps/internal/nodemanagement/nodemetric/redis_metric_test.go)
- [CubeOps/internal/server/server.go](CubeOps/internal/server/server.go)
- [CubeOps/internal/version/version.go](CubeOps/internal/version/version.go)
- [docs/guide/cli-tools.md](docs/guide/cli-tools.md)
- [docs/zh/guide/cli-tools.md](docs/zh/guide/cli-tools.md)
- [web/src/locales/en/network.json](web/src/locales/en/network.json)
- [web/src/locales/en/observability.json](web/src/locales/en/observability.json)
- [web/src/locales/en/settings.json](web/src/locales/en/settings.json)
- [web/src/locales/zh/network.json](web/src/locales/zh/network.json)
- [web/src/locales/zh/observability.json](web/src/locales/zh/observability.json)
- [web/src/locales/zh/settings.json](web/src/locales/zh/settings.json)
- [web/src/pages/Network.tsx](web/src/pages/Network.tsx)
- [web/src/pages/Observability.tsx](web/src/pages/Observability.tsx)
- [web/src/pages/Settings.tsx](web/src/pages/Settings.tsx)

</details>



## Purpose and Scope

CubeOps is the stateful administrative and operational backend service for the CubeSandbox platform, implemented in Go. It manages node metadata, node metrics, authentication, the warehouse and store components, and configuration. CubeOps orchestrates admin API operations, powers the Web Dashboard UI, and handles node registration and heartbeat operations. It acts as a proxy to CubeMaster for sandbox, template, and snapshot lifecycle operations via the SDK API, presenting a unified admin surface to operators.

This page describes CubeOps implementation, core data flows, key components, and its interaction with other CubeSandbox subsystems. It also covers the cubeopscli admin CLI, and explains how CubeOps supports Web Dashboard functionality such as cluster monitoring and node management.

---

## 1. Architecture Overview

CubeOps complements CubeAPI by focusing on cluster and node-level management:

- **CubeAPI (Rust/Axum)**: Exposes a stateless, public-facing, E2B-compatible SDK API lacking direct DB integration.
- **CubeOps (Go)**: Provides a stateful admin/ops API, persistent in MySQL and Redis, with authentication and authorization, plus a proxy SDK API forwarding sandbox-related calls to CubeMaster.

CubeOps listens by default on TCP port `3010`. For All-in-One deployments (one host hosting all components), it binds on `0.0.0.0:3010` to allow the WebUI nginx container to reach it via `host.docker.internal`.

### API Groups

CubeOps exposes three API groups on HTTP REST:

| API Group       | Path Prefix                    | Caller                         | Description                                                       |
|-----------------|--------------------------------|--------------------------------|-------------------------------------------------------------------|
| Admin/Ops API   | `/api/v1/auth/`, `/api/v1/cluster/`, `/api/v1/store/`, `/api/v1/config/`, `/api/v1/warehouse/`, `/api/v1/agenthub/` | Web Dashboard                    | Node management, cluster monitoring, credentials, store metadata, warehouse operations (import/export), AgentHub lifecycle management.   |
| SDK API         | `/api/v1/sdk/*`                | Web Dashboard via SDK            | Proxy to CubeMaster REST API for sandbox/template/snapshot CRUD operations, removing the old CubeAPI reverse proxy.  |
| Node Warehouse API | `/internal/warehouse/*`       | Compute nodes (Cubelet)          | Internal, unauthenticated endpoints for nodes to download pinned component versions; isolated similarly to CubeMaster internal meta API. |

### Persistence and Scalability

CubeOps node state and metrics are stored in a shared MySQL and Redis backend. This design allows horizontal scaling beyond a single replica for availability and load balancing.

The shared database schema is managed by the `CubeDB` Go module, which supports content fingerprint tamper detection and cluster-wide locking for safe migrations.

---

## 2. Configuration

CubeOps configuration is hierarchical with precedence as:

1. Environment variables prefixed with `CUBE_OPS_*` plus `DATABASE_URL`, `JWT_SECRET`, etc.
2. A YAML file (`/etc/cube/ops.yaml` by default, customizable via `CUBE_OPS_CONFIG`).
3. Built-in defaults.

The YAML configuration groups related settings by component section, e.g., `s3:`, `warehouse:`, supporting the same keys available via environment variables.

**Important config highlights:**

| Config Key / Env Var       | Default                  | Description                                                |
|----------------------------|--------------------------|------------------------------------------------------------|
| `bind` / `CUBE_OPS_BIND`   | `127.0.0.1:3010`          | HTTP listen address. For All-in-One set to `0.0.0.0:3010`. |
| `log_level`                | `info`                   | Logging verbosity level (debug/info/warn/error).            |
| `jwt_secret`               | Auto-generated if empty  | JWT token signing secret.                                   |
| `database_url`             | (Built from individual MySQL fields or legacy env vars) | MySQL connection string.                                     |
| `cubemaster_addr`          | `http://127.0.0.1:8089` | CubeMaster base URL used by CubeOps proxy and node checks. |
| `sandbox_domain`           | `cube.app`               | Used for SDK handler to construct sandbox URLs.            |
| `s3.endpoint`              | empty                    | If empty, disables warehouse-related routes (returns 501). |
| `warehouse.work_dir`       | `/var/tmp/cubeops-warehouse` | Local scratch space for component warehouse unpacking.    |
| `warehouse.upload_timeout` | `30m`                    | HTTP write timeout for uploads and related S3 put abort.   |
| `warehouse.fetch_timeout`  | `30m`                    | Download timeout for one-click imports from GitHub/CNB.    |

CubeOps supports configuring Redis either through a complete `REDIS_URL` or via Sentinel or split host/port/DB configs.

---

## 3. Core Components and Data Flow

### 3.1 Server Initialization (`CubeOps/internal/server/server.go`)

The main `Server` struct initializes:

- Config (`config.Config`)
- Persistent storage layer (`store.Store`) backed by MySQL
- JWT authentication manager (`auth.JWTManager`)
- CubeMaster client (`cubemaster.Client`), to forward SDK CRUD operations
- Warehouse importer and blob store for component management
- Node management service (`nodemanagement.Service`), which tracks nodes and their sandbox inventories.

The HTTP router is built with the Gin framework:

- Middlewares:
  - `requestLogger` for structured request logging with request IDs.
  - `cubeopsRecovery` for panic recovery with graceful error responses.
- Routes are grouped into:
  - Public routes (e.g., login, no auth).
  - Authenticated routes with JWT middleware.
  - Internal routes with no authentication but restricted by network/security.

### 3.2 Node Management and Metrics

CubeOps implements a **node management service** that exposes node metadata and health data, including:

- Registration and heartbeat APIs for nodes (via `/internal/v1/node-agent`).
- Node isolation/unisolation support for maintenance workflows.
- Node deletion with sandbox inventory verification to prevent unsafe removals.
- Node metrics ingestion and redistribution (via Redis-backed nodemetric).

This enables the Web Dashboard to display live cluster status and resource quotas per node.

### 3.3 Authentication

CubeOps provides JWT-based authentication:

- Manages login, session, logout, and password change endpoints.
- Signs access and refresh tokens with configurable TTLs.
- Supports auto-generation or explicit setting of the JWT secret.
- Integrates authentication middleware on all relevant API endpoints.

### 3.4 Warehouse and Store

CubeOps hosts a **component warehouse** where operator-imported components and third-party GitHub and CNB imports are stored:

- It provides HTTP APIs to upload, download, and fetch component metadata.
- Blob storage is abstracted, typically backed by S3-compatible object storage (MinIO, Tencent Cloud COS, etc.).
- Implements presigned URLs for secure downloads to compute nodes.
- Batch background imports are handled asynchronously by the warehouse importer.
- Warehouse APIs `/api/v1/warehouse/` and `/internal/warehouse/` serve warehouse clients including nodes (Cubelet) for preinstall claims and inventory reports.
- The store handler exposes APIs for component image metadata caching and refreshing, using container registry clients for validation.

### 3.5 SDK API Proxy

In the past, CubeAPI acted as a reverse proxy for sandbox SDK operations. CubeOps now includes an SDK API group (`/api/v1/sdk/*`) that forwards sandbox, template, and snapshot CRUD calls directly to CubeMaster. This centralizes admin and sandbox lifecycle actions behind a single authenticated backend.

---

## 4. cubeopscli — Node & Cluster Admin CLI

`cubeopscli` is the command-line interface tool designed for node and cluster operators to manage nodes and administrative aspects directly against CubeOps.

### Usage Examples

```bash
# List all nodes:
cubeopscli --address <cubeops-host> --port 3010 node list

# Isolate or unisolate a node for maintenance:
cubeopscli --address <cubeops-host> --port 3010 node isolate <node-id>
cubeopscli --address <cubeops-host> --port 3010 node unisolate <node-id>

# Delete an isolated node that has no running sandboxes:
cubeopscli --address <cubeops-host> --port 3010 node delete <node-id>

# Version info:
cubeopscli version
```

Deleting nodes requires them to be first isolated and free of sandboxes to prevent accidental data loss.

The CLI bypasses the user-facing CubeAPI experience and is intended for trusted operators managing cluster health and capacity.

---

## 5. Interactions with the Web Dashboard

CubeOps exposes all admin APIs consumed by the Web Dashboard UI at `/api/v1` authenticated endpoints:

- **Node List and Health**: Queries node metadata and metrics to display per-node resource quotas and states.
- **Cluster Configuration**: Allows runtime cluster adjustments and displays config parameters.
- **Warehouse and Store Info**: Provides UI routes for browsing component stores and managing warehouse imports.
- **AgentHub Management**: Controls the lifecycle of digital assistant agents.

UI requests carry JWT tokens authenticated by CubeOps, and requests are logged with tracing ID to facilitate debugging.

---

## 6. Data Flow Summary

```mermaid
graph LR
  subgraph Admin_Clients
    WebDashboard["Web Dashboard (React/TypeScript)"]
    Cubeopscli["cubeopscli CLI"]
  end

  subgraph CubeOps_Service[CubeOps (Go)]
    Srv["Server (internal/server/server.go)"]
    Auth["Auth (JWT manager & middleware)"]
    NodeMan["Node Management Service"]
    CubeMClient["CubeMaster Client (Proxy)"]
    Warehouse["Warehouse Importer & BlobStore"]
    StoreAPI["Store Handler (component metadata)"]
  end
  
  subgraph Persistence["Persistence Layer"]
    MySQL["MySQL DB (shared with CubeMaster)"]
    Redis["Redis (metrics, cache)"]
    S3["S3-compatible Object Store (for warehouse)"]
  end

  subgraph CubeMaster_Service["CubeMaster (Go)"]
    SandboxAPI["Sandbox/Template/Snapshot API"]
  end

  WebDashboard --> |Authenticated REST API| Srv
  Cubeopscli --> |Node admin REST API| Srv

  Srv --> Auth
  Srv --> NodeMan
  Srv --> StoreAPI
  Srv --> Warehouse
  Srv --> CubeMClient --> SandboxAPI

  NodeMan --> MySQL
  StoreAPI --> MySQL
  Warehouse --> S3
  Warehouse --> MySQL
  Warehouse --> Redis
  NodeMan --> Redis

  CubeMaster_Service --> MySQL
  CubeMaster_Service --> Redis
```

**Explanation:**

- CubeOps listens for REST calls from the Web Dashboard and `cubeopscli`.
- All requests pass authentication/authorization logic.
- Node management updates node states and metrics persistently in MySQL and Redis.
- Warehouse manages uploads/downloads to S3 and metadata cache in MySQL/Redis.
- Sandbox lifecycle SDK API calls are proxied to CubeMaster transparently.
- The Web Dashboard uses these APIs to show cluster topology, node health, and warehouse contents.

---

## 7. Detailed Code Entities

### 7.1 Main Server (`internal/server/server.go`)

- `type Server`: Central struct holding config, DB store, JWT manager, CubeMaster client, Node service, warehouse importer, and HTTP server.
- `func New(cfg *config.Config, s *store.Store, blobs warehouse.BlobStore) *Server`: Constructs a new CubeOps server instance with all dependencies.
- `func (s *Server) Start() error`: Starts HTTP server, initializes node metrics, node management service, warehouse importer goroutine, and listens for incoming requests.
- `func (s *Server) buildRouter() *gin.Engine`: Configures Gin routes, attaches middleware, sets up API groups.
- `func (s *Server) Shutdown(ctx context.Context) error`: Gracefully shuts down HTTP server and background components.

### 7.2 Configuration (`internal/config/config.go`)

- Defines `Config` struct encompassing all runtime settings: server bind, logging, MySQL, Redis, JWT, CubeMaster address, warehouse and S3 configs, etc.
- `func Load() (*Config, error)`: Loads and merges config from YAML and environment variables, applying defaults.
- Helper methods to check S3 readiness, default boolean options, and MySQL URL building.

### 7.3 Authentication (`internal/auth`)

- JWT manager and middleware provide token issuance and authentication guards.
- Registers auth API routes:
  - `/api/v1/auth/login`
  - `/api/v1/auth/logout`
  - `/api/v1/auth/refresh`
  - `/api/v1/auth/session`
  - `/api/v1/auth/change-password`

### 7.4 Node Management (`internal/nodemanagement`)

- Manages node metadata persistence.
- Supports:
  - Node registration (`internal/v1/node-agent/register`)
  - Node heartbeat (`internal/v1/node-agent/heartbeat`)
  - Node isolation & unisolation
  - Node deletion (with sandbox inventory checks via CubeMaster)
- Tracks resource quotas and health for metrics reporting.

### 7.5 Warehouse and Store

- Warehouse importer background job downloads component archives from external GitHub/CNB repos and processes node upload requests.
- Warehouse APIs (admin and internal) serve blob downloads via presigned URLs.
- Store handler maintains a registry client interface to fetch container registry metadata for component images.
- Provides `/api/v1/store/meta` and `/api/v1/store/refresh` endpoints for querying and refreshing cached image metadata.

### 7.6 SDK API Proxy

- Routes `/api/v1/sdk/*` forward (proxy) calls directly to CubeMaster, allowing the WebUI to perform sandbox/template/snapshot CRUD transparently via CubeOps auth and routing layers.

---

## 8. Integrations and Related Tools in CubeSandbox

| Component           | Role & Relation to CubeOps                                          |
|---------------------|---------------------------------------------------------------------|
| CubeMaster          | Cluster scheduler and primary control plane. CubeOps proxies SDK CRUD requests to CubeMaster. Maintains node and sandbox authoritative state. |
| CubeAPI             | Public SDK API (stateless). CubeOps handles admin/auth stateful APIs and proxies SDK calls. |
| cubeopscli          | CLI client for node and cluster admin operations against CubeOps. |
| Web Dashboard       | React/TypeScript SPA consuming CubeOps APIs for cluster monitoring & node management UI. |
| Cubelet             | Node-local agent that registers with CubeOps node APIs on startup, sends heartbeats, and downloads components from CubeOps warehouse. |

---

## 9. Operational Notes

- CubeOps logs requests using a structured context-aware logger (`cubelog`), assigning `X-RequestID` when missing.
- Cross-service tracing IDs are propagated via HTTP headers (`X-RequestID`, `X-Caller`, `CalleeAction`) for observability.
- Migration fingerprint checks at startup prevent accidental DB schema drifts.
- Auto-migration can be disabled in production using `CUBE_AUTO_MIGRATION=false`.
- Runs under systemd as `cube-sandbox-cubeops.service` in one-click deployments.
- Health endpoint `/health` is unauthenticated and checks Redis connectivity.

---

## 10. Summary Diagram: CubeOps Code Entities and System Roles

```mermaid
classDiagram
    class Server {
      +Start()
      +Shutdown()
      +buildRouter()
    }
    class Auth {
      +NewJWTManager()
      +Middleware()
    }
    class NodeManagement {
      +New()
      +SetSandboxInventoryChecker()
    }
    class CubeMasterClient {
      +New()
    }
    class WarehouseImporter {
      +Run()
    }
    class StoreHandler {
      +GetStoreMeta()
      +RefreshStoreMeta()
    }

    Server --> Auth : uses JWTManager and Middleware
    Server --> NodeManagement : manages nodes
    Server --> CubeMasterClient : proxies SDK API calls
    Server --> WarehouseImporter : handles warehouse blobs
    Server --> StoreHandler : manages component metadata
```

---

## References and Source File Citations

- CubeOps README (startup, architecture, env vars): `CubeOps/README.md:1-138`()
- Server implementation and routing configuration: `CubeOps/internal/server/server.go:31-187`()
- Configuration loading and defaults: `CubeOps/internal/config/config.go:22-204`()
- Store handler tests and caching: `CubeOps/internal/handler/store_test.go:1-218`()
- CLI tools overview and `cubeopscli` usage: `docs/guide/cli-tools.md:1-217`(), `docs/zh/guide/cli-tools.md:1-217`()
- Web Dashboard usage of cluster API (node quota, network info): `web/src/pages/Network.tsx:1-186`(), `web/src/pages/Settings.tsx:1-190`(), `web/src/pages/Observability.tsx:1-187`() 

---

This document comprehensively covers the CubeOps backend's design, implementation, APIs, CLI, configuration, and how it integrates into the CubeSandbox platform to manage nodes, clusters, warehouses, and admin operations.

---

# Page: Cubelet — Node-Local Sandbox Agent

# Cubelet — Node-Local Sandbox Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeAPI/src/error/mod.rs](CubeAPI/src/error/mod.rs)
- [CubeMaster/pkg/service/sandbox/sandbox_resume_pause.go](CubeMaster/pkg/service/sandbox/sandbox_resume_pause.go)
- [CubeMaster/pkg/service/sandbox/util.go](CubeMaster/pkg/service/sandbox/util.go)
- [CubeMaster/pkg/service/sandbox/util_test.go](CubeMaster/pkg/service/sandbox/util_test.go)
- [CubeShim/shim/src/hypervisor/snapshot.rs](CubeShim/shim/src/hypervisor/snapshot.rs)
- [CubeShim/shim/src/snapshot/cmd.rs](CubeShim/shim/src/snapshot/cmd.rs)
- [Cubelet/cmd/cubecli/commands/container/exec.go](Cubelet/cmd/cubecli/commands/container/exec.go)
- [Cubelet/cmd/cubecli/commands/container/exec_test.go](Cubelet/cmd/cubecli/commands/container/exec_test.go)
- [Cubelet/cmd/cubelet/config.go](Cubelet/cmd/cubelet/config.go)
- [Cubelet/cmd/cubelet/cubelog.go](Cubelet/cmd/cubelet/cubelog.go)
- [Cubelet/cmd/cubelet/main.go](Cubelet/cmd/cubelet/main.go)
- [Cubelet/cmd/cubelet/main_test.go](Cubelet/cmd/cubelet/main_test.go)
- [Cubelet/cmd/cubelet/state_tmpfs.go](Cubelet/cmd/cubelet/state_tmpfs.go)
- [Cubelet/cmd/cubelet/state_tmpfs_test.go](Cubelet/cmd/cubelet/state_tmpfs_test.go)
- [Cubelet/config/config.toml](Cubelet/config/config.toml)
- [Cubelet/config/plugin.conf](Cubelet/config/plugin.conf)
- [Cubelet/dynamicconf/conf.yaml](Cubelet/dynamicconf/conf.yaml)
- [Cubelet/dynamicconf/resource.conf](Cubelet/dynamicconf/resource.conf)
- [Cubelet/pkg/config/config.go](Cubelet/pkg/config/config.go)
- [Cubelet/pkg/config/dns_config_test.go](Cubelet/pkg/config/dns_config_test.go)
- [Cubelet/pkg/constants/const.go](Cubelet/pkg/constants/const.go)
- [Cubelet/pkg/container/netfile/netfile.go](Cubelet/pkg/container/netfile/netfile.go)
- [Cubelet/pkg/container/netfile/netfile_test.go](Cubelet/pkg/container/netfile/netfile_test.go)
- [Cubelet/pkg/controller/runtemplate/template_manager.go](Cubelet/pkg/controller/runtemplate/template_manager.go)
- [Cubelet/pkg/controller/runtemplate/template_manager_test.go](Cubelet/pkg/controller/runtemplate/template_manager_test.go)
- [Cubelet/pkg/controller/runtemplate/templatetypes/clone.go](Cubelet/pkg/controller/runtemplate/templatetypes/clone.go)
- [Cubelet/pkg/controller/runtemplate/templatetypes/clone_test.go](Cubelet/pkg/controller/runtemplate/templatetypes/clone_test.go)
- [Cubelet/pkg/cubelet/cubelet.go](Cubelet/pkg/cubelet/cubelet.go)
- [Cubelet/pkg/cubelet/node_status.go](Cubelet/pkg/cubelet/node_status.go)
- [Cubelet/pkg/masterclient/client.go](Cubelet/pkg/masterclient/client.go)
- [Cubelet/pkg/store/cubebox/cubebox.go](Cubelet/pkg/store/cubebox/cubebox.go)
- [Cubelet/pkg/store/cubebox/deepcopy.go](Cubelet/pkg/store/cubebox/deepcopy.go)
- [Cubelet/pkg/store/cubebox/deepcopy_test.go](Cubelet/pkg/store/cubebox/deepcopy_test.go)
- [Cubelet/pkg/utils/localstorage.go](Cubelet/pkg/utils/localstorage.go)
- [Cubelet/pkg/utils/localstorage_test.go](Cubelet/pkg/utils/localstorage_test.go)
- [Cubelet/pkg/utils/resourcelock.go](Cubelet/pkg/utils/resourcelock.go)
- [Cubelet/pkg/utils/resourcelock_test.go](Cubelet/pkg/utils/resourcelock_test.go)
- [Cubelet/plugins/controller/cubelet_plugin.go](Cubelet/plugins/controller/cubelet_plugin.go)
- [Cubelet/plugins/controller/resource_manager_plugins.go](Cubelet/plugins/controller/resource_manager_plugins.go)
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go](Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go)
- [Cubelet/plugins/cube/internals/cgroup/handle/v2/manager.go](Cubelet/plugins/cube/internals/cgroup/handle/v2/manager.go)
- [Cubelet/services/cubebox/appsnapshot.go](Cubelet/services/cubebox/appsnapshot.go)
- [Cubelet/services/cubebox/cleanup_template_keep_test.go](Cubelet/services/cubebox/cleanup_template_keep_test.go)
- [Cubelet/services/cubebox/component_ensure_test.go](Cubelet/services/cubebox/component_ensure_test.go)
- [Cubelet/services/cubebox/cube_container_create.go](Cubelet/services/cubebox/cube_container_create.go)
- [Cubelet/services/cubebox/cube_container_create_test.go](Cubelet/services/cubebox/cube_container_create_test.go)
- [Cubelet/services/cubebox/delete_resume.go](Cubelet/services/cubebox/delete_resume.go)
- [Cubelet/services/cubebox/delete_resume_test.go](Cubelet/services/cubebox/delete_resume_test.go)
- [Cubelet/services/cubebox/events.go](Cubelet/services/cubebox/events.go)
- [Cubelet/services/cubebox/metric.go](Cubelet/services/cubebox/metric.go)
- [Cubelet/services/cubebox/pause_cow.go](Cubelet/services/cubebox/pause_cow.go)
- [Cubelet/services/cubebox/pause_cow_test.go](Cubelet/services/cubebox/pause_cow_test.go)
- [Cubelet/services/cubebox/resume_reconcile_test.go](Cubelet/services/cubebox/resume_reconcile_test.go)
- [Cubelet/services/cubebox/rollback_test.go](Cubelet/services/cubebox/rollback_test.go)
- [Cubelet/services/cubebox/service.go](Cubelet/services/cubebox/service.go)
- [Cubelet/services/cubebox/snapshot_base_memory.go](Cubelet/services/cubebox/snapshot_base_memory.go)
- [Cubelet/services/cubebox/snapshot_base_memory_fallback_test.go](Cubelet/services/cubebox/snapshot_base_memory_fallback_test.go)
- [Cubelet/services/cubebox/snapshot_incremental_test.go](Cubelet/services/cubebox/snapshot_incremental_test.go)
- [Cubelet/services/cubebox/snapshot_runtime_binding.go](Cubelet/services/cubebox/snapshot_runtime_binding.go)
- [Cubelet/services/cubebox/template_ops.go](Cubelet/services/cubebox/template_ops.go)
- [Cubelet/services/cubebox/update.go](Cubelet/services/cubebox/update.go)
- [Cubelet/services/server/config/config.go](Cubelet/services/server/config/config.go)
- [Cubelet/services/server/config/config_test.go](Cubelet/services/server/config/config_test.go)
- [Cubelet/storage/cow_store_ops.go](Cubelet/storage/cow_store_ops.go)
- [Cubelet/storage/local.go](Cubelet/storage/local.go)
- [Cubelet/storage/plugin.go](Cubelet/storage/plugin.go)
- [Cubelet/storage/s3_init.go](Cubelet/storage/s3_init.go)
- [Cubelet/storage/s3_init_test.go](Cubelet/storage/s3_init_test.go)
- [Cubelet/storage/s3_metadata_test.go](Cubelet/storage/s3_metadata_test.go)
- [Cubelet/storage/s3_upload.go](Cubelet/storage/s3_upload.go)
- [configs/single-node/cubelet.yaml](configs/single-node/cubelet.yaml)
- [cubecow/src/ffi.rs](cubecow/src/ffi.rs)
- [deploy/one-click/scripts/common/cubelet_config.sh](deploy/one-click/scripts/common/cubelet_config.sh)
- [deploy/one-click/scripts/systemd/cubelet-start.sh](deploy/one-click/scripts/systemd/cubelet-start.sh)
- [deploy/one-click/tests/test_cubeops_addr.sh](deploy/one-click/tests/test_cubeops_addr.sh)
- [docs/guide/resource-metrics.md](docs/guide/resource-metrics.md)
- [docs/zh/guide/resource-metrics.md](docs/zh/guide/resource-metrics.md)
- [web/src/components/SandboxActionErrorBanner.tsx](web/src/components/SandboxActionErrorBanner.tsx)
- [web/src/lib/sandboxActionError.ts](web/src/lib/sandboxActionError.ts)

</details>



Cubelet is the node-local agent responsible for managing the lifecycle of sandboxes on an individual compute node within CubeSandbox. Written in Go, it acts as the bridge between the cluster-level orchestrator (CubeMaster) and the local container runtime layer. Cubelet manages sandbox creation, execution, pause/resume, snapshot, backup, image management, and storage on the node, integrating tightly with container runtimes, the storage layer, and network agents.

Cubelet exposes a set of gRPC services for remote control and monitoring, and provides a CLI tool (`cubecli`) for operational management. It leverages a plugin system for modular extensibility, supports sophisticated snapshot and copy-on-write storage backends, and maintains persistent metadata state for reliability and recovery.

---

### System Overview

Cubelet operates as a daemon continuously managing sandbox state and runtime resources on the local node. It persists metadata in a BoltDB-based store (`CubeStore`) for robust statefulness, allowing crash recovery and consistent lifecycle management.

Cubelet runs within an isolated mount namespace created during startup, isolating the container runtime bind mounts and shared directories to ensure stable filesystem paths that do not interfere with the host OS mount points.

At its core, Cubelet comprises:

- A gRPC server exposing services for sandbox lifecycle management, image pulling, and node information.
- A workflow engine orchestrating sandbox creation, destruction, and snapshot workflows.
- A storage subsystem managing CoW snapshot objects and external volume plugins.
- Controllers managing CPU/memory cgroups, networking, volumes, and templates.
- Clients for external services like network-agent and CubeMaster.

```mermaid
title Cubelet Component Interaction Overview

graph TD
    subgraph CubeletDaemon["Cubelet Daemon (Go)"]
        main["cmd/cubelet/main.go"] -- "initializes" --> cubeMnt["newCubeMnt() - mount namespace isolation"]
        main --> App["App() - CLI & Daemon entrypoint"]
        App --> grpcServer["gRPC Server"]
        
        subgraph GRPCServices["gRPC Services"]
            cubebox["CubeboxMgrServer (sandbox mgmt)"]
            images["ImagesServer (image mgmt)"]
            nbi["NBI Server (node info)"]
        end
        
        grpcServer --> cubebox
        grpcServer --> images
        grpcServer --> nbi
        
        cubebox --> workflow["workflow.Engine (sandbox lifecycle)"]
        workflow --> store["CubeStore (BoltDB metadata store)"]
        workflow --> plugins["CBRI / CHI Plugins (runtime integration)"]
        cubebox -- "network ops" --> netAgent["network-agent client"]
        
        cubeMnt -- "isolate mount ns" --> "stable bind-mount paths for container runtime"
    end
    
    subgraph External["External Components"]
        networkAgent["network-agent service"]
        containerd["containerd daemon (CHI)"]
        cubeShim["CubeShim v2 shim (Rust)"]
    end
    
    netAgent -- "gRPC" --> networkAgent
    cubebox --> containerd
    containerd --> cubeShim
```

Sources:  
- [Cubelet/cmd/cubelet/main.go:65-109]()  
- [Cubelet/services/cubebox/service.go:191-203]()  
- [Cubelet/cmd/cubelet/main.go:145-218]()

---

### Core Components Overview

#### 1. Sandbox Lifecycle & Workflow Engine

Cubelet manages sandboxes through a structured controller and workflow framework. The main lifecycle operations supported are Create, Destroy, Exec, Snapshot, Commit, Pause, Resume, and Update.

- The `workflow.Engine` orchestrates sandbox lifecycle steps by executing modular actions. These workflows are configured declaratively in `config.toml` and `dynamicconf`, allowing flexible tuning and extension [Cubelet/config/config.toml:165-176]().
- Persistent sandbox state and metadata are stored in `CubeStore` (BoltDB wrapper) to guarantee crash recovery and consistent state transitions [Cubelet/config/config.toml:14-18]().
- The `CubeboxMgrServer` gRPC service exposes lifecycle APIs and internally acquires lifecycle locks to serialize sandbox operations [Cubelet/services/cubebox/service.go:191-203]().
- Lifecycle updates support key transitions, e.g., pausing/resuming sandboxes with copy-on-write snapshotting and network policy changes [Cubelet/services/cubebox/update.go:33-125]().

Resource usage and node status reporting are integrated into Cubelet’s controller architecture, enabling cluster-level resource scheduling and local admission controls through plugins [Cubelet/plugins/controller/cubelet_plugin.go:46-115]().

For detailed lifecycle internals and workflow mechanics, see the child page [Cubelet Plugin System & Container Runtime](#2.3.1).

Sources:  
- [Cubelet/services/cubebox/service.go:191-203]()  
- [Cubelet/services/cubebox/update.go:33-125]()  
- [Cubelet/config/config.toml:165-176]()  
- [Cubelet/plugins/controller/cubelet_plugin.go:46-115]()

#### 2. Runtime Integration (CBRI & CHI Plugins)

Cubelet abstracts container runtimes behind the Cube Box Runtime Interface (CBRI), allowing pluggable runtime implementations.

- The main runtime plugin, CHI, integrates with containerd via a custom runtime shim managing MicroVM-backed containers for strong isolation.
- Cubelet’s private mount namespace isolates container runtime bind mounts under `/run/cube-containers/shared` and related directories, ensuring stable and isolated mount points without host interference [Cubelet/cmd/cubelet/main.go:145-184]().
- Plugin registration using containerd’s registry is done in `cubelet_plugin.go`, where Cubelet also obtains the runtime instances and controller maps from required plugins [Cubelet/plugins/controller/cubelet_plugin.go:46-115]().

Deep-dive into plugin architecture and container runtime integration is covered at [Cubelet Plugin System & Container Runtime](#2.3.1).

Sources:  
- [Cubelet/cmd/cubelet/main.go:108-218]()  
- [Cubelet/plugins/controller/cubelet_plugin.go:46-115]()

#### 3. gRPC Services (Cubebox, Images, NBI)

Cubelet exposes several gRPC services that facilitate remote management and monitoring:

- **Cubebox Service**: The authoritative sandbox lifecycle gRPC server implementation handling Create, Update, Destroy, Exec, Commit, and AppSnapshot RPC calls [Cubelet/services/cubebox/service.go:191-203]().
- **Images Service**: Handles pulling, caching, garbage collection, and image lifecycle operations integrated into workflows [Cubelet/config/config.toml:155-160]().
- **Network Integration**: Cubelet acts as a gRPC client to the network-agent for TAP device provisioning and network state reconciliation [Cubelet/network/plugin_tap.go:113-126]().

The full protobuf service definitions and message schemas are documented in the companion child page [Cubelet gRPC API & Services](#2.3.2).

Sources:  
- [Cubelet/services/cubebox/service.go:191-203]()  
- [Cubelet/config/config.toml:155-160]()  
- [Cubelet/network/plugin_tap.go:113-126]()

#### 4. Image, Snapshot, and Storage Management

The storage and snapshot system is a critical part of Cubelet’s functionality:

- The default storage backend is `cubecow`, a reflink-based (XFS or S3) copy-on-write engine providing efficient sandbox snapshots and clones [Cubelet/config/config.toml:100-128]().
- Cubelet manages volume plugins (e.g., `cos`, `s3`) as external binary plugins configured in `config.toml` for adding persistent volumes to sandboxes.
- `CommitSandbox` and `AppSnapshot` implement snapshot creation, delta memory snapshotting, and template updates using `cubecow` and underlying volume abstractions [Cubelet/services/cubebox/template_ops.go:31-186]().
- Host mounts under `/data/cube-shared/volume` are supported to allow sandboxes safe access to local node directories [Cubelet/storage/hostdir.go:109-167]().

For comprehensive details on snapshot storage internals, volume plugins, and image lifecycle, consult [Cubelet Plugin System & Container Runtime](#2.3.1).

Sources:  
- [Cubelet/config/config.toml:100-128]()  
- [Cubelet/services/cubebox/template_ops.go:31-186]()  
- [Cubelet/storage/hostdir.go:109-167]()

---

### Configuration: config.toml and dynamicconf

Cubelet is primarily configured via a static `config.toml` file defining plugin configurations (storage, images, network, workflow), gRPC server settings, and resource limits.

Dynamic configuration is supported via a `dynamicconf/conf.yaml` file allowing live updates of certain runtime parameters such as node status update frequency and feature toggles.

Key configuration highlights include:

- **Plugins section**: Defines internal Cubelet plugins, runtime configurations, storage backend options (e.g., cubecow, volume plugins), and image runtime type [Cubelet/config/config.toml:41-178]().
- **gRPC and HTTP addresses** for local service exposure and inter-component communication.
- **Storage paths and disk thresholds**, supporting dynamic allocation and monitoring of storage capacity.

Sources:  
- [Cubelet/config/config.toml:1-178]()

---

### Command-Line Interface: cubecli

Cubelet provides a rich CLI tool `cubecli` for local interactions including:

- Inspecting and viewing sandbox logs (e.g., container stdout/stderr) within Cubelet’s mount namespace.
- Querying and manipulating metadata stored in BoltDB (`CubeStore`).
- Executing lifecycle operations such as sandbox creation, destruction, and updates by calling Cubelet gRPC services locally.

This tool facilitates debugging, testing, and manual node-local operations outside of the cluster orchestrator.

Sources:  
- [Cubelet/cmd/cubecli/commands/container/exec.go]() (not fully shown but relevant)

---

### Code Entity Mapping Diagram

This diagram maps Cubelet subsystems to their primary code representations to connect the conceptual domain to specific code artifacts.

```mermaid
title Cubelet Code Entity to Concept Mapping

graph LR
  subgraph API_Services["Cubelet gRPC API & Services"]
    cubeboxGrpc["CubeboxMgrServer\ndefined in cubebox.pb.go"]
    serviceImpl["service struct\n(services/cubebox/service.go)"]
  end

  subgraph Storage_And_Persistence["Storage & Persistence Layer"]
    boltDB["CubeStore (BoltDB)\n(storage/local.go & config.toml)"]
    cowEngine["cubecow Engine\n(storage/local.go:70)"]
    localStore["local struct\n(storage/local.go:52)"]
  end

  subgraph Workflow_And_Plugins["Workflow & Plugin Framework"]
    workflowEngine["workflow.Engine\n(plugins/workflow/engine.go)"]
    networkRuntime["NetworkController\n(network/plugin_tap.go:113)"]
  end

  mainGo["main.go entrypoint\n(cmd/cubelet/main.go)"]  

  mainGo --> serviceImpl
  serviceImpl --> workflowEngine
  serviceImpl --> boltDB
  serviceImpl --> localStore
  localStore --> cowEngine
  serviceImpl --> networkRuntime
```

Sources:  
- [Cubelet/services/cubebox/service.go:191-203]()  
- [Cubelet/config/config.toml:100-128]()  
- [Cubelet/cmd/cubelet/main.go:65-109]()  
- [Cubelet/storage/local.go:52-80]()  
- [Cubelet/network/plugin_tap.go:113-126]()

---

### Sub-Pages

This page serves as an overview of Cubelet components and their organization. Detailed information is available in the following child pages:

- [Cubelet Plugin System & Container Runtime](#2.3.1) — Detailed explanation of Cubelet’s plugin architecture including the Cube Box Runtime Interface (cbri), CHI containerd integration, snapshot plugins, virtiofs, pmem/ext4 storage handling, and their orchestration to manage MicroVM-backed containers.

- [Cubelet gRPC API & Services](#2.3.2) — Documentation of the gRPC services exposed by Cubelet including sandbox lifecycle management (CreateSandbox, DestroySandbox, ExecSandbox, CommitSandbox, AppSnapshot), image management, Node Bootstrap Interface (NBI), GC services, and the protobuf message definitions.

---

Sources Summary:  
- [Cubelet/cmd/cubelet/main.go:65-109]()  
- [Cubelet/services/cubebox/service.go:191-203]()  
- [Cubelet/config/config.toml:1-178]()  
- [Cubelet/services/cubebox/update.go:33-125]()  
- [Cubelet/plugins/controller/cubelet_plugin.go:46-115]()  
- [Cubelet/storage/local.go:52-80]()  
- [Cubelet/storage/hostdir.go:109-167]()  
- [Cubelet/services/cubebox/template_ops.go:31-186]()  
- [Cubelet/network/plugin_tap.go:113-126]()

---

# Page: Cubelet Plugin System & Container Runtime

# Cubelet Plugin System & Container Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cubelet/integration/nested_hostdir_restore_test.go](Cubelet/integration/nested_hostdir_restore_test.go)
- [Cubelet/internal/cube/server/images/ext4image/utils.go](Cubelet/internal/cube/server/images/ext4image/utils.go)
- [Cubelet/internal/cube/server/images/ext4image/utils_test.go](Cubelet/internal/cube/server/images/ext4image/utils_test.go)
- [Cubelet/internal/cube/server/images/image_distribution_handler.go](Cubelet/internal/cube/server/images/image_distribution_handler.go)
- [Cubelet/internal/cube/server/images/image_distribution_handler_test.go](Cubelet/internal/cube/server/images/image_distribution_handler_test.go)
- [Cubelet/pkg/constants/const.go](Cubelet/pkg/constants/const.go)
- [Cubelet/pkg/container/pmem/kernel_sync.go](Cubelet/pkg/container/pmem/kernel_sync.go)
- [Cubelet/pkg/container/pmem/kernel_sync_test.go](Cubelet/pkg/container/pmem/kernel_sync_test.go)
- [Cubelet/pkg/container/pmem/pmem.go](Cubelet/pkg/container/pmem/pmem.go)
- [Cubelet/pkg/container/virtiofs/virtiofs.go](Cubelet/pkg/container/virtiofs/virtiofs.go)
- [Cubelet/pkg/cubelet/cubelet.go](Cubelet/pkg/cubelet/cubelet.go)
- [Cubelet/pkg/cubelet/node_status.go](Cubelet/pkg/cubelet/node_status.go)
- [Cubelet/pkg/masterclient/client.go](Cubelet/pkg/masterclient/client.go)
- [Cubelet/pkg/utils/dentry.go](Cubelet/pkg/utils/dentry.go)
- [Cubelet/pkg/utils/dentry_test.go](Cubelet/pkg/utils/dentry_test.go)
- [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go](Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go)
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go](Cubelet/plugins/cbri/cubeboxcbri/cubebox.go)
- [Cubelet/plugins/cbri/cubeboxcbri/virtiofs.go](Cubelet/plugins/cbri/cubeboxcbri/virtiofs.go)
- [Cubelet/plugins/cbri/cubeboxcbri/virtiofs_test.go](Cubelet/plugins/cbri/cubeboxcbri/virtiofs_test.go)
- [Cubelet/plugins/controller/cubelet_plugin.go](Cubelet/plugins/controller/cubelet_plugin.go)
- [Cubelet/plugins/controller/resource_manager_plugins.go](Cubelet/plugins/controller/resource_manager_plugins.go)
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go](Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go)
- [hypervisor/virtiofsd/src/filesystem.rs](hypervisor/virtiofsd/src/filesystem.rs)
- [hypervisor/virtiofsd/src/passthrough/mod.rs](hypervisor/virtiofsd/src/passthrough/mod.rs)
- [hypervisor/virtiofsd/src/passthrough/read_only.rs](hypervisor/virtiofsd/src/passthrough/read_only.rs)
- [hypervisor/virtiofsd/src/server.rs](hypervisor/virtiofsd/src/server.rs)

</details>



This page provides an in-depth technical overview of Cubelet's internal plugin architecture designed to manage MicroVM-backed containers. It details how the `cbri` (Cube Box Runtime Interface) abstracts container runtime interactions, how the `chi` plugin integrates with `containerd`, and the roles of cube plugins, snapshot plugins, workflow plugins, and mount/transfer plugins in orchestrating sandbox lifecycles atop MicroVMs.

---

## Cube Box Runtime Interface (cbri)

The core runtime abstraction in Cubelet is the **Cube Box Runtime Interface (`cbri`)**. It provides a generic contract for container runtimes by defining lifecycle management methods such as sandbox creation, destruction, and execution.

### Runtime Abstractions

- The `Runtime` interface specifies key operations to interact with container sandboxes.
- Cubelet registers runtime implementations as plugins conforming to the plugin type `io.cubelet.cbri.v1` [Cubelet/pkg/constants/const.go:31-33]().

The main implementation for MicroVM-backed sandboxes is the **cubebox Instance Plugin** located in:

- `Cubelet/plugins/cbri/cubeboxcbri/cubebox.go`

This plugin includes methods like `CreateSandbox`, `DestroySandbox` and controls the MicroVM lifecycle with integration to the hypervisor and storage image management [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:100-175]().

Key runtime features include:

- Resolving kernel and image paths, using the PMEM (persistent memory) subsystem and ext4 image helpers for persistent VM artifacts.
- Injecting runtime annotations for snapshot and workflow plugins to operate correctly (e.g., `cube.master.appsnapshot.create`).
- Building OCI specs and configuring containerd containers to run MicroVMs via cube-shim.

---

### Data Flow: Sandbox Creation with `cbri`

The diagram below connects a high-level sandbox creation request through key Cubelet plugin layers down to the container runtime and hypervisor.

**Title: Sandbox Creation Flow (API to Hypervisor Runtime)**

```mermaid
flowchart TD
  subgraph "Service Layer"
    A["RunCubeSandbox (gRPC API)"] --> B["cubebox.local.Create"]
    B --> C["cubebox.local.createContainers"]
  end

  subgraph "Plugin Layer (cbri)"
    C --> D["cubeboxcbri.cubeboxInstancePlugin.CreateSandbox"]
    D --> E["cubeboxcbri.applySpecOpts"]
  end

  subgraph "Container Runtime (containerd)"
    E --> F["containerd.NewContainer"]
    F --> G["CubeShim (containerd v2 shim)"]
  end

  subgraph "Hypervisor Layer"
    G --> H["Cloud Hypervisor (KVM MicroVM)"]
  end

  %% Code References
  B --- [Cubelet/services/cubebox/cube_container_create.go:87-135]()
  D --- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:101-108]()
  E --- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:200-250]()
```

**Sources:**

- [Cubelet/pkg/constants/const.go:31-33]() — plugin type declaration for `cbri`
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go:100-175]() — cubeboxPlugin CreateSandbox method
- [Cubelet/services/cubebox/cube_container_create.go:87-135]() — cubebox service container create flow

---

## Workflow & Plugin Architecture

Cubelet's sandbox lifecycle management is powered by a **workflow engine** and a suite of specialized plugins to modularize complex operations into composable units.

### Workflow Engine

- Centralized orchestration of multi-step workflows processed sequentially or conditionally.
- Each action in the lifecycle is a `Step` implementing lifecycle callbacks: `Init`, `Create`, `Destroy`, and `CleanUp`.
- Workflow plugins are registered using the type `io.cubelet.workflow.v1` [Cubelet/pkg/constants/const.go:23]().
- The engine supports extensions for snapshotting, mount handling, transfer management, and more, allowing isolation of concerns and easier future extensions.

### AppSnapshot Plugin & RunTemplate Integration

The **appsnapshotCompleter** plugin (internal plugin of type `io.cubelet.internal.v1`) handles:

- Resolving the snapshot template ID and ensuring the corresponding run template exists locally.
- If needed, fallback to local sandbox ID for cross-node snapshot recovery.
- Interfacing with the Cube Run Template manager (`runtemplate.Manager`) to guarantee the availability of the template before sandbox start [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go:44-105]().

This mechanism ensures that snapshots are correctly restored or created with the relevant associated VM image artifacts.

---

**Sources:**

- [Cubelet/plugins/workflow/engine.go:274-281]() — workflow `Step` and `Engine` management
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go:44-105]() — appsnapshot lifecycle plugin
- [Cubelet/pkg/constants/const.go:23-25]() — plugin types

---

## Snapshot & Storage Plugins

### Snapshot & Restore Workflow

To support rapid sandbox startup and E2B-compatible "instant boot":

- The snapshot flow refreshes the kernel artifact before creating a snapshot to ensure kernel consistency with the shared kernel on the host.
- The `cubeboxcbri` plugin triggers this kernel refresh when the `cube.master.appsnapshot.create` annotation is detected [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go:29-69]().

### Log Forwarding Serialization in CubeShim

- CubeShim manages log forwarding in the containerd shim.
- To safely serialize this task across repeated pause/resume cycles, it uses a `LogForwardHandle` with a semaphore to ensure no concurrent re-invocations cause race conditions or data loss [CubeShim/shim/src/container/mod.rs:58-79]().

### Host Directory Mount Plugin (`hostdir`)

- Provides mounting of host directories into MicroVMs using `virtio-fs`.
- The plugin creates sandbox-specific share directories and uses `mount --rbind` to bind-host path to the sandbox share [Cubelet/storage/hostdir.go:76-88]().
- Upon sandbox termination, it recursively unmounts all virtio-fs mounts and removes the sandbox directory [Cubelet/storage/hostdir.go:169-234]().

---

**Sources:**

- [Cubelet/plugins/cbri/cubeboxcbri/create_sandbox_kernel_test.go:29-69]() — kernel refresh behavior test
- [CubeShim/shim/src/container/mod.rs:58-79]() — log forward serialization
- [Cubelet/storage/hostdir.go:76-88]() — hostdir mount implementation
- [Cubelet/storage/hostdir.go:169-234]() — hostdir cleanup and unmount

---

## Artifact Management: Kernels & Images

Persistent VM artifacts such as kernels and ext4 root filesystems are managed by the **PMEM plugin** and accompanying ext4 image helpers.

### Kernel Synchronization (pmem)

Cubelet enforces synchronized kernel artifact copies between a shared host kernel and per-sandbox raw kernel files:

- `EnsureKernelFilePresent` verifies the kernel exists and is valid before sandbox start [Cubelet/pkg/container/pmem/kernel_sync.go:30-49]().
- When a kernel refresh is required, `RefreshKernelFile` performs an atomic file copy from the shared kernel to the target file and writes a `version` file containing the SHA256 checksum [Cubelet/pkg/container/pmem/kernel_sync.go:52-88]().
- The atomic copy method uses a same-directory temporary file for safe overwrite [Cubelet/pkg/container/pmem/kernel_sync.go:206-235]().
- Unit tests validate that kernel refresh replaces stale kernel files correctly and cleans invalid kernels on verification failure [Cubelet/pkg/container/pmem/kernel_sync_test.go]().

### ext4 Image Handling

- The ext4 image plugin verifies presence of PMEM files, downloads them if missing, and ensures the rootfs is ready before VM start.
- It uses `EnsurePmemFile` and `EnsurePmemRootfs` calls to enforce availability and validation [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]().

---

**Title: Artifact Management and Kernel Sync**

```mermaid
flowchart TD
  subgraph "Image Management"
    A["ext4image.EnsurePmemFile"] --> B["ext4image.EnsurePmemRootfs"]
    B -- "on cache miss" --> C["tryDownloadPmemFile (HTTP)"]
    A --> D["ext4image.refreshKernelFile"]
  end

  subgraph "Kernel Sync (pmem)"
    D --> E["pmem.RefreshKernelFile"]
    E --> F["pmem.CopyFileAtomically"]
    E --> G["pmem.writeKernelVersionFile"]
  end

  subgraph "Verification"
    F --> H["SHA256 Checksum Validation"]
    G --> I["version file with sha256:<checksum>"]
  end

  %% Code References
  E --- [Cubelet/pkg/container/pmem/kernel_sync.go:52-88]()
  C --- [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]()
  H --- [Cubelet/pkg/container/pmem/kernel_sync.go:149-173]()
```

**Sources:**

- [Cubelet/pkg/container/pmem/kernel_sync.go:30-88]()
- [Cubelet/pkg/container/pmem/kernel_sync_test.go:16-183]()
- [Cubelet/internal/cube/server/images/ext4image/utils.go:28-68]()
- [Cubelet/internal/cube/server/images/ext4image/utils_test.go:47-82]()

---

## Summary of Plugin Components

| Component               | Code Entity                                         | Role                                                                             |
|------------------------|----------------------------------------------------|----------------------------------------------------------------------------------|
| **Workflow Engine**      | `workflow.Engine`                                   | Orchestrates lifecycle flows with Steps and Plugins [Cubelet/pkg/constants/const.go:23]()         |
| **CBRI Runtime Plugin**  | `cubeboxcbri.cubeboxInstancePlugin`                | MicroVM runtime abstraction: sandbox create/start/destroy, kernel/image handling [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go]() |
| **AppSnapshot Plugin**   | `appsnapshot.appsnapshotCompleter`                  | Manages snapshot template resolution and recovery [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go]() |
| **HostDir Storage Plugin** | `storage.local`                                  | Manages host directory mounts using virtio-fs [Cubelet/storage/hostdir.go]()                   |
| **PMEM Manager**         | `pmem` package                                      | Kernel/image file sync, verification and atomic updates [Cubelet/pkg/container/pmem/kernel_sync.go]() |
| **Cubelet Controller**   | `controller.cubelet_plugin`                         | Registers controller plugins integrating all Cubelet runtime/service plugins [Cubelet/plugins/controller/cubelet_plugin.go]() |
| **RunTemplate Manager**  | `controller.resource_manager_plugins.go`            | Manages run template metadata and lifecycle [Cubelet/plugins/controller/resource_manager_plugins.go]() |

---

References and supported extensions are registered using the standard Containerd plugin framework using plugin types defined in `Cubelet/pkg/constants/const.go` such as:

- `io.cubelet.cbri.v1` for runtime interface
- `io.cubelet.workflow.v1` for lifecycle workflows
- `io.cubelet.mount.v1` for mount managers
- `io.cubelet.cubebox-service.v1` for internal applications services

---

# Notes on Containerd Integration (`chi`)

While detailed in other sections, Cubelet also integrates containerd via the **chi** plugin (`io.cubelet.chi.v1`), which:

- Wraps containerd functionality to manage workloads.
- Interfaces tightly with `cbri` runtime plugins to start MicroVMs.
- Provides native containerd lifecycle semantics including snapshot, commit, and exec.

This multi-layer plugin architecture enables Cubelet to reuse containerd tooling while extending to hardware-isolated MicroVM-based sandbox environments.

---

**Sources:**

- [Cubelet/pkg/constants/const.go:12-40]()
- [Cubelet/plugins/controller/cubelet_plugin.go:26-117]()
- [Cubelet/plugins/controller/resource_manager_plugins.go:23-41]()
- [Cubelet/plugins/cbri/cubeboxcbri/cubebox.go]()
- [Cubelet/plugins/cube/internals/appsnapshot/appsnapshot_plugin.go]()
- [Cubelet/pkg/container/pmem/kernel_sync.go]()
- [Cubelet/internal/cube/server/images/ext4image/utils.go]()
- [Cubelet/storage/hostdir.go]()

---

This completes the detailed technical breakdown of Cubelet's plugin and container runtime system, illustrating how modular plugins collectively support the high-performance MicroVM container lifecycle with snapshot, image, and mount management.

---

# Page: Cubelet gRPC API & Services

# Cubelet gRPC API & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-dev/SKILL.md](.claude/skills/run-dev/SKILL.md)
- [.github/workflows/unit-test-check.yml](.github/workflows/unit-test-check.yml)
- [CubeAPI/src/error/mod.rs](CubeAPI/src/error/mod.rs)
- [CubeMaster/Makefile](CubeMaster/Makefile)
- [CubeMaster/pkg/base/queueworker/queue_test.go](CubeMaster/pkg/base/queueworker/queue_test.go)
- [CubeMaster/pkg/base/recov/runtime_test.go](CubeMaster/pkg/base/recov/runtime_test.go)
- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go](CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go](CubeMaster/pkg/service/httpservice/cube/snapshot_test.go)
- [CubeMaster/pkg/service/httpservice/cube/volume_test.go](CubeMaster/pkg/service/httpservice/cube/volume_test.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go](CubeMaster/pkg/service/sandbox/hostdir_mount.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount_test.go](CubeMaster/pkg/service/sandbox/hostdir_mount_test.go)
- [CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go](CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go)
- [CubeMaster/pkg/templatecenter/job_dto.go](CubeMaster/pkg/templatecenter/job_dto.go)
- [CubeMaster/pkg/templatecenter/job_dto_test.go](CubeMaster/pkg/templatecenter/job_dto_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops.go](CubeMaster/pkg/templatecenter/snapshot_ops.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops_test.go](CubeMaster/pkg/templatecenter/snapshot_ops_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler.go](CubeMaster/pkg/templatecenter/snapshot_reconciler.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go](CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go)
- [Cubelet/Makefile](Cubelet/Makefile)
- [Cubelet/pkg/utils/resourcelock.go](Cubelet/pkg/utils/resourcelock.go)
- [Cubelet/pkg/utils/resourcelock_test.go](Cubelet/pkg/utils/resourcelock_test.go)
- [Cubelet/plugins/cube/images/plugin_test.go](Cubelet/plugins/cube/images/plugin_test.go)
- [Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go](Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go)
- [Cubelet/services/cubebox/delete_resume.go](Cubelet/services/cubebox/delete_resume.go)
- [Cubelet/services/cubebox/delete_resume_test.go](Cubelet/services/cubebox/delete_resume_test.go)
- [Cubelet/services/cubebox/events.go](Cubelet/services/cubebox/events.go)
- [Cubelet/services/cubebox/probe_test.go](Cubelet/services/cubebox/probe_test.go)
- [Cubelet/services/cubebox/release_paused_resources_test.go](Cubelet/services/cubebox/release_paused_resources_test.go)
- [Cubelet/services/cubebox/resume_reconcile_test.go](Cubelet/services/cubebox/resume_reconcile_test.go)
- [Cubelet/services/cubebox/rollback_test.go](Cubelet/services/cubebox/rollback_test.go)
- [Cubelet/services/cubebox/service.go](Cubelet/services/cubebox/service.go)
- [Cubelet/services/cubebox/service_test.go](Cubelet/services/cubebox/service_test.go)
- [Cubelet/services/cubebox/update.go](Cubelet/services/cubebox/update.go)
- [Cubelet/storage/local_test.go](Cubelet/storage/local_test.go)
- [Cubelet/storage/shell.go](Cubelet/storage/shell.go)
- [Cubelet/storage/shell_test.go](Cubelet/storage/shell_test.go)
- [pkgs/proto/services/images/v1/images_utils.go](pkgs/proto/services/images/v1/images_utils.go)
- [tests/unittest/run.sh](tests/unittest/run.sh)

</details>



The Cubelet gRPC API serves as the primary node-local control plane interface for sandbox lifecycle management, image handling, and network configuration. It is the fundamental channel through which CubeMaster, CLI tools (`cubecli`), and other management components orchestrate sandbox MicroVMs efficiently on each cluster node.

This page provides a comprehensive technical overview of the gRPC services exposed by Cubelet, detailing the **CubeBox** sandbox management service, **Images**, **Node Binary Interface (NBI)**, **Volume Plugin**, and **Garbage Collection (GC)** services. It also references the central protobuf message schema documented in `cubelet-api.md`, providing schema details and gRPC method contracts.

---

## Service Architecture & Key Interfaces

Cubelet comprises multiple discrete gRPC services, each designed for specific operational domains like sandbox lifecycle, image management, node-level maintenance, and volume plugin integrations. These services are implemented in Go, leveraging protobuf-generated interfaces.

| Service Name         | Description                                              | Protobuf Package                      | Main Proto File & Lines                                        |
|----------------------|----------------------------------------------------------|-------------------------------------|----------------------------------------------------------------|
| **CubeboxMgr**        | Sandbox lifecycle operations (CreateSandbox, DestroySandbox, ExecSandbox, CommitSandbox, AppSnapshot) | `cubelet.services.cubebox.v1`       | [Cubelet/api/services/cubebox/v1/cubebox.proto:16-51]()             |
| **Images**            | Image management (pull, list, destroy, volume utilities) | `cubelet.services.images.v1`         | [Cubelet/api/services/images/v1/images.proto:14-36]()               |
| **CubeLet (NBI)**     | Node Binary Interface: Host init and administrative tasks | `cubelet.services.nbi.v1`            | [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()             |
| **VolumePlugin**      | RPC storage plugin interface for attach/detach calls     | `cubelet.services.volumeplugin.v1`  | [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]() |

### gRPC Service Registration & Implementation Mapping

Cubelet’s main gRPC server registers each service using generated registration functions linking the protocol definition to the concrete Go server implementations.

```mermaid
graph TD
    subgraph "gRPC Service Interfaces"
        CubeboxMgr["CubeboxMgrServer"]
        ImagesSvc["ImagesServer"]
        NBISvc["CubeLetServer (NBI)"]
        VolPlugin["VolumePluginServiceServer"]
    end

    subgraph "Register Functions"
        RegCubebox["RegisterCubeboxMgrServer()"]
        RegImages["RegisterImagesServer()"]
        RegNBI["RegisterCubeLetServer()"]
        RegVolPlugin["RegisterVolumePluginServiceServer()"]
    end

    CubeboxMgr --> RegCubebox
    ImagesSvc --> RegImages
    NBISvc --> RegNBI
    VolPlugin --> RegVolPlugin

    subgraph "Cubelet Runtime gRPC Server"
        RuntimeServer["Cubelet gRPC Server Implementation"]
    end

    RegCubebox -.-> RuntimeServer
    RegImages -.-> RuntimeServer
    RegNBI -.-> RuntimeServer
    RegVolPlugin -.-> RuntimeServer
```

This registration enables CubeMaster and other clients to invoke node-local sandbox operations through these well-defined RPCs.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:16-51]()  
- [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:113-122]()  

---

## CubeBox Service (`CubeboxMgr`)

The **CubeboxMgr** service is Cubelet’s core sandbox lifecycle management API. It manages MicroVM sandbox states—from creation, command execution inside sandboxes, snapshotting (commit), application-specific snapshots, to destruction.

### Primary RPC Methods

| RPC Method           | Description                                                  | Request Type                     | Notes/Comments                                                                         |
|----------------------|--------------------------------------------------------------|---------------------------------|----------------------------------------------------------------------------------------|
| `Create`             | Create and start a sandbox instance                           | `RunCubeSandboxRequest`          | Accepts detailed sandbox specs. [cubebox.proto:16]()                                  |
| `Destroy`            | Tear down sandbox and clean resources                         | `DestroyCubeSandboxRequest`      | Graceful shutdown, resource release. [cubebox.proto:17]()                            |
| `Exec`               | Execute commands or attach to a running sandbox               | `ExecCubeSandboxRequest`         | Exec attach support for runtime exec. [cubebox.proto:20]()                           |
| `AppSnapshot`        | App snapshot lifecycle: create, snapshot backup, destroy     | `AppSnapshotRequest`             | Orchestrates app-related snapshots. [cubebox.proto:25]()                             |
| `CommitSandbox`      | Commit sandbox writable layer snapshot                        | `CommitSandboxRequest`           | Persist sandbox state as a new template snapshot. [cubebox.proto:27]()               |
| `RollbackSandbox`    | Rollback sandbox to prior committed snapshot                  | `RollbackSandboxRequest`         | Restore sandbox writable layer. [cubebox.proto:29]()                                 |
| `List`               | List sandboxes with optional filters                          | `ListCubeSandboxRequest`         | Used by CubeMaster for caching and discovery. [cubebox.proto:18]()                   |

### Data Flow: Sandbox Listing & Discovery

The `List` RPC is frequently used by CubeMaster to aggregate node-local sandbox state for scheduling and status display.

```mermaid
sequenceDiagram
    participant CubeMaster as "CubeMaster (sandbox_list.go)"
    participant CubeletSvc as "Cubelet CubeboxMgr.List RPC"
    participant Store as "cubeboxstore (BoltDB storage)"
    participant Cache as "Local cache in CubeMaster"

    CubeMaster->>CubeletSvc: ListCubeSandboxRequest(filter=LabelSelector)
    CubeletSvc->>Store: Query sandbox records with filter
    Store-->>CubeletSvc: Return matching sandbox entries
    CubeletSvc-->>CubeMaster: ListCubeSandboxResponse(items)
    CubeMaster->>Cache: Cache sandbox info by SandboxID & NodeIP
```

This flow supports distributed sandbox state visibility and efficient scheduling decisions.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:18-18]()  
- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go:38-91]()  

---

## Images Service

The **Images** service exposes node-local container image management capabilities to pull, list, and manage sandbox base images and volume images.

### Key Responsibilities

- Pulling OCI or engine-compatible images from registries, supporting authentication.
- Listing local images to inform scheduling and lifecycle decisions.
- Removing unwanted images to reclaim storage.
- Utility volume functions to assist volume/image integration.

| RPC Method       | Description                                              |
|------------------|----------------------------------------------------------|
| `CreateImage`    | Pull or prepare an image, optionally forcing pull policy |
| `ListImages`     | List local images metadata                                |
| `DestroyImage`   | Remove specific image blobs and metadata                  |
| `VolumeUtils`    | Utility operations on image volumes                       |

The protobuf messages and RPC contracts for image operations are defined in [images.proto](Cubelet/api/services/images/v1/images.proto:14-36) under the `cubelet.services.images.v1` package.

**Sources:**  
- [Cubelet/api/services/images/v1/images.proto:14-36]()  

---

## Node Binary Interface (NBI) Service

The **CubeLet (NBI)** service covers node-level operations that require privileged host access, mostly about node initialization and cluster health maintenance.

### Key RPCs

- **`InitHost`**: Fully cleans the node from all sandbox containers, and resets containerd metadata as part of node preparation or recovery [cubelet_api.proto:16-16].

This service is intended as a powerful admin tool for node maintenance workflows during startup or repair scenarios.

**Sources:**  
- [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()  

---

## Volume Plugin Service

The **VolumePluginService** enables external RPC volume plugins to be called directly by Cubelet for volume lifecycle management. This replaces the traditional exec-based plugin model with an RPC approach.

| RPC Method | Description |
|------------|-------------|
| `Attach`   | Attach and provision a storage volume to the host, returning metadata [volumeplugin_grpc.pb.go:37-40] |
| `Detach`   | Detach and cleanup a previously attached storage volume [volumeplugin_grpc.pb.go:41-42] |

This RPC-driven plugin approach offers more control and flexibility for integrating third-party or custom storage solutions in the Cubelet lifecycle.

**Sources:**  
- [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]()  

---

## Garbage Collection (GC) & Storage Services

Cubelet includes special RPC calls for managing orphan storage files and inspecting node-local storage health:

| RPC Method                  | Description                                                             |
|-----------------------------|-------------------------------------------------------------------------|
| `GetStorageMetrics`         | Returns internal `cubecow` storage pool metrics for monitoring          |
| `InspectStorageVolumes`     | Lists detailed sandbox volume records, performing device path re-resolution |
| `CleanupOrphanStorageFiles` | Scans and deletes unused storage files to reclaim space and prevent leak |

These calls are part of the cubebox service and complement sandbox lifecycle by keeping storage consistent and performant.

**Sources:**  
- [Cubelet/api/services/cubebox/v1/cubebox.proto:41-50]()  

---

## Protobuf Message Schema & Documentation

To understand the gRPC message structures and schema details, refer to the auto-generated documentation file `cubelet-api.md`. It documents all messages including:

- **RunCubeSandboxRequest and related types**, which encapsulate container configs, networks, volumes, and annotations.
- **VolumeSource** types supporting host directories, empty dirs, and sandbox-level path volumes.
- **ContainerConfig** with fields for security, sysctls, resources, mounts, and lifecycle hooks.
- **Snapshot and commit requests** and responses for persistent sandbox state.
- **Annotations and metadata** conventions used inside request objects.

Example excerpt location for container-related message documentation: [Cubelet/doc/cubelet-api.md:15-45]().

**Sources:**  
- [Cubelet/doc/cubelet-api.md:1-100]()  
- [Cubelet/api/services/cubebox/v1/cubebox.pb.go:30-60]()


---

# Summary

Cubelet's gRPC API provides a multi-service architecture supporting sandbox lifecycle management (**CubeBox**), image operations, node-level privileged tasks (NBI), volume plugin lifecycle handling, and garbage collection. These services expose fine-grained control and high integration with CubeMaster and the cluster ecosystem, enabling efficient MicroVM management, reproducible snapshots, and robust node local storage handling.

---

# References and Sources

- CubeBox service protobuf: [Cubelet/api/services/cubebox/v1/cubebox.proto:15-51]()
- Images service protobuf: [Cubelet/api/services/images/v1/images.proto:14-36]()
- NBI service protobuf: [Cubelet/api/services/nbi/v1/cubelet_api.proto:14-22]()
- Volume Plugin service protobuf: [Cubelet/api/services/volumeplugin/v1/volumeplugin_grpc.pb.go:33-43]()
- CubeBox Go service implementation: [Cubelet/services/cubebox/service.go:33-125]()
- CubeBox update handler: [Cubelet/services/cubebox/update.go:33-125]()
- HostDir mount injection: [CubeMaster/pkg/service/sandbox/hostdir_mount.go:29-130]()
- Snapshot handling and tests: [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go:31-96]()
- Protobuf message schema docs: [Cubelet/doc/cubelet-api.md:1-100]()

---

This technical page should fully inform developers and integrators on Cubelet's gRPC interface design, data flow, RPC contracts, and message schema for robust node-local sandbox management within CubeSandbox.

---

# Page: CubeShim — containerd Shim v2 Bridge

# CubeShim — containerd Shim v2 Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeShim/docs/shimapi/README.md](CubeShim/docs/shimapi/README.md)
- [CubeShim/docs/shimapi/rollback-snapshot.md](CubeShim/docs/shimapi/rollback-snapshot.md)
- [CubeShim/shim/src/common/utils.rs](CubeShim/shim/src/common/utils.rs)
- [CubeShim/shim/src/container/exec.rs](CubeShim/shim/src/container/exec.rs)
- [CubeShim/shim/src/container/mod.rs](CubeShim/shim/src/container/mod.rs)
- [CubeShim/shim/src/hypervisor/config.rs](CubeShim/shim/src/hypervisor/config.rs)
- [CubeShim/shim/src/hypervisor/cube_hypervisor.rs](CubeShim/shim/src/hypervisor/cube_hypervisor.rs)
- [CubeShim/shim/src/sandbox/config.rs](CubeShim/shim/src/sandbox/config.rs)
- [CubeShim/shim/src/sandbox/pmem.rs](CubeShim/shim/src/sandbox/pmem.rs)
- [CubeShim/shim/src/sandbox/sb.rs](CubeShim/shim/src/sandbox/sb.rs)
- [CubeShim/shim/src/service/srv.rs](CubeShim/shim/src/service/srv.rs)
- [CubeShim/shim/src/service/update_ext.rs](CubeShim/shim/src/service/update_ext.rs)
- [CubeShim/shim/src/snapshot/mod.rs](CubeShim/shim/src/snapshot/mod.rs)
- [Cubelet/cmd/cubecli/commands/cubebox/logs.go](Cubelet/cmd/cubecli/commands/cubebox/logs.go)
- [Cubelet/cmd/cubecli/commands/cubebox/logs_test.go](Cubelet/cmd/cubecli/commands/cubebox/logs_test.go)
- [Cubelet/pkg/sandboxlog/sandboxlog.go](Cubelet/pkg/sandboxlog/sandboxlog.go)
- [agent/rustjail/src/process.rs](agent/rustjail/src/process.rs)
- [agent/src/rpc.rs](agent/src/rpc.rs)

</details>



CubeShim is a high-performance Rust implementation of the **containerd Runtime V2 (Shim v2)** interface. It acts as the critical translation layer bridging `containerd` to CubeSandbox's KVM MicroVMs, enabling containerd to manage MicroVM-backed sandboxes transparently.

---

## 1. Purpose and Scope

CubeShim implements the containerd Shim v2 API in Rust as the runtime bridge to CubeSandbox MicroVMs. It:

- Presents an OCI container interface to containerd while managing KVM VM lifecycles internally.
- Uses `ttrpc` over AF_VSOCK to communicate with the in-guest `cube-agent`.
- Provides lifecycle, IO, and event management for MicroVM containers.
- Supports VM snapshot/restore operations facilitated by the `snapshot` module and hypervisor bindings.
- Implements Protobuf-generated Rust types for API compatibility across shim, agent, and containerd.

---

## 2. Architecture and Data Flow

CubeShim comprises the following key components:

- **Shim Service (`containerd-shim-cube-rs`)**: A per-sandbox long-lived Rust process implementing the containerd shim API to manage MicroVM lifecycles and container operations.
- **Sandbox (`SandBox`)**: Core logical object representing a MicroVM sandbox, encapsulating the VM state, container states, and communication endpoints.
- **Container and Exec modules**: Manage container processes inside the sandbox with support for exec, IO forwarding, and lifecycle handling.
- **Hypervisor bridge (`CubeHypervisor`)**: Wraps the underlying cube-hypervisor VMM interface to manage VM lifecycle operations (create, boot, pause, snapshot, restore).
- **Snapshot module**: Coordinates VM snapshotting and rollback semantics via hypervisor APIs.
- **CLI helper (`cube-runtime`)**: Command-line front end assisting with runtime and snapshot operations.
- **ttrpc communication**: Uses `ttrpc` (a lightweight variant of gRPC optimized for containerd) over AF_VSOCK for RPC calls with the in-guest agent.
- **Protobuf / `protoc`**: Auto-generated Rust bindings provide the API schema for shim-agent interactions.

### 2.1. Data Flow Diagram: Container Lifecycle & Shim Interaction

```mermaid
graph TD
    subgraph "Host Space"
        Containerd["containerd"]
        Shim["containerd-shim-cube-rs"]
        CH["CubeHypervisor (VMM Manager)"]
        VMM["Cloud Hypervisor (VMM Process)"]
    end

    subgraph "Guest Space (MicroVM)"
        Agent["cube-agent (PID 1)"]
        UserProc["User Process (OCI Container)"]
    end

    Containerd -->|Shim v2 API (ttrpc)| Shim
    Shim -->|"ch: Arc<Mutex<CH>>"| CH
    CH -->|"launch_vmm()"| VMM
    Shim -->|"ttrpc over vsock"| Agent
    Agent -->|"rustjail/OCI"| UserProc

    classDef code font-family:monospace;
    class CH,Agent code;
```

- The `containerd` daemon invokes CubeShim using containerd Shim v2 API endpoints.
- CubeShim controls MicroVM lifecycle using the `CubeHypervisor` abstraction wrapping Cloud Hypervisor [CubeShim/shim/src/sandbox/sb.rs:89-108]().
- Shim communicates with the in-VM `cube-agent` daemon over `ttrpc` through AF_VSOCK sockets [CubeShim/shim/src/sandbox/sb.rs:196-203]().
- Inside the MicroVM, the `cube-agent` uses `rustjail` to run OCI container processes [agent/rustjail/src/container.rs:211-225]().

---

## 3. Shim v2 API Implementation

CubeShim implements containerd's Shim v2 protocol, including sandbox and container lifecycle management, event forwarding, and IO.

### 3.1. Sandbox Management: `SandBox` Struct

- `SandBox` is the core struct managing the VM lifecycle and container states [CubeShim/shim/src/sandbox/sb.rs:61-120]().

- **Initialization**: 
  - Parses the OCI `Spec` and annotation map to configure sandbox behavior, such as snapshot mode or normal VM creation [CubeShim/shim/src/sandbox/sb.rs:165-190]().
  - Initializes the `CubeHypervisor` instance that controls the VM lifecycle [CubeShim/shim/src/sandbox/sb.rs:89-108]().
  
- **State Management**:
  - Tracks logical states like `Normal`, `Paused`, `Exited` [CubeShim/shim/src/sandbox/sb.rs:53-58]().
  - Supports snapshot-related flags to detect if the sandbox is being started from a snapshot or pause resume [CubeShim/shim/src/sandbox/sb.rs:120-160]().

- **Agent Connectivity**:
  - Maintains async `ttrpc` clients to the `cube-agent` for RPC calls.
  - Uses Tokio channels to forward shim events back to containerd (`tx_containerd`) [CubeShim/shim/src/sandbox/sb.rs:73, 107-114]().

### 3.2. Container and Exec Subsystems

- Containers are managed via `Container` and `ContainerMgr` types [CubeShim/shim/src/container/mod.rs:5-10]().

- **Log Forwarding and Serialization**:
  - `LogForwardHandle` uses an asynchronous semaphore to serialize start/stop of log forwarding across container clones, avoiding race conditions during pause/resume cycles [CubeShim/shim/src/container/mod.rs:58-130]().

- **Exec Command I/O Relay**:
  - The `Exec` struct handles forwarding of `stdin`, `stdout`, and `stderr` streams between host FIFOs and guest vsock streams using `ttrpc` calls [CubeShim/shim/src/container/exec.rs:18-70]().
  - For the init process (init container with empty exec ID), `start_log_forward` creates dedicated forwarding tasks for stdout/stderr.
  - Exec forwards stdin data by reading host FIFO and writing to the agent's `WriteStream` endpoint [CubeShim/shim/src/container/exec.rs:43-170]().

### 3.3. Event Forwarding

- Shim forwards container lifecycle events such as `TaskExit` and `TaskOOM` from the `cube-agent` to `containerd` asynchronously via the `tx_containerd` Tokio channel [CubeShim/shim/src/sandbox/sb.rs:73]().

---

## 4. Snapshot and Rollback Support

CubeShim provides advanced snapshot and rollback capabilities for MicroVMs coordinated with Cubelet.

### 4.1. Snapshot Modes

- Supports **App Snapshot** flows, detected through specific annotations such as `ANNO_APP_SNAPSHOT_CREATE` and `ANNO_APP_SNAPSHOT_RESTORE` [CubeShim/shim/src/sandbox/sb.rs:123-129]().

- On restore, it verifies the presence of a memory volume URL annotation to ensure correct memory state loading [CubeShim/shim/src/sandbox/sb.rs:175-190]().

- For pause/resume or runtime snapshot restore, shim reconnects virtio-fs mounts on the host side without remounting inside the guest to avoid conflicts [CubeShim/shim/src/sandbox/sb.rs:133-146]().

### 4.2. Rollback Snapshot Implementation

- The extended update logic supports rollback operations driven by shim API annotations like `cube.shimapi.update.action` with JSON encoded `RollbackRestoreConfig` [CubeShim/shim/src/service/update_ext.rs:136-174]().

- Rollback involves cleanly pausing the sandbox, disconnecting the agent, deleting the current VM, and restoring from the specified snapshot via the hypervisor [CubeShim/shim/src/service/update_ext.rs:144-174]().

---

## 5. CubeHypervisor — Hypervisor Lifecycle Wrapper

- `CubeHypervisor` wraps the `cube_hypervisor` Rust API, providing async methods to launch, boot, pause, resume, snapshot, restore, and remove VM instances [CubeShim/shim/src/hypervisor/cube_hypervisor.rs:44-186]().

- It performs Seccomp setup, event subscription via channels, and translates shim-level configs into VMM configs.

- Primary exposed async operations include `launch_vmm()`, `create_vm()`, `boot_vm()`, `snapshot_vm()`, `pause_vm()`, `resume_vm()`, and `restore_vm()`.

- The shim holds a shared mutex-wrapped `CubeHypervisor` to coordinate VMM state safely.

---

## 6. ttrpc and Protobuf Code Generation

- CubeShim uses Protobuf definitions compiled via the `protoc` crate into Rust modules for `agent`, `agent_ttrpc`, `health`, and `health_ttrpc` [CubeShim/shim/src/sandbox/sb.rs:21]().

- `ttrpc` provides a lightweight, high-performance RPC channel over the AF_VSOCK socket to the in-guest agent.

- Context handling with timeouts (typically 3 seconds) manages RPC deadlines in shim operations [CubeShim/shim/src/sandbox/sb.rs:107]().

- Shim forwards `Event` messages and container lifecycle updates to `containerd` via Tokio channels.

---

## 7. cube-runtime CLI Helper and Logging

- The `cube-runtime` CLI tool provides commands for snapshot and sandbox management that interface with CubeShim [CubeShim/shim/src/snapshot/cmd.rs - not shown in excerpts].

- CubeShim creates and manages sandbox log files at `/data/cubelet/log/<sandbox_id>/stdout` and `stderr` accessible by `cube-runtime` and `cubecli` [CubeShim/shim/src/container/mod.rs:138-164]().

- Log forwarding coordinates between shim, guest agent, and CLI tool to provide real-time container output streaming.

---

## 8. Key Annotations and Configuration Mapping

The shim parses OCI annotations to configure sandbox, VM, and container behavior. Some key annotations:

| Annotation Key | Purpose | Description |
|---|---|---|
| `cube.sandbox.dns` (`ANNO_SANDBOX_DNS`) | Guest DNS config | Passes DNS settings to guest agent for network setup [CubeShim/shim/src/sandbox/sb.rs:49]()|
| `cube.master.enable_ivshmem` (`ANNO_ENABLE_IVSHMEM`) | Enable ivshmem | Enables shared memory region for inter-VM communication [CubeShim/shim/src/sandbox/sb.rs:50]()|
| `cube.container.log_forwarding` (`ANNO_CONTAINER_LOG_FORWARDING`) | Enable log forwarding | Requests agent to forward container process IO over vsock [agent/rustjail/src/process.rs:88-92]()|
| `cube.container.custom_file` (`ANNO_CONTAINER_CUSTOM_FILE`) | Guest file injection | Forwards custom files into guest rootfs mount [CubeShim/shim/src/container/mod.rs:31]()|
| `cube.snapshot.disable` (`ANNO_SNAPSHOT_DISABLE`) | Snapshot control | Optimizes whether VM snapshot/restore flows are enabled [CubeShim/shim/src/sandbox/config.rs]()|
| `cube.vmmres` (`ANNO_VM_RES`) | VM resources | Specifies VM CPU/memory configuration for the hypervisor [CubeShim/shim/src/sandbox/config.rs]()|

---

## 9. Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    "Containerd Shim v2 API"["containerd Shim v2 API"] -->|Implemented by| SandBox["SandBox (shim/src/sandbox/sb.rs)"]
    SandBox -->|Manages| CubeHypervisor["CubeHypervisor (shim/src/hypervisor/cube_hypervisor.rs)"]
    CubeHypervisor -->|Controls| VMM["Cloud Hypervisor VMM"]

    SandBox -->|Manages| Containers["Container (shim/src/container/mod.rs)"]
    Containers -->|Exec IO| Exec["Exec (shim/src/container/exec.rs)"]

    SandBox -->|RPC over vsock| Agent["cube-agent (in-guest ttrpc)"]

    SandBox -.->|Event/*Signal*/| Containerd["containerd"]

    Agent -->|OCI Runtime| UserProc["User Process (rustjail)"]
```

---

## 10. Summary Diagram: ttrpc Communication and Log Forwarding

```mermaid
graph LR
    HostFIFO["Host FIFO (stdin/stdout)"] --> ExecForward["Exec::forward_std() (shim/src/container/exec.rs)"]
    ExecForward -->|ttrpc| AgentRPC["agent_ttrpc::AgentServiceClient"]
    AgentRPC <-->|vsock| AgentSrv["cube-agent (ttrpc server)"]
    AgentSrv --> ProcessIO["Process stdio pipes"]

    ExecForward -.->|Serialized by| LogForwardHandle["LogForwardHandle (shim/src/container/mod.rs)"]
```

---

# References and Sources

- [CubeShim/shim/src/sandbox/sb.rs:1-192]()
- [CubeShim/shim/src/container/mod.rs:1-164]()
- [CubeShim/shim/src/container/exec.rs:1-222]()
- [agent/rustjail/src/process.rs:1-217]()
- [CubeShim/shim/src/hypervisor/cube_hypervisor.rs:1-186]()
- [CubeShim/shim/src/service/update_ext.rs:1-174]()
- [CubeShim/shim/src/snapshot/mod.rs:1-215]()
- [CubeShim/shim/src/sandbox/config.rs:1-178]()

---

# Page: Hypervisor — KVM MicroVM Manager

# Hypervisor — KVM MicroVM Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeShim/Cargo.lock](CubeShim/Cargo.lock)
- [CubeShim/shim/Cargo.toml](CubeShim/shim/Cargo.toml)
- [agent/Cargo.lock](agent/Cargo.lock)
- [agent/Cargo.toml](agent/Cargo.toml)
- [agent/libs/Cargo.lock](agent/libs/Cargo.lock)
- [hypervisor/Cargo.lock](hypervisor/Cargo.lock)
- [hypervisor/Cargo.toml](hypervisor/Cargo.toml)
- [hypervisor/arch/src/aarch64/layout.rs](hypervisor/arch/src/aarch64/layout.rs)
- [hypervisor/devices/src/legacy/gpio_pl061.rs](hypervisor/devices/src/legacy/gpio_pl061.rs)
- [hypervisor/devices/src/legacy/mod.rs](hypervisor/devices/src/legacy/mod.rs)
- [hypervisor/devices/src/legacy/uart_pl011.rs](hypervisor/devices/src/legacy/uart_pl011.rs)
- [hypervisor/hypervisor/Cargo.toml](hypervisor/hypervisor/Cargo.toml)
- [hypervisor/hypervisor/src/kvm/aarch64/gic/dist_regs.rs](hypervisor/hypervisor/src/kvm/aarch64/gic/dist_regs.rs)
- [hypervisor/hypervisor/src/kvm/aarch64/gic/icc_regs.rs](hypervisor/hypervisor/src/kvm/aarch64/gic/icc_regs.rs)
- [hypervisor/hypervisor/src/kvm/aarch64/gic/mod.rs](hypervisor/hypervisor/src/kvm/aarch64/gic/mod.rs)
- [hypervisor/hypervisor/src/kvm/aarch64/gic/redist_regs.rs](hypervisor/hypervisor/src/kvm/aarch64/gic/redist_regs.rs)
- [hypervisor/hypervisor/src/kvm/mod.rs](hypervisor/hypervisor/src/kvm/mod.rs)
- [hypervisor/net_util/Cargo.toml](hypervisor/net_util/Cargo.toml)
- [hypervisor/net_util/src/open_tap.rs](hypervisor/net_util/src/open_tap.rs)
- [hypervisor/net_util/src/queue_pair.rs](hypervisor/net_util/src/queue_pair.rs)
- [hypervisor/rate_limiter/Cargo.toml](hypervisor/rate_limiter/Cargo.toml)
- [hypervisor/scripts/run_integration_tests_x86_64.sh](hypervisor/scripts/run_integration_tests_x86_64.sh)
- [hypervisor/scripts/test-util.sh](hypervisor/scripts/test-util.sh)
- [hypervisor/src/main.rs](hypervisor/src/main.rs)
- [hypervisor/test_infra/src/lib.rs](hypervisor/test_infra/src/lib.rs)
- [hypervisor/tests/integration.rs](hypervisor/tests/integration.rs)
- [hypervisor/vhost_user_block/Cargo.toml](hypervisor/vhost_user_block/Cargo.toml)
- [hypervisor/vhost_user_net/Cargo.toml](hypervisor/vhost_user_net/Cargo.toml)
- [hypervisor/vhost_user_net/src/lib.rs](hypervisor/vhost_user_net/src/lib.rs)
- [hypervisor/virtio-devices/src/block.rs](hypervisor/virtio-devices/src/block.rs)
- [hypervisor/virtio-devices/src/device.rs](hypervisor/virtio-devices/src/device.rs)
- [hypervisor/virtio-devices/src/epoll_helper.rs](hypervisor/virtio-devices/src/epoll_helper.rs)
- [hypervisor/virtio-devices/src/fs.rs](hypervisor/virtio-devices/src/fs.rs)
- [hypervisor/virtio-devices/src/mem.rs](hypervisor/virtio-devices/src/mem.rs)
- [hypervisor/virtio-devices/src/net.rs](hypervisor/virtio-devices/src/net.rs)
- [hypervisor/virtio-devices/src/pmem.rs](hypervisor/virtio-devices/src/pmem.rs)
- [hypervisor/virtio-devices/src/seccomp_filters.rs](hypervisor/virtio-devices/src/seccomp_filters.rs)
- [hypervisor/virtio-devices/src/transport/pci_device.rs](hypervisor/virtio-devices/src/transport/pci_device.rs)
- [hypervisor/virtiofsd/Cargo.toml](hypervisor/virtiofsd/Cargo.toml)
- [hypervisor/virtiofsd/src/passthrough/device_state/mod.rs](hypervisor/virtiofsd/src/passthrough/device_state/mod.rs)
- [hypervisor/virtiofsd/src/passthrough/util.rs](hypervisor/virtiofsd/src/passthrough/util.rs)
- [hypervisor/vmm/src/acpi.rs](hypervisor/vmm/src/acpi.rs)
- [hypervisor/vmm/src/config.rs](hypervisor/vmm/src/config.rs)
- [hypervisor/vmm/src/cpu.rs](hypervisor/vmm/src/cpu.rs)
- [hypervisor/vmm/src/device_manager.rs](hypervisor/vmm/src/device_manager.rs)
- [hypervisor/vmm/src/memory_manager.rs](hypervisor/vmm/src/memory_manager.rs)
- [hypervisor/vmm/src/pagemap_anon.rs](hypervisor/vmm/src/pagemap_anon.rs)
- [hypervisor/vmm/src/seccomp_filters.rs](hypervisor/vmm/src/seccomp_filters.rs)
- [hypervisor/vmm/src/soft_dirty.rs](hypervisor/vmm/src/soft_dirty.rs)
- [hypervisor/vmm/src/vm.rs](hypervisor/vmm/src/vm.rs)

</details>



The CubeSandbox Hypervisor layer operates as a specialized Virtual Machine Monitor (VMM) based on a Rust fork of **Cloud Hypervisor**. It leverages the Linux Kernel Virtual Machine (KVM) interface to run minimal MicroVMs, optimized for fast boot, efficient device emulation, and resource isolation specifically tailored for the CubeSandbox cloud-native microVM ecosystem.

This section details the hypervisor's architecture, its core VMM components found primarily in the `vmm/` and `hypervisor/` Rust crates, device model implementations (virtio), sophisticated CPU and memory management, PCI/ACPI subsystems, VM migration support, the integrated virtiofsd file sharing daemon, custom kernel build pipeline, and comprehensive integration tests.

---

## 1. Architectural Overview

CubeSandbox’s hypervisor is designed as a layered architecture of Rust crates:

| Crate / Component               | Description                                                                                                  |
|--------------------------------|--------------------------------------------------------------------------------------------------------------|
| **`vmm` crate**                | The core Virtual Machine Manager. It manages VM lifecycle, CPU and memory managers, device managers, migration, snapshotting, integration tests, and kernel loading. |
| **`hypervisor` crate**         | Provides hardware abstraction around KVM, including vCPU execution, interrupt controller setup, memory handling. |
| **`virtio-devices` crate**     | Implements virtio device models: network, block, filesystem, pmem, vsock, etc., following virtio specifications with async-friendly APIs. |
| **`virtiofsd`**                | A user-space FUSE daemon, implemented in Rust, integrated as the virtio-fs backend providing high performance file sharing between host and guest. |
| **`vhost-user_*` crates**      | Separate vhost-user backends for network and block device offloading.                                        |

### VM Startup and Main Components Interaction

The VM lifecycle is coordinated by the central `vmm::Vmm` struct, which consumes a configuration (`vmm::vm_config::VmConfig`). It creates the hypervisor backend (via `hypervisor::kvm::Kvm`), sets up guest memory and vCPUs (`vmm::cpu::CpuManager`), instantiates devices using `vmm::device_manager::DeviceManager`, and runs the VM vCPU loop.

```mermaid
graph TD
    subgraph "Host Space (Rust Hypervisor Layer)"
        VMM["vmm::Vmm::new()"]
        VM_CONFIG["vmm::vm_config::VmConfig"]
        KVM_BACKEND["hypervisor::kvm::Kvm::new()"]
        MEMORY["vmm::memory_manager::MemoryManager"]
        CPU["vmm::cpu::CpuManager::create_vcpus()"]
        DEVICES["vmm::device_manager::DeviceManager"]
        VCPU_RUN["vmm::cpu::Vcpu::run() Loop"]

        VMM --> VM_CONFIG
        VMM --> KVM_BACKEND
        KVM_BACKEND --> MEMORY
        MEMORY --> CPU
        CPU --> DEVICES
        DEVICES --> VCPU_RUN
    end

    subgraph "Guest Space"
        GUEST_KERNEL["Guest Kernel: vmlinux (EntryPoint)"]
        VIRTIO_PROBE["Virtio Device Initialization"]
        CUBE_AGENT["cube-agent (PID 1 Init Agent)"]
    end

    VCPU_RUN --> GUEST_KERNEL
    GUEST_KERNEL --> VIRTIO_PROBE
    VIRTIO_PROBE --> CUBE_AGENT

    VCPU_RUN -- "Exit MMIO/IO" --> DEVICES
```

**Sources:**  
- VM config & VMM entry: [hypervisor/vmm/src/cpu.rs:20-60]()  
- Device Manager: [hypervisor/vmm/src/device_manager.rs:12-200]()  
- Memory Manager: [hypervisor/vmm/src/memory_manager.rs:1-204]()  
- Integration tests setup (kernel cmdline): [hypervisor/tests/integration.rs:78-79]()  

---

## 2. CPU and Memory Management

### CPU Manager (`vmm/src/cpu.rs`)

The `CpuManager` handles vCPU lifecycle, creation, and run loops. It creates virtual CPUs according to the configuration (`CpusConfig`), supports CPU snapshot/restore for migration, and manages the virtualization exits. It interacts closely with the `hypervisor` crate for KVM vCPU execution and state saving.

- Key concepts:
  - `Vcpu::run()` enters the VM and handles exits.
  - vCPU configuration and CPUID setup are abstracted for architecture differences (x86_64, aarch64).
  - Supports guest debugging features if enabled.

### Memory Manager (`vmm/src/memory_manager.rs`)

Manages guest memory regions, hotplug of memory zones, and snapshotting of guest memory state.

- Uses `GuestMemoryMmap` abstraction for guest physical address space.
- Handles memory snapshot persistence, including integration with incremental soft-dirty tracking to efficiently migrate and snapshot memory.
- Supports NUMA-aware allocations and protection flags using KVM APIs.
- Generates ACPI memory tables to inform the guest OS of memory layout.

```mermaid
graph LR
    MemoryManager -- manages --> GuestMemoryMmap
    MemoryManager -- snapshots --> MemorySnapshotFile
    MemoryManager -- hotplug --> MemoryZoneConfig

    subgraph SoftDirty Tracking
        FilterAnonSoftDirty -- probe & clear --> MemoryManager
    end
```

**Sources:**  
- CPU manager detailed error handling and state: [hypervisor/vmm/src/cpu.rs:104-172]()  
- Memory snapshot management: [hypervisor/vmm/src/memory_manager.rs:69-127]()  
- ACPI memory table size constant: [hypervisor/vmm/src/memory_manager.rs:63-63]()  

---

## 3. Virtio Device Model

The hypervisor implements a comprehensive virtio device model to provide paravirtualized virtual devices for guest communication.

### Trait `VirtioDevice` (`virtio-devices/src/device.rs`)

All virtio devices implement the `VirtioDevice` trait, which defines lifecycle methods including:

- `device_type()`: returns the device type for virtio device enumeration.
- `queue_max_sizes()`: describes maximum supported queue sizes.
- `features()` / `ack_features()`: capability bit negotiation.
- `activate()`: start device emulation with guest memory, interrupt callbacks, and virtqueues.
- `reset()`, `shutdown()`, and configuration space access APIs.

### Key Virtio Device Implementations

| Device           | Location/Entity                         | Functionality                                 |
|------------------|---------------------------------------|-----------------------------------------------|
| `virtio-net`     | `virtio_devices::net::Net`             | Network device exposing TAP interfaces, multi-queue support, packet transmission/reception. |
| `virtio-blk`     | `virtio_devices::block::Block`         | Block device abstraction for disk image IO.  |
| `virtio-fs`      | `virtio_devices::fs::Fs`               | High performance shared filesystem via virtio-fs protocol. Uses integrated `virtiofsd` as FUSE backend. |
| `virtio-pmem`    | `virtio_devices::pmem::Pmem`           | Persistent memory block device for fast cache or readonly data. |
| `virtio-vsock`   | `virtio_devices::vsock::Vsock`         | VM socket interface for communication with cube-agent via vsock and ttrpc. |

### Example: `virtio-net` Epoll Handler (`virtio-devices/src/net.rs`)

Packet IO is event-driven via epoll on the host side:

- `NetEpollHandler` manages RX and TX queues for virtio-net.
- Uses callbacks to guest interrupt controller through `VirtioInterrupt`.
- Supports control queues for runtime configuration.

```mermaid
graph LR
    VirtioNet["virtio_devices::net::Net"]
    NetEpollHandler["NetEpollHandler"]
    GuestMemory["GuestMemoryMmap"]
    VirtioInterrupt["VirtioInterrupt (Signal to guest)"]
    TapDevice["net_util::Tap"]

    VirtioNet --> NetEpollHandler
    NetEpollHandler --> GuestMemory
    NetEpollHandler --> VirtioInterrupt
    NetEpollHandler --> TapDevice
```

**Sources:**  
- Trait and devices: [hypervisor/virtio-devices/src/device.rs:74-180]()  
- virtio-net handler: [hypervisor/virtio-devices/src/net.rs:167-183]()  
- Device Manager device creation: [hypervisor/vmm/src/device_manager.rs:140-180]()  

---

## 4. PCI and ACPI Subsystems

### PCI Configuration and Device Enumeration

- `DeviceManager` manages PCI enumeration, assigning BDF addresses for devices including virtio PCI devices.
- PCI segments are abstracted and allocated for device groups.
- Uses `PciSegment` struct and manages BAR resource assignment.

### ACPI Table Generation (`vmm/src/acpi.rs`)

- A dynamic ACPI table generator creates DSDT, FACP, MCFG, and other tables describing the platform topology.
- Uses the `acpi_tables` crate to build AML bytecode.
- CPU and memory managers append their AML objects to describe processor and memory nodes to guest firmware.
- These tables are mapped to guest memory and exposed via ACPI MMIO regions.

```mermaid
graph TD
    DeviceManager --> PCI_Segment
    CPUManager --> ACPI_AML
    MemoryManager --> ACPI_AML
    ACPI_Generator["create_acpi_tables()"] --> DSDT["create_dsdt_table()"]
    ACPI_Generator --> FACP["create_facp_table()"]
    ACPI_Generator --> MCFG["create_mcfg_table()"]

    DSDT --> ACPI_BYTECODE
    ACPI_BYTECODE --> GuestFirmware
```

**Sources:**  
- PCI: [hypervisor/vmm/src/device_manager.rs:16-26]()  
- ACPI size constants: [hypervisor/vmm/src/memory_manager.rs:63-63](), [hypervisor/vmm/src/cpu.rs:102-102]()  
- ACPI table creation (from integration tests references)  

---

## 5. VM Migration and Snapshot Support

CubeSandbox provides live migration and VM snapshot features by supporting migration APIs and the `vm_migration` crate traits.

### Soft-Dirty Memory Tracking

- Supports incremental memory snapshotting using Linux's soft-dirty feature.
- Tracks memory pages dirtied since last snapshot for efficient transfer.
- Provides functions to probe kernel support and clear the soft-dirty bits.

### Snapshot File Handling

- Memory snapshots are stored in well-defined files, managed via `MemorySnapshotFile`.
- Supports both internal snapshot storage and external memory volume references.

### Migration Traits

- CPU, memory, devices implement `Migratable`, `Snapshottable`, and `Transportable` traits to support migration lifecycle.
- State sections are serialized and restored through these traits.

**Sources:**  
- Soft dirty and snapshot: [hypervisor/vmm/src/memory_manager.rs:10-50]()  
- Migration traits: [hypervisor/vmm/src/cpu.rs:80-100](), [hypervisor/vmm/src/config.rs:40-60]()  
- Integration tests show restoring and snapshotting ([hypervisor/tests/integration.rs:31-90]())  

---

## 6. Custom Linux Kernel Build Pipeline

CubeSandbox uses a custom-built Linux kernel optimized for minimal footprint and fast boot, patched for virtio-pmem and virtio-fs support.

- Base version: Linux 6.6.119, OpenCloudOS 9 variant.
- Configured for minimal drivers focusing on the paravirtualized devices enabled.
- Builds produce `vmlinux` (x86_64) or `Image` (aarch64).
- Integration test scripts download this custom kernel alongside EDK2 firmware (`CLOUDHV.fd`) and supporting binaries (`virtiofsd`).
- Kernel boot command line like `root=/dev/vda1 console=hvc0 rw systemd.journald.forward_to_console=1` used for direct boot.

```mermaid
sequenceDiagram
  participant BuildScript as "build-vm-assets.sh"
  participant KernelSource
  participant Make as "make vmlinux | Image"
  participant FirmwareFetcher as "Download EDK2 firmware"
  participant Vmlinux as "Custom kernel vmlinux binaries"

  BuildScript->>KernelSource: Fetch kernel source and patches
  KernelSource->>Make: Build kernel image
  FirmwareFetcher->>BuildScript: Download CLOUDHV.fd
  BuildScript->>Vmlinux: Produce final kernel image for VM
```

**Sources:**  
- Build script fragment and image URLs: [hypervisor/scripts/run_integration_tests_x86_64.sh:39-160]()  
- Kernel boot command line: [hypervisor/tests/integration.rs:78-79]()  

---

## 7. Integration Test Framework

The hypervisor includes robust integration tests under `hypervisor/tests/integration.rs`:

- Tests perform full VM boots using Cloud Hypervisor binaries.
- They prepare guest disk images, virtiofsd socket daemons, vhost-user block daemons.
- Perform assertions on console output to ensure VM boot correctness.
- Support for both x86_64 and aarch64 architectures with several image variants.
- Employ long-running processes and wait-timeouts to synchronize setup.

**Example: Preparing virtiofsd daemon**

```rust
fn prepare_virtiofsd(tmp_dir: &TempDir, shared_dir: &str) -> (Child, String) {
    // Starts virtiofsd with --shared-dir and --socket-path
    // Sleeps 10 seconds to allow daemon startup
}
```

**Sources:**  
- Test harness and device setup: [hypervisor/tests/integration.rs:83-140]()  
- Integration shell test script: [hypervisor/scripts/run_integration_tests_x86_64.sh:1-204]()  

---

# Summary

CubeSandbox’s hypervisor is a highly specialized, modular VMM built on a fork of Cloud Hypervisor. It provides robust CPU and memory management, rich virtio device models (network, block, fs, vsock, pmem), dynamic ACPI/PCI generation, live migration and snapshot functionality, as well as integration with virtiofsd for seamless filesystem sharing.

The integration of these components ensures extremely fast VM boot times, robust hardware isolation, and efficient handling of containerized workloads in the CubeSandbox platform — all implemented in safe, idiomatic Rust with comprehensive integration tests and a custom Linux kernel pipeline.

---

**Sources:**  
- hypervisor/vmm/src/cpu.rs  
- hypervisor/vmm/src/memory_manager.rs  
- hypervisor/vmm/src/device_manager.rs  
- hypervisor/virtio-devices/src/device.rs  
- hypervisor/virtio-devices/src/net.rs  
- hypervisor/virtio-devices/src/fs.rs  
- hypervisor/tests/integration.rs  
- hypervisor/scripts/run_integration_tests_x86_64.sh  
- hypervisor/vmm/src/config.rs

---

# Page: cube-agent — In-Guest Init Daemon

# cube-agent — In-Guest Init Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CubeShim/Cargo.lock](CubeShim/Cargo.lock)
- [CubeShim/protoc/build.rs](CubeShim/protoc/build.rs)
- [CubeShim/protoc/protos/agent.proto](CubeShim/protoc/protos/agent.proto)
- [CubeShim/protoc/src/agent.rs](CubeShim/protoc/src/agent.rs)
- [CubeShim/shim/Cargo.toml](CubeShim/shim/Cargo.toml)
- [CubeShim/shim/src/common/mod.rs](CubeShim/shim/src/common/mod.rs)
- [CubeShim/shim/src/service/task_srv.rs](CubeShim/shim/src/service/task_srv.rs)
- [agent/.cargo/config.toml](agent/.cargo/config.toml)
- [agent/Cargo.lock](agent/Cargo.lock)
- [agent/Cargo.toml](agent/Cargo.toml)
- [agent/cube/src/rootfs.rs](agent/cube/src/rootfs.rs)
- [agent/cube/src/utils.rs](agent/cube/src/utils.rs)
- [agent/libs/Cargo.lock](agent/libs/Cargo.lock)
- [agent/libs/protocols/protos/agent.proto](agent/libs/protocols/protos/agent.proto)
- [agent/rustjail/src/cgroups/fs/mod.rs](agent/rustjail/src/cgroups/fs/mod.rs)
- [agent/rustjail/src/cgroups/mock.rs](agent/rustjail/src/cgroups/mock.rs)
- [agent/rustjail/src/cgroups/mod.rs](agent/rustjail/src/cgroups/mod.rs)
- [agent/rustjail/src/container.rs](agent/rustjail/src/container.rs)
- [hypervisor/Cargo.lock](hypervisor/Cargo.lock)
- [hypervisor/hypervisor/Cargo.toml](hypervisor/hypervisor/Cargo.toml)
- [hypervisor/net_util/Cargo.toml](hypervisor/net_util/Cargo.toml)
- [hypervisor/rate_limiter/Cargo.toml](hypervisor/rate_limiter/Cargo.toml)
- [hypervisor/vhost_user_block/Cargo.toml](hypervisor/vhost_user_block/Cargo.toml)
- [hypervisor/vhost_user_net/Cargo.toml](hypervisor/vhost_user_net/Cargo.toml)
- [hypervisor/virtiofsd/Cargo.toml](hypervisor/virtiofsd/Cargo.toml)
- [tests/perf/cubebench.sh](tests/perf/cubebench.sh)
- [tests/skills/sdk-e2e-cases/REFERENCE.md](tests/skills/sdk-e2e-cases/REFERENCE.md)
- [tests/skills/sdk-e2e-cases/SKILL.md](tests/skills/sdk-e2e-cases/SKILL.md)

</details>



The `cube-agent` is a Rust-based in-guest agent derived from Kata Containers, functioning as the init daemon (PID 1) inside the CubeSandbox MicroVM guest. Its role is critical as it initializes the guest environment, manages container lifecycles according to OCI standards through the `rustjail` crate, hosts a ttrpc server over vsock for command/control, handles mounts and guest networking, and exposes telemetry metrics via `vsock-exporter`. This page provides a detailed technical deep dive into its implementation, data flows, and key components.

---

## Purpose and Scope

- Acts as the guest OS init system, becoming PID 1.
- Hosts a ttrpc (Tiny Transport RPC) server listening on vsock to communicate with CubeShim on the host.
- Manages containers runtime lifecycle through `rustjail` and OCI specifications.
- Coordinates rootfs mounting and propagation for container exec processes.
- Sets up guest networking including DNS configuration.
- Collects and exports guest metrics over vsock using `vsock-exporter`.
- Implements CubeSandbox-specific extensions in the `cube/` sub-crate.
- Embeds the `cube-init` component for guest system initialization tasks.

---

## 1. Agent Initialization and PID 1 Role

As the init process inside the guest, `cube-agent` is responsible for initializing the system environment:

- **Main Initialization:** The `main()` function (entry point) bootstraps the async runtime (`tokio`), sets up logging, and calls `setup_system()` to perform essential guest system setup. This includes mounting pseudo-filesystems like `/proc`, `/sys`, `/dev`, and ensuring container-supporting namespaces are prepared.

- **Signal Handling & Reaping:** Being PID 1, it implements orphaned child process reaping to prevent zombie processes, which is fundamental for container stability.

- **Namespace Management:** It manages Linux namespace flags and mappings (`user`, `ipc`, `pid`, `network`, `mount`, `uts`, `cgroup`) using `CloneFlags` and associated type name mappings. This ensures container isolation aligned with OCI runtime spec.

- **Mount Propagation:** The agent manages mounting propagation especially for exec lifecycle mounts that must be propagated into exec processes within containers.

**Diagram: Initialization Flow & Namespace Setup**

```mermaid
graph TD
    main["main() - PID 1 entry"] --> setup["setup_system()"]
    setup --> mount_fs["mount_pseudo_fs(/proc,/sys,/dev)"]
    mount_fs --> namespaces["setup namespaces (user, ipc, pid, network, ...)"]
    namespaces --> reap["setup orphan process reaping"]
```

**Sources:**  
- `agent/src/main.rs:98-99`  
- `agent/rustjail/src/container.rs:115-124`  
- `agent/src/rpc.rs:81-83`  

---

## 2. ttrpc Server Over vsock

Communication between the host and guest agent is via a fast and lightweight RPC mechanism called `ttrpc`, implemented over the `vsock` transport for local VM communication.

- **Vsock Listener:** Utilizes the `tokio_vsock` crate to listen asynchronously to the Hyper-V socket (vsock). `VsockListener` accepts connections from CubeShim on the host.

- **AgentService:** The core RPC service handler, implemented as the `AgentService` struct, exposes RPC methods such as `CreateContainer`, `StartContainer`, `ExecProcess`, `PauseContainer`, etc.

- **Async Runtime:** The whole RPC message processing runs in the `tokio` async runtime environment permitting concurrent management of multiple container lifecycles asynchronously.

- **Logging Integration:** Logs from ttrpc communications are integrated with `slog` structured logging for controllable verbosity and runtime log level adjustment.

**Diagram: ttrpc Request-Response Flow**

```mermaid
sequenceDiagram
    participant CubeShim as "CubeShim (host)"
    participant Vsock as "VsockListener (tokio_vsock)"
    participant Agent as "AgentService (cube-agent)"
    participant RustJail as "rustjail::container::LinuxContainer"
    
    CubeShim->>Vsock: Connect & ttrpc Request (e.g. CreateContainer)
    Vsock->>Agent: Dispatch to AgentService method
    Agent->>RustJail: Lifecycle operation (create/start/exec)
    RustJail-->>Agent: Status/Response
    Agent-->>Vsock: Send ttrpc Response
    Vsock-->>CubeShim: Respond over vsock
```

**Sources:**  
- `agent/Cargo.toml:15-16` (ttrpc)  
- `agent/Cargo.toml:34-34` (tokio-vsock)  
- `agent/src/rpc.rs:146-155` (AgentService implementation)  

---

## 3. Container Lifecycle Management with rustjail

`rustjail` is a Rust crate that provides an OCI runtime implementation—enabling `cube-agent` to manage container lifecycles strictly conforming to OCI specs.

- **Container Object:** The `LinuxContainer` struct is the core container abstraction implementing `BaseContainer` trait which exposes methods like `id()`, `status()`, `start()`, `state()`.

- **Process Management:** Processes inside containers are managed through `Process` structs with abstractions for controlling execution, stdio (`ProcessIo`), and namespaces.

- **Sync & IPC:** Implements sync primitives for coordinating between parent agent and container processes—for example, FIFOs and pipes to synchronize container startup and exec lifecycle.

- **Namespaces & Capabilities:** `rustjail` manages Linux namespaces and applies Linux capabilities and security configurations as per container spec.

- **Mount & Rootfs:** Root filesystem and mounts are applied following container spec configuration, supporting bind mounts, overlay, and virtiofs-based rootfs overlays.

**Diagram: Container Lifecycle Code Entities**

```mermaid
classDiagram
    class AgentService {
        +do_create_container()
        +start_container()
        +exec_process()
    }
    class LinuxContainer {
        +id: String
        +start()
        +state()
    }
    class Process {
        +pid: Pid
        +start()
        +wait()
    }
    AgentService --> LinuxContainer : manages
    LinuxContainer --> Process : starts
```

**Sources:**  
- `agent/src/rpc.rs:57-63`  
- `agent/rustjail/src/container.rs:210-225`  
- `agent/rustjail/src/process.rs:111-133`  

---

## 4. Mounts and Root Filesystem Propagation

The agent integrates CubeSandbox-specific logic for mounting and propagating mounts inside the guest and across containers.

- **Annotations:** Uses container annotations such as `ANNO_PROPAGATION_EXEC_MNTS` and `ANNO_PROPAGATION_CONTAINER_UMNTS` to record mounts that require propagation.

- **Exec Mounts:** Before exec-ing a new process inside a container, the agent invokes `do_exec_mount()` to apply required mounts inside the exec process mount namespace [cube/src/rootfs.rs].

- **Error Handling & Validation:** Mount source paths and destinations are checked for existence and proper directory/file types are created if missing. Mount operations use `MsFlags::MS_BIND` and propagation flags.

- **Unmount Propagation:** Supports unmount propagation cleanup to avoid residual mounts interfering with container lifecycle.

**Diagram: Rootfs Mount Propagation Flow**

```mermaid
graph TD
    ExecReq["Exec Process Request"] --> EnvVars["Read ANNO_PROPAGATION_EXEC_MNTS env var"]
    EnvVars --> Deserialize["Deserialize ExecMount structs"]
    Deserialize --> Setns["setns(mount namespace)"]
    Setns --> BindMounts["Bind mount sources to destinations"]
    BindMounts --> Completion["Exec Mount Propagation Done"]
```

**Sources:**  
- `agent/cube/src/rootfs.rs:82-204`  
- `agent/src/rpc.rs:31-33` (Annotations constants)  

---

## 5. Guest Networking Setup

- **DNS Configuration:** The agent includes functionality to write guest DNS configuration via `setup_guest_dns()` placing proper entries in `/etc/resolv.conf` inside the guest to ensure container DNS resolution works correctly [agent/src/rpc.rs:84-84].

- **Netlink Integration:** Uses Rust `rtnetlink` crates to configure interfaces and routing as requested by host side.

- **Namespace Sharing:** Guest-level policies regarding network namespace isolation and sharing follow OCI conventions and are managed by the `rustjail` lifecycles.

**Sources:**  
- `agent/src/rpc.rs:84-84`  

---

## 6. Metrics and Telemetry: vsock-exporter

- The agent exports guest metrics via `vsock-exporter` crate, which publishes Prometheus-style metrics over vsock.

- This enables host-side CubeOps or other telemetry systems to collect guest metrics efficiently, including resource usage, cgroup stats, and container-specific telemetry.

- The agent integrates the `vsock-exporter` library and exposes metrics via the ttrpc control channel or separate metrics connections [agent/Cargo.toml:64-64].

**Sources:**  
- `agent/Cargo.toml:64-64` (vsock-exporter dependency)  

---

## 7. Cube Subcrate & cube-init Guest Init Logic

- The `cube/` crate inside the agent provides CubeSandbox-specific extensions implemented by the guest agent.

- It contains specialized code to handle mounts, environment propagation, lifecycle annotations, and custom files.

- `cube-init/` is a subcomponent dedicated to guest initialization tasks beyond the general init duties of the PID 1 agent, such as container rootfs setup or guest environment configuration.

**Sources:**  
- `agent/Cargo.toml:12-12` (cube crate dependency)  

---

## Natural Language ⇔ Code Association Diagram: System Components and Primary Code Entities

```mermaid
graph TD
    GuestAgent["cube-agent (PID 1 init)"] --> TTRPC["ttrpc Server (agent/src/rpc.rs)"]
    GuestAgent --> RustJail["rustjail Container Runtime (rustjail/src/container.rs)"]
    GuestAgent --> Mounts["Mount Propagation (cube/src/rootfs.rs)"]
    GuestAgent --> Networking["Guest Networking (agent/src/rpc.rs)"]
    GuestAgent --> Metrics["vsock-exporter Metrics"]
    GuestAgent --> Cube["Cube Extensions (cube/ subcrate)"]
    GuestAgent --> CubeInit["cube-init Guest Init"]
    
    CubeInit -.-> RootfsSetup["Rootfs and Mounts Setup"]
    Metrics -.-> PromMetrics["Prometheus metrics over vsock"]
    TTRPC -.-> CubeShim["CubeShim Host RPC Client"]
```

**Sources:**  
- Entire page (as summarized above)  

---

## Summary Table of Key Files & Their Roles

| File / Module | Role |
|---------------|------|
| `agent/src/main.rs` | Guest agent main/entrypoint, init, setup |
| `agent/src/rpc.rs` | ttrpc service implementation and request handlers |
| `agent/rustjail/src/container.rs` | OCI container lifecycle logic |
| `agent/rustjail/src/process.rs` | Process spawning and management inside containers |
| `agent/cube/src/rootfs.rs` | Mount propagation and rootfs manipulation |
| `agent/Cargo.toml` | Dependencies showing key crates (`rustjail`, `cube`, `ttrpc`, `vsock-exporter`) |
| `agent/.cargo/config.toml` | Build configuration enforcing static linking for PID 1 suitability |
| `agent/rustjail/src/cgroups/fs/mod.rs` | Container resource and cgroup management |

---

# References

- `agent/Cargo.toml:8-79`  
- `agent/src/main.rs:90-110` (Main init and setup)  
- `agent/src/rpc.rs:130-180` (AgentService methods and container lifecycle)  
- `agent/rustjail/src/container.rs:78-160` (ContainerStatus, Namespace management, BaseContainer)  
- `agent/rustjail/src/process.rs:100-140` (Process and IO abstractions)  
- `agent/cube/src/rootfs.rs:55-204` (Rootfs mount propagation logic)  
- `agent/rustjail/src/cgroups/fs/mod.rs:80-210` (Cgroup resource set and stats)  
- `CubeShim/shim/src/container/mod.rs:50-120` (Log forward serialization, lifecycle integration)  

---

This document covers the in-guest agent's critical architecture, runtime behavior, and CubeSandbox-specific extensions enabling highly performant, OCI-compliant container lifecycle management within isolated MicroVM guests.

---

# Page: Web Dashboard

# Web Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeAPI/src/handlers/mod.rs](CubeAPI/src/handlers/mod.rs)
- [CubeAPI/src/routes.rs](CubeAPI/src/routes.rs)
- [CubeOps/internal/handler/config.go](CubeOps/internal/handler/config.go)
- [CubeOps/internal/handler/store_test.go](CubeOps/internal/handler/store_test.go)
- [CubeOps/internal/server/server.go](CubeOps/internal/server/server.go)
- [CubeOps/internal/service/openclaw.go](CubeOps/internal/service/openclaw.go)
- [web/package-lock.json](web/package-lock.json)
- [web/package.json](web/package.json)
- [web/src/api/client.ts](web/src/api/client.ts)
- [web/src/api/generated/schema.ts](web/src/api/generated/schema.ts)
- [web/src/components/CommandPalette.tsx](web/src/components/CommandPalette.tsx)
- [web/src/components/Rail.tsx](web/src/components/Rail.tsx)
- [web/src/components/ui/typography.tsx](web/src/components/ui/typography.tsx)
- [web/src/data/templateStore.ts](web/src/data/templateStore.ts)
- [web/src/hooks/useGlobalHotkeys.ts](web/src/hooks/useGlobalHotkeys.ts)
- [web/src/i18n/index.ts](web/src/i18n/index.ts)
- [web/src/i18n/resources.ts](web/src/i18n/resources.ts)
- [web/src/lib/templateConfig.ts](web/src/lib/templateConfig.ts)
- [web/src/locales/en/nav.json](web/src/locales/en/nav.json)
- [web/src/locales/en/network.json](web/src/locales/en/network.json)
- [web/src/locales/en/observability.json](web/src/locales/en/observability.json)
- [web/src/locales/en/sandboxDetail.json](web/src/locales/en/sandboxDetail.json)
- [web/src/locales/en/sandboxes.json](web/src/locales/en/sandboxes.json)
- [web/src/locales/en/settings.json](web/src/locales/en/settings.json)
- [web/src/locales/en/store.json](web/src/locales/en/store.json)
- [web/src/locales/en/templateDetail.json](web/src/locales/en/templateDetail.json)
- [web/src/locales/en/templates.json](web/src/locales/en/templates.json)
- [web/src/locales/zh/nav.json](web/src/locales/zh/nav.json)
- [web/src/locales/zh/network.json](web/src/locales/zh/network.json)
- [web/src/locales/zh/observability.json](web/src/locales/zh/observability.json)
- [web/src/locales/zh/sandboxDetail.json](web/src/locales/zh/sandboxDetail.json)
- [web/src/locales/zh/sandboxes.json](web/src/locales/zh/sandboxes.json)
- [web/src/locales/zh/settings.json](web/src/locales/zh/settings.json)
- [web/src/locales/zh/store.json](web/src/locales/zh/store.json)
- [web/src/locales/zh/templateDetail.json](web/src/locales/zh/templateDetail.json)
- [web/src/locales/zh/templates.json](web/src/locales/zh/templates.json)
- [web/src/main.tsx](web/src/main.tsx)
- [web/src/mocks/fixtures/index.ts](web/src/mocks/fixtures/index.ts)
- [web/src/mocks/handlers/index.ts](web/src/mocks/handlers/index.ts)
- [web/src/pages/Network.tsx](web/src/pages/Network.tsx)
- [web/src/pages/Observability.tsx](web/src/pages/Observability.tsx)
- [web/src/pages/SandboxDetail.tsx](web/src/pages/SandboxDetail.tsx)
- [web/src/pages/Sandboxes.tsx](web/src/pages/Sandboxes.tsx)
- [web/src/pages/Settings.tsx](web/src/pages/Settings.tsx)
- [web/src/pages/TemplateDetail.tsx](web/src/pages/TemplateDetail.tsx)
- [web/src/pages/TemplateStore.tsx](web/src/pages/TemplateStore.tsx)
- [web/src/pages/Templates.tsx](web/src/pages/Templates.tsx)
- [web/src/vite-env.d.ts](web/src/vite-env.d.ts)
- [web/vite.config.ts](web/vite.config.ts)

</details>



The CubeSandbox Web Dashboard is the browser-based management interface located in the `web/` directory. It provides a comprehensive and unified overview for cluster administrators and operators, enabling management and monitoring of sandboxes, templates, nodes, the network, settings, observability, and the integration of AI assistants via AgentHub.

## Purpose and Scope

The dashboard serves as a Single Page Application (SPA) built on React with TypeScript and styled with Tailwind CSS. It interfaces primarily with CubeAPI (the REST gateway) and CubeOps backend services to provide real-time cluster state visualization and operational capabilities.

It supports:

- Viewing and managing live MicroVM sandboxes
- Inspecting and controlling sandbox templates and compatibility
- Observing cluster nodes and resource allocations
- Configuring network settings and policies
- Managing dashboard settings for personalization and localization (i18n)
- Interacting with TemplateStore and AgentHub marketplaces for sandbox environments and AI assistants
- Providing a command palette UI for fast navigation and command execution

The dashboard is packaged with nginx for production use, listening on port 12088.

## Technology Stack

- **React** + **TypeScript**: UI components and type safety [web/src/main.tsx:1-1]()  
- **Vite**: Modern build tool with native ES modules and fast HMR  
- **Tailwind CSS**: Utility-first CSS framework for styling with responsive design  
- **TanStack Query (React Query)**: Server state synchronization and data caching for API calls [web/src/pages/TemplateDetail.tsx:5-5]()  
- **i18next**: Internationalization with English and Chinese locales [web/src/locales/en/templateDetail.json:1-104](), [web/src/locales/zh/templateDetail.json:1-104]()  
- **API Client**: Generated schema-based typed API client wrapping CubeAPI and CubeOps [web/src/api/client.ts:4-205]()  
- **Package and serve**: nginx container listening on port 12088 for frontend access and proxying to backend services  

**Sources:**  
[web/src/main.tsx:1-1](), [web/src/api/client.ts:4-205](), [web/src/pages/TemplateDetail.tsx:5-5](), [web/src/locales/en/templateDetail.json:1-104](), [web/src/locales/zh/templateDetail.json:1-104]()

## Implementation & Data Flow

### API Communication

The dashboard SPA interacts with:

- **CubeAPI**: The primary REST API backend implemented in Rust/Axum, providing endpoints for sandbox, template, snapshot, and cluster data [CubeAPI/src/routes.rs:38-189]().
- **CubeOps**: Management operations backend targeting warehouse/store layers and AgentHub features.
- The API client in `web/src/api/client.ts` wraps and types REST calls against these backends, using the OpenAPI-generated schema types for stable contracts. It provides multiple APIs such as `sandboxApi`, `templateApi`, `clusterApi`, and `agentHubApi` that cover:

  - Sandbox lifecycle (create, list, pause/resume, kill)  
  - Template CRUD and compatibility checks  
  - Node and cluster overview and metrics  
  - AI agent template registration and management  

  DTO transformations and mapper functions ensure the frontend data models remain consistent and facilitate UI rendering [web/src/api/client.ts:125-205]().

### Client State and Routes

- The dashboard is a Vite-powered SPA using React Router to manage application routes. Core views include:

  - `/` (Overview) - Cluster-wide status and health  
  - `/sandboxes` - Lists and manages running sandboxes [web/src/pages/Sandboxes.tsx:22-184]()  
  - `/templates` - Templates lifecycle management with create, update, and compatibility views [web/src/pages/Templates.tsx:1-195]()  
  - `/templateDetail/:templateID` - Detailed info and replica compatibility per template [web/src/pages/TemplateDetail.tsx:1-216]()  
  - `/nodes` - Listing and detailed node status and resource usage [web/src/pages/Network.tsx:4-186]()  
  - `/network` - Network domain, quotas, and policy info  
  - `/settings` - UI and user preferences including theme and language [web/src/pages/Settings.tsx:1-190]()  
  - `/observability` - Metrics and logging dashboards  
  - `/templateStore` - Marketplace for prebuilt sandbox environments [web/src/pages/TemplateStore.tsx:4-205]()  
  - `/agentHub` - Management of AI assistants and OpenClaw agent sandboxes  

- **TanStack Query** is used extensively for data fetching on most pages, supporting cache consistency, polling, and mutation side-effects [web/src/pages/Sandboxes.tsx:28-32]().

- Local UI state and store management facilitate filtering, pagination, and user interactions.

- Internationalization (i18n) keys enable switching between English and Chinese seamlessly.

### Command Palette

- A command palette component offers quick keyboard-driven navigation and command execution, enhancing workflow and productivity.

### Packaging and Deployment

- The dashboard is packaged using Vite into static assets.

- An nginx server image hosts the frontend, serving contents on port `12088`.

- nginx reverse proxies API requests to CubeAPI and CubeOps backend services, enabling a single origin experience for the UI.

---

### Data Flow Diagram: Frontend to Backend Interaction

```mermaid
graph TD
  Browser["Browser (React SPA)"]
  UI["React Components (e.g. TemplateDetail.tsx, Sandboxes.tsx)"]
  TQ["TanStack Query (Data Fetching Hooks)"]
  AC["API Client (`src/api/client.ts`)"]
  CAPI["CubeAPI (Rust/Axum) REST Gateway"]
  COPS["CubeOps Backend (Go)"]
  CM["CubeMaster Scheduler (Go)"]

  Browser --> UI
  UI --> TQ
  TQ --> AC
  AC -->|HTTP Requests| CAPI
  AC -->|Ops Requests| COPS
  CAPI --> CM
```

**Sources:**  
[web/src/api/client.ts:125-205](), [web/src/pages/TemplateDetail.tsx:1-216](), [web/src/pages/Sandboxes.tsx:1-184](), [CubeAPI/src/routes.rs:38-189]()

---

### Natural Language to Code Entity Mapping Diagram (API DTOs and Transformations)

```mermaid
graph LR
  NL["Natural Language (Cluster, Sandboxes, Templates)"] --> WDT["Web Dashboard Types"]
  WDT -->|`mapSandbox(dto)`| SB["`ListedSandboxDto`"]
  WDT -->|`mapTemplateDetail(dto)`| TP["`TemplateDetailDto`"]
  WDT -->|`mapNode(dto)`| ND["`ApiNodeView`"]

  SB --> DTO["`components['schemas']['ListedSandbox']`"]
  TP --> DTO2["`components['schemas']['TemplateDetail']`"]
  ND --> DTO3["`components['schemas']['NodeView']`"]

  WDT["Web Dashboard Data Types"] --> AC["API Client (`src/api/client.ts`)"]
  AC -->|REST Calls| API["CubeAPI (Rust)"]
```

**Sources:**  
[web/src/api/client.ts:125-205](), [web/src/api/generated/schema.ts:6-247]()

---

## Key Features Implementation

### Route Architecture & Views

The dashboard implements the following navigation routes reflecting key cluster resources:

| Route           | Description                             | Key File(s)                |
|-----------------|-------------------------------------|----------------------------|
| `/`             | Overview cluster dashboard           | Various overview components |
| `/sandboxes`    | Listing, filtering, and managing sandboxes including pause/resume/kill actions | `web/src/pages/Sandboxes.tsx` |
| `/templates`    | Template list, creation modal, deletion, and compatibility matrix | `web/src/pages/Templates.tsx` |
| `/templateDetail/:templateID` | Detailed view on selected template including network policy, replicas and compatibility badges | `web/src/pages/TemplateDetail.tsx` |
| `/nodes`        | Node status and resource quotas      | `web/src/pages/Network.tsx` |
| `/network`      | Network domain, quota, and settings overview | `web/src/pages/Network.tsx` |
| `/settings`     | User preferences (theme, language) and cluster endpoint tests | `web/src/pages/Settings.tsx` |
| `/observability`| Monitoring and logging UI (metrics)  | Observability components    |
| `/templateStore`| One-click install marketplace for community sandbox templates | `web/src/pages/TemplateStore.tsx` |
| `/agentHub`     | Management of AI agent assistants, templates, and deployments | AgentHub components         |

### Template Management and Compatibility

Templates are bootable OCI image snapshots used for sandbox instances. The dashboard supports:

- Listing all templates with status badges (READY, BUILDING, FAILED) [web/src/pages/Templates.tsx]()
- Detailed inspection of individual template status, replicas, and network policies [web/src/pages/TemplateDetail.tsx:32-131]()
- Compatibility matrix showing whether template replicas on nodes match current node environments (guest-image, cube-agent, kernel versions) [web/src/api/client.ts:73-76]()
- Functions like `replicaLiveDiffers` detect version drift to highlight stale replicas [web/src/pages/TemplateDetail.tsx:104-116]()
- Creation modal supports advanced options such as exposed ports, writable layer size, commands, and environment variables [web/src/pages/Templates.tsx:26-195]()

### Sandbox Lifecycle Management

- Listing running, paused, and all sandboxes with filters and search [web/src/pages/Sandboxes.tsx:22-184]()
- Pause, resume, kill operations implemented via mutations using the `sandboxApi` endpoints [web/src/pages/Sandboxes.tsx:47-82]()
- Polling refresh every 5 seconds for live status updates

### AI Agent Integration (Agent Hub)

- Offers management for AI assistant templates hosted within CubeSandbox sandboxes [web/src/pages/AgentHub.tsx:4-180]()  
- Uses CubeProxy for proxying to AI assistant sandbox endpoints on dynamic ports  
- Credential hosting and openclaw interaction provide secure token handling and clean client state  
- Automates registration of AI templates through calls to AgentHub backend

---

### Detailed Template Status Badge Logic

Status badges in templates and replicas use colored indicators:

| Status    | Visual Style                             | Meaning                             |
|-----------|----------------------------------------|-----------------------------------|
| READY     | Green (background and text), success   | Template or sandbox ready for use |
| BUILDING  | Yellow with pulse animation              | Template is under creation/build  |
| FAILED    | Red background and text                   | Template or build failure         |
| UNKNOWN   | Gray muted                               | Unknown or uninitialized state    |

The badges are implemented using Tailwind CSS utility classes and React components for reusability [web/src/pages/TemplateDetail.tsx:34-85]().

---

## Internationalization (i18n)

- The dashboard supports English and Simplified Chinese locales [web/src/locales/en/templateDetail.json](), [web/src/locales/zh/templateDetail.json]()  
- Locale files contain all UI strings including template status and compatibility messages  
- User can switch language in settings, and all UI reflects the choice immediately [web/src/pages/Settings.tsx:79-134]()

---

## Packaging and Deployment

- The dashboard frontend assets are built with Vite for fast incremental builds and minification  
- In production, assets are served by an nginx container image listening on port 12088  
- nginx config forwards API HTTP requests to CubeAPI and CubeOps backend services transparently  
- The API client uses relative URLs suited for this environment, supporting token management and error handling [web/src/api/client.ts:4-205]()

---

# Summary Diagram: Dashboard Subsystems and Code Artifacts

```mermaid
graph TD
  WEB["Web Dashboard (web/)"]
  Toolkit["Tech Stack: React + TypeScript + Tailwind + Vite + TanStack Query"]
  Routes["Routes: Overview, Sandboxes, Templates, Nodes, Network, Settings, Observability, TemplateStore, AgentHub"]
  APIClient["API Client (src/api/client.ts)"]
  i18n["i18n Locales (en, zh)"]
  Nginx["Nginx Packaging (Port 12088)"]

  WEB --> Toolkit
  WEB --> Routes
  WEB --> APIClient
  WEB --> i18n
  WEB --> Nginx

  APIClient --> CubeAPI["CubeAPI REST Backend"]
  APIClient --> CubeOps["CubeOps Backend"]
```

---

# References

- API client detailed types and functions: [web/src/api/client.ts:1-206]()  
- Template detail page with status and compatibility: [web/src/pages/TemplateDetail.tsx:1-216]()  
- Templates page with creation modals and compatibility: [web/src/pages/Templates.tsx:1-195]()  
- Sandbox listing and lifecycle: [web/src/pages/Sandboxes.tsx:1-184]()  
- Network and Node quota overview: [web/src/pages/Network.tsx:1-186]()  
- Settings and i18n switch: [web/src/pages/Settings.tsx:1-190]()  
- Template Store integration: [web/src/pages/TemplateStore.tsx:1-205]()  
- CubeAPI router for relevant REST endpoints: [CubeAPI/src/routes.rs:38-189]()

**Sources:**  
[web/src/api/client.ts:1-206](), [web/src/pages/TemplateDetail.tsx:1-216](), [web/src/pages/Templates.tsx:1-195](), [web/src/pages/Sandboxes.tsx:1-184](), [web/src/pages/Network.tsx:1-186](), [web/src/pages/Settings.tsx:1-190](), [web/src/pages/TemplateStore.tsx:1-205](), [CubeAPI/src/routes.rs:38-189]()

---

# Page: Networking

# Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeNet/cubevs/cubevs.go](CubeNet/cubevs/cubevs.go)
- [CubeNet/cubevs/direct_neigh_scanner.go](CubeNet/cubevs/direct_neigh_scanner.go)
- [CubeNet/cubevs/direct_neigh_scanner_test.go](CubeNet/cubevs/direct_neigh_scanner_test.go)
- [CubeNet/cubevs/dns_reaper.go](CubeNet/cubevs/dns_reaper.go)
- [CubeNet/cubevs/egress_policy_test.go](CubeNet/cubevs/egress_policy_test.go)
- [CubeNet/cubevs/miscs.go](CubeNet/cubevs/miscs.go)
- [CubeNet/cubevs/reaper.go](CubeNet/cubevs/reaper.go)
- [CubeNet/src/cubevs.h](CubeNet/src/cubevs.h)
- [CubeNet/src/egress_policy_test.bpf.c](CubeNet/src/egress_policy_test.bpf.c)
- [CubeNet/src/map.h](CubeNet/src/map.h)
- [CubeNet/src/mvmtap.bpf.c](CubeNet/src/mvmtap.bpf.c)
- [CubeNet/src/nodenic.bpf.c](CubeNet/src/nodenic.bpf.c)
- [CubeNet/src/session.h](CubeNet/src/session.h)
- [Cubelet/network/runtime/controller.go](Cubelet/network/runtime/controller.go)
- [docs/architecture/network.md](docs/architecture/network.md)
- [docs/zh/architecture/network.md](docs/zh/architecture/network.md)

</details>



CubeSandbox implements a high-performance, isolated networking stack designed to support sub-100ms boot times for MicroVMs while providing granular, per-sandbox security policies. The networking architecture spans from external request routing via a reverse proxy (“CubeProxy”) to a high-efficiency kernel-level eBPF data plane (“CubeVS”) that handles sandbox network virtualization and NAT. On each compute node, a node-local runtime (historically named `network-agent`) manages virtual network interface lifecycle and configuration, while a transparent L7 egress proxy (“CubeEgress”) enforces outbound security rules.

This page provides a high-level overview of CubeSandbox’s networking stack components, their roles, and their interactions. For detailed technical deep dives, follow the links to respective child pages.

---

## Networking Stack Components Overview

```mermaid
graph TD
    %% External Ingress
    Client["External Client"]
    CubeProxy["CubeProxy\n(Nginx + Lua)"]

    %% Host / Node Networking
    NetworkAgent["Node Network Runtime\n(Go network-agent)"]
    CubeVS["CubeVS eBPF dataplane\n(mvmtap.bpf.c, nodenic.bpf.c, localgw.bpf.c)"]
    CubeEgress["CubeEgress L7 Proxy\n(OpenResty/Lua)"]

    %% Kernel and Device
    TAPDevice["Sandbox TAP Device\n(virtual NIC)"]
    HostNIC["Host Physical NIC"]
    SandboxGuest["MicroVM Sandbox\n(guest eth0 with IP 169.254.68.6)"]

    %% Connections
    Client --> |"HTTP/TLS Host: <port>-<sandboxID>.<domain>"| CubeProxy
    CubeProxy --> |"Route to TAP device IP/Port"| TAPDevice
    TAPDevice --> |"TC ingress: from_cube<br/>(mvmtap.bpf.c)"| CubeVS
    CubeVS --> |"Outbound: SNAT + Policy"| HostNIC
    HostNIC --> |"External Network"| Client

    HostNIC --> |"TC ingress: from_world<br/>(nodenic.bpf.c)"| CubeVS
    CubeVS --> |"Reverse NAT + Port Mapping"| TAPDevice

    CubeEgress --> |"Traffic via cube-dev"| CubeVS
    CubeVS --> |"Redirect to sandbox TAP"| TAPDevice

    NetworkAgent --> |"Manage TAPs, BPF Maps & Policies"| CubeVS
    NetworkAgent --> |"Manage TAP devices and host routes"| TAPDevice
```
This diagram maps key natural-language components to the corresponding code artifacts and subsystems.

Sources: [docs/architecture/network.md:1-115](), [docs/zh/architecture/network.md:1-198](), [CubeNet/cubevs/cubevs.go:1-197](), [Cubelet/network/runtime/controller.go:1-195]().

---

## 3.1 CubeVS — eBPF Network Virtualization

CubeVS (also called CubeNet) is the kernel-space, high-performance network virtualization data plane of CubeSandbox. It replaces traditional Linux bridges and iptables NAT with a trio of tightly integrated eBPF programs attached by TC filters on critical kernel network paths:

- **`from_cube` (mvmtap.bpf.c)**: Handles packets from sandbox TAP devices going out to the host or external network. Performs per-sandbox policy enforcement, session creation/tracking, DNS inspection for domain-based policies, SNAT, and ARP proxying.

- **`from_world` (nodenic.bpf.c)**: Processes incoming packets from the external network at the host NIC. Performs reverse NAT on reply packets and DNAT/port-mapping for inbound access to sandbox services.

- **`from_envoy` (localgw.bpf.c)**: Handles packets originating on the host toward sandboxes via the `cube-dev` virtual interface. Supports redirecting proxy-generated replies back into sandboxes and host probes for liveness/readiness.

The CubeVS Go package (`cubevs/`) manages lifecycle concerns, including BPF program loading and pinning, TAP device registration with metadata and network policies (CIDR rules and domain whitelists), SNAT IP pool configuration, port mapping tables, and session/DNS DNS reapers to clean expired entries.

CubeVS maintains multiple shared pinned BPF maps for device registration (`mvmip_to_ifindex`), NAT session tracking (`egress_sessions`, `ingress_sessions`), SNAT IP pools (`snat_iplist`), port mappings, CIDR allow/deny policies (`allow_out_v2`, `deny_out`), and DNS domain-based rules (`dns_allow`, `dns_query_track`).

The eBPF dataplane enforces strict per-sandbox network isolation at L2/L3/L4 layer, supports scalable NAT with collision-resistant port allocation, and integrates with CubeEgress for L7 policy-redirection.

For complete technical details on program logic, maps, session tracking, and lifecycle, see the child page: [CubeVS — eBPF Network Virtualization](#3.1).

---

## 3.2 Node Network Runtime (`network-agent`)

The node network runtime — historically named `network-agent` — is a Go service running on every compute node. It manages the state and lifecycle of sandbox TAP devices, configures network namespaces, and acts as the controller coordinating the kernel BPF dataplane with sandbox network setup.

Responsibilities include:

- **TAP Device Management**: Allocates TAP devices to sandboxes, sets their IP addresses, and attaches CubeVS TC filters. Implements a TAP pool for pre-warming devices to minimize sandbox startup latency.

- **BPF Maps and Policies**: Registers TAP metadata and per-sandbox CIDR/domain policies with the CubeVS eBPF maps, using APIs in `cubevs` Go package.

- **Host Network Configuration**: Manages host-side devices such as `cube-dev` and `cube-router`, sets up routes and firewall rules needed for sandbox connectivity.

- **Port Mapping and Proxying**: Sets up and updates static host-to-guest port mapping entries in the BPF maps, enabling inbound access.

- **State Persistence & Recovery**: Persists sandbox network state and recovers TAP assignments on node restarts or upgrades.

High-level sequence of lifecycle interactions when provisioning sandbox network:

```mermaid
sequenceDiagram
    Cubelet->>NetworkAgent: EnsureNetwork(SandboxID, PortMappings)
    NetworkAgent->>TAP: Create or Acquire TAP Device (netlink calls)
    NetworkAgent->>CubeVS: AttachFilter(TAP Ifindex)
    NetworkAgent->>CubeVS: AddPortMapping(...)
    NetworkAgent-->>Cubelet: Return Sandbox Network Config (IP, TAP Name)
```

For detailed operational flows, TAP lifecycle, port mapping, and recovery logic, see: [Node Network Runtime](#3.2).

---

## 3.3 CubeProxy — Reverse Proxy & TLS

CubeProxy is the ingress front door to CubeSandbox sandboxes, implemented using Nginx with Lua scripting. It routes inbound HTTP(s) requests to the correct sandbox backend based on the Host header format `<port>-<sandbox_id>.<domain>`.

Key features:

- **Dynamic Request Routing**: Parses sandbox identifiers from hostnames and uses Redis-backed cache to map requests to sandbox backend services.

- **Path Rewriting & gRPC Ingress**: Supports URL rewriting and ingress of gRPC requests to sandboxes.

- **TLS Termination**: Leverages mkcert for automated TLS certificate generation and handles HTTPS configuration.

- **Admin & Stats**: Includes administrative handlers for proxy state and statistics.

- **Containerized Deployment**: Packaged as Docker images for flexible deployment.

This component is essential for SDK clients and developer workflows, enabling secure and scalable traffic routing to ephemeral sandboxes.

For complete module and configuration details, see: [CubeProxy — Reverse Proxy & TLS](#3.3).

---

## 3.4 CubeEgress — L7 Egress Policy Engine

CubeEgress is an outbound L7 proxy layer that runs per-sandbox on the host. It is built on OpenResty and Lua, providing transparent outbound traffic control beyond L3/L4.

Features include:

- **Domain-Level Policy Enforcement**: Applies allow/deny rules at the DNS/domain level, including domain-based L7 filtering.

- **Credential Injection**: Securely injects API keys or tokens into outbound requests, keeping credentials off the sandbox memory and logs.

- **Audit & Logging**: Records detailed logs of outbound flows for compliance and debugging.

- **Certificate Signing & CA Baking**: Supports automated issuance of certificates for TLS interception and integrates CA certs baked into templates.

- **Per-Sandbox Isolation**: Policies are scoped per sandbox and coupled with the CubeVS data plane eBPF marks for selective traffic redirect to the proxy.

For architecture, API, policy model, and certificate management, see: [CubeEgress — L7 Egress Policy Engine](#3.4).

---

## Component Interaction Reference

| Feature                   | Component           | Responsibility                                    | Code Entities                                                                 |
|---------------------------|---------------------|--------------------------------------------------|-------------------------------------------------------------------------------|
| Ingress Routing           | CubeProxy           | Routes external HTTP/TLS requests to sandboxes  | `CubeProxy` (Nginx+Lua)                                                       |
| TAP & BPF Lifecycle       | Node Network Runtime | Manages TAP devices, BPF map state, policies    | `network-agent` Go service, `cubevs` Go package, TAP netlink setup            |
| Kernel Packet Processing  | CubeVS eBPF programs| Network virtualization, SNAT/DNAT, policy       | `mvmtap.bpf.c`, `nodenic.bpf.c`, `localgw.bpf.c`                             |
| Session Management        | CubeVS + runtime    | Stateful NAT session tracking and reaping        | BPF maps: `egress_sessions`, `ingress_sessions`; reaper goroutine (`cubevs/reaper.go`) |
| L7 Egress Security Proxy  | CubeEgress          | Outbound domain filtering & credential injection | OpenResty + Lua scripts                                                        |
| Host Network Infrastructure| systemnet + Go runtime | Manages cube-dev virtual devices, routes        | `systemnet.CubeDev`, `CubeRouter`, Go `NetworkController`                     |

---

## Summary

CubeSandbox’s networking stack tightly integrates:

- Kernel-level eBPF programs for per-sandbox network isolation, NAT, and basic L3/L4 policy enforcement with minimal overhead.
- Node-local Go runtime for TAP interface lifecycle and BPF map management, enabling rapid sandbox network provisioning and recovery.
- Ingress proxy `CubeProxy` for dynamic HTTP routing and secure TLS termination.
- Outbound Layer 7 proxy `CubeEgress` for domain-level policy enforcement, auditing, and credential management.

Together, they provide a scalable, secure, and performant multi-tenant networking foundation aligned with CubeSandbox’s goals of fast startup and strong isolation.

---

## Child Pages

- [CubeVS — eBPF Network Virtualization](#3.1) — Technical deep dive into CubeVS eBPF programs, maps, policies, SNAT/DNAT, and TAP device lifecycle.
- [Node Network Runtime](#3.2) — Details on the node-local network runtime's TAP device management, network state persistence, and system network integration.
- [CubeProxy — Reverse Proxy & TLS](#3.3) — In-depth coverage of CubeProxy’s routing, TLS termination, and integration with Redis and Docker.
- [CubeEgress — L7 Egress Policy Engine](#3.4) — Exploration of CubeEgress L7 proxy policies, API, certificate handling, and sandbox-specific egress control.

---

Sources:  
- [docs/architecture/network.md:1-115]()  
- [docs/zh/architecture/network.md:1-198]()  
- [CubeNet/src/mvmtap.bpf.c:1-205]()  
- [CubeNet/src/nodenic.bpf.c:1-204]()  
- [CubeNet/cubevs/cubevs.go:1-197]()  
- [CubeNet/cubevs/miscs.go:1-186]()  
- [CubeNet/cubevs/reaper.go:1-264]()  
- [CubeNet/cubevs/egress_policy_test.go:1-216]()  
- [Cubelet/network/runtime/controller.go:1-195]()

---

# Page: CubeVS — eBPF Network Virtualization

# CubeVS — eBPF Network Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeNet/cubevs/cubevs.go](CubeNet/cubevs/cubevs.go)
- [CubeNet/cubevs/direct_neigh_scanner.go](CubeNet/cubevs/direct_neigh_scanner.go)
- [CubeNet/cubevs/direct_neigh_scanner_test.go](CubeNet/cubevs/direct_neigh_scanner_test.go)
- [CubeNet/cubevs/dns_reaper.go](CubeNet/cubevs/dns_reaper.go)
- [CubeNet/cubevs/dnspolicy.go](CubeNet/cubevs/dnspolicy.go)
- [CubeNet/cubevs/egress_policy_test.go](CubeNet/cubevs/egress_policy_test.go)
- [CubeNet/cubevs/miscs.go](CubeNet/cubevs/miscs.go)
- [CubeNet/cubevs/netpolicy.go](CubeNet/cubevs/netpolicy.go)
- [CubeNet/cubevs/netpolicy_test.go](CubeNet/cubevs/netpolicy_test.go)
- [CubeNet/cubevs/reaper.go](CubeNet/cubevs/reaper.go)
- [CubeNet/cubevs/tap.go](CubeNet/cubevs/tap.go)
- [CubeNet/cubevs/tap_test.go](CubeNet/cubevs/tap_test.go)
- [CubeNet/src/cubevs.h](CubeNet/src/cubevs.h)
- [CubeNet/src/egress_policy_test.bpf.c](CubeNet/src/egress_policy_test.bpf.c)
- [CubeNet/src/localgw.bpf.c](CubeNet/src/localgw.bpf.c)
- [CubeNet/src/map.h](CubeNet/src/map.h)
- [CubeNet/src/mvmtap.bpf.c](CubeNet/src/mvmtap.bpf.c)
- [CubeNet/src/nodenic.bpf.c](CubeNet/src/nodenic.bpf.c)
- [CubeNet/src/session.h](CubeNet/src/session.h)
- [CubeNet/src/tcp_reset.h](CubeNet/src/tcp_reset.h)
- [Cubelet/network/runtime/controller.go](Cubelet/network/runtime/controller.go)
- [Cubelet/services/cubebox/rollback.go](Cubelet/services/cubebox/rollback.go)

</details>



CubeVS (CubeNet) is the eBPF-based network virtualization component of CubeSandbox, implementing a high-performance, sandbox-isolated network data plane inside the Linux kernel. It replaces traditional Linux bridge and iptables-based container networking with cooperative eBPF programs attached at key virtual network interfaces. CubeVS executes network address translation (SNAT/DNAT), per-sandbox network and DNS policy enforcement, Layer 7 redirect marking, and session tracking with minimal kernel userspace interaction. The subsystem enables low latency, invertible host-guest networking, and robust session lifecycle handling with rollback safety.

---

## 1. Architectural Overview

The CubeVS datapath consists principally of three eBPF programs attached via Linux Traffic Control (TC) filters at critical packet path points, working together with several BPF maps for shared state:

| Component   | BPF Program Source     | Attach Point                 | Direction          | Role                                                        |
|-------------|------------------------|-----------------------------|--------------------|-------------------------------------------------------------|
| `mvmtap`    | `mvmtap.bpf.c`         | TAP devices (TC ingress)    | Sandbox → Host      | Egress SNAT, eBPF network & DNS policy enforcement, ARP proxying, session tracking, L7 proxy decision marking |
| `nodenic`   | `nodenic.bpf.c`        | Physical NIC (TC ingress)   | External → Host     | Reverse DNAT, port mapping proxying, session rollback reset |
| `localgw`   | `localgw.bpf.c`        | `cube-dev` (TC egress)      | Overlay/Proxy → VM  | DNAT to sandbox IPs, preserving source IP, delivering packets to TAPs |

The user-space Go control plane (`cubevs/` package) manages these programs, BPF map lifecycles, TAP interface registration, and policy synchronization.

### 1.1 Packet Flow Through CubeVS Data Plane

```mermaid
graph TD
    subgraph "External Network"
        EXT["Internet / LAN"]
    end

    subgraph "Host Kernel eBPF Data Plane"
        NIC_eth0["Physical NIC (eth0)"]
        GW_dev["Local Gateway (cube-dev)"]
        TAP_dev["MicroVM TAP Device"]
        
        PROG_nodenic["nodenic.bpf.c"]
        PROG_localgw["localgw.bpf.c"]
        PROG_mvmtap["mvmtap.bpf.c"]
        
        MAP_egress["egress_sessions"]
        MAP_ingress["ingress_sessions"]
        MAP_snat["snat_iplist"]
        MAP_ifindex_meta["ifindex_to_mvmmeta"]
    end

    subgraph "MicroVM Guest"
        GUEST_net["virtio-net eth0"]
    end

    subgraph "Go Control Plane (cubevs)"
        CV_init["Init (miscs.go)"]
        CV_policy["Policy Sync (netpolicy.go)"]
        CV_reaper["Session Reaper (reaper.go)"]
    end

    EXT -->|Inbound packets| NIC_eth0
    NIC_eth0 -->|TC ingress| PROG_nodenic
    PROG_nodenic -->|egress_sessions lookup / port mapping| MAP_ingress
    PROG_nodenic --> TAP_dev

    TAP_dev -->|virtio-net| GUEST_net
    GUEST_net --> TAP_dev

    TAP_dev -->|TC ingress| PROG_mvmtap
    PROG_mvmtap -->|classify egress flow + SNAT| MAP_snat
    PROG_mvmtap --> NIC_eth0

    GW_dev -->|TC egress| PROG_localgw
    PROG_localgw --> TAP_dev

    CV_init -->|rewrite constants/params| PROG_mvmtap
    CV_policy -->|policy map management| MAP_ifindex_meta
    CV_reaper -->|session cleanup| MAP_egress
```

**Sources:** `[CubeNet/src/mvmtap.bpf.c:30-93]()`, `[CubeNet/src/nodenic.bpf.c:21-52]()`, `[CubeNet/cubevs/cubevs.go:12-16]()`, `[CubeNet/cubevs/miscs.go:67-113]()`, `[CubeNet/src/session.h:60-77]()`, `[Cubelet/network/runtime/controller.go:55-93]()` 

---

## 2. eBPF Program Components

The CubeVS data plane eBPF programs are written in C with CO-RE (Compile Once - Run Everywhere) using the `vmlinux.h` BTF header for kernel struct compatibility. They communicate through a shared set of BPF maps stored as pinned objects in the BPF filesystem.

### 2.1 `mvmtap.bpf.c` — TAP Device TC Ingress Program

This program handles host-bound packets egressing from MicroVM TAP devices. Its core responsibilities:

- **ARP Proxying:** Intercepts ARP requests from the sandbox and replies using the gateway MAC (`cubegw0_macaddr`), avoiding gratuitous ARP and enabling simplified overlays.

  - The function `handle_arp(struct __sk_buff *skb, __u32 ifindex)` parses ARP requests and crafts ARP replies with gateway MAC substitution, issuing a `bpf_redirect` back to the TAP device interface.

- **SNAT & Session Tracking:** Applies source network address translation on outbound packets, performs session creation and refresh in the `egress_sessions` map, and updates checksums for modified IP/ports.

- **Network & DNS Policy Enforcement:** Uses longest-prefix match lookup on `allow_out_v3` and `deny_out` LPM trie inner maps keyed by TAP ifindex to enforce sandbox egress policies. It sets skb marks to indicate required L7 proxy for TCP flows matched by L7 rules.

- **L7 Redirect Marking:** Marks TCP packets needing L7 proxy using the `skb->mark` field with configured values (`cube_l7_mark_http`, `cube_l7_mark_https`) to enable TPROXY rules redirecting traffic to CubeEgress.

- **Handling Direct Neighbor Resolution:** For direct egress (off-host network) sends MAC address resolution caching using the `direct_neigh` map, falling back to the node gateway MAC when resolution fails or times out.

**Key functions:**  

- ARP proxy: `handle_arp()` `[CubeNet/src/mvmtap.bpf.c:30-93]()`  
- Direct neighbor MAC cache handling: `prepare_egress_l2()` `[CubeNet/src/mvmtap.bpf.c:138-207]()`  
- NAT and session lookup logic deeply integrated with session and map operations.

**Sources:** `[CubeNet/src/mvmtap.bpf.c:1-205]()`

### 2.2 `nodenic.bpf.c` — Physical NIC TC Ingress Program

Handles inbound host traffic from the physical NIC directed toward sandboxes:

- **Port Mapping Proxy:** For packets destined for externally exposed host ports mapped to a sandbox's internal port, it matches the port in `remote_port_mapping`, constructs NAT session entries to allow reverse translation (`egress_sessions`), and updates MAC/IP headers for delivery to the correct TAP.

- **Rollback Safety:** Deletes stale session entries for sandboxes rolled back to previous snapshots. The ingress session map keys use version `0` (always) for reliable lookup independent of rollback generation.

- **Reverse DNAT:** Performs source NAT and rewriting to forward packets to the VM's internal IP and port.

- **TCP Reset Injection:** Sends TCP reset packets to peers on invalid or stale connections, ensuring no half-open stale sessions persist.

**Key functions:**  

- `create_port_mapping_session()` creates tracked NAT sessions on packet ingress `[CubeNet/src/nodenic.bpf.c:21-52]()`  
- TCP NAT proxy handler: `tcp_nat_proxy()` performs packet rewriting and redirecting.

**Sources:** `[CubeNet/src/nodenic.bpf.c:1-204]()`

### 2.3 `localgw.bpf.c` — `cube-dev` TC Egress Program

(Details not fully included but inferred)

- Responsible for forwarding from local overlay networks via the gateway interface (`cube-dev`) toward MicroVM TAPs.

- Performs DNAT rewriting of packets addressed to sandbox IPs, mapping them into the TAP device for in-VM consumption.

---

## 3. Go Control-Plane Library (package `cubevs`)

The `cubevs` package is the Go control plane library responsible for loading, configuring, and managing CubeVS eBPF programs and state. It provides an API for higher layers (such as Cubelet’s network runtime) to manage TAP devices, synchronize network policies, and handle lifecycle events.

### 3.1 Parameters & Initialization

The `Params` struct collects all runtime parameters for CubeVS:

- IPs and MACs used inside MicroVMs (`MVMInnerIP`, `MVMMacAddr`), the MVM gateway (`MVMGatewayIP`), the host gateway device (`cubegw0`), and node-level MAC/IP information.

- Egress packet redirection flags, CubeRouter device ifindex for custom mode, and Layer 7 skb mark constants.

(Defined in `cubevs.go` at lines 17-47)

### 3.2 TAP Device Lifecycle & Map Registration

- `AddTAPDevice(ifindex, ip, id string)` adds an entry mapping a sandbox IP to its associated TAP `ifindex` in the `mvmip_to_ifindex` map.

- `initNetPolicy(ifindex)` initializes the sandbox-specific inner LPM policy maps for `allow_out_v3`, `deny_out`, and DNS allow lists — all keyed by the TAP interface index as outer keys in hash-of-maps BPF structures.

- `CleanupTAPDevicePolicy(ifindex)` flushes all per-TAP network and DNS policy entries when a network device is deleted or recycled.

These functions ensure correct resource setup and teardown tightly coupled to the TAP device lifecycle.

### 3.3 Network / DNS Policy Management

- Network policies are managed as LPM trie maps keyed by IP prefix & port tuples, with values carrying expiration time, flags, and optional Layer 7 scheme markings.

- DNS allow policies are stored in maps keyed by reversed domain names (e.g., "moc.qq." to match "qq.com") with support for wildcards `*.domain` matching subdomains.

- The DNS allow map (`dns_allow_v2`) and network allow/deny maps (`allow_out_v3`, `deny_out`) are hash-of-maps: one inner LPM trie per TAP interface (sandbox).

- Policy synchronization writes to the inner maps using helper functions which handle merging flags, ports, and cleanup.

- DNS learning updates the eBPF maps dynamically based on observed DNS queries/responses.

### 3.4 Session Reaper

The `reaper.go` file implements a long-running goroutine that periodically scans `egress_sessions` and expires NAT sessions based on protocol-specific timeouts and last access times. It ensures session map cleanup to avoid resource leakage.

The reaper:

- Honors TCP stateful timeouts, different UDP/ICMP expiry rules.

- Removes stale sessions associated with sandbox rollbacks.

- Synchronizes with DNS learned rules expiration to keep network policy maps clean.

---

## 4. TAP Lifecycle

TAP devices represent virtual network interfaces assigned to MicroVMs.

- When a MicroVM is created, its TAP device is assigned IP, ifindex, and added to CubeVS maps for connectivity.

- The Go control-plane registers the TAP device and initializes its policy maps.

- On teardown, the TAP device’s policy and session maps are cleaned up, and resources are recycled or released.

---

## 5. SNAT/DNAT Model and Session Tracking

CubeVS implements NAT with a dual-map session scheme:

- **`egress_sessions`** maps from sandbox-side tuples (`vm_ip:port -> dst:port`) plus a version to a `nat_session` struct that stores state and rollback generation.

- **`ingress_sessions`** maps from external tuples to sandbox tuples to allow O(1) reverse DNAT during inbound packet processing.

- The session key versions and sandbox rollback generations enable safe invalidation of sessions post sandbox rollback, avoiding stale connection persistence.

- SNAT IPs are selected from a finite pool (`snat_iplist`), and ports are allocated/reused via waterline tracking for efficient ephemeral port management in the kernel.

- NAT modifications update packet headers and checksums atomically via `bpf_l3_csum_replace` and `bpf_l4_csum_replace` helpers.

---

## 6. BPF Map Layout Summary

| Map Name           | Type           | Key                              | Value                         | Description                                      |
|--------------------|----------------|---------------------------------|-------------------------------|-------------------------------------------------|
| `mvmip_to_ifindex` | Hash           | `__u32` sandbox IP              | `__u32` TAP device ifindex    | Maps sandbox IP → host TAP ifindex              |
| `egress_sessions`  | Hash           | `session_key` (5-tuple + version) | `nat_session`                | Tracks outbound NAT sessions and states         |
| `ingress_sessions` | Hash           | `session_key` (external 5-tuple) | `ingress_session_value`      | For reverse direction SNAT lookup                |
| `allow_out_v3`     | Hash-of-Maps LPM Trie | Outer: TAP ifindex; Inner: `lpmKeyV3` (IP+Port) | `netPolicyValueV3`        | Per-sandbox egress allow list with L7 info      |
| `deny_out`         | Hash-of-Maps LPM Trie | Outer: TAP ifindex; Inner: `lpmKey` (IP prefix) | `uint32` (flags)            | Per-sandbox egress deny list                     |
| `dns_allow_v2`     | Hash-of-Maps LPM Trie | Outer: TAP ifindex; Inner: reversed domain name key | `dnsAllowValue`           | Per-sandbox DNS allow entries                     |
| `dns_query_track`  | LRU Hash       | `dnsQueryTrackKey` (DNS query metadata) | `dnsQueryTrackValue`       | Tracks pending DNS queries for dynamic learning |
| `direct_neigh`     | LRU Hash       | `__u32` IP                     | `direct_neighbor`            | Cache of direct neighbor MACs for host egress    |

**Sources:** `[CubeNet/src/map.h:8-202]()`, `[CubeNet/cubevs/cubevs.go:27-143]()`, `[CubeNet/cubevs/netpolicy.go:10-225]()`  

---

# Summary

CubeVS leverages a trio of CO-RE eBPF programs attached via TC filters and a rich set of shared BPF maps to provide isolated, policy-enforced network virtualization for CubeSandbox MicroVMs. It combines:

- TAP lifecycle-integrated network stack management  
- Efficient longest-prefix network/DNS policy enforcement  
- SNAT/DNAT with rollback-safe session tracking  
- ARP proxying and direct neighbor MAC caching  
- L7 proxy marking via skb mark fields for seamless TPROXY integration  
- Dynamic DNS learning for runtime policy expansion  

The `cubevs` Go library forms the control plane interface, managing eBPF program loading, map lifecycle, TAP device registration, and policy synchronization. Together, they enable CubeSandbox’s fast, secure, and flexible network virtualization layer suited for sub-millisecond boot sandboxes with hardware-like network isolation.

---

# References to Key Code Files

- `CubeNet/src/mvmtap.bpf.c` (lines 1–205): TAP device ingress eBPF program, ARP proxy and egress SNAT logic  
- `CubeNet/src/nodenic.bpf.c` (lines 1–204): Physical NIC ingress eBPF program, reverse DNAT and port-mapping proxy  
- `CubeNet/cubevs/cubevs.go`: Go control-plane library for CubeVS, TAP device registration, policy map management  
- `CubeNet/cubevs/netpolicy.go`: LPM trie policy map inner map lifecycle and cleanup helpers  
- `CubeNet/cubevs/dnspolicy.go`: DNS allow list encoding, map management, wildcard domain rules  
- `CubeNet/cubevs/reaper.go`: Session and DNS learned policy reaper goroutines, expiration handling  
- `Cubelet/network/runtime/controller.go`: Cubelet's embedded runtime managing TAP lifecycle and CubeVS integration  

**Sources:** As mentioned inline above.

---

# Additional Advanced Diagram: Go Control Plane to Kernel eBPF Map Interaction

```mermaid
classDiagram
    class NetworkController {
        - mu sync.Mutex
        - states map[string]*managedState
        + CreateNetwork()
        + ReleaseNetwork()
    }
    class TAPDeviceManager {
        + AddTAPDevice(ifindex uint32, ip net.IP, id string)
        + CleanupTAPDevicePolicy(ifindex uint32)
    }
    class NetPolicyManager {
        + InitNetPolicy(ifindex uint32)
        + SyncNetPolicy(ifindex uint32, plan netPolicyPlan)
    }
    class DNSPolicyManager {
        + PopulateDNSAllowInnerMap(inner *ebpf.Map, rules []dnsAllowRule)
        + SyncDNSAllowInner(ifindex uint32, rules []dnsAllowRule)
    }
    class SessionReaper {
        + StartSessionReaper() <-chan Event
    }
    class eBPFMap {
        + allow_out_v3  (Hash-of-Maps)
        + deny_out      (Hash-of-Maps)
        + dns_allow_v2  (Hash-of-Maps)
        + ingress_sessions
        + egress_sessions
        + mvmip_to_ifindex
    }

    NetworkController --> TAPDeviceManager : manages TAP 
    NetworkController --> NetPolicyManager : manages net policy
    NetworkController --> DNSPolicyManager : manages DNS allow rules
    NetworkController --> SessionReaper : starts cleanup
    TAPDeviceManager --> eBPFMap : modifies mvmip_to_ifindex and TAP keys
    NetPolicyManager --> eBPFMap : updates allow_out_v3, deny_out
    DNSPolicyManager --> eBPFMap : updates dns_allow_v2
    SessionReaper --> eBPFMap : cleans egress_sessions periodically
```

---

# Additional Advanced Diagram: Data Plane Program Responsibilities and Map Usage

```mermaid
graph TD
    mvmtap["mvmtap.bpf.c (TAP ingress)"] -->|Uses| mvmip_to_ifindex["mvmip_to_ifindex"]
    mvmtap -->|Session write/read| egress_sessions["egress_sessions"]
    mvmtap -->|Network policy| allow_out_v3["allow_out_v3 (Hash-of-Maps)"]
    mvmtap -->|Network policy| deny_out["deny_out (Hash-of-Maps)"]
    mvmtap -->|DNS policy| dns_allow_v2["dns_allow_v2 (Hash-of-Maps)"]
    mvmtap -->|DNS query tracking| dns_query_track["dns_query_track (LRU Hash)"]
    mvmtap -->|ARP proxy & neighbor cache| direct_neigh["direct_neigh (LRU Hash)"]

    nodenic["nodenic.bpf.c (NIC ingress)"] -->|Uses| ingress_sessions["ingress_sessions"]
    nodenic -->|Session read/write| egress_sessions

    localgw["localgw.bpf.c (cube-dev egress)"] -->|Uses| mvmip_to_ifindex["mvmip_to_ifindex"]
```

---

This completes the detailed technical dive into CubeVS eBPF network virtualization layer, including datapath programs, kernel map layout, and Go control-plane subscription model. For implementation details, please consult respective source files referenced throughout.

---

# Page: Node Network Runtime

# Node Network Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeNet/cubevs/inner_cache.go](CubeNet/cubevs/inner_cache.go)
- [CubeNet/cubevs/migration.go](CubeNet/cubevs/migration.go)
- [CubeNet/cubevs/migration_test.go](CubeNet/cubevs/migration_test.go)
- [CubeNet/cubevs/util.go](CubeNet/cubevs/util.go)
- [Cubelet/network/plugin_tap.go](Cubelet/network/plugin_tap.go)
- [Cubelet/network/plugin_tap_create_test.go](Cubelet/network/plugin_tap_create_test.go)
- [Cubelet/network/runtime/startup_recover.go](Cubelet/network/runtime/startup_recover.go)
- [Cubelet/network/runtime/startup_recover_gc_test.go](Cubelet/network/runtime/startup_recover_gc_test.go)
- [Cubelet/network/runtime/systemnet/device.go](Cubelet/network/runtime/systemnet/device.go)
- [Cubelet/network/runtime/systemnet/device_test.go](Cubelet/network/runtime/systemnet/device_test.go)
- [Cubelet/network/runtime/tap_device.go](Cubelet/network/runtime/tap_device.go)
- [Cubelet/network/runtime/tap_device_test.go](Cubelet/network/runtime/tap_device_test.go)
- [deploy/one-click/scripts/one-click/common.sh](deploy/one-click/scripts/one-click/common.sh)
- [deploy/one-click/scripts/one-click/up-dns.sh](deploy/one-click/scripts/one-click/up-dns.sh)
- [deploy/one-click/scripts/one-click/up-webui.sh](deploy/one-click/scripts/one-click/up-webui.sh)
- [deploy/one-click/scripts/one-click/up-with-deps.sh](deploy/one-click/scripts/one-click/up-with-deps.sh)
- [deploy/one-click/scripts/systemd/common.sh](deploy/one-click/scripts/systemd/common.sh)
- [deploy/one-click/scripts/systemd/coredns-prepare.sh](deploy/one-click/scripts/systemd/coredns-prepare.sh)
- [deploy/one-click/scripts/systemd/coredns-start.sh](deploy/one-click/scripts/systemd/coredns-start.sh)
- [deploy/one-click/scripts/systemd/cube-proxy-prepare.sh](deploy/one-click/scripts/systemd/cube-proxy-prepare.sh)
- [deploy/one-click/scripts/systemd/dns-host-route-down.sh](deploy/one-click/scripts/systemd/dns-host-route-down.sh)
- [deploy/one-click/scripts/systemd/dns-host-route-up.sh](deploy/one-click/scripts/systemd/dns-host-route-up.sh)
- [deploy/one-click/scripts/systemd/mysql-prepare.sh](deploy/one-click/scripts/systemd/mysql-prepare.sh)
- [deploy/one-click/scripts/systemd/redis-prepare.sh](deploy/one-click/scripts/systemd/redis-prepare.sh)
- [deploy/one-click/scripts/systemd/webui-prepare.sh](deploy/one-click/scripts/systemd/webui-prepare.sh)
- [deploy/one-click/systemd/cube-sandbox-dns.service](deploy/one-click/systemd/cube-sandbox-dns.service)

</details>



The **Node Network Runtime** is Cubelet's embedded network orchestration component (formerly the `network-agent`) responsible for managing sandbox network lifecycles on a node. It bridges the Cubelet workflow with the underlying virtual network infrastructure including TAP devices, CubeVS eBPF dataplane, system networking, local state persistence, and DNS/host route setup. It exposes the primary API functions such as `EnsureNetwork`, `ReleaseNetwork`, and `Reconcile`. This runtime handles TAP allocation and creation, host-port proxying, system network device validation, and startup recovery of network state.

---

## 1. Purpose and Scope

The Node Network Runtime manages the runtime lifecycle of network resources associated with sandboxes (MicroVM-backed containers) on a node. It guarantees network isolation, reclaims and releases TAP devices, maintains consistent local database state, configures CubeVS to enforce policies, and sets up DNS and host routes for sandbox connectivity.

Key responsibilities:
- **Network lifecycle APIs:** `EnsureNetwork`, `ReleaseNetwork`, and `Reconcile` manage per-sandbox network setup and teardown.
- **TAP device handling:** Allocation, creation, pooling, and mapping TAP devices to sandboxes and CubeVS.
- **System network device handling:** Validates uplink interfaces and retrieves host network context (IP/MAC/gateway).
- **Host-port proxying:** Maintains host-to-guest TCP/UDP port mappings for sandbox exposure.
- **Local state persistence:** Uses a BoltDB-backed store for sandbox-network state to enable recovery after node restarts.
- **Startup recovery:** Loads persisted state and triggers reconciliation to restore TAPs, BPF maps, and policies.
- **DNS & host route setup:** Configures dummy device and routing for host DNS integration with sandbox DNS interception.

---

## 2. Architecture and Key Components

The network runtime manifests primarily as the `NetworkRuntime` interface implemented by `NetworkController` in Cubelet. The higher-level network plugin facade (`plugin_tap.go`) delegates network lifecycle calls to this runtime.

### 2.1 Key Types and Interfaces

| Component | Description | Source Reference |
|-----------|-------------|------------------|
| `NetworkRuntime` interface | Defines methods `EnsureNetwork`, `ReleaseNetwork`, `UpdateNetworkPolicy`, `GetTapFile`, `Health` etc. | [Cubelet/network/runtime/controller.go:34-45]() |
| `NetworkController` | Core runtime implementation of network lifecycle and resource management. | [Cubelet/network/runtime/controller.go:47-66]() |
| `Config` struct | Configuration for the network plugin, includes TAP pool size, node CIDR, device names, MTU, CubeEgress/CubeRouter flags, etc. | [Cubelet/network/plugin_tap.go:39-68]() |
| `local` struct | Bridge object for the legacy plugin facade delegating to `NetworkRuntime`. Holds config and state store reference. | [Cubelet/network/plugin_tap.go:70-75]() |

### 2.2 Workflow Integration

- The legacy network plugin wires into the Cubelet workflow via `initTapPlugin()` which creates a `NetworkController` instance passing config fields (e.g., node CIDR, MVM IP/MAC, TAP init counts), then performs a health check to verify readiness [Cubelet/network/plugin_tap.go:81-126]().
- On sandbox creation, `Create()` decodes the network plan, builds CubeVS network policies and DNS settings, then calls `runtime.EnsureNetwork()` to reserve TAPs and configure CubeVS maps. It translates the response back into the legacy shim's expected network metadata [Cubelet/network/plugin_tap.go:166-218]().
- Release and Reconcile operations similarly delegate their execution to the `NetworkRuntime`.

---

## 3. Network Lifecycle Flows

### 3.1 EnsureNetwork

- Called when a sandbox starts or resumes.
- Allocates or reuses a TAP device for the sandbox.
- Assigns IP/MAC addresses within the node's configured CIDR.
- Sets up CubeVS eBPF maps for sandbox packet processing, such as `mvmip_to_ifindex` and `ifindex_to_mvmmeta`.
- Configures routes, ARP neighbors, and DNS according to the sandbox's specification and policy.
- Persists the allocated network state locally.

### 3.2 ReleaseNetwork

- Called on sandbox termination.
- Tears down TAP devices or returns them to the reusable pool depending on policy.
- Cleans up CubeVS and eBPF map entries to remove sandbox references.
- Updates local store to reflect released resources.

### 3.3 Reconcile

- Periodic or startup-triggered operation to recover lost or inconsistent network state.
- Loads persisted network state from local store.
- Queries host system TAP devices and reconciles with persisted state.
- Re-populates CubeVS BPF maps and resets policies as needed.
- Identifies TAPs still in use or orphaned and cleans up accordingly.

---

## 4. TAP Device Management and CubeVS Mapping

- TAP devices represent virtual Ethernet interfaces connected to MicroVM guests.
- The network runtime manages a **TAP pool** to reduce latency in sandbox startup by pre-creating TAP interfaces [Cubelet/network/plugin_tap.go:41-42]().
- Each TAP device has a unique ifindex and is mapped into CubeVS eBPF maps under the guest IP and metadata, enabling the eBPF programs to efficiently route and filter packet flows [CubeNet/cubevs/map.h:13-32]().

---

## 5. Systemnet Device Handling

System networking support is encapsulated in the `systemnet` package, which validates and collects host uplink device metadata used by CubeVS.

- The `HostDevice` struct holds interface index, name, IP, mask, hardware address, and gateway MAC [Cubelet/network/runtime/systemnet/device.go:134-142]().
- `GetHostDevice(name string)` fetches the active interface, its primary IPv4 address, subnet mask, and resolves the gateway MAC address through ARP [Cubelet/network/runtime/systemnet/device.go:151-175]().

The gateway MAC resolution retries multiple times if the ARP cache doesn't contain the entry, sending UDP probes to stimulate ARP [Cubelet/network/runtime/systemnet/device.go:18-117]().

---

## 6. Host-Port to Guest Proxying

- The network runtime manages host-side port mappings to direct incoming traffic on the node to appropriate sandbox guest IP:port endpoints.
- This involves setting up SNAT/DNAT rules in CubeVS BPF maps (`remote_port_mapping` and `local_port_mapping`) and maintaining session tracking for reliability and rollback correctness [CubeNet/src/map.h:34-84]().

---

## 7. Local State Persistence and Startup Recovery

- The runtime persists all network allocations, TAP bindings, and metadata to a BoltDB-backed store (`networkstore`).
- On startup, the `Reconcile` logic reads persisted entries and performs health checks to determine TAP presence.
- It reconciles BPF map states and host network devices to ensure continuity of sandbox reachability.
- Orphaned network state is cleaned up, ensuring no leaked resources.
- Health check calls also verify CubeVS dataplane readiness and kernel interface status [Cubelet/network/plugin_tap.go:121-164]().

---

## 8. DNS and Host Route Setup

- Cubelet configures a dummy network device (`cube-dns0`) bound to a loopback IP and sets routes for `.cube.app` domains routing through CoreDNS running in a container.
- This setup isolates sandbox DNS resolution while allowing host and sandbox integration.
- Helper scripts like `dns-host-route-up.sh` automate the creation and configuration of this dummy device, including integration with systemd-resolved or network-manager's dnsmasq [deploy/one-click/scripts/systemd/dns-host-route-up.sh:1-145]().

---

## 9. Code Entity Map: Network Plugin to Runtime

```mermaid
graph TD
    PLUGIN["network plugin (plugin_tap.go)"]
    LOCAL["local struct (plugin_tap.go)"]
    RUNTIME["NetworkRuntime interface"]
    CONTROLLER["NetworkController implementation (controller.go)"]
    STORE["networkstore Store (persistent state)"]
    SYSNET["systemnet device (device.go)"]
    CUBEVS["CubeVS BPF maps"]

    PLUGIN -->|initTapPlugin()| LOCAL
    LOCAL -->|calls| RUNTIME
    RUNTIME --> CONTROLLER
    CONTROLLER --> STORE
    CONTROLLER --> SYSNET
    CONTROLLER --> CUBEVS
```

---

## 10. Diagram: EnsureNetwork Flow (Natural Language to Code)

```mermaid
sequenceDiagram
    participant Plugin as "network plugin (plugin_tap.go)"
    participant Runtime as "NetworkRuntime (NetworkController)"
    participant Sysnet as "systemnet device (device.go)"
    participant CubeVS as "CubeVS BPF maps"
    participant Store as "networkstore (BoltDB)"

    Plugin->>Runtime: EnsureNetwork(sandbox request)
    Runtime->>Sysnet: validate host device, gateway MAC
    Runtime->>Runtime: allocate IP/MAC, create TAP device
    Runtime->>CubeVS: update eBPF maps (mvmip_to_ifindex, ifindex_to_mvmmeta)
    Runtime->>Store: persist sandbox network state
    Runtime-->>Plugin: EnsureNetworkResponse with network info
```

---

## 11. Summary

The Node Network Runtime is a critical component of Cubelet that manages the networking stack for sandbox MicroVMs at node-level. It abstracts TAP device lifecycle, maintains network configuration state, interacts with the CubeVS eBPF dataplane, and sets up DNS and host routes for sandbox network connectivity. Through its modular interface and persistent store, it supports robust recovery and consistent network environment across node restarts.

---

**Sources:**  
- [Cubelet/network/plugin_tap.go:1-187]()  
- [Cubelet/network/plugin_tap_create_test.go:26-175]()  
- [Cubelet/network/runtime/systemnet/device.go:1-175]()  
- [Cubelet/network/runtime/controller.go:34-66]()  
- [CubeNet/cubevs/map.h:1-84]()  
- [deploy/one-click/scripts/systemd/dns-host-route-up.sh:1-145]()

---

# Page: CubeProxy — Reverse Proxy & TLS

# CubeProxy — Reverse Proxy & TLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeProxy/Dockerfile](CubeProxy/Dockerfile)
- [CubeProxy/conf/includes/envd_streaming_host_route.inc](CubeProxy/conf/includes/envd_streaming_host_route.inc)
- [CubeProxy/conf/includes/envd_streaming_path_route.inc](CubeProxy/conf/includes/envd_streaming_path_route.inc)
- [CubeProxy/lua/admin_phase.lua](CubeProxy/lua/admin_phase.lua)
- [CubeProxy/lua/backend_cache.lua](CubeProxy/lua/backend_cache.lua)
- [CubeProxy/lua/balancer_phase.lua](CubeProxy/lua/balancer_phase.lua)
- [CubeProxy/lua/header_filter_phase.lua](CubeProxy/lua/header_filter_phase.lua)
- [CubeProxy/lua/init_worker_phase.lua](CubeProxy/lua/init_worker_phase.lua)
- [CubeProxy/lua/log_phase.lua](CubeProxy/lua/log_phase.lua)
- [CubeProxy/lua/path_rewrite_phase.lua](CubeProxy/lua/path_rewrite_phase.lua)
- [CubeProxy/lua/proxy_registry.lua](CubeProxy/lua/proxy_registry.lua)
- [CubeProxy/lua/redis_iresty.lua](CubeProxy/lua/redis_iresty.lua)
- [CubeProxy/lua/rewrite_phase.lua](CubeProxy/lua/rewrite_phase.lua)
- [CubeProxy/lua/sandbox_backend.lua](CubeProxy/lua/sandbox_backend.lua)
- [CubeProxy/lua/sandbox_state.lua](CubeProxy/lua/sandbox_state.lua)
- [CubeProxy/lua/utils.lua](CubeProxy/lua/utils.lua)
- [CubeProxy/nginx.conf](CubeProxy/nginx.conf)
- [CubeProxy/tests/backend_cache_test.lua](CubeProxy/tests/backend_cache_test.lua)
- [CubeProxy/tests/sandbox_backend_cache_test.lua](CubeProxy/tests/sandbox_backend_cache_test.lua)
- [CubeProxy/tests/sandbox_route_lookup_test.lua](CubeProxy/tests/sandbox_route_lookup_test.lua)
- [deploy/one-click/coredns/docker-compose.yaml.template](deploy/one-click/coredns/docker-compose.yaml.template)
- [deploy/one-click/cubeproxy/docker-compose.yaml.template](deploy/one-click/cubeproxy/docker-compose.yaml.template)
- [deploy/one-click/scripts/cube-diag/check-deps.sh](deploy/one-click/scripts/cube-diag/check-deps.sh)
- [deploy/one-click/scripts/cube-diag/check-procs.sh](deploy/one-click/scripts/cube-diag/check-procs.sh)
- [deploy/one-click/scripts/cube-diag/collect-logs.sh](deploy/one-click/scripts/cube-diag/collect-logs.sh)
- [deploy/one-click/scripts/cube-diag/cube-check.sh](deploy/one-click/scripts/cube-diag/cube-check.sh)
- [deploy/one-click/support/docker-compose.yaml.template](deploy/one-click/support/docker-compose.yaml.template)
- [deploy/one-click/webui/docker-compose.yaml.template](deploy/one-click/webui/docker-compose.yaml.template)
- [docs/guide/https-and-domain.md](docs/guide/https-and-domain.md)
- [docs/zh/guide/https-and-domain.md](docs/zh/guide/https-and-domain.md)
- [tests/e2e/sdk_compat/cases/commands/test_connect_stream.py](tests/e2e/sdk_compat/cases/commands/test_connect_stream.py)

</details>



CubeProxy is the edge networking component in CubeSandbox responsible for routing all sandbox SDK traffic. It is implemented as an extended Nginx (OpenResty) server augmented by Lua scripts. Its duties include:

- Parsing the `Host` header of incoming requests in the format `<port>-<sandbox_id>.<domain>` to dynamically determine target sandboxes.
- Supporting an alternative URL path-based sandbox routing mode.
- Consulting Redis for sandbox metadata and backend addresses.
- Performing TLS termination with certificates generated via `mkcert` or custom certs.
- Forwarding HTTP, WebSocket, and plaintext gRPC traffic to internal sandbox MicroVM IPs.
- Integrating with the Cube Lifecycle Manager for auto-pause/auto-resume of sandboxes.
- Providing a Docker image for seamless deployment.

---

## Purpose and Architecture

CubeProxy is the **primary ingress reverse proxy** that converts external SDK requests into internal sandbox IP:port connections, thereby connecting external clients to sandboxes securely and at low latency.

### Routing Modes

CubeProxy supports three parallel routing modes sharing a common Redis routing backend:

| Mode         | Description                                                                                  |
|--------------|----------------------------------------------------------------------------------------------|
| Host-based   | Parses the HTTP `Host` header of the form `<port>-<sandbox_id>.<domain>`                     |
| Path-based   | Parses HTTP request URL paths of the form `/sandbox/<sandbox-id>/<port>/<rest>?<query>`      |
| gRPC ingress | Dedicated HTTP/2 plaintext gRPC listener on a separate port; routes by `:authority` header  |

Host-based mode is suited for SPAs and frontend apps using root-absolute resource URLs, while path-based is for easier quick access without DNS/TLS setup. gRPC ingress supports clients unable to use wildcard DNS or TLS.

### Data Flow for Host-based Routing

```mermaid
graph TD
    SDKClient["SDK Client Request: Host=<port>-<sandbox_id>.<domain>"]
    CubeProxy["CubeProxy (nginx + Lua)"]
    Redis["Redis Metadata Store"]
    Sandbox["Sandbox MicroVM (SandboxIP:port)"]

    SDKClient -->|Request arrives over HTTPS (TLS Termination)| CubeProxy
    CubeProxy -->|Parse Host, extract sandbox_id, port| CubeProxy
    CubeProxy -->|Query Redis for sandbox backend metadata| Redis
    Redis -->|Return sandbox HostIP, SandboxIP, Port mappings| CubeProxy
    CubeProxy -->|Direct request proxied to internal Sandbox IP| Sandbox
    Sandbox -->|Response| SDKClient
```

---

## Implementation Details

### Nginx + OpenResty Core

- Based on an OpenResty Alpine image customized in `CubeProxy/Dockerfile` [CubeProxy/Dockerfile:5-29]().
- Main Nginx configuration in `CubeProxy/nginx.conf` sets worker counts, buffering, gzip, timeouts, upstream block with custom Lua balancer [CubeProxy/nginx.conf:1-177]().
- Environment variables are whitelisted in nginx.conf for Lua workers to access (such as Redis host, token config, proxy IDs).
- Custom log format captures detailed request info including `backend_ip` for sandboxes [CubeProxy/nginx.conf:41-46]().

### Request Handling Pipeline

#### Host-based Routing (rewrite_phase.lua)

- Lua script `lua/rewrite_phase.lua` is triggered in the nginx rewrite phase to parse the `Host` header.
- It extracts the sandbox ID and container port from the host string of form `<port>-<sandbox_id>.<domain>` [CubeProxy/lua/rewrite_phase.lua (not fully shown, inferred)].
- This parsed info is stored in Lua ngx variables for use downstream (balancer & header filter phases).

#### Path-based Routing (path_rewrite_phase.lua)

- Handles requests matching `/sandbox/<sandbox-id>/<container-port>/...` path style.
- Extracts sandbox ID and port, strips the prefix from upstream URI, and rewrites to `/` + remainder path, preserving query [CubeProxy/lua/path_rewrite_phase.lua:1-44]().
- Also triggers auto-pause gating by consulting sandbox paused state.
- Sets up proxy headers `X-Forwarded-Prefix` and rewrites `Location` and cookie `Path` headers to scope to the path prefix [CubeProxy/conf/includes/envd_streaming_path_route.inc (referenced)].

#### Backend Discovery (sandbox_backend.lua)

- Key module that queries Redis for sandbox backend routing metadata.
- Uses Redis keys with namespacing like `cube:v1:shared:sandbox:proxy:{sandbox_id}`, falling back to legacy keys.
- Caches routing info in `ngx.shared.local_cache` to reduce Redis queries [CubeProxy/lua/sandbox_backend.lua:79-166]().
- Enforces `AllowPublicTraffic` boolean; rejects unauthorized requests with HTTP 403 if sandbox is restricted and token headers do not match [CubeProxy/lua/sandbox_backend.lua:14-46]().
- Determines appropriate backend IP (sandbox IP or host IP + mapped port) depending on caller host.
- Supports `maskRequestHost` rewriting to customize Host header sent upstream, with original Host saved in `X-Forwarded-Host` [docs/guide/https-and-domain.md:90-120]().

### Load Balancer Phase (balancer_phase.lua)

- Sets the upstream target IP/port dynamically according to sandbox routing metadata retrieved from Redis/local cache.
- Works for both HTTP/1.1 and HTTP/2 gRPC upstream connections.
- Balancing logic performed inside this Lua balancer [CubeProxy/nginx.conf:104-107]().

### Shared Memory Caches

- `local_cache` (lua_shared_dict) holds sandbox routing metadata to speed up backend discovery.
- Caches keys like `{sandbox_id}:HostIP`, `{sandbox_id}:SandboxIP`, `{sandbox_id}:{container_port}`, etc. [CubeProxy/lua/backend_cache.lua:1-52]().
- Also caches sandbox state and last active timestamp for auto-pause/resume coordination [CubeProxy/nginx.conf:121-132]().
- Caches Redis Sentinel master node for robust Redis failover handling [CubeProxy/lua/redis_iresty.lua (partial)].

### Automatic Sandbox Pause/Resume Integration

- CubeProxy consults shared dicts and `lua/sandbox_state.lua` to track sandbox runtime state.
- If a sandbox is paused, CubeProxy triggers an internal Nginx subrequest to `/ _sidecar_resume` (internal location) to ask Cube Lifecycle Manager (CLM) to resume it.
- Admin token and sidecar address configured via environment vars [CubeProxy/nginx.conf:155-177]() and `lua/init_worker_phase.lua` registers CubeProxy instance for status heartbeats.
- This design allows CubeProxy to transparently gate traffic to paused sandboxes and ensure auto-resume before proxying.

### TLS Termination & HTTPS/DNS Management

- CubeProxy terminates TLS for incoming HTTPS requests on port 443.
- Supports both self-signed `mkcert` certificates for development and operator-provided cert/key for production [docs/guide/https-and-domain.md:151-186]().
- The one-click installer preconfigures `cube.app` wildcard wildcard domain with built-in CoreDNS to resolve `*.cube.app` to CubeProxy node IP [docs/guide/https-and-domain.md:30-33]().
- Production deployments should configure wildcard DNS pointing at CubeProxy nodes and supply certificates.
- TLS settings configured inside nginx.conf (not fully shown).

### Docker Containerization

- CubeProxy is packaged as a Docker image derived from OpenResty Alpine [CubeProxy/Dockerfile:1-29]().
- The Dockerfile installs required packages, configures timezone, mounts certificates and nginx conf as volumes.
- Container exposes ports `8080`, `8081` (main HTTP/HTTPS proxy), and `9090` (gRPC ingress) [CubeProxy/Dockerfile:25-25]().
- Environment variables configure runtime Redis, registry, and admin URLs in docker-compose templates [deploy/one-click/cubeproxy/docker-compose.yaml.template:1-31]().

---

## Detailed Data Flow and Component Mapping

```mermaid
graph TD
  subgraph Client
    Client["E2B SDK Client"]
  end

  subgraph Proxy["CubeProxy nginx + Lua"]
    REQ_PARSE["Rewrite Phase lua/rewrite_phase.lua\nParse Host header or gRPC :authority"]
    PATH_PARSE["Path Rewrite Phase lua/path_rewrite_phase.lua\nParse /sandbox/<id>/<port>/ path"]
    SANDBOX_BACKEND["Backend Resolver lua/sandbox_backend.lua\nQuery Redis + local_cache"]
    BALANCER["Balancer Phase lua/balancer_phase.lua\nSelect sandbox IP:port upstream"]
    LOG_PHASE["Log Phase lua/log_phase.lua\nRequest logging & activity tracking"]
    ADMIN_PHASE["Admin Phase lua/admin_phase.lua\nAuto-pause/resume coordination"]
  end

  subgraph Redis
    REDIS["Redis Sentinel/Standalone\nStores sandbox proxy metadata"]
  end

  subgraph Sandbox
    SANDBOX_VM["Sandbox MicroVM\n(SandboxIP + container port)"]
  end

  Client -->|HTTPS or HTTP/gRPC| REQ_PARSE
  Client -->|Path mode requests| PATH_PARSE
  REQ_PARSE --> SANDBOX_BACKEND
  PATH_PARSE --> SANDBOX_BACKEND
  SANDBOX_BACKEND --> REDIS
  SANDBOX_BACKEND --> BALANCER
  BALANCER --> SANDBOX_VM
  BALANCER --> LOG_PHASE --> ADMIN_PHASE
  ADMIN_PHASE --> SANDBOX_BACKEND
```

```mermaid
graph LR
  proxy_registry["proxy_registry.lua\n(init_worker phase)"]
  redis_iresty["redis_iresty.lua\n(Redis Sentinel & failover)"]
  sandbox_backend["sandbox_backend.lua\n(backend metadata and token enforcement)"]
  backend_cache["backend_cache.lua\n(in-memory cache helper)"]
  path_rewrite["path_rewrite_phase.lua\n(path parsing and URI rewrite)"]
  rewrite_phase["rewrite_phase.lua\n(host parsing)"]
  balancer_phase["balancer_phase.lua\n(upstream selection)"]
  utils["utils.lua\n(error handling, gRPC status map)"]

  rewrite_phase --> sandbox_backend
  path_rewrite --> sandbox_backend
  sandbox_backend --> backend_cache
  sandbox_backend --> redis_iresty
  balancer_phase --> sandbox_backend
  balancer_phase --> utils
  proxy_registry --> rewrite_phase
```

---

## Key Code Components and Excerpts

### Parsing the Host Header and Request URI

- `lua/rewrite_phase.lua`: Parse the `Host` header format `'port-sandboxid.domain'`, extracting `ins_id` and `container_port`. Stores in `$ins_id` and `$container_port`.  
- `lua/path_rewrite_phase.lua` parses `/sandbox/<id>/<port>` URL paths, rewrites upstream URI, and consults `sandbox_state.lua` for auto-pause gating.  
  See `lua/path_rewrite_phase.lua:12-45` and `docs/guide/https-and-domain.md:62-75` for details.

### Backend Resolution and Access Control

- `lua/sandbox_backend.lua`: Queries Redis keys (`cube:v1:shared:sandbox:proxy:{id}`), falling back to legacy keys. It reads metadata including IP addresses, public traffic flags, traffic access tokens, and mask request host config [CubeProxy/lua/sandbox_backend.lua:79-166]().  
- Enforces public access using traffic tokens: if `AllowPublicTraffic` is `"false"` and client token header mismatches, rejects with HTTP 403 [CubeProxy/lua/sandbox_backend.lua:14-46]().  
- Decides backend IP and port dynamically depending on whether the client is on the same host or external.

### Local Cache Helpers

- `backend_cache.lua` manages the `ngx.shared.local_cache` keys which mirror Redis values for rapid route lookup [CubeProxy/lua/backend_cache.lua:20-50]().

### Redis Client with Sentinel Support

- `redis_iresty.lua` implements connection to Redis with retry and Sentinel master resolution, caching master address for failover resilience [CubeProxy/lua/redis_iresty.lua:1-178]().

### TLS & HTTPS Setup

- CubeProxy listens on 443 and 80 for HTTPS/HTTP [CubeProxy/nginx.conf:177-192]().  
- Operators are expected to install certificates for the domain or use `mkcert` for development [docs/guide/https-and-domain.md:150-186]().  
- One-click install sets up built-in CoreDNS to resolve `*.cube.app`.

### Docker Deployment

- Dockerfile sets up nginx, copies Lua scripts and configuration, exposes proxy ports, and runs nginx [CubeProxy/Dockerfile:1-29]().  
- `docker-compose.yaml.template` shows environment variables for Redis and registry setup needed for production deployments [deploy/one-click/cubeproxy/docker-compose.yaml.template:8-31]().

---

## Summary

CubeProxy is a high-performance, Lua-augmented Nginx reverse proxy that forms the critical traffic ingress point in the CubeSandbox networking architecture. It dynamically routes sandbox SDK requests by inspecting the request `Host` or URL path, enforcing access tokens, and proxying requests to sandbox MicroVMs according to live Redis metadata. TLS is terminated here with flexible certificate options, and the proxy cooperates closely with Cube Lifecycle Manager for sandbox auto-pause/resume orchestration. Its pluggable Lua modular design enables extensibility and maintainability in distributed sandbox deployments.

---

## References and Sources

- [CubeProxy/nginx.conf:1-177]()  
- [CubeProxy/lua/sandbox_backend.lua:1-166]()  
- [CubeProxy/lua/path_rewrite_phase.lua:1-44]()  
- [CubeProxy/lua/backend_cache.lua:1-52]()  
- [CubeProxy/lua/redis_iresty.lua:1-178]()  
- [CubeProxy/lua/utils.lua:1-104]()  
- [CubeProxy/Dockerfile:1-29]()  
- [deploy/one-click/cubeproxy/docker-compose.yaml.template:1-31]()  
- [docs/guide/https-and-domain.md:9-150]()  
- [CubeProxy/lua/init_worker_phase.lua:1-29]()

---

# Page: CubeEgress — L7 Egress Policy Engine

# CubeEgress — L7 Egress Policy Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/Dockerfile](CubeEgress/Dockerfile)
- [CubeEgress/lua/admin.lua](CubeEgress/lua/admin.lua)
- [CubeEgress/lua/policy.lua](CubeEgress/lua/policy.lua)
- [CubeEgress/nginx.conf](CubeEgress/nginx.conf)
- [CubeEgress/openresty/Dockerfile](CubeEgress/openresty/Dockerfile)
- [CubeEgress/openresty/Makefile](CubeEgress/openresty/Makefile)
- [Cubelet/pkg/cubelet/versioninfo/collector.go](Cubelet/pkg/cubelet/versioninfo/collector.go)
- [Cubelet/pkg/cubelet/versioninfo/collector_test.go](Cubelet/pkg/cubelet/versioninfo/collector_test.go)
- [deploy/kubernetes/chart/templates/node-installer-daemonset.yaml](deploy/kubernetes/chart/templates/node-installer-daemonset.yaml)
- [deploy/kubernetes/images/scripts/test-stage-kernel-select.sh](deploy/kubernetes/images/scripts/test-stage-kernel-select.sh)
- [deploy/one-click/tests/test_release_manifest_contract.sh](deploy/one-click/tests/test_release_manifest_contract.sh)
- [deploy/pvm/build-pvm-guest-vmlinux.sh](deploy/pvm/build-pvm-guest-vmlinux.sh)
- [deploy/pvm/build-pvm-host-kernel-pkg.sh](deploy/pvm/build-pvm-host-kernel-pkg.sh)
- [deploy/pvm/common.sh](deploy/pvm/common.sh)
- [deploy/pvm/configs/README.md](deploy/pvm/configs/README.md)
- [deploy/pvm/grub/host_grub_config.sh](deploy/pvm/grub/host_grub_config.sh)
- [deploy/pvm/pvm_setup.sh](deploy/pvm/pvm_setup.sh)
- [docs/guide/restrict-public-access.md](docs/guide/restrict-public-access.md)
- [docs/guide/security-proxy.md](docs/guide/security-proxy.md)
- [docs/zh/guide/restrict-public-access.md](docs/zh/guide/restrict-public-access.md)
- [docs/zh/guide/security-proxy.md](docs/zh/guide/security-proxy.md)
- [sdk/go/aligned_test.go](sdk/go/aligned_test.go)
- [sdk/go/policy.go](sdk/go/policy.go)
- [sdk/node/src/policy.ts](sdk/node/src/policy.ts)
- [sdk/node/test/policy.test.ts](sdk/node/test/policy.test.ts)
- [sdk/python/cubesandbox/_policy.py](sdk/python/cubesandbox/_policy.py)
- [sdk/python/tests/test_policy.py](sdk/python/tests/test_policy.py)
- [tests/e2e/sdk_compat/cases/lifecycle/test_auto_lifecycle.py](tests/e2e/sdk_compat/cases/lifecycle/test_auto_lifecycle.py)
- [tests/e2e/sdk_compat/cases/lifecycle/test_create.py](tests/e2e/sdk_compat/cases/lifecycle/test_create.py)
- [tests/e2e/sdk_compat/cases/network/test_dns_allow.py](tests/e2e/sdk_compat/cases/network/test_dns_allow.py)
- [tests/e2e/sdk_compat/cases/network/test_l7_egress.py](tests/e2e/sdk_compat/cases/network/test_l7_egress.py)
- [tests/e2e/sdk_compat/cases/network/test_policy.py](tests/e2e/sdk_compat/cases/network/test_policy.py)
- [tests/e2e/sdk_compat/framework/l7_egress.py](tests/e2e/sdk_compat/framework/l7_egress.py)
- [tests/e2e/sdk_compat/framework/network_probe.py](tests/e2e/sdk_compat/framework/network_probe.py)

</details>



CubeEgress is the per-sandbox Layer 7 (L7) egress proxy responsible for enforcing outbound network policy. Implemented atop **OpenResty (Nginx + Lua)**, it transparently proxies sandbox outbound HTTP and HTTPS requests, applying fine-grained policy controls including filtering, credential injection, and audit logging. CubeEgress acts as a TLS MITM proxy, dynamically minting leaf certificates signed by a cluster-wide Root CA baked into sandbox templates.

## Purpose and Scope

CubeEgress runs as a privileged container on the compute node's host network. Its primary responsibilities are:
- **L7 Policy Enforcement:** Match and filter outbound traffic by SNI, Host header, HTTP Method, Path, Scheme, and Destination Port.
- **Credential Injection:** Inject headers containing secrets (e.g., Authorization tokens) transparently into egress requests.
- **TLS MITM:** Terminate sandbox TLS traffic and re-sign with a cluster Root CA to enable inspection and rewriting.
- **Audit Logging:** Persist per-request audit records including decision, latency, and TLS handshake info in JSONL format.
- **Admin API:** Provide a local RESTful control-plane API to load and update policies per sandbox IP.
- **Bootstrap and Certificate Baking:** Integrate with CubeMaster to bake Root CA trust into sandbox templates and ensure consistent CA material on hosts.
- **Route-Aware Routing:** Support the "cube-router" mode to embed route info in egress and respect policy-driven routing.
- **Restricting Public Access:** Enforce policies that can deny unrestricted public outbound traffic from sandboxes.

This page covers the architecture, data model, admin API, certificate signing, audit logging, bootstrap flow, and best practices/hardening.

Sources:  
`[CubeEgress/lua/admin.lua:1-23]()`, `[CubeEgress/Dockerfile:33-43]()`

---

## Policy Data Model

CubeEgress policies are per-sandbox lists of ordered rules, evaluated by first-match-wins. Each rule defines a `Match` condition and an `Action` to apply if matched.

### Rule Structure

| Field   | Type                  | Description                                       |
|---------|-----------------------|-------------------------------------------------|
| `Name`  | string                | Human-readable identifier for audit and debug. |
| `Match` | object                | Conditions on requests to match (host, sni, etc.) |
| `Action`| object                | What to do (allow/deny, audit level, inject headers) |

### Match Conditions

Match fields (all optional, ANDed together):

| Field   | Type     | Notes                                                       |
|---------|----------|-------------------------------------------------------------|
| `SNI`   | string   | TLS ClientHello SNI, supports leading `*.` wildcard.        |
| `Host`  | string   | HTTP `Host` header, supports leading `*.` wildcard.         |
| `Method`| []string | HTTP methods matched with OR semantics within list.         |
| `Path`  | string   | Request path, exact or prefix match with trailing `*`.      |
| `Scheme`| string   | `"http"` or `"https"` (case-insensitive).                   |
| `Port`  | int      | Destination TCP port, must be paired with `Scheme`.         |

Rules must be consistent: all rules for the same `(host, port)` share the same `scheme`. Port and scheme pairs drive which TCP port CubeEgress intercepts on the sandbox side.

### Action

| Field  | Type            | Description                               |
|--------|-----------------|-------------------------------------------|
| `Allow`| bool            | `true` to allow the request; `false` to deny (HTTP 403). |
| `Audit`| string          | Audit verbosity; defaults to `"metadata"` if unset.       |
| `Inject`| []Inject       | List of header credentials to inject on allowed HTTPS requests. |

### Injected Credentials

`Inject` objects specify a header name, a secret value, and optionally a formatting string (default `"${SECRET}"`). CubeEgress injects these headers outbound without exposing secrets inside the sandbox.

### Validation

The SDK and CubeEgress enforce consistent constraints on:
- Valid ports `[1,65535]` when set with a scheme.
- Scheme normalization and validation (`http`/`https`).
- Injected secret size limits (`<= 2048 bytes`).
- Rules with DNS domain names or single IPs (no CIDRs in L7).
- At most 8 distinct `(port, scheme)` tuples per host.

Sources:  
- SDK: `[sdk/go/policy.go:12-160]()`, `[sdk/python/cubesandbox/_policy.py:1-188]()`,  
- Tests: `[tests/e2e/sdk_compat/cases/network/test_l7_egress.py:1-191]()`

---

## Architecture and Data Flow

CubeEgress operates as a host-network container running OpenResty with embedded Lua modules. It is bound to IP `192.168.0.1` on ports 8080 (HTTP) and 8443 (HTTPS) with TPROXY sockets enabling transparent interception. The eBPF-based CubeVS data plane marks outbound packets for redirection to these listeners.

### Overview Diagram

```mermaid
graph TD
    A["Sandbox Guest VM Application"]
    B["CubeVS eBPF Network Virtualization"]
    C["iptables TPROXY Redirect"]
    D["CubeEgress OpenResty Proxy (nginx + lua)"]
    E["Lua shared_dict: policy_store & meta_store"]
    F["cert_signer.lua (Dynamic TLS MITM leaf certs)"]
    G["Audit Logging (/data/log/cube-egress/access.jsonl)"]
    H["Admin API (/admin/v1/*)"]
    I["Upstream Internet APIs"]

    A -->|Outbound traffic HTTP/HTTPS| B
    B -->|Packet mark + TPROXY redirect| C
    C -->|Transparent TCP proxy to 192.168.0.1:8080/8443| D
    D -->|Lookup Policy in shared_dict| E
    D -->|Intercept TLS, generate leaf cert| F
    D -->|Log decisions| G
    H -->|Load/Update policies| E
    D -->|Proxy pass to original destination| I
```

### Key Components in Process

- **`nginx.conf`** configures OpenResty's worker processes, environment variables, shared Lua dictionaries, and logging format.
- **`policy.lua`** implements policy matching logic and rule enforcement.
- **`cert_signer.lua`** dynamically signs and mints TLS certificates on the fly to establish MITM.
- **`admin.lua`** provides the REST API to push policies into shared memory and dump current state.
- Audit logs record every request with rich metadata on latency, host, TLS details, and upstream interaction.

Sources:  
`[CubeEgress/nginx.conf:1-195]()`, `[CubeEgress/lua/admin.lua:1-23]()`, `[CubeEgress/lua/admin.lua:186-198]()`, `[CubeEgress/Dockerfile:33-43]()`, `[tests/e2e/sdk_compat/cases/network/test_l7_egress.py:1-191]()`

---

## Admin API and Bootstrap Flow

CubeEgress exposes a RESTful Admin API on port 9091 for managing per-sandbox policies:

- `GET /admin/v1/policies` — retrieve all active policies with secrets redacted.
- `PUT /admin/v1/policies/{sandbox_ip}` — overwrite all rules for a given sandbox.
- `PATCH /admin/v1/policies/{sandbox_ip}` — partially update rules.
- `GET /admin/v1/health` — liveness check returning active policy count.

Policies pushed via the Admin API are stored in Lua shared dictionaries (`policy_store`) for efficient lookup.

### Bootstrap Flow

- On startup, `init_by_lua_block` loads the `cert_signer`, initializes the audit logger, and loads policy modules.
- The container consumes CA certificates and keys baked into `/etc/cube/ca`.
- The agent or CubeMaster prepares the CA via `cube-egress-prepare.sh`.
- Connection to Cubelet and Network Agent orchestrates policy pushes.

Sources:  
`[CubeEgress/lua/admin.lua:44-63]()`, `[CubeEgress/lua/admin.lua:186-198]()`, `[deploy/one-click/scripts/systemd/cube-egress-prepare.sh:12-27]()`

---

## Certificate Signing and CA Baking

### MITM CA and Dynamic Leaf Certificates

- CubeEgress holds a cluster-wide **Root CA key and cert** (`cube-root-ca.key` and `cube-root-ca.crt`) in `/etc/cube/ca`.
- This CA is used dynamically to sign leaf certificates for intercepted TLS connections.
- The `ssl_certificate_by_lua_block` hook leverages `cert_signer.lua` to generate leaf certs per SNI on-the-fly.
- Leaf cert TTL is typically 7 days; caching minimizes signing overhead.

### Root CA Baking into Sandbox Templates

- CubeMaster embeds the cluster Root CA certificate into sandbox template rootfses.
- When the sandbox boots, its trusted system store includes this CA, ensuring sandbox TLS clients trust CubeEgress MITM.
- During host initialization, the CA key and cert are pulled securely from CubeMaster to ensure consistency.
- The `cube-egress-prepare.sh` script is the orchestrator for generating, fetching, and validating CA assets.

### Deployment Diagram for CA Baking

```mermaid
graph LR
    CM["CubeMaster Control Plane"]
    HostPrep["cube-egress-prepare.sh (Compute Node Preparation)"]
    HostCA["/etc/cube/ca/ root CA key+cert"]
    SandboxTpl["Sandbox Template (RootFS)"]
    Sandbox["Running Sandbox VM"]

    CM -->|Distribute CA key+cert| HostPrep
    HostPrep -->|Install CA key+cert| HostCA
    CM -->|Inject public CA cert| SandboxTpl
    SandboxTpl -->|Sandbox boots & trusts CA| Sandbox
```

Sources:  
`[deploy/one-click/scripts/systemd/cube-egress-prepare.sh:12-27]()`,  
`[CubeEgress/lua/admin.lua:150-198]()`,  
`[CubeEgress/nginx.conf:30-51]()`

---

## Audit Logging

- Each request handled by CubeEgress results in an audit log entry written to `/data/log/cube-egress/access.jsonl`.
- Logged fields include timestamps, sandbox IP, destination IP and port, request scheme, host, HTTP method, request path, and status.
- TLS-specific info such as cipher and protocol version, plus upstream response status and latency, are also tracked.
- Audit logging is performed asynchronously via Lua and periodically flushed.

Sources:  
`[CubeEgress/nginx.conf:58-77]()`, `[CubeEgress/lua/admin.lua:130-150]()`

---

## Route-Aware Egress and Public Access Controls

- CubeEgress supports route-aware egress by coordinating with CubeRouter, embedding route info into egress connections.
- Public internet egress can be selectively enabled or disabled per sandbox policy via `allowPublicTraffic` and related fields.
- Domain-specific allow/deny rules augment L3/L4 allow_out and deny_out for fine-grained outbound control.
- Absent rules deny all by default to enforce a least-privilege security posture.

Sources:  
`[sdk/go/policy.go:110-160]()`, `[docs/guide/security-proxy.md:3-164]()`, `[tests/e2e/sdk_compat/cases/network/test_policy.py]()`  

---

## Deployment and Hardening

- The CubeEgress container is built on a base OpenResty image with the addition of LuaRocks-installed modules (`lua-resty-http`, `lua-resty-openssl`) for HTTP client and TLS operations.
- Runs as non-root user `cube-proxy` (UID 8049) for process isolation and security.
- CA key permissions restricted (040 / 0640) to root and `cube-proxy` group.
- Placeholder certificates boot CubeEgress before dynamic cert signing is active.
- Nginx worker_rlimit_nofile is raised for heavy concurrent connections.
- Debug and dump modules allow runtime troubleshooting without restarting.
- Extensive request and response logging aids forensic analysis.

Sources:  
`[CubeEgress/Dockerfile:1-43]()`, `[deploy/one-click/scripts/systemd/cube-egress-prepare.sh:40-52]()`, `[CubeEgress/nginx.conf:1-195]()`  

---

## Code Entity Mapping Diagram

```mermaid
graph TD
    subgraph "CubeEgress Container"
        nginx[nginx.conf]
        adminLua[admin.lua (Admin API)]
        certSigner[cert_signer.lua (Cert Signing)]
        auditLua[audit.lua (Audit Logging)]
        policyLua[policy.lua (Policy Logic)]
        startScript[start.sh]
    end

    subgraph "Sandbox Network Flow"
        sandboxVM["Sandbox Guest VM"]
        cubeVS["CubeVS eBPF Data Plane"]
        iptables["iptables TPROXY Rules"]
        egressProxy["CubeEgress Proxy (nginx + lua)"]
        upstream["External Internet/API"]
    end

    sandboxVM -->|Outbound HTTP/HTTPS| cubeVS
    cubeVS -->|Mark + Redirect| iptables
    iptables --> egressProxy
    egressProxy --> upstream

    egressProxy -->|Load Policies| adminLua
    adminLua -->|Shared Dict| policyLua
    egressProxy -->|Sign TLS Leaf Certs| certSigner
    egressProxy -->|Log Requests| auditLua
```

Sources:  
`[CubeEgress/nginx.conf]()`, `[CubeEgress/lua/admin.lua]()`, `[CubeEgress/Dockerfile]()`, `[tests/e2e/sdk_compat/cases/network/test_l7_egress.py]()`

---

## Summary

CubeEgress is a critical security and compliance component enabling highly granular, per-sandbox L7 egress control, TLS inspection, and auditability. It leverages OpenResty/Lua for flexible rule enforcement, dynamic MITM TLS proxying, and credential injection without exposing secrets to sandbox guests. The integration of CA baking into sandbox templates ensures transparent MITM capabilities trusted by sandbox clients. Admin APIs and on-host bootstrap scripts enable controlled rollout and dynamic policy updates. CubeEgress operates seamlessly with the CubeVS eBPF datapath and Cubelet orchestration for a unified sandbox networking security solution.

---

# References and Sources

- CubeEgress OpenResty configuration and Lua modules:  
  `[CubeEgress/nginx.conf:1-195]()`, `[CubeEgress/lua/admin.lua:1-198]()`, `[CubeEgress/Dockerfile:1-43]()`

- SDK policy definitions and validation:  
  `[sdk/go/policy.go:12-160]()`, `[sdk/python/cubesandbox/_policy.py:1-188]()`

- E2E SDK compatibility tests illustrating L7 egress:  
  `[tests/e2e/sdk_compat/cases/network/test_l7_egress.py:1-191]()`

- Security Proxy guide documentation (English + Chinese):  
  `[docs/guide/security-proxy.md:1-164]()`, `[docs/zh/guide/security-proxy.md:1-212]()`

- Bootstrap and CA baking scripts and flow:  
  `[deploy/one-click/scripts/systemd/cube-egress-prepare.sh:12-27]()`, `[deploy/one-click/scripts/systemd/cube-egress-prepare.sh:44-52]()`

- Cubelet version info integration detecting CubeEgress:  
  `[Cubelet/pkg/cubelet/versioninfo/collector_test.go:132-156]()`

- L7 policy client tests confirming validation logic:  
  `[sdk/go/aligned_test.go:1-208]()`

---

This completes the comprehensive technical wiki page on CubeEgress — the Layer 7 Egress Policy Engine for CubeSandbox.

---

# Page: Infrastructure & CI/CD

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-builder-image.yml](.github/workflows/build-builder-image.yml)
- [.github/workflows/build-check.yml](.github/workflows/build-check.yml)
- [.github/workflows/cube-s3lvol-test.yml](.github/workflows/cube-s3lvol-test.yml)
- [.github/workflows/fmt-check.yml](.github/workflows/fmt-check.yml)
- [.github/workflows/hypervisor-integration.yaml](.github/workflows/hypervisor-integration.yaml)
- [.github/workflows/migration-check.yml](.github/workflows/migration-check.yml)
- [.github/workflows/terraform-validate.yml](.github/workflows/terraform-validate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [CubeAPI/Makefile](CubeAPI/Makefile)
- [CubeMaster/docker/Dockerfile](CubeMaster/docker/Dockerfile)
- [CubeNet/Makefile](CubeNet/Makefile)
- [CubeS3lvol/Makefile](CubeS3lvol/Makefile)
- [CubeS3lvol/patches/apply.sh](CubeS3lvol/patches/apply.sh)
- [CubeShim/Makefile](CubeShim/Makefile)
- [Makefile](Makefile)
- [cubecow/Makefile](cubecow/Makefile)
- [deploy/one-click/CubeMaster/Dockerfile](deploy/one-click/CubeMaster/Dockerfile)
- [deploy/one-click/build-release-bundle-builder.sh](deploy/one-click/build-release-bundle-builder.sh)
- [deploy/scripts/docker-install-volume-deps.sh](deploy/scripts/docker-install-volume-deps.sh)
- [docker/Dockerfile.builder](docker/Dockerfile.builder)
- [hypervisor/scripts/dev_cli.sh](hypervisor/scripts/dev_cli.sh)
- [scripts/build-kernel.sh](scripts/build-kernel.sh)

</details>



The CubeSandbox infrastructure is designed to provide a reproducible build environment, automated kernel and image pipelines, and a streamlined deployment process for both development and production environments. This system ensures that the diverse components — including the Rust-based hypervisor and guest agents, Go-based orchestration software, and the eBPF data plane — are continuously built, tested, and deployed with a unified, versioned toolchain.

---

## Build System & Docker Images

CubeSandbox uses a multi-stage Docker-based build system to ensure consistent and isolated compilation environments across architectures and CI runners. This architecture separates heavy compilation dependencies from runtime artifacts.

### Builder Image

The foundational element is the `cubesandbox-builder` image, which contains all necessary build tools and language runtimes:

- Ubuntu 20.04 base with multi-arch support (amd64, arm64)  
- Go 1.25.7  
- Rust 1.89, with selectively pinned Rust toolchain versions for components like the Hypervisor and CubeAPI  
- Protocol Buffers compiler (protoc) 28.3  
- LLVM 14 toolchain and Clang  
- Python 3.9 + Meson/Ninja for SPDK/DPDK builds (CubeS3lvol)  
- Additional tools including Docker client, binutils, git, and debugging utilities  

A special build argument allows sourcing from China-accessible mirrors (`MIRROR=cn`) for faster CI builds in mainland China setups. Otherwise, the default upstream sources are used, especially in GitHub Actions CI [[docker/Dockerfile.builder:1-193](), [Makefile:4-14, 110-128]()].

The Makefile defines targets to build this builder image (`make builder-image`) and to run interactive or scripted commands inside the builder container (`make builder-shell`, `make builder-run`) facilitating standardized builds across all Go and Rust components [[Makefile:132-141]()].

### Component Builds & Versioning

CubeSandbox builds multiple components written in Go and Rust:

- Go components: CubeMaster, Cubelet, CubeOps and related CLIs  
- Rust components: CubeAPI, CubeShim, cube-agent, cubecow, hypervisor  

The root Makefile orchestrates the build of all binaries, defining the full set of outputs including `cube-agent`, `cube-init`, `cubemaster`, `cubelet`, `shim` binaries, and volume plugins [[Makefile:83-93]()].

Versioning is centrally controlled: all binaries embed the canonical triplet of `CUBE_VERSION`, `CUBE_COMMIT`, and `CUBE_BUILD_TIME` sourced from git tags and commit metadata, ensuring reproducible artifact provenance [[Makefile:95-103]()].

For detailed image builds and Docker packaging of runtime components like CubeMaster, see the CubeMaster Dockerfile (`CubeMaster/docker/Dockerfile`) and related workflows [[CubeMaster/docker/Dockerfile:1-131]()].

For comprehensive details on the builder image composition, component compilation targets, and Docker image workflows, see the child page [CI Pipelines & Docker Images](#4.1).

---

## GitHub Actions Workflows

CubeSandbox’s CI/CD pipelines automate build validation, artifact publishing, and cross-architecture image management.

### Build Verification & Formatting

Automated GitHub workflows run on pushes and pull requests, building all key components across amd64 and arm64 architectures inside the `cubesandbox-builder` image. They run unit tests, enforce code formatting (Go `gofmt`, Rust `rustfmt`), and check migration immutability, preventing changes to already-merged DB migrations [[.github/workflows/build-check.yml:1-201](), [.github/workflows/fmt-check.yml:1-184](), [.github/workflows/migration-check.yml:1-161]()].

### Release & Packaging

- The `release-one-click.yml` workflow assembles the entire product release on new version tags (`v*`), producing the "one-click" tarball bundle and publishing release assets [[.github/workflows/release-one-click.yml:3-62]()].
- The `release-docker-images.yml` workflow builds, tags, signs, and pushes multi-arch Docker images for all runtime components like CubeMaster, Cubelet, CubeOps, CubeProxy, and plugins [[.github/workflows/release-docker-images.yml:3-140]()].
- The `build-builder-image.yml` workflow manages rebuilding and publishing the foundational builder Docker image when its Dockerfile or dependencies change [[.github/workflows/build-builder-image.yml:1-143]()].
- Synchronization to Tencent’s `CNB.cool` mirror is accomplished via `sync-to-cnb.yml` to ensure regional availability [[.github/workflows/sync-to-cnb.yml:1-34]()].

### Build & Release Flow Diagram

```mermaid
graph TD
    subgraph "Source_Code"
        A["configs/kernel-oc9.config"]
        B["docker/Dockerfile.builder"]
        C["Makefile"]
        D["deploy/release-assets.yaml"]
    end

    subgraph "GitHub_Actions"
        WA["release-one-click.yml"]
        WB["builder-image build"]
        WC["release-docker-images.yml"]
        WD["sync-to-cnb.yml"]
    end

    subgraph "Artifacts"
        RA["cubesandbox-builder image"]
        RB["Multi-arch Component Images"]
        RC["One-Click Bundle"]
        RD["CNB.cool Mirror"]
    end

    B --> WB --> RA
    RA --> WC
    C & D --> WA
    WA --> RC
    WC --> RB
    RC & RB --> WD --> RD
```

---

## Deployment & Release Packaging

The release bundle produced by the CI includes everything necessary to deploy CubeSandbox in an isolated, consistent environment:

- The `deploy/one-click/` directory contains scripts and manifests to create the release tarball, build VM guest assets (kernel and rootfs), and install the full system on bare-metal or cloud servers [[deploy/one-click/build-release-bundle-builder.sh:1-145]()].
- The release system handles concurrent builds, embedding consistent version information into Go binaries via linker flags (`-ldflags`) to maintain traceability [[deploy/one-click/build-release-bundle-builder.sh:50-67]()].
- Kernel images are built out-of-tree using pinned configuration, supporting cross-compilation and integration of custom patches [[Makefile:33-46]()].
- The produced bundle packages `cube-agent.ext4`, `cube-init`, and support services managed by Docker Compose or systemd units for easy machine bootstrap.
- Release packaging integrates automated smoke tests (`quickcheck`) and diagnostic collections (`cube-diag`) to reduce operational friction.

For detailed usage and scripts in this system, see [One-Click Deployment & Release Packaging](#4.2).

---

## Infrastructure Entity Mapping

To better understand how high-level infrastructure concepts relate to concrete code entities, below is a mapping diagram linking builder images, compiled binaries, unit tests, and CI workflows to resulting artifacts:

```mermaid
graph LR
    subgraph "Build_Entities"
        BUILDER["cubesandbox-builder"] --- FILE1["docker/Dockerfile.builder"]
        BINARIES["make all"] --- FILE2["Makefile"]
        UNIT_TESTS["Unit Tests"] --- FILE3["tests/unittest/run.sh"]
    end

    subgraph "CI_Workflows"
        W1["Release Docker Images"]
        W2["Release One-Click Bundle"]
        W3["Sync to CNB.cool"]
    end

    subgraph "Release_Artifacts"
        BUNDLE["One-Click Bundle"] --- WF1["release-one-click.yml"]
        DOCKER["Multi-arch Manifests"] --- WF2["release-docker-images.yml"]
    end

    FILE1 --> W1
    FILE2 --> W2
    FILE3 --> W2
    W1 --> W3
    W2 --> W3
    W2 --- WF1
    W1 --- WF2
```

---

## Shared Libraries & Modules

CubeSandbox depends on several shared Go and Rust libraries, which provide reusable functionality across components:

- **CubeLog**: A Go-based structured logging library supporting context-aware log levels, module metadata, and metrics integration, used widely in CubeMaster, Cubelet, and CubeOps [[Makefile:65-79](), [Shared Libraries — CubeLog & CubeDB](#4.3)].
- **CubeDB**: A Go module managing database schema migrations with tamper detection, connection pooling, and cluster-wide locks, ensuring consistent state in orchestrator services [[Makefile:65-79](), [Shared Libraries — CubeLog & CubeDB](#4.3)].
- **cubecow**: A Rust library providing an efficient, XFS reflink-backed Copy-on-Write storage engine with O(1) snapshot and clone, integrated into Cubelet via cgo [[Makefile:26-30](), [cubecow — CoW Storage Engine](#4.5)].

---

## Development Environment

For smooth development and debugging, CubeSandbox provides a QEMU-based dev VM (`dev-env/`), running a complete OpenCloudOS sandbox. This VM supports nested KVM, source syncing, autostart scripts, and log gathering to let developers iterate on the full stack even from non-Linux hosts.

Targets like `make builder-shell` spin up interactive shells inside the builder container, while helper scripts streamline working inside the dev VM [[Makefile:132-141](), [CONTRIBUTING.md:40-64]()].

For detailed usage, see [Development Environment](#4.4).

---

For all detailed information and deep dives, refer to the linked child pages:

- [CI Pipelines & Docker Images](#4.1)  
- [One-Click Deployment & Release Packaging](#4.2)  
- [Shared Libraries — CubeLog & CubeDB](#4.3)  
- [Development Environment](#4.4)  
- [cubecow — CoW Storage Engine](#4.5)  
- [CubeS3lvol & Cross-Node Snapshots](#4.6)

---

**Sources:**  
- Makefile [Makefile:1-152]()  
- docker/Dockerfile.builder [docker/Dockerfile.builder:1-193]()  
- CubeMaster/docker/Dockerfile [CubeMaster/docker/Dockerfile:1-131]()  
- deploy/one-click/build-release-bundle-builder.sh [deploy/one-click/build-release-bundle-builder.sh:1-145]()  
- .github/workflows/build-check.yml [build-check.yml:1-201]()  
- .github/workflows/build-builder-image.yml [build-builder-image.yml:1-144]()  
- .github/workflows/fmt-check.yml [fmt-check.yml:1-185]()  
- CONTRIBUTING.md [CONTRIBUTING.md:40-64]()

---

# Page: CI Pipelines & Docker Images

# CI Pipelines & Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/run-dev/SKILL.md](.claude/skills/run-dev/SKILL.md)
- [.dockerignore](.dockerignore)
- [.github/workflows/build-builder-image.yml](.github/workflows/build-builder-image.yml)
- [.github/workflows/build-check.yml](.github/workflows/build-check.yml)
- [.github/workflows/build-envd-base-image.yml](.github/workflows/build-envd-base-image.yml)
- [.github/workflows/cube-s3lvol-test.yml](.github/workflows/cube-s3lvol-test.yml)
- [.github/workflows/hypervisor-integration.yaml](.github/workflows/hypervisor-integration.yaml)
- [.github/workflows/release-docker-images.yml](.github/workflows/release-docker-images.yml)
- [.github/workflows/release-guest-image.yml](.github/workflows/release-guest-image.yml)
- [.github/workflows/release-kernel.yml](.github/workflows/release-kernel.yml)
- [.github/workflows/release-one-click.yml](.github/workflows/release-one-click.yml)
- [.github/workflows/sync-to-cnb.yml](.github/workflows/sync-to-cnb.yml)
- [.github/workflows/unit-test-check.yml](.github/workflows/unit-test-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_zh.md](CONTRIBUTING_zh.md)
- [CubeMaster/Makefile](CubeMaster/Makefile)
- [CubeMaster/pkg/base/queueworker/queue_test.go](CubeMaster/pkg/base/queueworker/queue_test.go)
- [CubeMaster/pkg/base/recov/runtime_test.go](CubeMaster/pkg/base/recov/runtime_test.go)
- [CubeS3lvol/Makefile](CubeS3lvol/Makefile)
- [CubeS3lvol/patches/apply.sh](CubeS3lvol/patches/apply.sh)
- [Cubelet/Makefile](Cubelet/Makefile)
- [Cubelet/plugins/cube/images/plugin_test.go](Cubelet/plugins/cube/images/plugin_test.go)
- [Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go](Cubelet/plugins/snapshots/overlay/patchoverlay/overlay_test.go)
- [Cubelet/services/cubebox/probe_test.go](Cubelet/services/cubebox/probe_test.go)
- [Cubelet/services/cubebox/release_paused_resources_test.go](Cubelet/services/cubebox/release_paused_resources_test.go)
- [Cubelet/storage/local_test.go](Cubelet/storage/local_test.go)
- [Cubelet/storage/shell.go](Cubelet/storage/shell.go)
- [Cubelet/storage/shell_test.go](Cubelet/storage/shell_test.go)
- [Makefile](Makefile)
- [deploy/one-click/build-release-bundle-builder.sh](deploy/one-click/build-release-bundle-builder.sh)
- [deploy/one-click/tests/test_bump_image.sh](deploy/one-click/tests/test_bump_image.sh)
- [deploy/release-assets.yaml](deploy/release-assets.yaml)
- [docker/Dockerfile.builder](docker/Dockerfile.builder)
- [docker/Dockerfile.cube-base](docker/Dockerfile.cube-base)
- [docker/README.md](docker/README.md)
- [docker/cube-entrypoint.sh](docker/cube-entrypoint.sh)
- [docs/guide/tutorials/bring-your-own-image.md](docs/guide/tutorials/bring-your-own-image.md)
- [docs/zh/guide/tutorials/bring-your-own-image.md](docs/zh/guide/tutorials/bring-your-own-image.md)
- [docs/zh/guide/tutorials/template-build-practice.md](docs/zh/guide/tutorials/template-build-practice.md)
- [examples/cubesandbox-base-nginx/Dockerfile](examples/cubesandbox-base-nginx/Dockerfile)
- [examples/cubesandbox-base-nginx/README.md](examples/cubesandbox-base-nginx/README.md)
- [examples/cubesandbox-base-nginx/requirements.txt](examples/cubesandbox-base-nginx/requirements.txt)
- [examples/cubesandbox-base-nginx/test_files.py](examples/cubesandbox-base-nginx/test_files.py)
- [examples/mini-rl-training/envd-inject/Dockerfile](examples/mini-rl-training/envd-inject/Dockerfile)
- [hypervisor/scripts/dev_cli.sh](hypervisor/scripts/dev_cli.sh)
- [pkgs/proto/services/images/v1/images_utils.go](pkgs/proto/services/images/v1/images_utils.go)
- [scripts/build-kernel.sh](scripts/build-kernel.sh)
- [scripts/bump-image.sh](scripts/bump-image.sh)
- [scripts/read-kernel-metadata.sh](scripts/read-kernel-metadata.sh)
- [scripts/read-release-assets.sh](scripts/read-release-assets.sh)
- [tests/unittest/run.sh](tests/unittest/run.sh)

</details>



This page details the automation infrastructure of CubeSandbox, including GitHub Actions workflows, the Docker images used for building and running sandboxes, and the kernel compilation pipeline.

## Overview of CI/CD Workflows

CubeSandbox utilizes a multi-stage CI/CD pipeline to manage its diverse set of artifacts, which range from Rust/Go binaries to custom Linux kernels and specialized base images.

### Primary Workflows

| Workflow | File | Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| **Build Builder Image** | [.github/workflows/build-builder-image.yml:1-1]() | `Dockerfile.builder` changes | Creates the standard compilation environment. |
| **Build Check** | [.github/workflows/build-check.yml:1-1]() | PR/Push to code paths | Validates compilation of all major components. |
| **Release One-Click Bundle** | [.github/workflows/release-one-click.yml:1-1]() | Tag push (`v*`) | Packages release components and one-click bundles. |
| **Release Docker Images** | [.github/workflows/release-docker-images.yml:1-1]() | Workflow Dispatch / Call | Builds multi-arch manifests for all components. |
| **Sync to CNB** | [.github/workflows/sync-to-cnb.yml:1-1]() | Master push / Release | Mirrors the repository and releases to CNB.cool. |
| **Unit Test Check** | [.github/workflows/unit-test-check.yml:1-1]() | PR/Push to code paths | Executes unit tests for specific components. |
| **Kubernetes Chart Check** | [.github/workflows/kubernetes-chart-check.yml:1-1]() | Chart/Script changes | Lints Helm charts and validates setup scripts. |

Sources: [[.github/workflows/build-builder-image.yml:1-1](), [.github/workflows/build-check.yml:1-1](), [.github/workflows/release-one-click.yml:1-1](), [.github/workflows/release-docker-images.yml:1-1](), [.github/workflows/sync-to-cnb.yml:1-1](), [.github/workflows/unit-test-check.yml:1-1]()]

---

## Docker Image Infrastructure

### 1. The Builder Image (`cubesandbox-builder`)
The `Dockerfile.builder` defines a consistent environment for compiling all system components. It is pushed to `ghcr.io/tencentcloud/cubesandbox-builder` [[.github/workflows/build-builder-image.yml:16-16]()].

**Key Components in `Dockerfile.builder`:**
*   **Base OS:** Ubuntu 20.04 [[docker/Dockerfile.builder:3-3]()].
*   **Toolchains:** Go 1.25.7 [[docker/Dockerfile.builder:12-12]()], Protoc 28.3 [[docker/Dockerfile.builder:13-13]()], and multiple Rust toolchains (1.77.2 for Hypervisor, 1.85 for CubeAPI, 1.89 for Agent/Default) [[docker/Dockerfile.builder:15-18]()].
*   **Libraries:** Static `libseccomp` (v2.5.5) compiled with `musl-gcc` for portable binaries [[docker/Dockerfile.builder:14-14](), [docker/Dockerfile.builder:181-185]()].
*   **Mirrors:** Supports `MIRROR=cn` build argument to source packages from China-reachable mirrors for `apt` and `rustup` [[Makefile:123-130](), [docker/Dockerfile.builder:62-75]()].

Sources: [[docker/Dockerfile.builder:3-3](), [docker/Dockerfile.builder:12-18](), [docker/Dockerfile.builder:14-14](), [docker/Dockerfile.builder:181-185](), [Makefile:123-130](), [docker/Dockerfile.builder:62-75]()]

### 2. The Sandbox Base Image (`cubesandbox-base`)
This image serves as the foundation for user-defined sandbox templates. It is based on `Dockerfile.cube-base` and includes the `envd` guest daemon [[docker/Dockerfile.cube-base:1-16]()].

**Implementation Details:**
*   **Entrypoint:** Uses `cube-entrypoint.sh` to launch `envd` in the background before executing the user's `CMD` [[docker/Dockerfile.cube-base:95-96]()].
*   **Smoke Test:** The `build-envd-base-image.yml` workflow starts a container and probes the `envd` health endpoint at `http://127.0.0.1:49983/health` [[.github/workflows/build-envd-base-image.yml:87-109]()].
*   **`envd` Injection:** Users can build on `cubesandbox-base` directly or inject `envd` into their own images either by `COPY --from` in their Dockerfile or by using `cubemastercli tpl create-from-image --enable-inject-envd` [[docs/guide/tutorials/bring-your-own-image.md:35-50](), [docs/guide/tutorials/bring-your-own-image.md:97-101](), [docs/guide/tutorials/bring-your-own-image.md:144-151]()].

**Diagram: Docker Build & Registry Flow**
```mermaid
graph TD
    subgraph "Local_Source" ["Local Source Code"]
        DFB["docker/Dockerfile.builder"]
        DFBase["docker/Dockerfile.cube-base"]
        EP["docker/cube-entrypoint.sh"]
        MK["Makefile"]
    end

    subgraph "GitHub_Actions" ["GitHub Actions"]
        WFB["build-builder-image.yml"]
        WFBase["build-envd-base-image.yml"]
        WFCheck["build-check.yml"]
    end

    subgraph "Registry" ["GHCR / Local Docker"]
        IB["ghcr.io/.../cubesandbox-builder:ubuntu2004"]
        IBS["ghcr.io/.../cubesandbox-base:latest"]
    end

    DFB --> WFB
    WFB --> IB
    IB -- "Used by" --> WFCheck
    DFBase & EP --> WFBase
    WFBase -- "Build & Smoke Test" --> IBS
    MK -- "make builder-image" --> IB
```
Sources: [[docker/Dockerfile.builder:1-190](), [docker/Dockerfile.cube-base:1-97](), [.github/workflows/build-builder-image.yml:1-64](), [Makefile:141-150](), [docs/guide/tutorials/bring-your-own-image.md:35-50](), [docs/guide/tutorials/bring-your-own-image.md:97-101](), [docs/guide/tutorials/bring-your-own-image.md:144-151]()]

---

## Component Build Validation (`build-check.yml`)

The `build-check.yml` workflow performs a matrix build for all major components using the `cubesandbox-builder` image [[.github/workflows/build-check.yml:46-47]()].

**Build Matrix Coverage:**
*   **CubeAPI:** Rust build producing `cube-api` [[.github/workflows/build-check.yml:69-72]()].
*   **CubeMaster:** Go build producing `cubemaster` and `cubemastercli` [[.github/workflows/build-check.yml:78-82]()].
*   **Cubelet:** Go build producing `cubelet` and `cubecli` [[.github/workflows/build-check.yml:83-87]()].
*   **agent:** Rust build producing `cube-agent` [[.github/workflows/build-check.yml:88-91]()].
*   **CubeShim:** Rust build producing `containerd-shim-cube-rs` and `cube-runtime` [[.github/workflows/build-check.yml:92-96]()].

The workflow dynamically detects if `Dockerfile.builder` has changed to decide whether to pull the remote image or build a local one for the check [[.github/workflows/build-check.yml:110-142]()].

Sources: [[.github/workflows/build-check.yml:50-103](), [.github/workflows/build-check.yml:165-187]()]

---

## Release Pipeline & Artifact Management

CubeSandbox manages heavy assets (kernels and guest images) through dedicated releases, which are then pinned for product releases.

### 1. Asset Pinning (`release-assets.yaml`)
Product releases do not rebuild heavy assets. Instead, they download specific versions pinned in `deploy/release-assets.yaml` [[deploy/release-assets.yaml:1-7]()].
*   **kernel_bm_amd64**: Pinned to `kernel-release-260812-1` [[deploy/release-assets.yaml:20-20]()].
*   **guest_image**: Pinned to `guest-image-260820-1` [[deploy/release-assets.yaml:23-23]()].

### 2. One-Click Release Workflow
Triggered by `v*` tags, this workflow validates that hard-coded image tags in the codebase match the release tag via `scripts/bump-image.sh --check` [[.github/workflows/release-one-click.yml:33-34]()].

**Process Flow:**
1.  **Verify Versions**: The `verify_versions` job checks if hard-coded image tags match the release tag using `scripts/bump-image.sh --check` [[.github/workflows/release-one-click.yml:26-34]()].
2.  **Resolve Pins**: The `resolve_pins` job reads `deploy/release-assets.yaml` to identify which kernel and guest image versions to use. It also verifies that the pinned releases exist and contain required assets like `vmlinux-amd64` and `kernel-metadata.json` [[.github/workflows/release-one-click.yml:36-149]()].
3.  **Ensure Release**: The `ensure_release` job creates a GitHub Release if it doesn't already exist for the given tag [[.github/workflows/release-one-click.yml:150-163]()].
4.  **Publish Agent Assets**: The `publish_agent_release_assets` job builds and publishes `cube-agent` assets for `amd64` and `arm64` architectures [[.github/workflows/release-one-click.yml:166-180]()].

### 3. Release Docker Images
This workflow builds multi-arch production images. It supports building individual components or `all` via `workflow_dispatch` or `workflow_call` [[.github/workflows/release-docker-images.yml:9-91]()].
*   **Multi-arch Manifests**: GitHub-hosted runners build both architectures and publish a unified manifest to GHCR [[.github/workflows/release-docker-images.yml:4-5]()].
*   **CubeMaster Image**: Uses a multi-stage build starting from `golang:1.25-bookworm` [[CubeMaster/docker/Dockerfile:12-12]()]. It includes host tools like `skopeo`, `umoci`, and `tcpdump` for operational support [[CubeMaster/docker/Dockerfile:64-90]()].

**Diagram: Natural Language to Code Entity Space (Release Flow)**
```mermaid
graph LR
    subgraph "Natural Language"
        Tag["Release Tag (v0.5.0)"]
        Asset["Pinned Assets"]
        Bundle["One-Click Bundle"]
    end

    subgraph "Code Entities"
        Check["scripts/bump-image.sh"]
        Yaml["deploy/release-assets.yaml"]
        Script["scripts/read-release-assets.sh"]
        WF["release-one-click.yml"]
    end

    Tag -- "Trigger" --> WF
    WF -- "Validates with" --> Check
    WF -- "Reads" --> Yaml
    Yaml -- "Parsed by" --> Script
    Script -- "Outputs to" --> WF
```
Sources: [[.github/workflows/release-one-click.yml:1-149](), [deploy/release-assets.yaml:1-23](), [CubeMaster/docker/Dockerfile:1-131](), [.github/workflows/release-one-click.yml:26-34](), [.github/workflows/release-one-click.yml:36-149](), [.github/workflows/release-one-click.yml:150-163](), [.github/workflows/release-one-click.yml:166-180](), [.github/workflows/release-docker-images.yml:9-91]()]

---

## Documentation & Quality Checks

### Documentation Pipeline
The documentation site is built using VitePress. The `docs-build-check.yml` workflow runs on PRs affecting the `docs/` directory [[.github/workflows/docs-build-check.yml:3-7]()].
*   **VitePress Build**: Runs `npm run docs:build` using Node.js 22 [[.github/workflows/docs-build-check.yml:24-37]()].
*   **Crawler Discovery**: Validates discovery files via `docs/scripts/check-crawler-discovery.sh` [[.github/workflows/docs-build-check.yml:39-40]()].

### Quality Gates
*   **Format Check**: Enforces `make fmt` for Go and Rust files, and `npm run fmt` for the web dashboard [[.github/workflows/fmt-check.yml:144-165]()].
*   **Unit Tests**: The `unit-test-check.yml` workflow uses a `detect-changes` job to selectively run tests for components like `CubeAPI`, `CubeMaster`, or `Cubelet` based on which files were modified [[.github/workflows/unit-test-check.yml:79-212]()]. The `tests/unittest/run.sh` script provides a local way to run these tests, distinguishing between self-contained and "gated" tests that require external dependencies like a database or a full VM [[tests/unittest/run.sh:61-77]()].
*   **Kubernetes Linting**: Validates Helm charts using `helm lint` and `helm template` [[.github/workflows/kubernetes-chart-check.yml:39-48]()].

**Diagram: Component Test Selection Logic**
```mermaid
graph TD
    subgraph "Source Change"
        CDB["pkgs/cubedb/*"]
        CLG["pkgs/CubeLog/*"]
        CAP["CubeAPI/*"]
        CMST["CubeMaster/*"]
        CTC["CubeTemplateCenter/*"]
    end

    subgraph "Test Target (unit-test-check.yml)"
        TDB["cubedb tests"]
        TOPS["CubeOps tests"]
        TAPI["CubeAPI tests"]
        TMST["CubeMaster tests"]
        TCTC["CubeTemplateCenter tests"]
    end

    CDB -- "Triggers" --> TDB
    CDB -- "Changes in pkgs/cubedb also trigger" --> TOPS
    CDB -- "Changes in pkgs/cubedb also trigger" --> TMST
    CDB -- "Changes in pkgs/cubedb also trigger" --> TCTC
    CLG -- "Shared dependency" --> TMST
    CLG -- "Shared dependency" --> TOPS
    CAP -- "Triggers" --> TAPI
    CMST -- "Changes in CubeMaster also trigger" --> TCTC
```
Sources: [[.github/workflows/unit-test-check.yml:169-208](), [.github/workflows/fmt-check.yml:1-183](), [.github/workflows/docs-build-check.yml:1-40](), [tests/unittest/run.sh:61-77](), [.github/workflows/unit-test-check.yml:188-196](), [.github/workflows/unit-test-check.yml:200-203]()]

---

## CNB Synchronization
The `sync-to-cnb.yml` workflow ensures that all GitHub updates are mirrored to `cnb.cool`.
*   **Repo Sync**: Uses `tencentcom/git-sync` to push code and tags to the CNB target URL [[.github/workflows/sync-to-cnb.yml:47-58]()]. This job is triggered on `push` events to the `master` branch or any tags [[.github/workflows/sync-to-cnb.yml:4-7]()].
*   **Release Sync**: When a GitHub release is published, or a `workflow_run` for "Release One-Click Bundle", "Release Kernel Assets", or "Release Guest Image" completes, the workflow resolves the release tag and ensures the mirror is up to date before syncing assets [[.github/workflows/sync-to-cnb.yml:8-15](), [.github/workflows/sync-to-cnb.yml:60-149]()]. It also supports manual `workflow_dispatch` with a specified tag [[.github/workflows/sync-to-cnb.yml:17-22]()].

Sources: [[.github/workflows/sync-to-cnb.yml:1-188](), [.github/workflows/sync-to-cnb.yml:4-7](), [.github/workflows/sync-to-cnb.yml:8-15](), [.github/workflows/sync-to-cnb.yml:17-22]()]

---

# Page: One-Click Deployment & Release Packaging

# One-Click Deployment & Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/Makefile](CubeEgress/Makefile)
- [CubeProxy/Makefile](CubeProxy/Makefile)
- [cube-lifecycle-manager/Makefile](cube-lifecycle-manager/Makefile)
- [cube-lifecycle-manager/README.md](cube-lifecycle-manager/README.md)
- [deploy/guest-image/Dockerfile](deploy/guest-image/Dockerfile)
- [deploy/kubernetes/chart/scripts/cleanup-node-host.sh](deploy/kubernetes/chart/scripts/cleanup-node-host.sh)
- [deploy/kubernetes/chart/templates/node-bootstrap-daemonset.yaml](deploy/kubernetes/chart/templates/node-bootstrap-daemonset.yaml)
- [deploy/kubernetes/images/scripts/cube-node-init.sh](deploy/kubernetes/images/scripts/cube-node-init.sh)
- [deploy/one-click/README.md](deploy/one-click/README.md)
- [deploy/one-click/README_zh.md](deploy/one-click/README_zh.md)
- [deploy/one-click/assets/bin/mkcert-v1.4.4-linux-amd64](deploy/one-click/assets/bin/mkcert-v1.4.4-linux-amd64)
- [deploy/one-click/assets/bin/mkcert-v1.4.4-linux-arm64](deploy/one-click/assets/bin/mkcert-v1.4.4-linux-arm64)
- [deploy/one-click/build-release-bundle.sh](deploy/one-click/build-release-bundle.sh)
- [deploy/one-click/build-vm-assets.sh](deploy/one-click/build-vm-assets.sh)
- [deploy/one-click/env.example](deploy/one-click/env.example)
- [deploy/one-click/install.sh](deploy/one-click/install.sh)
- [deploy/one-click/lib/common.sh](deploy/one-click/lib/common.sh)
- [deploy/one-click/online-install.sh](deploy/one-click/online-install.sh)
- [deploy/one-click/scripts/one-click/down-compute.sh](deploy/one-click/scripts/one-click/down-compute.sh)
- [deploy/one-click/scripts/one-click/down-cube-egress.sh](deploy/one-click/scripts/one-click/down-cube-egress.sh)
- [deploy/one-click/scripts/one-click/down-local.sh](deploy/one-click/scripts/one-click/down-local.sh)
- [deploy/one-click/scripts/one-click/quickcheck.sh](deploy/one-click/scripts/one-click/quickcheck.sh)
- [deploy/one-click/scripts/one-click/up-compute.sh](deploy/one-click/scripts/one-click/up-compute.sh)
- [deploy/one-click/scripts/one-click/up-cube-egress.sh](deploy/one-click/scripts/one-click/up-cube-egress.sh)
- [deploy/one-click/scripts/one-click/up-cube-lifecycle-manager.sh](deploy/one-click/scripts/one-click/up-cube-lifecycle-manager.sh)
- [deploy/one-click/scripts/one-click/up-cube-proxy.sh](deploy/one-click/scripts/one-click/up-cube-proxy.sh)
- [deploy/one-click/scripts/one-click/up-support.sh](deploy/one-click/scripts/one-click/up-support.sh)
- [deploy/one-click/scripts/one-click/up.sh](deploy/one-click/scripts/one-click/up.sh)
- [deploy/one-click/scripts/systemd/cube-egress-start.sh](deploy/one-click/scripts/systemd/cube-egress-start.sh)
- [deploy/one-click/scripts/systemd/mysql-postcheck.sh](deploy/one-click/scripts/systemd/mysql-postcheck.sh)
- [deploy/one-click/systemd/cube-sandbox-s3lvol.service](deploy/one-click/systemd/cube-sandbox-s3lvol.service)
- [deploy/one-click/terraform/tencentcloud/build_images.sh](deploy/one-click/terraform/tencentcloud/build_images.sh)
- [deploy/one-click/terraform/tencentcloud/create.sh](deploy/one-click/terraform/tencentcloud/create.sh)
- [deploy/one-click/terraform/tencentcloud/env.example](deploy/one-click/terraform/tencentcloud/env.example)
- [deploy/one-click/terraform/tencentcloud/variables.tf](deploy/one-click/terraform/tencentcloud/variables.tf)
- [deploy/one-click/tests/test_cidr_preflight.sh](deploy/one-click/tests/test_cidr_preflight.sh)
- [deploy/one-click/tests/test_env_merge.sh](deploy/one-click/tests/test_env_merge.sh)
- [deploy/one-click/tests/test_external_postgres.sh](deploy/one-click/tests/test_external_postgres.sh)
- [deploy/one-click/tests/test_install_mode.sh](deploy/one-click/tests/test_install_mode.sh)
- [deploy/one-click/tests/test_package_layout.sh](deploy/one-click/tests/test_package_layout.sh)
- [deploy/one-click/tests/test_runtime_file_safety.sh](deploy/one-click/tests/test_runtime_file_safety.sh)
- [deploy/one-click/tests/test_toggle_inputs.sh](deploy/one-click/tests/test_toggle_inputs.sh)
- [docs/guide/tencentcloud-terraform-deploy.md](docs/guide/tencentcloud-terraform-deploy.md)
- [docs/guide/troubleshooting/component-log-locations.md](docs/guide/troubleshooting/component-log-locations.md)
- [docs/guide/troubleshooting/deployment.md](docs/guide/troubleshooting/deployment.md)
- [docs/guide/troubleshooting/host-mount-permissions.md](docs/guide/troubleshooting/host-mount-permissions.md)
- [docs/guide/troubleshooting/index.md](docs/guide/troubleshooting/index.md)
- [docs/guide/troubleshooting/local-network-cidr-conflict.md](docs/guide/troubleshooting/local-network-cidr-conflict.md)
- [docs/zh/guide/tencentcloud-terraform-deploy.md](docs/zh/guide/tencentcloud-terraform-deploy.md)
- [docs/zh/guide/troubleshooting/component-log-locations.md](docs/zh/guide/troubleshooting/component-log-locations.md)
- [docs/zh/guide/troubleshooting/deployment.md](docs/zh/guide/troubleshooting/deployment.md)
- [docs/zh/guide/troubleshooting/host-mount-permissions.md](docs/zh/guide/troubleshooting/host-mount-permissions.md)
- [docs/zh/guide/troubleshooting/index.md](docs/zh/guide/troubleshooting/index.md)
- [docs/zh/guide/troubleshooting/local-network-cidr-conflict.md](docs/zh/guide/troubleshooting/local-network-cidr-conflict.md)

</details>



The CubeSandbox one-click deployment system provides a streamlined path from source code to a fully operational MicroVM-based sandbox environment. It automates cross-compilation of Rust and Go components, guest OS image construction, vmlinux kernel injection, and the orchestration of support services (MySQL, Redis, Nginx) via systemd and Docker for infrastructure.

## System Overview & Data Flow

The deployment pipeline is split into two phases: **Packaging** (CI/CD) and **Installation** (On-Premise). The packaging phase produces a self-contained `.tar.gz` bundle containing all binaries, guest assets, and configuration templates.

### Release Packaging Flow
The following diagram illustrates the transformation of source code into a release bundle.

**Diagram: Build-to-Bundle Data Flow**
```mermaid
graph TD
    subgraph "Source_Repository"
        K_Config["configs/kernel-oc9.config"]
        C_Config["deploy/one-click/config-cube.toml"]
        SRC_Go["Go_Source_(CubeMaster/Cubelet)"]
        SRC_Rust["Rust_Source_(CubeAPI/CubeShim/Agent)"]
    end

    subgraph "CI/CD_Pipeline"
        ONE["release-one-click.yml"] -->|Invokes| BRB_B_SH["build-release-bundle-builder.sh"]
    end

    subgraph "Builder_Container_(cubesandbox-builder)"
        BRB_B_SH -->|Compiles| BIN["Binaries_(cube-api,_cubemaster,_etc.)"]
        BRB_B_SH -->|Invokes| BVA["build-vm-assets.sh"]
        BVA -->|Generates| GUEST["Guest_Image_(cube-guest-image-cpu.img)"]
        BVA -->|Injects| AGENT["cube-agent_(init)"]
    end

    BIN --> BUNDLE["cube-sandbox-one-click-VERSION.tar.gz"]
    GUEST --> BUNDLE
    C_Config --> BUNDLE
```
Sources: [deploy/one-click/build-release-bundle.sh:10-44](), [deploy/one-click/README.md:7-11](), [deploy/one-click/README.md:84-113]().

---

## Release Packaging Implementation

### 1. Kernel Construction (`vmlinux`)
CubeSandbox uses a customized kernel optimized for MicroVMs.
- **Ordinary Guest**: The standard `vmlinux` (often named `vmlinux-bm` in the layout) is the primary artifact [deploy/one-click/README.md:47-53]().
- **PVM Support**: For environments requiring Protected Virtual Machines, a specialized `vmlinux-pvm` is packaged. If `CUBE_PVM_ENABLE=1` is set during installation, the installer points the active kernel symlink to the PVM variant [deploy/one-click/README.md:60-67]().
- **Packaging**: Kernels are collected from `assets/kernel-artifacts/` and compressed into `cube-kernel-scf.zip` for the final bundle [deploy/one-click/build-release-bundle.sh:54-55]().

### 2. The Release Bundle Builder
The script `build-release-bundle-builder.sh` is the recommended entry point for packaging.
- **Containerized Build**: It compiles core components (CubeMaster, Cubelet, CubeAPI, etc.) inside a builder image to ensure environment consistency and caches Go modules in the builder's HOME [deploy/one-click/README.md:108-112]().
- **VM Asset Generation**: It executes `build-vm-assets.sh` to construct the guest environment. This script builds `containerd-shim-cube-rs`, `cube-runtime`, and the guest image [deploy/one-click/README.md:8-8]().
- **Guest Image**: The guest image is generated locally from `deploy/guest-image/Dockerfile` or can be provided via `ONE_CLICK_GUEST_IMAGE_TAR` [deploy/one-click/README.md:69-82]().

### 3. Release Manifest
The packaging process generates a `release-manifest.json` which contains machine-readable metadata, including component versions, commit SHAs, and build times [deploy/one-click/build-release-bundle.sh:57-67]().

Sources: [deploy/one-click/build-release-bundle.sh:1-130](), [deploy/one-click/README.md:7-120]().

---

## Deployment & Installation

The installation system supports all-in-one (Control) or distributed (Compute) roles, using shell scripts to manage host processes and Docker for infrastructure.

### Installation Logic Entity Map
This diagram maps the installation scripts to the system components and runtime entities they manage.

**Diagram: Installation Entity Mapping**
```mermaid
graph LR
    subgraph "Installation_Entrypoints"
        INST["install.sh_(Control)"]
        COMP["install-compute.sh_(Compute)"]
    end

    subgraph "Support_Services_(Docker_Compose)"
        DB["cube-sandbox-mysql"]
        REDIS["cube-sandbox-redis"]
        MINIO["cube-sandbox-minio"]
        PROXY["cube-proxy"]
        WEBUI["cube-webui"]
    end

    subgraph "Host_Processes_(Systemd_Targets)"
        CTAR["cube-sandbox-control.target"]
        MTAR["cube-sandbox-compute.target"]
    end

    INST -->|Starts| DB
    INST -->|Starts| REDIS
    INST -->|Starts| MINIO
    INST -->|Starts| PROXY
    INST -->|Starts| WEBUI
    INST -->|Enables| CTAR
    COMP -->|Enables| MTAR
```
Sources: [deploy/one-click/install.sh:57-58](), [deploy/one-click/README.md:13-17](), [deploy/one-click/env.example:33-44]().

### 1. Modes and Upgrades
The installer supports three modes: `install`, `upgrade`, and `auto` [deploy/one-click/install.sh:11-13]().
- **Three-Way Merge**: During upgrades, the installer merges configuration to preserve user settings while adopting new defaults [deploy/one-click/install.sh:45-55]().
- **Role Selection**: Nodes can be deployed as `control` (all-in-one) or `compute` (worker only) [deploy/one-click/install.sh:57-58]().

### 2. Runtime Configuration
- **External Dependencies**: Users can bypass bundled MySQL/Redis by setting `CUBE_EXTERNAL_MYSQL_HOST` or `CUBE_EXTERNAL_REDIS_HOST`. The installer then avoids starting local Docker containers for these services [deploy/one-click/install.sh:64-82]().
- **MinIO Support**: A local MinIO container is deployed by default to provide S3-compatible storage for the volume plugin [deploy/one-click/install.sh:87-102]().
- **CubeProxy**: The `up-cube-proxy.sh` script manages the `cube-proxy` container, handling image resolution (CN vs Int mirrors), certificate generation via `mkcert`, and registration with `cube-lifecycle-manager` [deploy/one-click/scripts/one-click/up-cube-proxy.sh:32-114]().

Sources: [deploy/one-click/install.sh:1-134](), [deploy/one-click/env.example:1-131](), [deploy/one-click/scripts/one-click/up-cube-proxy.sh:1-129]().

---

## Clustered Deployment (Terraform)

For production-grade or highly available environments, CubeSandbox provides a Terraform-based deployer for Tencent Cloud. For details, see [Tencent Cloud Terraform & PVM Provisioning](#4.2.2).

### Architecture Overview
The deployer provisions a managed TKE (Kubernetes) cluster for the control plane and CVM instances for the compute plane [docs/guide/tencentcloud-terraform-deploy.md:3-4]().
- **Jumpserver**: Acts as a bastion and build host (SSH on port 443) [docs/guide/tencentcloud-terraform-deploy.md:59]().
- **Managed Services**: Uses Cloud MySQL 8.0 and Redis 7.0 for persistence [docs/guide/tencentcloud-terraform-deploy.md:63]().
- **Security Groups**: Creates four per-role security groups (`cubesandbox-sg-jumpserver`, `cubesandbox-sg-compute`, `cubesandbox-sg-tke-pod`, `cubesandbox-sg-clb`) with least-privilege ingress rules [docs/guide/tencentcloud-terraform-deploy.md:6]().

### Deployment Flow (`create.sh`)
1. **Infrastructure Provisioning**: Terraform creates VPC, subnets, NAT gateways, and CVM/TKE resources [deploy/one-click/terraform/tencentcloud/variables.tf:1-195]().
2. **Component Deployment**: Deploys `cube-master`, `cube-api`, `cube-ops`, `cube-proxy`, `cube-lifecycle-manager`, and `cube-webui` as Kubernetes Pods [docs/guide/tencentcloud-terraform-deploy.md:32-40]().
3. **Compute Node Setup**: Automatically installs `Cubelet` and `network-agent` on CVM compute nodes [docs/guide/tencentcloud-terraform-deploy.md:62]().

Sources: [deploy/one-click/terraform/tencentcloud/create.sh:1-187](), [docs/guide/tencentcloud-terraform-deploy.md:1-94](), [deploy/one-click/terraform/tencentcloud/variables.tf:1-181]().

---

## Diagnostics & Verification

### 1. Diagnostic Tooling (`cube-diag`)
The `cube-diag` system provides automated troubleshooting scripts.
- **Log Collection**: `collect-logs.sh` gathers logs from systemd units and Docker containers for analysis.
- **Maintenance**: `scripts/one-click/` contains validation and maintenance helpers used by systemd-managed deployments [deploy/one-click/README.md:23-23]().

### 2. Smoke Testing
The `smoke.sh` script executes basic health checks on a live installation to ensure core components (API, Proxy, Database) are responsive [deploy/one-click/README.md:19-19]().

Sources: [deploy/one-click/README.md:19-23](), [deploy/one-click/env.example:14-29]().

---

# Page: Kubernetes Helm Chart Deployment

# Kubernetes Helm Chart Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/kubernetes-chart-check.yml](.github/workflows/kubernetes-chart-check.yml)
- [Cubelet/Dockerfile](Cubelet/Dockerfile)
- [deploy/kubernetes/chart/README.md](deploy/kubernetes/chart/README.md)
- [deploy/kubernetes/chart/files/cube-master/conf.yaml](deploy/kubernetes/chart/files/cube-master/conf.yaml)
- [deploy/kubernetes/chart/runtime-values.example.yaml](deploy/kubernetes/chart/runtime-values.example.yaml)
- [deploy/kubernetes/chart/scripts/test-cubecli-discovery.sh](deploy/kubernetes/chart/scripts/test-cubecli-discovery.sh)
- [deploy/kubernetes/chart/scripts/test-helm-test-guards.sh](deploy/kubernetes/chart/scripts/test-helm-test-guards.sh)
- [deploy/kubernetes/chart/scripts/test-redis-db-guard.sh](deploy/kubernetes/chart/scripts/test-redis-db-guard.sh)
- [deploy/kubernetes/chart/templates/NOTES.txt](deploy/kubernetes/chart/templates/NOTES.txt)
- [deploy/kubernetes/chart/templates/_helpers.tpl](deploy/kubernetes/chart/templates/_helpers.tpl)
- [deploy/kubernetes/chart/templates/lifecycle-manager.yaml](deploy/kubernetes/chart/templates/lifecycle-manager.yaml)
- [deploy/kubernetes/chart/templates/mysql.yaml](deploy/kubernetes/chart/templates/mysql.yaml)
- [deploy/kubernetes/chart/templates/node-daemonset.yaml](deploy/kubernetes/chart/templates/node-daemonset.yaml)
- [deploy/kubernetes/chart/templates/ops.yaml](deploy/kubernetes/chart/templates/ops.yaml)
- [deploy/kubernetes/chart/templates/proxy.yaml](deploy/kubernetes/chart/templates/proxy.yaml)
- [deploy/kubernetes/chart/templates/secret.yaml](deploy/kubernetes/chart/templates/secret.yaml)
- [deploy/kubernetes/chart/templates/tests/node-health.yaml](deploy/kubernetes/chart/templates/tests/node-health.yaml)
- [deploy/kubernetes/chart/templates/validate.yaml](deploy/kubernetes/chart/templates/validate.yaml)
- [deploy/kubernetes/chart/values.yaml](deploy/kubernetes/chart/values.yaml)
- [deploy/kubernetes/images/README.md](deploy/kubernetes/images/README.md)
- [deploy/kubernetes/images/build-cube-images.sh](deploy/kubernetes/images/build-cube-images.sh)
- [deploy/kubernetes/images/scripts/component-entrypoint.sh](deploy/kubernetes/images/scripts/component-entrypoint.sh)
- [deploy/kubernetes/images/scripts/cube-node-entrypoint.sh](deploy/kubernetes/images/scripts/cube-node-entrypoint.sh)
- [deploy/kubernetes/images/scripts/test-cubelet-cubecli-path.sh](deploy/kubernetes/images/scripts/test-cubelet-cubecli-path.sh)
- [deploy/one-click/build-agent-ext4.sh](deploy/one-click/build-agent-ext4.sh)
- [deploy/one-click/build-guest-image.sh](deploy/one-click/build-guest-image.sh)
- [docs/guide/kubernetes/architecture.md](docs/guide/kubernetes/architecture.md)
- [docs/guide/kubernetes/faq.md](docs/guide/kubernetes/faq.md)
- [docs/guide/kubernetes/index.md](docs/guide/kubernetes/index.md)
- [docs/guide/kubernetes/install.md](docs/guide/kubernetes/install.md)
- [docs/guide/kubernetes/upgrade.md](docs/guide/kubernetes/upgrade.md)
- [docs/zh/guide/kubernetes/architecture.md](docs/zh/guide/kubernetes/architecture.md)
- [docs/zh/guide/kubernetes/faq.md](docs/zh/guide/kubernetes/faq.md)
- [docs/zh/guide/kubernetes/index.md](docs/zh/guide/kubernetes/index.md)
- [docs/zh/guide/kubernetes/install.md](docs/zh/guide/kubernetes/install.md)
- [docs/zh/guide/kubernetes/upgrade.md](docs/zh/guide/kubernetes/upgrade.md)

</details>



This page details the Kubernetes Helm chart deployment for CubeSandbox, located in the `deploy/kubernetes/chart/` directory. It covers the structure of the chart, the images used, the topology for control plane and compute node placement, the various DaemonSets involved, secret management, database and caching configurations, proxy and operations templates, validation mechanisms, Helm tests, image build scripts, and documentation for upgrades and frequently asked questions.

Sources:
- [deploy/kubernetes/chart/README.md:1-3]()

## Chart Structure and `values.yaml` Topology

The Helm chart for CubeSandbox is organized within `deploy/kubernetes/chart/`. The core configuration is defined in `values.yaml` [deploy/kubernetes/chart/values.yaml:1-195](), which dictates the deployment topology, image versions, and various component settings.

The chart separates the deployment into control plane and compute plane components. This separation is crucial for resource management and operational flexibility.

### Control Plane Placement

Control plane components, such as `cube-master`, `cube-api`, `cube-ops`, `cube-templatecenter`, `cube-lifecycle-manager`, and `cube-proxy` (when enabled), are scheduled on dedicated control nodes. This is enforced by the `placement.controlPlane` section in `values.yaml` [deploy/kubernetes/chart/values.yaml:166-175](). These nodes typically have the label `cube.tencent.com/cube-control: "true"` and a corresponding toleration for `cube.tencent.com/control` taint.

### Compute Plane Placement

Compute plane components, primarily the `cube-node` DaemonSet and its associated bootstrap and installer DaemonSets, run on compute nodes. The `placement.compute` section [deploy/kubernetes/chart/values.yaml:177-187]() defines the node selectors and tolerations for these components, typically requiring the `cube.tencent.com/cube-node: "true"` label and tolerating the `cube.tencent.com/compute` taint.

### PVM Placement

For nodes that support PVM (Privileged Virtual Machine) host kernel installation, a specific `placement.pvm` section [deploy/kubernetes/chart/values.yaml:189-195]() is used. This ensures that the `cube-node-pvm` DaemonSet, which installs and configures the PVM host kernel, is only scheduled on nodes explicitly labeled with `cube.tencent.com/allow-pvm-bootstrap: "true"`. This prevents non-PVM nodes from pulling the large PVM bootstrap image.

### `values.yaml` Overview

The `values.yaml` file contains:
*   **`global`**: General settings like `timezone` and `clusterDomain` [deploy/kubernetes/chart/values.yaml:7-13](). It also includes `imageRegistry` for overriding the default image registry for Cube-owned images [deploy/kubernetes/chart/values.yaml:14-16]().
*   **`images`**: Defines the repository, tag, and pull policy for all Docker images used by CubeSandbox components [deploy/kubernetes/chart/values.yaml:18-127](). This includes bootstrap images (`pvmHostBootstrap`, `nodeInit`, `waitNodePrep`), runtime images (`cubelet`, `cubeShim`, `cubeKernel`, `cubeGuest`, `cubeAgent`), control plane images (`master`, `api`, `templateCenter`, `ops`, `cubemastercli`, `proxy`, `lifecycleManager`, `cubeEgress`, `cubeEgressNet`, `cubeS3lvol`, `webui`), and utility images (`kubectl`).
*   **`imagePullSecrets`**: Allows specifying Kubernetes image pull secrets [deploy/kubernetes/chart/values.yaml:128]().
*   **`storageClass`**: Configuration for an optional StorageClass created by the chart, off by default [deploy/kubernetes/chart/values.yaml:130-156]().
*   **`persistence`**: Convenience setting to pin PVCs to a specific StorageClass name [deploy/kubernetes/chart/values.yaml:158-163]().
*   **`placement`**: As described above, defines node selectors and tolerations for `controlPlane`, `compute`, and `pvm` components [deploy/kubernetes/chart/values.yaml:165-195]().

Sources:
- [deploy/kubernetes/chart/README.md:1-120]()
- [deploy/kubernetes/chart/values.yaml:1-195]()

## Cube-Node Big Pod DaemonSet

The `cube-node` is deployed as a native `apps/v1` DaemonSet [deploy/kubernetes/chart/README.md:6](). This "Big Pod" encapsulates several runtime components necessary for sandbox execution on a compute node.

The `cube-node` DaemonSet includes:
*   **`wait-node-prep` initContainer**: This initContainer uses the `cube-wait-node-prep` image [deploy/kubernetes/chart/values.yaml:31-33]() and is responsible for waiting until the node preparation steps (performed by bootstrap DaemonSets) are complete. It exits once `node-prep-ready` is signaled [deploy/kubernetes/chart/README.md:7]().
*   **`cubelet` container**: The main runtime container for the compute node, using the `cubelet` image [deploy/kubernetes/chart/values.yaml:38-40](). It includes the embedded network runtime and optional egress functionality [deploy/kubernetes/chart/README.md:7]().
*   **Optional `cube-egress` and `cube-egress-net` sidecars**: When `cubeEgress.enabled` is true, these containers are added to the Big Pod to provide transparent outbound proxy and host TPROXY helper functionality [deploy/kubernetes/chart/README.md:53]().
*   **Optional `cubeS3lvol` sidecar**: If `cubeS3lvol.enabled` is true, this container is added for S3-backed volume functionality [deploy/kubernetes/chart/values.yaml:111-114]().

The `cube-node` Pod typically runs with `hostNetwork=false` [deploy/kubernetes/chart/README.md:7](), meaning it uses the Kubernetes Pod network. However, for specific upgrade scenarios or to avoid network interruptions during Pod recreation, `hostNetwork: true` can be enabled [docs/zh/guide/kubernetes/upgrade.md:12-13](). Image or template changes to the `cube-node` DaemonSet will recreate the Pod, interrupting sandboxes on that node [deploy/kubernetes/chart/README.md:7]().

Sources:
- [deploy/kubernetes/chart/README.md:6-7]()
- [deploy/kubernetes/chart/values.yaml:31-33]()
- [deploy/kubernetes/chart/values.yaml:38-40]()
- [deploy/kubernetes/chart/values.yaml:101-109]()
- [deploy/kubernetes/chart/values.yaml:111-114]()
- [docs/zh/guide/kubernetes/upgrade.md:12-13]()

## Installer, Bootstrap, and PVM DaemonSets

Beyond the `cube-node` Big Pod, several other DaemonSets are deployed to manage node-level setup and artifact staging.

### `cube-node-installer` DaemonSet

This DaemonSet is responsible for staging critical artifacts (shim, kernel, guest images) into the host's toolbox tree, typically at `/usr/local/services/cubetoolbox` [deploy/kubernetes/chart/README.md:8](). It uses images like `cubeShim`, `cubeKernel`, `cubeGuest`, and `cubeAgent` [deploy/kubernetes/chart/README.md:45]().

### `cube-node-bootstrap` DaemonSet

This DaemonSet performs initial node preparation steps. It runs `wait-pvm-host` (if PVM is enabled) and `cube-node-init` [deploy/kubernetes/chart/README.md:9](). The `cube-node-init` image [deploy/kubernetes/chart/values.yaml:26-29]() is used to load KVM, prepare host directories, and validate `/dev/kvm` and XFS filesystem [deploy/kubernetes/chart/README.md:43](). After successful initialization, it writes a `node-prep-ready` signal [deploy/kubernetes/chart/README.md:9]().

### `cube-node-pvm` DaemonSet

This DaemonSet is specifically for PVM-enabled nodes. It uses the `cube-pvm-host-bootstrap` image [deploy/kubernetes/chart/values.yaml:20-23]() to install and configure the PVM host kernel, which may involve rebooting the node [deploy/kubernetes/chart/README.md:10](). It writes a `pvm-host-ready` fingerprint upon completion [deploy/kubernetes/chart/README.md:10](). This DaemonSet is only scheduled on nodes matching `placement.pvm` [deploy/kubernetes/chart/README.md:10]().

The interaction between these DaemonSets and the `wait-node-prep` initContainer ensures a staged and validated node setup before the main `cubelet` container starts.

```mermaid
graph TD
    subgraph "Control Plane"
        CM[CubeMaster]
        CA[CubeAPI]
        CO[CubeOps]
        CTC[CubeTemplateCenter]
        CLM[CubeLifecycleManager]
        CP[CubeProxy]
        CWEB[CubeWebUI]
    end

    subgraph "Compute Node (DaemonSets)"
        PVM_DS[cube-node-pvm DaemonSet]
        BOOTSTRAP_DS[cube-node-bootstrap DaemonSet]
        INSTALLER_DS[cube-node-installer DaemonSet]
        BIG_POD_DS[cube-node Big Pod DaemonSet]
    end

    subgraph "Images"
        IMG_PVM_BOOTSTRAP[cube-pvm-host-bootstrap]
        IMG_NODE_INIT[cube-node-init]
        IMG_WAIT_NODE_PREP[cube-wait-node-prep]
        IMG_CUBELET[cubelet]
        IMG_SHIM[cube-shim]
        IMG_KERNEL[cube-kernel]
        IMG_GUEST[cube-guest]
        IMG_AGENT[cube-agent]
        IMG_MASTER[cube-master]
        IMG_API[cube-api]
        IMG_TEMPLATE_CENTER[cube-templatecenter]
        IMG_OPS[cube-ops]
        IMG_PROXY[cube-proxy]
        IMG_LIFECYCLE_MGR[cube-lifecycle-manager]
        IMG_EGRESS[cube-egress]
        IMG_EGRESS_NET[cube-egress-net]
        IMG_S3LVOL[cube-s3lvol]
        IMG_WEBUI[cube-webui]
    end

    PVM_DS -- uses --> IMG_PVM_BOOTSTRAP
    BOOTSTRAP_DS -- uses --> IMG_NODE_INIT
    BOOTSTRAP_DS -- uses --> IMG_WAIT_NODE_PREP
    INSTALLER_DS -- uses --> IMG_SHIM
    INSTALLER_DS -- uses --> IMG_KERNEL
    INSTALLER_DS -- uses --> IMG_GUEST
    INSTALLER_DS -- uses --> IMG_AGENT

    BIG_POD_DS -- initContainer --> IMG_WAIT_NODE_PREP
    BIG_POD_DS -- main container --> IMG_CUBELET
    BIG_POD_DS -- sidecar --> IMG_EGRESS
    BIG_POD_DS -- sidecar --> IMG_EGRESS_NET
    BIG_POD_DS -- sidecar --> IMG_S3LVOL

    CM -- uses --> IMG_MASTER
    CA -- uses --> IMG_API
    CO -- uses --> IMG_OPS
    CTC -- uses --> IMG_TEMPLATE_CENTER
    CLM -- uses --> IMG_LIFECYCLE_MGR
    CP -- uses --> IMG_PROXY
    CWEB -- uses --> IMG_WEBUI

    PVM_DS -- "installs PVM kernel" --> "Host OS"
    BOOTSTRAP_DS -- "prepares host directories" --> "Host OS"
    INSTALLER_DS -- "stages toolbox artifacts" --> "Host OS"

    "Host OS" -- "node-prep-ready signal" --> BIG_POD_DS
```
Title: Kubernetes DaemonSet and Image Topology

Sources:
- [deploy/kubernetes/chart/README.md:8-10]()
- [deploy/kubernetes/chart/README.md:42-45]()
- [deploy/kubernetes/chart/values.yaml:20-23]()
- [deploy/kubernetes/chart/values.yaml:26-29]()
- [deploy/kubernetes/chart/values.yaml:31-33]()

## Secrets Management

Sensitive information like database passwords and API tokens are managed through Kubernetes Secrets. The chart defines a main Secret named `cube-secret` (or `<release>-secret` if the release name is not `cube`) [docs/zh/guide/kubernetes/faq.md:156](). This secret holds credentials for MySQL, Redis, and the CubeProxy admin token.

For example, the `cube.adminToken` helper [deploy/kubernetes/chart/files/cube-master/conf.yaml:54]() is used to retrieve the CubeProxy admin token, which must match the key in the `cube-secret`.

Sources:
- [deploy/kubernetes/chart/files/cube-master/conf.yaml:54]()
- [docs/zh/guide/kubernetes/faq.md:156]()
- [deploy/kubernetes/chart/templates/secret.yaml]()

## MySQL and Redis Configuration

CubeSandbox relies on MySQL for persistent data storage and Redis for caching and real-time data. The Helm chart provides options to deploy these services internally or connect to external instances.

### MySQL

The chart can deploy a MySQL StatefulSet internally. Configuration for MySQL, including host, port, user, and password, is defined in `values.yaml` and rendered into `conf.yaml` for CubeMaster [deploy/kubernetes/chart/files/cube-master/conf.yaml:67-78](). CubeMaster embeds schema migrations using `goose` [docs/zh/guide/kubernetes/faq.md:71]().

Alternatively, an external MySQL instance can be used by setting `mysql.host` in `runtime-values.example.yaml` [deploy/kubernetes/chart/runtime-values.example.yaml:50](). The chart also supports PostgreSQL as an external database [deploy/kubernetes/chart/runtime-values.example.yaml:57-65]().

### Redis

Similar to MySQL, the chart can deploy a Redis StatefulSet. Redis configuration, including nodes, master name, sentinel nodes, and passwords, is specified in `values.yaml` and used by CubeMaster [deploy/kubernetes/chart/files/cube-master/conf.yaml:80-90]().

External Redis instances, including Sentinel setups, can be configured by overriding `redis.host`, `redis.masterName`, `redis.sentinelNodes`, and `redis.password` in `runtime-values.example.yaml` [deploy/kubernetes/chart/runtime-values.example.yaml:66-71]().

Sources:
- [deploy/kubernetes/chart/files/cube-master/conf.yaml:67-78]()
- [deploy/kubernetes/chart/files/cube-master/conf.yaml:80-90]()
- [deploy/kubernetes/chart/runtime-values.example.yaml:50]()
- [deploy/kubernetes/chart/runtime-values.example.yaml:57-65]()
- [deploy/kubernetes/chart/runtime-values.example.yaml:66-71]()
- [docs/zh/guide/kubernetes/faq.md:71]()
- [deploy/kubernetes/chart/templates/mysql.yaml]()

## Proxy and Ops Templates

### CubeProxy

CubeProxy acts as a reverse proxy and TLS terminator. It routes SDK requests based on the `<port>-<sandbox_id>.<domain>` Host header, performs backend caching, and looks up sandbox state via Redis [docs/guide/kubernetes/architecture.md](). The chart deploys CubeProxy as a Deployment, typically on control plane nodes [deploy/kubernetes/chart/README.md:51]().

Key configurations for CubeProxy include:
*   `advertiseIP`: The IP address to advertise for the proxy [deploy/kubernetes/chart/runtime-values.example.yaml:22]().
*   `domain`: The domain used for sandbox access, e.g., `cube.app` [deploy/kubernetes/chart/runtime-values.example.yaml:23]().
*   `tls`: TLS termination mode (self-signed, existing secret, or cert-manager) [deploy/kubernetes/chart/runtime-values.example.yaml:25]().
*   `service`: Service type and annotations for exposing CubeProxy, e.g., LoadBalancer for Tencent Cloud TKE [deploy/kubernetes/chart/runtime-values.example.yaml:28-30]().
*   `ingress`: Ingress controller configuration [deploy/kubernetes/chart/runtime-values.example.yaml:38-39]().

The chart automatically patches cluster CoreDNS to rewrite `*.cube.app` to the CubeProxy Service when enabled [deploy/kubernetes/chart/README.md:64-65]().

### CubeOps

CubeOps is the administrative and operations backend. It provides node management, metrics, and powers the web dashboard. It uses JWT for authentication and acts as an SDK proxy to CubeMaster [deploy/kubernetes/chart/README.md:49]().

The `cube.opsEndpoint` helper [deploy/kubernetes/chart/files/cube-master/conf.yaml:7]() is used to configure CubeMaster to communicate with CubeOps.

Sources:
- [deploy/kubernetes/chart/README.md:49]()
- [deploy/kubernetes/chart/README.md:51]()
- [deploy/kubernetes/chart/README.md:64-65]()
- [deploy/kubernetes/chart/files/cube-master/conf.yaml:7]()
- [deploy/kubernetes/chart/runtime-values.example.yaml:22-39]()
- [docs/guide/kubernetes/architecture.md]()
- [deploy/kubernetes/chart/templates/ops.yaml]()
- [deploy/kubernetes/chart/templates/proxy.yaml]()

## Validation and Helm Tests

The Helm chart includes robust validation mechanisms and Helm tests to ensure a correct and healthy deployment.

### Chart Validation

The chart uses `templates/validate.yaml` to enforce deployment rules and prevent misconfigurations. For instance, it forbids "wildcard" deploys that could harm nodes by requiring explicit `placement.*.nodeSelector` configurations [docs/zh/guide/kubernetes/faq.md:26]().

Common validation errors include:
*   `cube-node requires placement.compute.nodeSelector`: Compute nodes must be explicitly specified [docs/zh/guide/kubernetes/faq.md:39]().
*   `…placement.pvm… allow-pvm-bootstrap`: The PVM DaemonSet selector must include this label, and it should not be under `placement.compute` [docs/zh/guide/kubernetes/faq.md:40-41]().
*   `cubeProxy.enabled=true requires placement.controlPlane.nodeSelector`: CubeProxy must run on control plane nodes [docs/zh/guide/kubernetes/faq.md:42]().
*   `configureClusterDNS=true requires cubeProxy.domain`: Injecting cluster DNS requires a sandbox domain [docs/zh/guide/kubernetes/faq.md:43]().

### Helm Tests

The chart includes Helm tests, defined in `templates/tests/`, to verify the health and functionality of deployed components. The `node-health.yaml` test [deploy/kubernetes/chart/templates/tests/node-health.yaml:1-132]() performs checks on CubeMaster, CubeOps, CubeAPI, node registration, WebUI, CubeProxy, CubeNode DaemonSet readiness, and the presence of CubeEgress and CubeS3lvol containers.

To run these tests, use `helm test <release-name> -n <namespace> --logs --timeout <duration>` [docs/zh/guide/kubernetes/faq.md:79-80](). If tests hang, individual test Pods can be inspected using `kubectl logs` [docs/zh/guide/kubernetes/faq.md:85-86]().

Sources:
- [deploy/kubernetes/chart/templates/validate.yaml]()
- [deploy/kubernetes/chart/templates/tests/node-health.yaml:1-132]()
- [docs/zh/guide/kubernetes/faq.md:26]()
- [docs/zh/guide/kubernetes/faq.md:39-43]()
- [docs/zh/guide/kubernetes/faq.md:79-80]()
- [docs/zh/guide/kubernetes/faq.md:85-86]()
- [deploy/kubernetes/chart/scripts/test-helm-test-guards.sh]()
- [deploy/kubernetes/chart/scripts/test-redis-db-guard.sh]()
- [deploy/kubernetes/chart/scripts/test-cubecli-discovery.sh]()
- [deploy/kubernetes/images/scripts/test-cubelet-cubecli-path.sh]()

## Image Build Scripts

The `deploy/kubernetes/images/` directory contains scripts for building Docker images used by the Kubernetes Helm chart. The primary script is `build-cube-images.sh` [deploy/kubernetes/images/build-cube-images.sh:1-169]().

This script is responsible for:
*   Building component images from repository source or pre-built release artifacts (kernel/guest) [deploy/kubernetes/images/build-cube-images.sh:4-5]().
*   Supporting selective image builds by passing image names as arguments [deploy/kubernetes/images/README.md:33-34]().
*   Allowing specification of `VERSION`, `IMAGE_TAG`, `REGISTRY`, and `SOURCE_REF` [deploy/kubernetes/images/build-cube-images.sh:18-29](). `SOURCE_REF` ensures that images are built from a specific Git tag, matching the release version [deploy/kubernetes/images/build-cube-images.sh:29]().
*   Handling `NO_CACHE` for rebuilding all Docker image layers [deploy/kubernetes/images/README.md:18-20]().
*   Managing temporary build roots to avoid cluttering the Git worktree [deploy/kubernetes/images/README.md:27-28]().
*   Downloading and verifying release artifacts like one-click packages, PVM kernel RPMs/DEBs, guest images, and agent images [deploy/kubernetes/images/build-cube-images.sh:51-77]().
*   Supporting local binaries for development and pinning source to a release tag [deploy/kubernetes/images/README.md:43-131]().

The `build-cube-images.sh` script defines an `ALL_IMAGES` array [deploy/kubernetes/images/build-cube-images.sh:93-113]() listing all images that can be built, and `SOURCE_IMAGES` [deploy/kubernetes/images/build-cube-images.sh:120-133]() for those built from source.

Sources:
- [deploy/kubernetes/images/build-cube-images.sh:1-169]()
- [deploy/kubernetes/images/build-cube-images.sh:93-113]()
- [deploy/kubernetes/images/build-cube-images.sh:120-133]()
- [deploy/kubernetes/images/README.md:3-34]()
- [deploy/kubernetes/images/README.md:43-131]()
- [deploy/one-click/build-agent-ext4.sh]()
- [deploy/one-click/build-guest-image.sh:1-108]()
- [deploy/kubernetes/images/scripts/component-entrypoint.sh]()
- [deploy/kubernetes/images/scripts/cube-node-entrypoint.sh]()

## Upgrade and FAQ Documentation

Comprehensive documentation for Kubernetes deployment, including upgrade procedures and frequently asked questions, is available.

### Upgrade Documentation

The upgrade guide [docs/zh/guide/kubernetes/upgrade.md:1-196]() emphasizes that control plane components can undergo rolling upgrades, but compute plane upgrades (specifically recreating the `cube-node` Big Pod) will interrupt existing sandboxes [docs/zh/guide/kubernetes/upgrade.md:3-8](). It provides detailed instructions on how to update image tags in `runtime-values.yaml` and perform the `helm upgrade` command [docs/zh/guide/kubernetes/upgrade.md:48-72]().

Key considerations for upgrades:
*   **Big Pod recreation**: Changes to `cubelet`, `wait-node-prep`, or resource limits will recreate the Big Pod, interrupting sandboxes [docs/zh/guide/kubernetes/upgrade.md:31-32]().
*   **Installer/Bootstrap/PVM upgrades**: Changes to `cubeShim`, `cubeKernel`, `cubeGuest`, `nodeInit`, or `pvmHostBootstrap` images generally do not recreate the Big Pod, though PVM host kernel changes might trigger a node reboot [docs/zh/guide/kubernetes/upgrade.md:33-36]().
*   **Upgrade order**: A recommended upgrade order is provided, especially concerning CubeOps and CubeMaster [docs/zh/guide/kubernetes/upgrade.md:96-107]().
*   **Red lines**: Operations that will definitely recreate the Big Pod and should be avoided during normal operation are listed [docs/zh/guide/kubernetes/upgrade.md:110-122]().
*   **PVM kernel/boot args changes**: Specific steps are outlined for modifying PVM kernel patterns or boot arguments, which may involve node reboots and manual taints [docs/zh/guide/kubernetes/upgrade.md:128-154]().

### FAQ Documentation

The FAQ section [docs/zh/guide/kubernetes/faq.md:1-224]() addresses common issues related to installation, validation, node scheduling, control plane/database problems, compute/PVM/sandbox issues, CubeProxy/TLS/DNS, egress networking, and upgrade/rollback/uninstall procedures. It provides troubleshooting steps and commands, such as checking DaemonSet readiness [docs/zh/guide/kubernetes/faq.md:49-54]() or debugging MySQL connection issues [docs/zh/guide/kubernetes/faq.md:151-163]().

Sources:
- [docs/guide/kubernetes/faq.md:1-160]()
- [docs/guide/kubernetes/upgrade.md]()
- [docs/zh/guide/kubernetes/faq.md:1-224]()
- [docs/zh/guide/kubernetes/faq.md:49-54]()
- [docs/zh/guide/kubernetes/faq.md:151-163]()
- [docs/zh/guide/kubernetes/upgrade.md:3-8]()
- [docs/zh/guide/kubernetes/upgrade.md:31-36]()
- [docs/zh/guide/kubernetes/upgrade.md:48-72]()
- [docs/zh/guide/kubernetes/upgrade.md:96-107]()
- [docs/zh/guide/kubernetes/upgrade.md:110-122]()
- [docs/zh/guide/kubernetes/upgrade.md:128-154]()
- [docs/guide/kubernetes/index.md]()
- [docs/zh/guide/kubernetes/index.md]()
- [docs/zh/guide/kubernetes/install.md]()
- [docs/guide/kubernetes/install.md]()
- [docs/guide/kubernetes/architecture.md]()
- [docs/zh/guide/kubernetes/architecture.md]()

---

# Page: Tencent Cloud Terraform & PVM Provisioning

# Tencent Cloud Terraform & PVM Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/Dockerfile](CubeEgress/Dockerfile)
- [CubeEgress/lua/admin.lua](CubeEgress/lua/admin.lua)
- [CubeEgress/openresty/Dockerfile](CubeEgress/openresty/Dockerfile)
- [CubeEgress/openresty/Makefile](CubeEgress/openresty/Makefile)
- [Cubelet/pkg/cubelet/versioninfo/collector.go](Cubelet/pkg/cubelet/versioninfo/collector.go)
- [Cubelet/pkg/cubelet/versioninfo/collector_test.go](Cubelet/pkg/cubelet/versioninfo/collector_test.go)
- [configs/kernel-oc9.aarch64.config](configs/kernel-oc9.aarch64.config)
- [configs/kernel-oc9.x86_64.config](configs/kernel-oc9.x86_64.config)
- [deploy/kubernetes/chart/scripts/test-service-nodeport.sh](deploy/kubernetes/chart/scripts/test-service-nodeport.sh)
- [deploy/kubernetes/chart/templates/api.yaml](deploy/kubernetes/chart/templates/api.yaml)
- [deploy/kubernetes/chart/templates/node-installer-daemonset.yaml](deploy/kubernetes/chart/templates/node-installer-daemonset.yaml)
- [deploy/kubernetes/chart/templates/proxy-service.yaml](deploy/kubernetes/chart/templates/proxy-service.yaml)
- [deploy/kubernetes/images/scripts/test-stage-kernel-select.sh](deploy/kubernetes/images/scripts/test-stage-kernel-select.sh)
- [deploy/one-click/terraform/tencentcloud/destroy.sh](deploy/one-click/terraform/tencentcloud/destroy.sh)
- [deploy/one-click/terraform/tencentcloud/main.tf](deploy/one-click/terraform/tencentcloud/main.tf)
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf](deploy/one-click/terraform/tencentcloud/tke-addons.tf)
- [deploy/one-click/tests/test_release_manifest_contract.sh](deploy/one-click/tests/test_release_manifest_contract.sh)
- [deploy/pvm/build-pvm-guest-vmlinux.sh](deploy/pvm/build-pvm-guest-vmlinux.sh)
- [deploy/pvm/build-pvm-host-kernel-pkg.sh](deploy/pvm/build-pvm-host-kernel-pkg.sh)
- [deploy/pvm/common.sh](deploy/pvm/common.sh)
- [deploy/pvm/configs/README.md](deploy/pvm/configs/README.md)
- [deploy/pvm/configs/pvm_guest](deploy/pvm/configs/pvm_guest)
- [deploy/pvm/configs/pvm_host](deploy/pvm/configs/pvm_host)
- [deploy/pvm/grub/host_grub_config.sh](deploy/pvm/grub/host_grub_config.sh)
- [deploy/pvm/pvm_setup.sh](deploy/pvm/pvm_setup.sh)
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md](docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md)
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md](docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md)
- [examples/snapshot-rollback-clone/bench_clone_concurrency.py](examples/snapshot-rollback-clone/bench_clone_concurrency.py)
- [examples/snapshot-rollback-clone/bench_create_concurrency.py](examples/snapshot-rollback-clone/bench_create_concurrency.py)
- [examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py](examples/snapshot-rollback-clone/bench_pause_resume_concurrency.py)
- [examples/snapshot-rollback-clone/bench_rollback_concurrency.py](examples/snapshot-rollback-clone/bench_rollback_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_concurrency.py](examples/snapshot-rollback-clone/bench_snapshot_concurrency.py)
- [examples/snapshot-rollback-clone/bench_snapshot_dirty.py](examples/snapshot-rollback-clone/bench_snapshot_dirty.py)

</details>



This page details the CubeSandbox deployment on Tencent Cloud using Terraform. It covers the provisioning of a Kubernetes cluster (TKE) for the control plane and CVM instances for compute nodes, including state synchronization and phased application. It also describes optional configurations for Tencent Cloud Load Balancer (CLB), Tencent Container Registry (TCR), and Cloud File Storage (CFS). Furthermore, this page delves into the PVM (Parallel Virtual Machine) host and guest kernel packaging, located in `deploy/pvm/`, and references performance benchmarks conducted on Tencent Cloud infrastructure.

Sources:
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf]()
- [deploy/pvm/build-pvm-host-kernel-pkg.sh]()
- [deploy/pvm/build-pvm-guest-vmlinux.sh]()
- [deploy/pvm/configs/pvm_guest]()
- [configs/kernel-oc9.x86_64.config]()
- [configs/kernel-oc9.aarch64.config]()
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]()
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]()
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]()
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]()

## Tencent Cloud Terraform Deployer

The `deploy/one-click/terraform/tencentcloud/` directory contains the Terraform configuration for deploying CubeSandbox on Tencent Cloud. This setup provisions a Tencent Kubernetes Engine (TKE) cluster for the CubeSandbox control plane components and Tencent Cloud Virtual Machine (CVM) instances to act as compute nodes.

### Architecture Overview

The deployment leverages Terraform to manage the lifecycle of Tencent Cloud resources. The control plane services like `CubeMaster`, `CubeAPI`, `CubeOps`, `CubeProxy`, `CubeWebUI`, `CubeLifecycleManager`, and `CubeTemplateCenter` are deployed as Kubernetes resources within the TKE cluster. Compute nodes, where sandboxes actually run, are provisioned as CVM instances.

Optional services like Tencent Container Registry (TCR) for image storage, Cloud Load Balancer (CLB) for external access, and Cloud File Storage (CFS) for shared storage are also configurable.

#### Terraform Configuration (`tke-addons.tf`)

The `tke-addons.tf` file [deploy/one-click/terraform/tencentcloud/tke-addons.tf]() defines the Kubernetes resources that are deployed into the TKE cluster. It uses `locals` to manage image registries, namespaces, and various CubeSandbox component images.

- **Image Registry Configuration**: The `image_registry` and `image_namespace` locals are dynamically set based on the `use_tcr` variable. If `use_tcr` is true, images are pulled from a Tencent Container Registry instance created specifically for the deployment; otherwise, public images are used [deploy/one-click/terraform/tencentcloud/tke-addons.tf:7-14]().
- **CubeSandbox Component Images**: Each CubeSandbox component (e.g., `cube_master_image`, `cube_api_image`) has its image path constructed using the determined `image_registry` and `image_namespace` [deploy/one-click/terraform/tencentcloud/tke-addons.tf:15-21]().
- **Database and User Configuration**: `cube_db`, `cube_user`, and `cube_password` are wired through Terraform variables, ensuring consistency across the MySQL account, the `cube-master` configuration secret, and health checks [deploy/one-click/terraform/tencentcloud/tke-addons.tf:29-31]().
- **CubeMaster and CubeOps URLs**: Internal Kubernetes service DNS names are used for inter-service communication within the cluster, such as `http://cubemaster.cubesandbox.svc.cluster.local:8089` for CubeMaster [deploy/one-click/terraform/tencentcloud/tke-addons.tf:35-36]().
- **CubeMaster High Availability**: `cubemaster_replicas` determines the number of `CubeMaster` instances, which are backed by a shared CFS store. The `cubemaster_priority_select_num` ensures multi-node scheduling by picking from top-scored compute nodes [deploy/one-click/terraform/tencentcloud/tke-addons.tf:43-53]().
- **Artifact Store**: When CFS is not used (`use_cfs=false`), a fixed host directory `/data/cube-sandbox/cubemaster-artifact-store` is used as the artifact store for `CubeMaster` and `CubeTemplateCenter` [deploy/one-click/terraform/tencentcloud/tke-addons.tf:49]().
- **Nginx Configuration**: The `webui_nginx_conf` and `cubeproxy_nginx_conf` locals define the Nginx configurations for the WebUI and CubeProxy, respectively. These configurations handle routing, proxying, and SSL termination [deploy/one-click/terraform/tencentcloud/tke-addons.tf:61-133]().

#### Diagram: Tencent Cloud Terraform Deployment Flow
```mermaid
graph TD
    A[Terraform Apply] --> B{Tencent Cloud Provider}
    B --> C[TKE Cluster Provisioning]
    B --> D[CVM Compute Nodes Provisioning]
    C --> E[Kubernetes Addons Deployment]
    E --> F[CubeMaster Deployment]
    E --> G[CubeAPI Deployment]
    E --> H[CubeOps Deployment]
    E --> I[CubeProxy Deployment]
    E --> J[CubeWebUI Deployment]
    E --> K[CubeLifecycleManager Deployment]
    E --> L[CubeTemplateCenter Deployment]
    D --> M[Cubelet Installation on CVMs]
    F --> N[MySQL Database]
    F --> O[Redis Cache]
    G --> F
    H --> F
    I --> G
    J --> H
    K --> O
    L --> N
    subgraph Optional Services
        P[TCR Instance]
        Q[CLB for External Access]
        R[CFS for Shared Storage]
    end
    B --> P
    B --> Q
    B --> R
    P --> E
    R --> F
    R --> L
    Q --> I
```
Sources:
- [deploy/one-click/terraform/tencentcloud/tke-addons.tf:7-133]()

### State Sync and Phased Apply

The deployment process includes mechanisms for state synchronization and phased application, particularly important during `terraform destroy` operations.

The `destroy.sh` script [deploy/one-click/terraform/tencentcloud/destroy.sh]() ensures that the local Terraform state is reconciled with the actual cloud environment before destruction. This is crucial for adopting and tearing down any out-of-band stateful resources (resources existing in the cloud but not in the local state), preventing orphaned resources that could incur costs [deploy/one-click/terraform/tencentcloud/destroy.sh:26-30]().

The script loads saved environment variables from `.env` to ensure that the destroy operation uses the exact same configuration as the deployment, preventing plan drift [deploy/one-click/terraform/tencentcloud/destroy.sh:35-40](). It also re-exports critical Terraform variables like `TF_VAR_compute_node_count` and `TF_VAR_tke_node_count` to match the deployed topology, ensuring that all compute nodes are accounted for during destruction [deploy/one-click/terraform/tencentcloud/destroy.sh:69-72]().

Before destroying the TKE cluster, the script ensures that Kubernetes addons are deleted first by writing the latest kubeconfig to a local file, allowing Terraform to connect to the cluster and manage its resources [deploy/one-click/terraform/tencentcloud/destroy.sh:109-113]().

#### Diagram: Terraform State Sync and Destroy
```mermaid
graph TD
    A[Start Destroy.sh] --> B[Set Umask 077]
    B --> C[Load Saved Environment Variables from .env]
    C --> D{Tencent Cloud Credentials Set?}
    D -- No --> E[Error: Credentials Missing]
    D -- Yes --> F[Export TF_VARs for SSH, MySQL, Redis, Node Counts]
    F --> G[Create .kube Directory]
    G --> H{Terraform .terraform Directory Exists?}
    H -- No --> I[terraform init]
    H -- Yes --> J[Skip terraform init]
    I --> K[Call ss_sync_state with SS_MODE=destroy]
    J --> K
    K --> L{TKE Cluster Exists in State?}
    L -- Yes --> M[Get TKE Kubeconfig]
    L -- Yes --> N[Write Kubeconfig to .kube/config]
    N --> O[terraform destroy -target=kubernetes_addons]
    O --> P[terraform destroy -target=tke_cluster]
    L -- No --> Q[Skip TKE Cluster Destroy]
    P --> R[terraform destroy -target=all_other_resources]
    Q --> R
    R --> S[Final Cleanup and Summary]
    E --> T[Exit 1]
```
Sources:
- [deploy/one-click/terraform/tencentcloud/destroy.sh:1-113]()

## PVM Host/Guest Kernel Packaging

CubeSandbox utilizes custom-built Linux kernels for both the host and guest environments to optimize performance and enable specific features like nested virtualization. These kernels are referred to as PVM (Parallel Virtual Machine) kernels. The `deploy/pvm/` directory contains the scripts and configurations for building these kernels.

### PVM Host Kernel

The PVM host kernel is designed to run on the physical or virtual machine hosting CubeSandbox. It includes necessary configurations for virtualization and performance.

The `build-pvm-host-kernel-pkg.sh` script [deploy/pvm/build-pvm-host-kernel-pkg.sh]() is responsible for building the PVM host kernel installation package.
- It clones the `OpenCloudOS-Kernel.git` repository at a specific tag (e.g., `6.6.69-1.2.cubesandbox`) [deploy/pvm/build-pvm-host-kernel-pkg.sh:37]().
- It applies a custom kernel `.config` file, which can be either fetched from a URL or provided locally [deploy/pvm/build-pvm-host-kernel-pkg.sh:38-44](). The default local config file is `deploy/pvm/configs/pvm_host`.
- It then builds an RPM or DEB package based on the host distribution family [deploy/pvm/build-pvm-host-kernel-pkg.sh:58-111]().
- The script ensures all necessary build dependencies are installed before compilation [deploy/pvm/build-pvm-host-kernel-pkg.sh:128-144]().

The `deploy/pvm/configs/pvm_host` file contains the kernel configuration for the PVM host. This configuration is optimized for running virtual machines and includes features like `CONFIG_PREEMPT_NONE=y` for reduced preemption latency and `CONFIG_BPF=y` for eBPF support.

Sources:
- [deploy/pvm/build-pvm-host-kernel-pkg.sh:1-160]()
- [deploy/pvm/configs/pvm_host]()

### PVM Guest Kernel

The PVM guest kernel is a highly optimized kernel that runs inside the CubeSandbox MicroVMs. It is stripped down to include only essential drivers and features required for the sandbox environment, contributing to the fast boot times and low overhead.

The `build-pvm-guest-vmlinux.sh` script [deploy/pvm/build-pvm-guest-vmlinux.sh]() builds the `vmlinux` image for the PVM guest kernel.
- Similar to the host kernel script, it clones the `OpenCloudOS-Kernel.git` repository [deploy/pvm/build-pvm-guest-vmlinux.sh:36]().
- It applies a specific `.config` file for the guest kernel, `deploy/pvm/configs/pvm_guest` [deploy/pvm/build-pvm-guest-vmlinux.sh:44-45]().
- Instead of packaging, it builds only the `vmlinux` target, which is the uncompressed Linux kernel executable [deploy/pvm/build-pvm-guest-vmlinux.sh:54-61]().
- The `objcopy -S vmlinux.full vmlinux` command is used to strip symbols from the `vmlinux` image, reducing its size [deploy/pvm/build-pvm-guest-vmlinux.sh:60]().

The `deploy/pvm/configs/pvm_guest` file [deploy/pvm/configs/pvm_guest]() defines the configuration for the guest kernel. Key aspects include:
- **Minimalism**: Many non-essential modules and features are disabled to reduce kernel size and boot time.
- **Virtualization Support**: Configurations relevant to running as a guest in a virtualized environment are enabled.
- **Tencent Compiler**: The kernel is compiled with `gcc (Tencent Compiler 12.3.1.4) 12.3.1 20230912 (TencentOS 12.3.1.4-2)` [deploy/pvm/configs/pvm_guest:5]().
- **Local Version**: The `CONFIG_LOCALVERSION` is set to `"-opencloudos9.cubesandbox.pvm.guest"` [deploy/pvm/configs/pvm_guest:33](), indicating its specific use case.
- **BPF Support**: `CONFIG_BPF=y` and `CONFIG_BPF_JIT=y` are enabled for eBPF functionality within the guest [deploy/pvm/configs/pvm_guest:110-118]().
- **Preemption**: `CONFIG_PREEMPT_NONE=y` is configured, indicating a non-preemptible kernel, which can be beneficial for certain real-time or low-latency workloads by reducing context switching overhead [deploy/pvm/configs/pvm_guest:128]().

Sources:
- [deploy/pvm/build-pvm-guest-vmlinux.sh:1-111]()
- [deploy/pvm/configs/pvm_guest:1-258]()

## Performance Benchmarks

CubeSandbox's performance, particularly cold-start latency and concurrency, is a critical metric. Benchmarks are conducted on Tencent Cloud infrastructure, including bare-metal and CVM instances with PVM kernels.

### Bare-Metal Benchmarks

The `docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md` [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]() and its Chinese counterpart `docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md` [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md]() detail performance benchmarks on Tencent Cloud Memory-optimized Bare Metal Instance BMI5.

- **Hardware**: Tencent Cloud BMI5 with Intel Xeon Platinum 8255C (96 logical cores, 375 GiB memory) running OpenCloudOS (TencentOS Server 4) kernel 6.6.119 x86_64 [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:29-37]().
- **Sandbox Spec**: 2 vCPU / 2 GiB memory, using `cube-sandbox-cn.tencentcloudcr.com/cube-sandbox/sandbox-code:latest` image, CoW reflink storage, and soft-dirty memory tracking [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:47-52]().
- **Cold-Start Latency**: Single-concurrent sandbox creation latency is approximately 48 ms (min 43.5 ms / p95 57.4 ms) [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:169]().
- **Concurrency Scaling**: At 20 concurrent requests, throughput reaches 180.9 sandboxes/second, with an amortized per-sandbox time of 5.5 ms [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:160-166]().
- **Single-Host Density**: The memory overhead per sandbox is measured by incrementally launching sandboxes and observing memory usage.

### PVM Cloud Server Benchmarks

The `docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md` [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]() and its Chinese version `docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md` [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md]() provide benchmarks on a Tencent Cloud Standard CVM SA9.4XLARGE32 running a PVM kernel.

- **Hardware**: Tencent Cloud SA9.4XLARGE32 with AMD EPYC 9K65 (16 logical cores, 32 GiB memory) running OpenCloudOS 9.4 with kernel `6.6.69-opencloudos9.cubesandbox.pvm.host` [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:30-41](). This setup supports nested virtualization, allowing CubeSandbox to run on a standard cloud server [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:43]().
- **Sandbox Spec**: Same as bare-metal benchmarks: 2 vCPU / 2 GiB memory, `cube-sandbox-cn.tencentcloudcr.com/cube-sandbox/sandbox-code:latest` image, CoW reflink storage, and soft-dirty memory tracking [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:47-52]().
- **Cold-Start Latency**: Single-concurrent sandbox creation latency is approximately 67 ms (min 55.9 ms / P95 78.2 ms) [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:173]().
- **Concurrency Scaling**: At 10 concurrent requests, the amortized per-sandbox time is 17.1 ms [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:174]().
- **Single-Host Density**: The memory overhead per sandbox is approximately 27-34 MB [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:223-231]().

These benchmarks demonstrate CubeSandbox's ability to achieve low cold-start latencies and high concurrency on both bare-metal and virtualized Tencent Cloud environments.

Sources:
- [docs/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:1-233]()
- [docs/zh/blog/posts/2026-06-01-cubesandbox-perf-benchmark.md:1-233]()
- [docs/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:1-159]()
- [docs/zh/blog/posts/2026-06-03-cubesandbox-perf-benchmark-pvm.md:1-232]()

---

# Page: Shared Libraries — CubeLog & CubeDB

# Shared Libraries — CubeLog & CubeDB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/fmt-check.yml](.github/workflows/fmt-check.yml)
- [.github/workflows/migration-check.yml](.github/workflows/migration-check.yml)
- [.github/workflows/terraform-validate.yml](.github/workflows/terraform-validate.yml)
- [CubeAPI/Makefile](CubeAPI/Makefile)
- [CubeMaster/cmd/cubemaster/app/main.go](CubeMaster/cmd/cubemaster/app/main.go)
- [CubeMaster/docker/Dockerfile](CubeMaster/docker/Dockerfile)
- [CubeMaster/go.mod](CubeMaster/go.mod)
- [CubeMaster/go.sum](CubeMaster/go.sum)
- [CubeMaster/integration/mock_init.go](CubeMaster/integration/mock_init.go)
- [CubeMaster/pkg/base/db/db.go](CubeMaster/pkg/base/db/db.go)
- [CubeMaster/pkg/base/db/db_test.go](CubeMaster/pkg/base/db/db_test.go)
- [CubeMaster/pkg/base/db/postgres_testutil_test.go](CubeMaster/pkg/base/db/postgres_testutil_test.go)
- [CubeMaster/pkg/instancecache/metadata.go](CubeMaster/pkg/instancecache/metadata.go)
- [CubeMaster/pkg/templatecenter/artifact_gc.go](CubeMaster/pkg/templatecenter/artifact_gc.go)
- [CubeMaster/pkg/templatecenter/artifact_gc_mysql_test.go](CubeMaster/pkg/templatecenter/artifact_gc_mysql_test.go)
- [CubeMaster/pkg/templatecenter/artifact_gc_test.go](CubeMaster/pkg/templatecenter/artifact_gc_test.go)
- [CubeMaster/pkg/templatecenter/postgres_testutil_test.go](CubeMaster/pkg/templatecenter/postgres_testutil_test.go)
- [CubeMaster/pkg/templatecenter/store_postgres_test.go](CubeMaster/pkg/templatecenter/store_postgres_test.go)
- [CubeNet/Makefile](CubeNet/Makefile)
- [CubeOps/internal/store/db.go](CubeOps/internal/store/db.go)
- [CubeShim/Makefile](CubeShim/Makefile)
- [Cubelet/cmd/cubelet/config.go](Cubelet/cmd/cubelet/config.go)
- [Cubelet/cmd/cubelet/cubelog.go](Cubelet/cmd/cubelet/cubelog.go)
- [Cubelet/cmd/cubelet/main.go](Cubelet/cmd/cubelet/main.go)
- [Cubelet/cmd/cubelet/main_test.go](Cubelet/cmd/cubelet/main_test.go)
- [Cubelet/cmd/cubelet/state_tmpfs.go](Cubelet/cmd/cubelet/state_tmpfs.go)
- [Cubelet/cmd/cubelet/state_tmpfs_test.go](Cubelet/cmd/cubelet/state_tmpfs_test.go)
- [Cubelet/services/server/config/config.go](Cubelet/services/server/config/config.go)
- [Cubelet/services/server/config/config_test.go](Cubelet/services/server/config/config_test.go)
- [cubecow/Makefile](cubecow/Makefile)
- [deploy/one-click/CubeMaster/Dockerfile](deploy/one-click/CubeMaster/Dockerfile)
- [deploy/scripts/docker-install-volume-deps.sh](deploy/scripts/docker-install-volume-deps.sh)

</details>



This page details the shared Go libraries located in the `pkgs/` directory: `CubeLog` for structured, context-aware logging, and `CubeDB` for database interactions, including migrations, connection pooling, and soft-delete management. These libraries provide foundational services for various CubeSandbox components, such as CubeMaster and Cubelet.

## CubeLog — Structured Logging Library

CubeLog is the unified, structured logging library used across the Go-based components of CubeSandbox, specifically **CubeMaster** and **Cubelet**. It provides a standardized way to handle log levels, context-aware metadata (such as region, cluster, and module), and efficient log writing through buffer pooling and metric integration.

### Core Architecture and Data Flow

CubeLog is designed to bridge the gap between high-level application logic and low-level log serialization. It ensures that every log entry carries essential environmental metadata required for debugging distributed sandbox operations. The library is shared via the `pkgs/CubeLog` directory [CubeMaster/go.mod:34-34]().

#### Logging Pipeline
The following diagram illustrates how a log request moves from the application code through the CubeLog infrastructure to the final output.

**Log Entry Lifecycle**
```mermaid
graph TD
    subgraph "Application Space"
        A["App Code (CubeMaster/Cubelet)"] -- "log.G(ctx).Info(msg)" --> B["cubelog.Logger"]
    end

    subgraph "CubeLog Entity Space"
        B -- "Extract Trace" --> C["RequestTrace Metadata"]
        B -- "Add Global Fields" --> D["Global Metadata (Region, Cluster, Module)"]
        C & D --> E["Log Formatter (JSON/Console)"]
        E -- "Acquire Buffer" --> F["Buffer Pool (sync.Pool)"]
        F -- "Write Log" --> G["Log Writer"]
    end

    subgraph "Output Space"
        G --> H["Standard Output"]
        G --> I["Log Files (Rotation)"]
        G -- "Metric Integration" --> J["Prometheus Metrics / Trace"]
    end
```
Sources:
- [CubeMaster/cmd/cubemaster/app/main.go:39-39]()
- [Cubelet/cmd/cubelet/main.go:46-46]()

---

### Key Components and Implementation

CubeLog leverages structured logging to ensure logs are machine-readable (JSON) while remaining useful for human operators.

#### 1. Context-Aware Logging
CubeLog emphasizes "context-aware" logging. Configuration for the logger is managed via the `log.Conf` struct, which defines parameters like `file_size`, `file_num`, and `level` [CubeMaster/pkg/base/config/config.go:35-35](). These settings are typically parsed from YAML configurations where snake_case keys like `file_size` are mapped to PascalCase struct fields [CubeMaster/pkg/base/config/config_test.go:55-76]().

#### 2. Metadata Enrichment
Every instance of a CubeLog logger is initialized with specific environmental tags or request-specific metadata defined in the configuration:

| Metadata Field | Description | Source |
| :--- | :--- | :--- |
| `module` | The name of the module (e.g., `cubemaster`). | [configs/single-node/cubemaster.yaml:19-19]() |
| `path` | The directory where log files are stored. | [configs/single-node/cubemaster.yaml:20-20]() |
| `level` | The logging threshold (info, debug, error, etc.). | [configs/single-node/cubemaster.yaml:23-23]() |
| `file_size` | Max size in MB before rotation. | [configs/single-node/cubemaster.yaml:21-21]() |
| `file_num` | Number of rotated log files to retain. | [configs/single-node/cubemaster.yaml:22-22]() |

#### 3. Configuration and Initialization
The logging system is initialized during the startup of the Master or Cubelet services. The `Config` struct in CubeMaster includes a `Log` field of type `*log.Conf` [CubeMaster/pkg/base/config/config.go:35-35](). During testing, the `TestInit` function ensures that the configuration is correctly loaded from `conf.yaml`, which includes the logging setup [CubeMaster/pkg/base/config/config_test.go:22-53]().

Sources:
- [CubeMaster/pkg/base/config/config.go:32-60]()
- [CubeMaster/pkg/base/config/config_test.go:55-76]()
- [configs/single-node/cubemaster.yaml:18-23]()

---

### Integration with Metrics and Tracing

CubeLog acts as a telemetry source. It is designed to track execution costs and integrate with Prometheus-style metrics, controlled by the `enable_log_metric` flag in the configuration [CubeMaster/pkg/base/config/config_test.go:57-57]().

**Entity Association: Logging to Metrics**
```mermaid
graph LR
    subgraph "Code Entities"
        CFG["config.Config"]
        L["log.Conf"]
        M["Metrics (EnableLogMetric)"]
    end

    subgraph "Logic Flow"
        CFG -- "contains" --> L
        L -- "enables" --> M
        M -- "triggers" --> LOG["Structured Log Entry"]
    end

    style CFG stroke-dasharray: 5 5
    style L stroke-dasharray: 5 5
```

The system ensures that when `enable_log_metric` is set to true, log entries are enriched with timing and success data suitable for automated analysis [CubeMaster/pkg/base/config/config_test.go:65-72]().

Sources:
- [CubeMaster/pkg/base/config/config_test.go:55-76]()
- [CubeMaster/pkg/base/config/config.go:46-49]()

---

### Usage and Testing

CubeLog's behavior is verified through unit tests that ensure proper serialization and round-trip consistency of logging configurations.

**Configuration Validation Flow**
```mermaid
graph TD
    subgraph "Test Execution"
        T1["TestInit"] -- "Load conf.yaml" --> C["Config Loaded"]
        T2["TestNestedLogSettings"] -- "Unmarshal YAML" --> S["Struct Populated"]
    end

    subgraph "Verification"
        S -- "Marshal to YAML" --> V["Verify Snake Case"]
        V -- "Check Fields" --> R["Success"]
    end
```

The library supports a "short" test mode used in the CI pipeline to skip environment-heavy tests while ensuring the core logging logic remains intact [tests/unittest/run.sh:112-112]().

Sources:
- [CubeMaster/pkg/base/config/config_test.go:22-76]()
- [tests/unittest/run.sh:112-112]()

---

### Component Summary

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Log Format** | Structured JSON/Console based on configuration. | [CubeMaster/pkg/base/config/config_test.go:55-76]() |
| **Log Rotation** | Size-based and count-based file rotation. | [configs/single-node/cubemaster.yaml:21-22]() |
| **Metric Integration** | Toggleable structured metric logging. | [CubeMaster/pkg/base/config/config_test.go:65-65]() |
| **Shared Library** | Located in `pkgs/CubeLog` for cross-component use. | [CubeMaster/pkg/base/config/config.go:26-26]()

Sources:
- [CubeMaster/pkg/base/config/config.go:26-49]()
- [CubeMaster/pkg/base/config/config_test.go:55-76]()
- [configs/single-node/cubemaster.yaml:18-23]()

## CubeDB — Database Abstraction and Management

CubeDB, located in `pkgs/cubedb`, provides a robust and standardized way for CubeSandbox components to interact with relational databases. It encapsulates database connection management, schema migrations, and soft-delete logic, ensuring data consistency and operational reliability across the cluster.

### Core Architecture and Data Flow

CubeDB acts as an abstraction layer over various SQL databases (MySQL, PostgreSQL, SQLite) and integrates with the `goose` migration tool. It ensures that all database operations adhere to CubeSandbox's requirements for high availability and data integrity.

#### Database Interaction Flow
```mermaid
graph TD
    subgraph "CubeSandbox Component (e.g., CubeMaster)"
        A[Application Logic] -- "dao.Default().Create(...)" --> B[CubeDB DAO Layer]
    end

    subgraph "CubeDB Library (pkgs/cubedb)"
        B -- "GORM ORM" --> C[Connection Pool]
        C -- "Driver Registry" --> D{Database Driver (MySQL, PostgreSQL, SQLite)}
        D -- "SQL Queries" --> E[Relational Database]
    end

    subgraph "Database Management"
        F[Schema Migrations] -- "goose" --> E
        G[Tombstone Purger] -- "Soft Delete Cleanup" --> E
        H[Cluster Session Locking] -- "Advisory Locks" --> E
    end

    A -- "Configuration (DBConfig)" --> I[CubeDB Config]
    I -- "dao.Open(ctx, cfg)" --> B
```
Sources:
- [CubeMaster/cmd/cubemaster/app/main.go:40-43]()
- [CubeMaster/pkg/base/db/db.go:13-14]()
- [CubeMaster/pkg/base/db/db.go:31-48]()

### Key Components and Implementation

CubeDB provides several critical features for database management.

#### 1. DAO Layer and Connection Pool
The `dao` package within `pkgs/cubedb` provides the Data Access Object (DAO) layer. It manages the global database handle, which is a `*gorm.DB` instance. The `dao.Open()` function initializes this handle based on the provided `dao.Config` [CubeMaster/pkg/base/db/db.go:31-48](). This configuration includes details like driver, address, credentials, and connection pool settings (`MaxIdleConns`, `MaxOpenConns`, `MaxConnLifeTimeSeconds`) [CubeMaster/pkg/base/db/db.go:44-46]().

The `db.Init()` function in CubeMaster's `pkg/base/db` package returns the global `dao.Default()` handle, ensuring all components use the same connection pool [CubeMaster/pkg/base/db/db.go:21-23]().

#### 2. Goose-based Migrations
CubeDB integrates with `github.com/pressly/goose/v3` for schema migrations [CubeMaster/go.mod:29-29](). Migrations are run *before* any business logic initialization to ensure the database schema is up-to-date [CubeMaster/cmd/cubemaster/app/main.go:144-149]().

A key feature of CubeDB's migration system is **fingerprint tamper detection**. This ensures that migration files have not been altered after being applied, preventing unexpected schema changes. Additionally, **cluster session locking** is used during migrations to prevent multiple CubeMaster instances from attempting to apply migrations concurrently, which could lead to database corruption. This locking mechanism uses database-specific advisory locks (`pg_try_advisory_lock` for PostgreSQL, `GET_LOCK` for MySQL) [CubeMaster/pkg/templatecenter/artifact_gc.go:40-69]().

**Migration Process**
```mermaid
sequenceDiagram
    participant CM as CubeMaster
    participant CD as CubeDB (pkgs/cubedb)
    participant DB as Database

    CM->>CD: initDatabaseSchema(ctx, cfg)
    CD->>DB: Acquire Migration Lock (e.g., pg_try_advisory_lock)
    alt Lock Acquired
        CD->>CD: Verify Migration Fingerprints
        CD->>DB: Apply Pending Migrations (goose)
        CD->>DB: Release Migration Lock
        CM->>CM: Continue Startup
    else Lock Not Acquired
        CD->>CM: Return Error (Migration in progress)
        CM->>CM: Exit
    end
```
Sources:
- [CubeMaster/cmd/cubemaster/app/main.go:144-149]()
- [CubeMaster/pkg/templatecenter/artifact_gc.go:40-69]()
- [CubeMaster/pkg/templatecenter/artifact_gc.go:75-102]()
- [CubeMaster/go.mod:29-29]()

#### 3. Tombstone and Soft Delete
The `tombstone` package in `pkgs/cubedb` handles the scheduled purging of soft-deleted rows [CubeMaster/cmd/cubemaster/app/main.go:157-183](). This mechanism allows for logical deletion of records (marking them as deleted) while retaining them for a configurable retention period before a hard delete. The `tombstone.Start()` function launches a background goroutine that periodically purges old soft-deleted entries. This feature is disabled by default and requires explicit opt-in via `soft_delete_purge.enable: true` in the configuration [CubeMaster/cmd/cubemaster/app/main.go:162-163]().

The purger uses a cluster-wide lock (`cubemaster_tombstone_purge_v1`) to ensure only one instance performs the cleanup at a time [CubeMaster/cmd/cubemaster/app/main.go:183-183]().

#### 4. Driver Registry
CubeDB supports multiple database drivers. The `dao` package includes blank imports for `mysql` and `postgres` drivers, which register themselves with the `database/sql` package upon import [CubeMaster/cmd/cubemaster/app/main.go:41-42](). This allows CubeDB to dynamically select the appropriate driver based on the `Driver` field in the `dao.Config` [CubeMaster/pkg/base/db/db.go:36-36]().

**Supported Drivers**
```mermaid
graph TD
    A[CubeDB DAO Layer] --> B{Driver Registry}
    B --> C[MySQL Driver]
    B --> D[PostgreSQL Driver]
    B --> E[SQLite Driver]
```
Sources:
- [CubeMaster/cmd/cubemaster/app/main.go:41-42]()
- [CubeMaster/go.mod:17-17]()
- [CubeMaster/go.mod:23-23]()
- [CubeMaster/go.mod:16-16]()

### Configuration and Usage

The `db.ConfigFromDBConfig()` helper function maps CubeMaster's internal `config.DBConfig` to `dao.Config`, ensuring consistency when opening the shared database handle [CubeMaster/pkg/base/db/db.go:31-48](). This is crucial for components like CubeMaster, CubeOps, and Cubelet that interact with the database.

Sources:
- [CubeMaster/pkg/base/db/db.go:31-48]()
- [CubeMaster/pkg/base/db/db_test.go:48-79]()

### Component Summary

| Feature | Implementation Detail | Source |
| :--- | :--- | :--- |
| **DAO Layer** | `pkgs/cubedb/dao` provides `*gorm.DB` handle and connection pool. | [CubeMaster/pkg/base/db/db.go:21-23]() |
| **Migrations** | `goose`-based with fingerprint tamper detection and cluster session locking. | [CubeMaster/cmd/cubemaster/app/main.go:144-149](), [CubeMaster/pkg/templatecenter/artifact_gc.go:40-69]() |
| **Soft Delete** | `pkgs/cubedb/tombstone` for scheduled purging of soft-deleted rows. | [CubeMaster/cmd/cubemaster/app/main.go:157-183]() |
| **Driver Registry** | Supports MySQL, PostgreSQL, and SQLite via blank imports. | [CubeMaster/cmd/cubemaster/app/main.go:41-42]() |
| **Cluster Locking** | Uses database advisory locks for migrations and GC. | [CubeMaster/pkg/templatecenter/artifact_gc.go:40-69]() |

Sources:
- [CubeMaster/cmd/cubemaster/app/main.go:40-43]()
- [CubeMaster/cmd/cubemaster/app/main.go:144-149]()
- [CubeMaster/cmd/cubemaster/app/main.go:157-183]()
- [CubeMaster/pkg/base/db/db.go:21-23]()
- [CubeMaster/pkg/base/db/db.go:31-48]()
- [CubeMaster/pkg/templatecenter/artifact_gc.go:40-69]()
- [CubeMaster/go.mod:16-17]()
- [CubeMaster/go.mod:23-23]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev-env/.gitignore](dev-env/.gitignore)
- [dev-env/README.md](dev-env/README.md)
- [dev-env/README_zh.md](dev-env/README_zh.md)
- [dev-env/copy_logs.sh](dev-env/copy_logs.sh)
- [dev-env/cube-autostart.sh](dev-env/cube-autostart.sh)
- [dev-env/internal/setup_autostart.sh](dev-env/internal/setup_autostart.sh)
- [dev-env/internal/setup_banner.sh](dev-env/internal/setup_banner.sh)
- [dev-env/login.sh](dev-env/login.sh)
- [dev-env/prepare_image.sh](dev-env/prepare_image.sh)
- [dev-env/run_vm.sh](dev-env/run_vm.sh)
- [dev-env/sync_to_vm.sh](dev-env/sync_to_vm.sh)
- [docs/guide/dev-environment.md](docs/guide/dev-environment.md)
- [docs/zh/guide/dev-environment.md](docs/zh/guide/dev-environment.md)

</details>



The CubeSandbox development environment is a QEMU-based virtualization setup designed to provide a disposable, isolated workspace. It allows developers to run the full CubeSandbox stack—including nested MicroVMs—on a standard Linux host without modifying the host system's configuration.

The environment is managed by a suite of shell scripts located in the `dev-env/` directory, which automate image preparation, VM lifecycle management, and artifact synchronization.

## Architecture Overview

The development environment utilizes a "Guest-in-Host" model. The host runs a QEMU/KVM virtual machine (the "Guest") running OpenCloudOS 9. Inside this Guest, CubeSandbox is installed and uses nested KVM to launch MicroVM sandboxes.

### Network Topology and Port Forwarding
The `run_vm.sh` script configures QEMU user-mode networking with specific port forwards to make the guest services accessible on `localhost` [dev-env/run_vm.sh:7-13]().

| Host Port | Guest Port | Service |
| :--- | :--- | :--- |
| `10022` | `22` | SSH (via `login.sh`, `sync_to_vm.sh`, `copy_logs.sh`) [dev-env/run_vm.sh:9]() |
| `13000` | `3000` | CubeAPI (E2B-compatible REST endpoint) [dev-env/run_vm.sh:10]() |
| `11080` | `80` | CubeProxy (HTTP) [dev-env/run_vm.sh:11]() |
| `11443` | `443` | CubeProxy (HTTPS) [dev-env/run_vm.sh:12]() |
| `12088` | `12088` | Web Dashboard (Vite/React) [dev-env/run_vm.sh:13]() |

Sources: [dev-env/run_vm.sh:7-13]()

### Development Flow Diagram

The following diagram illustrates the workflow from source code modification to execution within the development VM.

**Code Iteration Loop**
```mermaid
graph TD
    subgraph "Host Space"
        A["Source Code"] -- "make all" --> B["_output/bin/"]
        B -- "sync_to_vm.sh bin" --> C["SCP Transfer"]
    end

    subgraph "Guest VM (OpenCloudOS 9)"
        C -- "Atomic Move" --> D["/usr/local/services/cubetoolbox/"]
        D -- "systemctl restart" --> E["cube-sandbox-oneclick.service"]
        E -- "Nested KVM" --> F["MicroVM Sandboxes"]
    end

    subgraph "Access"
        G["Developer Shell"] -- "login.sh" --> D
        H["Browser / SDK"] -- "localhost:13000" --> E
    end
```
Sources: [dev-env/README.md:129-150](), [dev-env/run_vm.sh:165-169](), [dev-env/sync_to_vm.sh:244-253]()

## Core Management Scripts

### Image Preparation (`prepare_image.sh`)
This script creates the "golden image" used for development. It performs the following sequence:
1.  **Download**: Fetches the OpenCloudOS 9 cloud image [dev-env/prepare_image.sh:37]().
2.  **Resize**: Expands the qcow2 image to `TARGET_SIZE` (default 100G) using `qemu-img` to accommodate multiple sandbox images and nested VMs [dev-env/prepare_image.sh:38](), [dev-env/prepare_image.sh:8-9]().
3.  **Provisioning**: Boots the VM temporarily and waits for SSH [dev-env/prepare_image.sh:10](). It then uploads and runs internal setup scripts:
    *   `grow_rootfs.sh`: Expands the partition table and filesystem to fill the disk [dev-env/prepare_image.sh:53]().
    *   `setup_selinux.sh`: Sets SELinux to `permissive` mode to prevent bind-mount issues with Docker/MySQL [dev-env/prepare_image.sh:54]().
    *   `setup_path.sh`: Adds `/usr/local/{sbin,bin}` to the guest system `PATH` [dev-env/prepare_image.sh:55]().
    *   `setup_banner.sh`: Installs a custom SSH login banner [dev-env/prepare_image.sh:56](), [dev-env/internal/setup_banner.sh:43-76]().
    *   `setup_autostart.sh`: Configures the `cube-sandbox-oneclick.service` unit but leaves it disabled [dev-env/prepare_image.sh:57]().

Sources: [dev-env/prepare_image.sh:7-14](), [dev-env/README.md:48-57](), [dev-env/internal/setup_banner.sh:1-80]()

### VM Execution (`run_vm.sh`)
Launches the VM using QEMU with KVM acceleration. Key configuration parameters include:
*   **Nested KVM**: Uses `-cpu host` [dev-env/run_vm.sh:199]() and verifies host nested virtualization support via `/sys/module/kvm_intel/parameters/nested` (or `kvm_amd`) [dev-env/run_vm.sh:86-104]().
*   **Resources**: Defaults to 4 vCPUs and 8GB RAM [dev-env/run_vm.sh:36-37]().
*   **Networking**: Uses `-nic user` with multiple `hostfwd` rules [dev-env/run_vm.sh:206-211]().
*   **Persistence**: Uses the `.workdir/` directory for storing the PID file (`qemu.pid`) and serial logs (`qemu-serial.log`) [dev-env/run_vm.sh:45-46]().

Sources: [dev-env/run_vm.sh:195-212](), [dev-env/README.md:63-71]()

### Login to VM (`login.sh`)
This script provides a convenient way to SSH into the running development VM. It connects to the host-side forwarded SSH port (default `127.0.0.1:10022`) and handles password authentication automatically using `SSH_ASKPASS` [dev-env/login.sh:5-9](). By default, it logs in as the `opencloudos` user and then switches to the root user using `sudo -i` [dev-env/login.sh:92-93]().

Sources: [dev-env/login.sh:5-9](), [dev-env/login.sh:92-93]()

### Artifact Synchronization (`sync_to_vm.sh`)
The primary tool for code iteration. It supports two modes:
1.  **`bin` mode**: Detects known components (e.g., `cubemaster`, `cubelet`, `cube-api`) and copies them from `_output/bin/` to their respective service directories under `TOOLBOX_ROOT` (default `/usr/local/services/cubetoolbox`) [dev-env/sync_to_vm.sh:21-23](), [dev-env/sync_to_vm.sh:190-210]().
2.  **`files` mode**: Copies arbitrary files to a specified remote directory [dev-env/sync_to_vm.sh:65]().

Synchronization is performed atomically: files are uploaded to `/tmp`, then moved to the destination via `sudo mv`, with the previous version preserved as a `.bak` file [dev-env/sync_to_vm.sh:244-253]().

Sources: [dev-env/sync_to_vm.sh:5-8](), [dev-env/README.md:133-149]()

### Log Collection (`copy_logs.sh`)
This script automates the collection of runtime logs from the guest VM. It creates a tarball of the specified remote log directory (default `/data/log`) inside the VM, downloads it to the host, and then cleans up the temporary archive in the VM [dev-env/copy_logs.sh:5-8](), [dev-env/copy_logs.sh:138-146]().

Sources: [dev-env/copy_logs.sh:5-8](), [dev-env/copy_logs.sh:138-146]()

## Service Management

The environment uses a systemd unit, `cube-sandbox-oneclick.service`, to manage the lifecycle of all CubeSandbox components as a single logical group.

### Autostart Management (`cube-autostart.sh`)
This host-side script manages the systemd unit inside the guest using SSH:
*   **`enable`**: Configures the VM to launch CubeSandbox on boot by running `systemctl enable --now` inside the guest [dev-env/cube-autostart.sh:180-182](), [dev-env/README.md:101-109]().
*   **`disable`**: Removes the autostart configuration and optionally stops the unit [dev-env/cube-autostart.sh:204-210](), [dev-env/README.md:120]().
*   **`status`**: Checks the active/enabled state of the service [dev-env/cube-autostart.sh:220-224](), [dev-env/README.md:119]().

Sources: [dev-env/README.md:101-122](), [dev-env/cube-autostart.sh:5-16](), [dev-env/cube-autostart.sh:162-226]()

## Implementation Details: Code-to-VM Mapping

The `sync_to_vm.sh` script maintains a mapping between local binary names and their remote installation paths within the guest VM.

**Binary Installation Mapping**
```mermaid
graph LR
    subgraph "Local Host (_output/bin/)"
        B1["cubemaster"]
        B2["cubelet"]
        B4["cube-api"]
        B5["cube-runtime"]
        B6["containerd-shim-cube-rs"]
    end

    subgraph "Guest VM Paths"
        P1["/usr/local/services/cubetoolbox/CubeMaster/bin/"]
        P2["/usr/local/services/cubetoolbox/Cubelet/bin/"]
        P4["/usr/local/services/cubetoolbox/CubeAPI/bin/"]
        P5["/usr/local/services/cubetoolbox/cube-shim/bin/"]
    end

    B1 --> P1
    B2 --> P2
    B4 --> P4
    B5 --> P5
    B6 --> P5
```
Sources: [dev-env/sync_to_vm.sh:156-166](), [dev-env/sync_to_vm.sh:21-23]()

## Iteration Workflow

For day-to-day development, the recommended workflow is:

1.  **Modify Code**: Edit source files in the repository.
2.  **Build**: Run `make all` on the host to generate binaries in `_output/bin/`.
3.  **Sync**: Run `./sync_to_vm.sh bin <component>` to push the new binary to the VM [dev-env/README.md:137-138]().
4.  **Restart**: In the VM (accessed via `./login.sh`), run `systemctl restart cube-sandbox-oneclick.service` [dev-env/README.md:148]().
5.  **Verify**: Check logs in the guest at `/data/log/` or use `./copy_logs.sh` to pull them to the host [dev-env/README.md:191-197](), [dev-env/copy_logs.sh:140-143]().

Sources: [dev-env/README.md:129-150](), [dev-env/sync_to_vm.sh:185-188](), [dev-env/copy_logs.sh:1-5]()

---

# Page: cubecow — CoW Storage Engine

# cubecow — CoW Storage Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeShim/shim/src/hypervisor/snapshot.rs](CubeShim/shim/src/hypervisor/snapshot.rs)
- [CubeShim/shim/src/snapshot/cmd.rs](CubeShim/shim/src/snapshot/cmd.rs)
- [Cubelet/config/config.toml](Cubelet/config/config.toml)
- [Cubelet/services/cubebox/appsnapshot.go](Cubelet/services/cubebox/appsnapshot.go)
- [Cubelet/services/cubebox/snapshot_incremental_test.go](Cubelet/services/cubebox/snapshot_incremental_test.go)
- [Cubelet/services/cubebox/snapshot_runtime_binding.go](Cubelet/services/cubebox/snapshot_runtime_binding.go)
- [Cubelet/storage/cow/store.go](Cubelet/storage/cow/store.go)
- [Cubelet/storage/cow_store_ops.go](Cubelet/storage/cow_store_ops.go)
- [Cubelet/storage/cubecow_volume_manager.go](Cubelet/storage/cubecow_volume_manager.go)
- [Cubelet/storage/local_pause_resume_memory_test.go](Cubelet/storage/local_pause_resume_memory_test.go)
- [Cubelet/storage/plugin.go](Cubelet/storage/plugin.go)
- [Cubelet/storage/s3_init.go](Cubelet/storage/s3_init.go)
- [Cubelet/storage/s3_init_test.go](Cubelet/storage/s3_init_test.go)
- [Cubelet/storage/s3_metadata_test.go](Cubelet/storage/s3_metadata_test.go)
- [Cubelet/storage/s3_upload.go](Cubelet/storage/s3_upload.go)
- [cubecow/src/ffi.rs](cubecow/src/ffi.rs)
- [deploy/one-click/scripts/common/cubelet_config.sh](deploy/one-click/scripts/common/cubelet_config.sh)
- [deploy/one-click/scripts/systemd/cubelet-start.sh](deploy/one-click/scripts/systemd/cubelet-start.sh)
- [deploy/one-click/tests/test_cubeops_addr.sh](deploy/one-click/tests/test_cubeops_addr.sh)

</details>



`cubecow` is a high-performance Rust library providing a Copy-on-Write (CoW) storage engine optimized for sandbox volume management. It leverages Linux XFS/ext4 reflink capabilities to achieve $O(1)$ snapshots and clones, allowing Cubelet to provision sandbox root filesystems and data volumes with sub-millisecond latency.

## Overview

The engine is primarily used by **Cubelet** to manage the lifecycle of sandbox storage. It replaces traditional heavy-weight image copying with filesystem-level block sharing. When a new sandbox is created from a template, `cubecow` creates a reflink-based clone of the template's rootfs, ensuring that only modified blocks consume additional disk space.

### Key Features
- **O(1) Cloning**: Instantaneous sandbox provisioning via the `FICLONE` ioctl, invoked through `cp --reflink=always` [Cubelet/storage/shell.go:129-132]().
- **Engine Trait**: An abstract interface allowing for multiple backend implementations, primarily the `ReflinkEngine` [cubecow/src/ffi.rs:41-41]().
- **Multi-Backend Support**: Supports both `xfscow` (local reflink) and `s3` (S3-backed volumes) through the `cow.Store` interface [Cubelet/storage/cow/store.go:7-15](), [Cubelet/storage/cow_store_ops.go:155-163]().
- **C FFI Layer**: Provides a stable C interface for integration with the Go-based Cubelet via `cgo` [cubecow/src/ffi.rs:1-23]().
- **XFS/ext4 Reflink Support**: Utilizes underlying filesystem features for efficient data deduplication.

Sources: [Cubelet/storage/shell.go:129-132](), [cubecow/src/ffi.rs:41-41](), [Cubelet/storage/cow/store.go:7-15](), [Cubelet/storage/cow_store_ops.go:155-163](), [cubecow/src/ffi.rs:1-23]()

---

## Architecture & Data Flow

The storage engine operates as a bridge between Cubelet's high-level volume requests and the Linux kernel's block-sharing mechanisms.

### Storage Entity Mapping
The following diagram bridges the high-level storage concepts to the specific code entities implementing them.

**Storage Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Cubelet_Go_Space"
        A["storage.local"] -- "manages" --> B["cow.Store (Interface)"]
        B -- "impl" --> B1["XfsCow (xfscow)"]
        B -- "impl" --> B2["S3Cow (s3)"]
        B1 -- "calls" --> C["cubecow.Engine (Rust Handle)"]
        B2 -- "calls" --> C
    end

    subgraph "cubecow_Rust_Space"
        C -- "FFI_cubecow.h" --> D["Engine_Trait"]
        D -- "impl" --> E["ReflinkEngine"]
        E -- "ioctl" --> F["FICLONE_FICLONERANGE"]
    end

    subgraph "On_Disk_Layout"
        G["/data/cubelet/storage/xfs/objects/"] -- "contains" --> H["base.raw"]
        G -- "contains" --> I["sb-{id}-rootfs-gen{n}.raw"]
    end

    B1 -- "CreateSandboxRootfsFromTemplate" --> E
    E -- "FS_Ops" --> G
```
Sources: [Cubelet/storage/cow/store.go:47-69](), [Cubelet/storage/cubecow_volume_manager.go:76-85](), [Cubelet/storage/plugin.go:177-179](), [Cubelet/config/config.toml:109-109]()

---

## Implementation Details

### The FICLONE Mechanism
The core of `cubecow`'s performance is the `FICLONE` ioctl. Instead of a standard `read()`/`write()` loop, the engine instructs the kernel to share the extent pointers between the source (template) and destination (sandbox volume).

| Function | File Path | Mechanism |
| :--- | :--- | :--- |
| `newExt4RawByReflinkCopy` | [Cubelet/storage/shell.go:129-162]() | Executes `cp --reflink=always` to trigger `FICLONE`. |
| `newExt4BaseRaw` | [Cubelet/storage/shell.go:34-66]() | Initializes base images with `mkfs.ext4`, `truncate`, and `mount`. |
| `initExt4BlockDevice` | [Cubelet/storage/shell.go:68-95]() | Formats and prepares internal directories like `containerd` and `disk`. |

Sources: [Cubelet/storage/shell.go:129-162](), [Cubelet/storage/shell.go:34-66](), [Cubelet/storage/shell.go:68-95]()

### Volume Lifecycle Management
Cubelet's `local` storage struct coordinates the `cubecow` engine to handle sandbox creation and recovery.

1.  **Initialization**: The engine is initialized via `initCowEngine` or `initS3CowEngine` using a JSON payload generated from TOML configuration [Cubelet/storage/plugin.go:33-34](), [Cubelet/storage/plugin.go:182-190]().
2.  **Creation**: When `CreateSandboxRootfsFromTemplate` is called, the `XfsCow` manager performs a reflink copy and may resize the snapshot if the desired size exceeds the source [Cubelet/storage/cubecow_volume_manager.go:139-164]().
3.  **Reflink Probing**: At startup, Cubelet ensures that necessary external commands like `mkfs.ext4`, `mount`, `umount`, and `losetup` are available for reflink-backed ext4 volumes [Cubelet/storage/plugin.go:64-69]().

Sources: [Cubelet/storage/plugin.go:33-34](), [Cubelet/storage/plugin.go:182-190](), [Cubelet/storage/cubecow_volume_manager.go:139-164](), [Cubelet/storage/plugin.go:64-69]()

### Pause/Resume Memory Management
For S3-backed sandboxes, `cubecow` handles memory state cloning to ensure that a sandbox can be resumed from a specific checkpoint even if the original pause package is deleted [Cubelet/storage/local_pause_resume_memory_test.go:121-144](). XFS-backed sandboxes typically mmap the original snapshot file directly [Cubelet/storage/local_pause_resume_memory_test.go:100-119](). The `CubeShim` also stores `SnapshotInfo` which includes `memory_vol_url` for memory snapshots [CubeShim/shim/src/hypervisor/snapshot.rs:32-32]().

Sources: [Cubelet/storage/local_pause_resume_memory_test.go:121-144](), [Cubelet/storage/local_pause_resume_memory_test.go:100-119](), [CubeShim/shim/src/hypervisor/snapshot.rs:32-32]()

---

## Code Entity Interaction

The following diagram illustrates the call sequence when Cubelet provisions a new sandbox volume using the `cubecow` backend.

**Volume Provisioning Sequence**
```mermaid
sequenceDiagram
    participant C as "Cubelet (storage/local.go)"
    participant M as "XfsCow (cubecow_volume_manager.go)"
    participant E as "cubecow::Engine (Rust)"
    participant K as "Linux Kernel (XFS/ext4)"

    C->>M: "CreateSandboxRootfsFromTemplate(sb_id, tpl_id)"
    M->>E: "CreateSnapshotFromVolume(source, snapshot)"
    Note over E: "FFI Call to Rust"
    E->>K: "ioctl(dest_fd, FICLONE, src_fd)"
    K-->>E: "Success (0)"
    E-->>M: "devPath"
    M->>M: "resizeSnapshotIfTooSmall()"
    M-->>C: "cow.Object { FilePath, Kind, Gen }"
```
Sources: [Cubelet/storage/cubecow_volume_manager.go:139-164](), [Cubelet/storage/shell.go:129-132](), [Cubelet/storage/cow/store.go:37-42]()

---

## Configuration and Layout

### On-Disk Layout
`cubecow` maintains a structured directory under the configured `data_path` (default `/data/cubelet/storage`):
- `xfs/objects/`: Contains the raw image files for both templates and active sandboxes.
- `base.raw`: The initial formatted image used as a seed for new volumes.

Sources: [Cubelet/config/config.toml:109-109]()

### Configuration (TOML)
The engine is configured via Cubelet's `[plugins."io.cubelet.internal.v1.storage"]` block in `config.toml`.

```toml
[plugins."io.cubelet.internal.v1.storage"]
storage_backend = "cubecow"
data_path = "/data/cubelet/storage"

[plugins."io.cubelet.internal.v1.storage".cow.log]
level = "info,h2=warn,hyper=warn,tower=warn"
format = "compact"
file = "/data/log/cubecow/cubecow.log"
rotation = "daily"

[plugins."io.cubelet.internal.v1.storage".cow.s3]
enable = false
socket_path = "/var/run/s3lvol.sock"
```
Sources: [Cubelet/config/config.toml:104-104](), [Cubelet/config/config.toml:109-109](), [Cubelet/config/config.toml:125-130](), [Cubelet/config/config.toml:132-135]()

- `storage_backend`: Set to `"cubecow"` to enable the reflink/S3 engines [Cubelet/config/config.toml:104-104]().
- `data_path`: The working directory for the storage plugin. The filesystem backing this path must support `FICLONE` (e.g., XFS with `-m reflink=1` or Btrfs) [Cubelet/config/config.toml:109-109]().
- `cow.log`: Configures logging for the `cubecow` Rust library, including log level, format, output file, and rotation policy [Cubelet/config/config.toml:125-130]().
- `cow.s3`: Specific configuration for the S3 backend, including `enable` flag and `socket_path` for `s3lvol` communication [Cubelet/config/config.toml:132-135](). The `enable` flag is often flipped by the one-click installer [deploy/one-click/scripts/common/cubelet_config.sh:24-24]().

### Host Directory Support
In addition to CoW volumes, Cubelet supports `hostdir` volumes using bind mounts. These are managed via `bindHostDir`, which uses `/usr/bin/mount --rbind` and handles read-only remounts if necessary [Cubelet/storage/hostdir.go:76-107]().

Sources: [Cubelet/config/config.toml:104-104](), [Cubelet/config/config.toml:109-109](), [Cubelet/config/config.toml:125-130](), [Cubelet/config/config.toml:132-135](), [deploy/one-click/scripts/common/cubelet_config.sh:24-24](), [Cubelet/storage/hostdir.go:76-107]()

---

# Page: CubeS3lvol & Cross-Node Snapshots

# CubeS3lvol & Cross-Node Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeS3lvol/README.md](CubeS3lvol/README.md)
- [CubeS3lvol/app/s3lvol_tgt/Makefile](CubeS3lvol/app/s3lvol_tgt/Makefile)
- [CubeS3lvol/make_release.sh](CubeS3lvol/make_release.sh)
- [CubeS3lvol/mk/s3lvol.common.mk](CubeS3lvol/mk/s3lvol.common.mk)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_xfer.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_xfer.c)
- [CubeS3lvol/scripts/rcow_common.sh](CubeS3lvol/scripts/rcow_common.sh)
- [CubeS3lvol/scripts/rcow_cpumask.sh](CubeS3lvol/scripts/rcow_cpumask.sh)
- [CubeS3lvol/scripts/rcow_start.sh](CubeS3lvol/scripts/rcow_start.sh)
- [CubeS3lvol/test/README.md](CubeS3lvol/test/README.md)
- [CubeS3lvol/test/dataplane/run_activation_test.sh](CubeS3lvol/test/dataplane/run_activation_test.sh)
- [CubeS3lvol/test/dataplane/run_agent_template_test.sh](CubeS3lvol/test/dataplane/run_agent_template_test.sh)
- [CubeS3lvol/test/dataplane/run_decouple_queue_test.sh](CubeS3lvol/test/dataplane/run_decouple_queue_test.sh)
- [CubeS3lvol/test/dataplane/run_export_test.sh](CubeS3lvol/test/dataplane/run_export_test.sh)
- [CubeS3lvol/test/dataplane/run_pending_delete_test.sh](CubeS3lvol/test/dataplane/run_pending_delete_test.sh)
- [CubeS3lvol/test/dataplane/run_selfimport_test.sh](CubeS3lvol/test/dataplane/run_selfimport_test.sh)
- [CubeS3lvol/test/dataplane/run_snapshot_test.sh](CubeS3lvol/test/dataplane/run_snapshot_test.sh)
- [CubeS3lvol/test/dataplane/run_srcdel_test.sh](CubeS3lvol/test/dataplane/run_srcdel_test.sh)
- [CubeS3lvol/test/integration/Makefile](CubeS3lvol/test/integration/Makefile)
- [CubeS3lvol/test/run_all.sh](CubeS3lvol/test/run_all.sh)
- [CubeS3lvol/test/tools/s3lvol_rpc.py](CubeS3lvol/test/tools/s3lvol_rpc.py)
- [CubeS3lvol/test/tools/test_tgt_cpumask.sh](CubeS3lvol/test/tools/test_tgt_cpumask.sh)
- [deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh](deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh)
- [deploy/one-click/scripts/systemd/cubeops-start.sh](deploy/one-click/scripts/systemd/cubeops-start.sh)
- [docs/guide/cross-node-snapshot.md](docs/guide/cross-node-snapshot.md)
- [docs/zh/guide/cross-node-snapshot.md](docs/zh/guide/cross-node-snapshot.md)

</details>



This page details CubeS3lvol, an NVMe-over-TCP target that uses S3 object storage as its backend. It explains its architecture, including the lvstore/lvol model, WAL image, and journal. It also covers the `rcow_*` JSON-RPC interface, snapshot export/import mechanisms, and lease management. Furthermore, it describes the startup scripts, testing procedures, and how CubeS3lvol enables critical features like cross-node pause/resume and snapshot migration, highlighting the conditions for these operations (S3 backend, remote status, CPU/kernel compatibility).

## CubeS3lvol Architecture

CubeS3lvol provides block storage on S3 by acting as an NVMe/TCP target. It stores volume data in S3, while using local disk primarily for the Write-Ahead Log (WAL) and metadata journal [CubeS3lvol/README.md:3-5](). This design allows for persistent storage that can be accessed across different nodes.

The core of CubeS3lvol is built on SPDK (Storage Performance Development Kit), leveraging its `lib/blob` and `lib/lvol` components directly [CubeS3lvol/vbdev_s3lvol.h:8-10](). However, it implements its own bespoke JSON-RPC interface (`rcow_*`) because the upstream `module/bdev/lvol` is not reusable due to its static `g_spdk_lvol_pairs` list [CubeS3lvol/vbdev_s3lvol.h:11-12](), [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:6-10]().

### Lvstore and Lvol Model

CubeS3lvol manages storage through an `lvstore` (logical volume store) and `lvol` (logical volume) model. An `lvstore` represents a collection of `lvols` and is backed by S3. Each `lvol` is a thin-provisioned volume within an `lvstore`.

The `lvstore` lifecycle involves creation, attachment, unloading, and destruction [CubeS3lvol/vbdev_s3lvol.h:77-134]().
*   **Creation**: A new `lvstore` is created on S3, which involves initializing an SPDK blobstore (`spdk_lvs_init`) backed by an S3-specific block device (`s3_bs_dev_create`) [CubeS3lvol/vbdev_s3lvol.h:77-78]().
*   **Attachment**: An existing `lvstore` can be re-attached, which includes crash recovery. This process involves opening the local device, journal, and WAL, replaying logs, and then loading the SPDK `lvstore` [CubeS3lvol/vbdev_s3lvol.h:90-95]().
*   **Unload**: An `lvstore` can be unloaded without deleting its S3 data. This flushes all acknowledged writes to S3 and closes the log [CubeS3lvol/vbdev_s3lvol.h:101-109]().
*   **Destroy**: This operation unloads the `lvstore` and then deletes all associated S3 objects. The object list for deletion is derived from the chunk map and fixed metadata keys [CubeS3lvol/vbdev_s3lvol.h:113-134]().

Each `s3lvol_lvstore` structure holds references to the SPDK `lvol_store`, the S3 block device, the S3 client, and its name. It also tracks its UUID, namespace, blobstore name, and local devices for the journal and WAL [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c:49-89]().

#### Diagram: Lvstore and Lvol Lifecycle

```mermaid
graph TD
    subgraph "S3lvol Target"
        A[rcow_create_lvstore] --> B{s3lvol_lvstore_create};
        B --> C[s3_client_get_or_create];
        C --> D[s3_bs_dev_create];
        D --> E[spdk_lvs_init];
        E --> F[lvstore created];

        G[rcow_attach_lvstore] --> H{s3lvol_lvstore_attach};
        H --> I[s3_local_dev_open];
        I --> J[s3_journal_open];
        J --> K[s3_wal_open];
        K --> D;
        D --> L[Journal Replay];
        L --> M[WAL Replay];
        M --> N[spdk_lvs_load_ext];
        N --> O[Register bdev per lvol];
        O --> P[lvstore attached];

        Q[rcow_unload_lvstore] --> R{s3lvol_lvstore_unload};
        R --> S[Flush dirty chunks to S3];
        S --> T[Close WAL/Journal];
        T --> U[lvstore unloaded];

        V[rcow_delete_lvstore] --> R;
        U --> W[Delete S3 objects (chunk map, metadata)];
        W --> X[lvstore destroyed];
    end

    subgraph "SPDK Components"
        E -- "uses" --> SPDK_LVS[spdk_lvs];
        N -- "uses" --> SPDK_LVS;
    end

    subgraph "S3 Backend"
        D -- "interacts with" --> S3_BUCKET[S3 Bucket];
        S -- "writes to" --> S3_BUCKET;
        W -- "deletes from" --> S3_BUCKET;
    end

    subgraph "Local Disk"
        I -- "reads/writes" --> WAL_IMG[wal_bdev.img];
        J -- "reads/writes" --> WAL_IMG;
        K -- "reads/writes" --> WAL_IMG;
    end
```
Sources:
- [CubeS3lvol/vbdev_s3lvol.h:77-134]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c:49-89]()

### WAL Image and Journal

The local disk is crucial for the WAL and metadata journal [CubeS3lvol/README.md:4-5](). The WAL (`wal_bdev.img`) stores writes that have been acknowledged to the host but not yet persisted to S3. The metadata journal records changes to the chunk map and other metadata.

The size of the `wal_bdev.img` file is critical as it fixes the journal and WAL layout [CubeS3lvol/README.md:102-103](). If this file is missing or has a different size on startup, it can lead to data loss or an inability to recover previous state [CubeS3lvol/README.md:104-108](). The default size for `wal_bdev.img` is 512 GiB, accommodating the journal, WAL segments, and a chunk cache [CubeS3lvol/README.md:93-95]().

### `rcow_*` JSON-RPC Interface

CubeS3lvol exposes a bespoke JSON-RPC interface prefixed with `rcow_` for managing `lvstores` and `lvols` [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:19-28](). This interface is used by control scripts and tools to interact with the `s3lvol_tgt` process.

Key RPC methods include:
*   `rcow_create_lvstore`, `rcow_attach_lvstore`, `rcow_delete_lvstore`, `rcow_unload_lvstore`, `rcow_flush_lvstore`, `rcow_checkpoint_lvstore`, `rcow_get_lvstores`, `rcow_add_s3_config` for `lvstore` management.
*   `rcow_create_lvol`, `rcow_delete_lvol`, `rcow_resize_lvol` for `lvol` management.
*   `rcow_create_snapshot`, `rcow_create_clone` for snapshot operations.
*   `rcow_export_snapshot`, `rcow_get_snapshot_status`, `rcow_import_lvol`, `rcow_release_export`, `rcow_get_exports`, `rcow_get_imports`, `rcow_decouple_lvol`, `rcow_get_decouple` for cross-node snapshot features.
*   `rcow_active_bdev`, `rcow_deactive_bdev`, `rcow_get_bdev` for block device activation.

Credentials for S3 are read from the environment and never passed as RPC parameters, ensuring security [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:31-34](). RPC responses for external callers typically use a `{"bool_value":true, "string_value":"..."}` format to indicate success or failure, which is then unwrapped by client tools [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:106-120](), [CubeS3lvol/test/tools/s3lvol_rpc.py:30-44]().

#### Diagram: `rcow_*` JSON-RPC Interface

```mermaid
graph TD
    subgraph "Client (e.g., rcow_start.sh, s3lvol_rpc.py)"
        A[Call rcow_* RPC] --> B{JSON-RPC Request};
    end

    subgraph "s3lvol_tgt Process"
        B --> C[vbdev_s3lvol_rpc.c];
        C -- "Registers RPC methods" --> D[SPDK RPC Framework];
        D -- "Calls handler functions" --> E{rcow_create_lvstore_fn};
        E -- "Calls handler functions" --> F{rcow_attach_lvstore_fn};
        E -- "Calls handler functions" --> G{rcow_create_lvol_fn};
        E -- "Calls handler functions" --> H{rcow_export_snapshot_fn};
        H -- "Interacts with" --> I[vbdev_s3lvol_exports.c];
        E,F,G,H -- "Interacts with" --> J[vbdev_s3lvol_lvstore.c];
        J -- "Interacts with" --> K[S3 Client];
        K -- "Reads S3 credentials from environment" --> L[Environment Variables];
        J -- "Interacts with" --> M[Local WAL/Journal];
        M -- "Reads/Writes" --> N[wal_bdev.img];
        K -- "Interacts with" --> O[S3 Object Storage];
        C -- "Returns response" --> P{JSON-RPC Response};
    end

    P --> Q[Client processes response];
```
Sources:
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:19-28]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:31-34]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:106-120]()
- [CubeS3lvol/test/tools/s3lvol_rpc.py:30-44]()

### Snapshot Export/Import and Leases

CubeS3lvol enables cross-node snapshot capabilities through export/import mechanisms and a lease system. A snapshot is a "package" of rootfs, memory, and metadata [docs/guide/cross-node-snapshot.md:7]().

*   **Export**: When a snapshot is exported, its live objects are named. The exporting node is obligated to keep the snapshot readable as long as it exists, preventing deletion by garbage collection [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:8-13](). This obligation is recorded in a registry, which is read on attach and rewritten when exports are added or removed [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:15-19]().
*   **Import**: An importer can read an exported snapshot. Importers renew a lease (`<lvstore>/meta/exports/<uuid>.lease` in S3) to indicate they are still using the snapshot [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:73-75]().
*   **Leases**: The lease system ensures that a snapshot is not deleted while an importer is actively using it. The exporting node polls the lease object in S3 to determine if an importer is still active. If the lease expires or is absent, the snapshot can be considered for deletion [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:73-115](). Derived exports (snapshots published from an imported volume) also renew leases on their own behalf to protect their upstream sources [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:118-139]().

### Startup Scripts

The `rcow_start.sh` script is responsible for bringing up the CubeS3lvol data plane [CubeS3lvol/scripts/rcow_start.sh:5](). It performs a series of ordered operations:
1.  Starts the `s3lvol_tgt` process.
2.  Configures TCP transport and NVMe subsystems.
3.  Sets up the WAL bdev.
4.  Configures S3 namespaces.
5.  Attaches to or creates the `lvstore` based on existing state (`/data/cubelet/rcow/bstore.json`) [CubeS3lvol/scripts/rcow_start.sh:24-28]().
6.  Replays the active volume registry to restore previously active volumes to their original subsystem and NSID [CubeS3lvol/scripts/rcow_start.sh:30-33]().
7.  Adds listeners and connects the host NVMe initiator. This step is performed last to ensure the host sees the fully configured layout [CubeS3lvol/scripts/rcow_start.sh:35-41]().

The `rcow_common.sh` script provides shared configuration and helper functions for `rcow_start.sh`, `rcow_stop.sh`, and `rcow_recovery.sh` [CubeS3lvol/scripts/rcow_common.sh:5-6](). It handles detecting whether the scripts are running from a source checkout or a release package [CubeS3lvol/scripts/rcow_common.sh:55-70]().

### Tests

CubeS3lvol includes a comprehensive test suite to ensure its functionality and reliability. The `run_all.sh` script executes all tests, providing an honest summary of passes, failures, and skips [CubeS3lvol/test/run_all.sh:2-3](). Tests are run serially because dataplane scripts often require exclusive use of the machine's NVMe stack [CubeS3lvol/test/run_all.sh:21-28]().

The test suite is organized into:
*   **Offline integration tests**: These do not require S3 credentials or root privileges.
*   **S3 integration tests**: These require real S3 credentials.
*   **Dataplane scripts**: These require root privileges, S3 credentials, a writable `/data` directory, and exclusive use of the NVMe stack. Examples include `run_export_test.sh`, `run_snapshot_test.sh`, `run_activation_test.sh`, `run_pending_delete_test.sh`, `run_decouple_queue_test.sh`, `run_selfimport_test.sh`, `run_srcdel_test.sh`, and `run_agent_template_test.sh`.

The `s3lvol_rpc.py` tool is used in tests to send raw JSON-RPC requests to the `s3lvol_tgt` process, bypassing the standard SPDK `rpc.py` which does not know about `rcow_*` methods [CubeS3lvol/test/tools/s3lvol_rpc.py:8-12](). It also handles unwrapping the `bool_value`/`string_value` envelope from RPC responses [CubeS3lvol/test/tools/s3lvol_rpc.py:30-44]().

## Cross-Node Pause/Resume and Snapshot Migration

CubeS3lvol, with its S3 backend, enables cross-node pause/resume and snapshot migration for sandboxes. This means a paused sandbox or a snapshot can be restored on a different, compatible node [docs/guide/cross-node-snapshot.md:14]().

### Conditions for Cross-Node Restore

Several conditions must be met for a cross-node restore to occur:

1.  **S3 Backend**: The sandbox must have been created with `backend=s3` at the template creation stage [docs/guide/cross-node-snapshot.md:26-27](). This choice is inherited by all derived objects (sandboxes, pause packages, snapshots) and cannot be changed later [docs/guide/cross-node-snapshot.md:29]().
    ```bash
    cubemastercli tpl create-from-image \
      --image <img> \
      --writable-layer-size 4Gi \
      --backend s3 \
      --expose-port 49983 \
      --probe 49983 \
      --probe-path /health
    ```
    Sources: [docs/guide/cross-node-snapshot.md:35-44]()

2.  **Origin Preference**: The scheduler (`restoreplace`) always prefers the origin node. Cross-node restore only happens if the origin node cannot schedule the job AND the snapshot meets all cross-node conditions [docs/guide/cross-node-snapshot.md:48-50]().
    *   A sandbox with a **host-mount** is pinned to its origin and will not cross nodes [docs/guide/cross-node-snapshot.md:74]().
    *   **Plugin Volumes** may attempt cross-node restore, but the target Cubelet must have the required driver and backend access [docs/guide/cross-node-snapshot.md:77-81]().

3.  **Remote Status `ready`**: The snapshot's `remote_status` must be `ready`. This indicates that the rootfs, memory, and metadata have been successfully exported and synchronized to S3 [docs/guide/cross-node-snapshot.md:88-91](). If `remote_status` is not `ready` (e.g., `pending`, `inprogress`, `failed`, or empty for `xfs` backend), the snapshot can only be restored on the origin node [docs/guide/cross-node-snapshot.md:94-97]().

4.  **CPU/Kernel Compatibility Gates**: The target node's kernel and CPU information must match the origin node's. This is crucial for correctly restoring the VM's memory state, including CPU registers and feature bits [docs/guide/cross-node-snapshot.md:99-100]().
    *   Currently, compatibility is checked based on `cpuid_hash` and `host_kernel_release` [docs/guide/cross-node-snapshot.md:122-123]().
    *   `cpuid_hash` is a SHA-256 hash of CPU identity and feature sets, ensuring exact matches [docs/guide/cross-node-snapshot.md:138-146]().
    *   A non-empty `kvm_module_taint` on the target node will prevent cross-node restore [docs/guide/cross-node-snapshot.md:132]().

#### Diagram: Cross-Node Restore Decision Flow

```mermaid
graph TD
    A[Resume/FromSnap Request] --> B{Origin Node Schedulable?};
    B -- "Yes" --> C[Restore on Origin Node];
    B -- "No" --> D{CanCrossNode?};
    D -- "Yes" --> E[Cross-Node Restore (Compatible Peer)];
    D -- "No" --> F[Error: Cannot Restore Cross-Node];

    subgraph "CanCrossNode Conditions"
        D -- "backend=s3" --> D1[S3 Backend];
        D -- "remote_status=ready" --> D2[Snapshot Remote Status Ready];
        D -- "kernel/cpu match" --> D3[Target Kernel/CPU Compatible];
    end

    subgraph "Constraints"
        G[Host-Mounted Sandbox] --> H[PinToOrigin];
        H --> D -- "Overrides" --> D;
    end
```
Sources:
- [docs/guide/cross-node-snapshot.md:48-70]()
- [docs/guide/cross-node-snapshot.md:74]()
- [docs/guide/cross-node-snapshot.md:88-91]()
- [docs/guide/cross-node-snapshot.md:99-100]()
- [docs/guide/cross-node-snapshot.md:122-123]()
- [docs/guide/cross-node-snapshot.md:132]()
- [docs/guide/cross-node-snapshot.md:138-146]()

### S3 Backend Configuration

CubeS3lvol is **off by default** in deployments [docs/guide/cross-node-snapshot.md:4](). To enable it, the `cubeS3lvol.enabled` flag must be set to `true` in Kubernetes Helm deployments [docs/zh/guide/cross-node-snapshot.md:169](). The `cube-s3lvol-entrypoint.sh` script [deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh]() handles the configuration within the Kubernetes environment.

The S3 configuration, including endpoint, access keys, and bucket names, is typically stored in `/data/cubelet/s3.cfg` [CubeS3lvol/README.md:86](). This file is read by the `rcow_start.sh` script and its contents are passed to the `s3lvol_tgt` process via environment variables, never on the command line or in logs, to protect secrets [CubeS3lvol/README.md:121-122]().

Sources:
- [docs/guide/cross-node-snapshot.md:4]()
- [docs/zh/guide/cross-node-snapshot.md:169]()
- [CubeS3lvol/README.md:86]()
- [CubeS3lvol/README.md:121-122]()
- [deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh]()

Sources:
- [CubeS3lvol/README.md:3-5]()
- [CubeS3lvol/README.md:8-9]()
- [CubeS3lvol/README.md:86]()
- [CubeS3lvol/README.md:93-95]()
- [CubeS3lvol/README.md:102-103]()
- [CubeS3lvol/README.md:104-108]()
- [CubeS3lvol/README.md:121-122]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:8-13]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:15-19]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:73-75]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:73-115]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c:118-139]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c:49-89]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:6-10]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:19-28]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:31-34]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:106-120]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:8-10]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:11-12]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:77-134]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:90-95]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:101-109]()
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h:113-134]()
- [CubeS3lvol/scripts/rcow_common.sh:5-6]()
- [CubeS3lvol/scripts/rcow_common.sh:55-70]()
- [CubeS3lvol/scripts/rcow_start.sh:5]()
- [CubeS3lvol/scripts/rcow_start.sh:24-28]()
- [CubeS3lvol/scripts/rcow_start.sh:30-33]()
- [CubeS3lvol/scripts/rcow_start.sh:35-41]()
- [CubeS3lvol/test/run_all.sh:2-3]()
- [CubeS3lvol/test/run_all.sh:21-28]()
- [CubeS3lvol/test/tools/s3lvol_rpc.py:8-12]()
- [CubeS3lvol/test/tools/s3lvol_rpc.py:30-44]()
- [docs/guide/cross-node-snapshot.md:4]()
- [docs/guide/cross-node-snapshot.md:7]()
- [docs/guide/cross-node-snapshot.md:14]()
- [docs/guide/cross-node-snapshot.md:26-27]()
- [docs/guide/cross-node-snapshot.md:29]()
- [docs/guide/cross-node-snapshot.md:35-44]()
- [docs/guide/cross-node-snapshot.md:48-50]()
- [docs/guide/cross-node-snapshot.md:74]()
- [docs/guide/cross-node-snapshot.md:77-81]()
- [docs/guide/cross-node-snapshot.md:88-91]()
- [docs/guide/cross-node-snapshot.md:94-97]()
- [docs/guide/cross-node-snapshot.md:99-100]()
- [docs/guide/cross-node-snapshot.md:122-123]()
- [docs/guide/cross-node-snapshot.md:132]()
- [docs/guide/cross-node-snapshot.md:138-146]()
- [docs/zh/guide/cross-node-snapshot.md:169]()
- [deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh]()

---

# Page: SDK, Examples & Templates

# SDK, Examples & Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/integrations/index.md](docs/guide/integrations/index.md)
- [docs/guide/integrations/openai-agents-sdk.md](docs/guide/integrations/openai-agents-sdk.md)
- [docs/zh/guide/integrations/index.md](docs/zh/guide/integrations/index.md)
- [docs/zh/guide/integrations/openai-agents-sdk.md](docs/zh/guide/integrations/openai-agents-sdk.md)
- [examples/volume/s3/README.md](examples/volume/s3/README.md)
- [examples/volume/s3/README.zh.md](examples/volume/s3/README.zh.md)
- [examples/volume/s3/volume-s3.conf.example](examples/volume/s3/volume-s3.conf.example)
- [sdk/python/.gitignore](sdk/python/.gitignore)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/README.zh.md](sdk/python/README.zh.md)
- [sdk/python/cubesandbox/__init__.py](sdk/python/cubesandbox/__init__.py)
- [sdk/python/cubesandbox/_commands.py](sdk/python/cubesandbox/_commands.py)
- [sdk/python/cubesandbox/_config.py](sdk/python/cubesandbox/_config.py)
- [sdk/python/cubesandbox/_exceptions.py](sdk/python/cubesandbox/_exceptions.py)
- [sdk/python/cubesandbox/_filesystem.py](sdk/python/cubesandbox/_filesystem.py)
- [sdk/python/cubesandbox/_models.py](sdk/python/cubesandbox/_models.py)
- [sdk/python/cubesandbox/_stream.py](sdk/python/cubesandbox/_stream.py)
- [sdk/python/cubesandbox/_transport.py](sdk/python/cubesandbox/_transport.py)
- [sdk/python/cubesandbox/_volume.py](sdk/python/cubesandbox/_volume.py)
- [sdk/python/cubesandbox/sandbox.py](sdk/python/cubesandbox/sandbox.py)
- [sdk/python/docs/volume.md](sdk/python/docs/volume.md)
- [sdk/python/docs/volume.zh.md](sdk/python/docs/volume.zh.md)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/tests/conftest.py](sdk/python/tests/conftest.py)
- [sdk/python/tests/test_sandbox.py](sdk/python/tests/test_sandbox.py)

</details>



This page provides a high-level overview of how developers and AI agents interact with CubeSandbox. CubeSandbox is wire-compatible with the E2B API, allowing it to leverage the existing E2B SDK ecosystem while providing its own native SDKs for Python, Go, and Node.js. These SDKs facilitate interaction with the sandbox lifecycle, code execution, and advanced features like L7 network policies and hundred-millisecond granularity memory snapshots.

## Developer Interface & SDKs

CubeSandbox provides official SDKs in `sdk/python/`, `sdk/go/`, and `sdk/node/` that simplify interaction with the `CubeAPI` REST gateway. While compatible with E2B, the native SDKs expose Cube-specific capabilities such as event-level snapshot rollback and fine-grained egress control [sdk/python/README.md:119-122]().

### Interaction Flow
The system is divided into a **Control Plane** for lifecycle management (creating/deleting VMs) and a **Data Plane** for high-frequency execution (running code via the `envd` agent). The SDKs communicate with the Control Plane via `CubeAPI` (port 3000) and the Data Plane via `CubeProxy` (ports 80/443).

**SDK to MicroVM Request Flow**
```mermaid
graph TD
    subgraph "Client_Space"
        SDK_Client[SDK Client] -- "Sandbox.create()" --> CubeAPI_Axum_3000[CubeAPI (Axum):3000]
        SDK_Client -- "sandbox.run_code()" --> CubeProxy_Nginx_80_443[CubeProxy (Nginx):80/443]
    end
    subgraph "Control_Plane"
        CubeAPI_Axum_3000 -- "gRPC:CreateSandbox" --> CubeMaster_Scheduler[CubeMaster Scheduler]
        CubeMaster_Scheduler -- "gRPC:CreateSandbox" --> Cubelet_Agent[Cubelet Agent]
    end
    subgraph "Data_Plane_Node"
        CubeProxy_Nginx_80_443 -- "WSS/HTTP Routing" --> envd_Agent_Process[envd Agent Process]
        Cubelet_Agent -- "containerd shim v2" --> CubeShim_Rust[CubeShim (Rust)]
        CubeShim_Rust -- "ttrpc vsock" --> cube_agent_PID_1[cube-agent (PID 1)]
        cube_agent_PID_1 -- "fork/exec" --> envd_Agent_Process
    end
```
*Sources: [sdk/python/README.md:29-34](), [sdk/python/cubesandbox/sandbox.py:123-124](), [sdk/python/cubesandbox/_commands.py:19-20](), [sdk/python/cubesandbox/_filesystem.py:20-20]()*

For detailed SDK configuration, authentication setup, and language-specific APIs, see **[Python, Go & Node.js SDKs](#5.1)**.

## Example Projects

The `examples/` directory contains a variety of end-to-end projects demonstrating how to use CubeSandbox for AI agent workflows, automated browsing, and resource-intensive training.

| Example Category | Description | Key Components |
|:---|:---|:---|
| **Quickstart** | Basic sandbox creation, Python execution, and shell commands. | `Sandbox.create` [sdk/python/cubesandbox/sandbox.py:184-199](), `run_code` [sdk/python/README.md:50-67](), `commands.run` [sdk/python/cubesandbox/_commands.py:40-49]() |
| **Browsing** | Remote-controlled Chromium via Playwright and CDP. | `browser-sandbox` example |
| **AI Agents** | Integration with LLM frameworks like LangChain, Claude Code, and OpenAI. | `LangChain` [docs/guide/integrations/index.md:52-52](), `Claude Code` [docs/guide/integrations/index.md:51-51](), `OpenAI Agents SDK` [docs/guide/integrations/index.md:53-53]() |
| **Advanced Networking** | L7 Egress policies with credential injection and domain filtering. | `network` parameter in `Sandbox.create` [sdk/python/cubesandbox/sandbox.py:194-194](), `Rule`, `Match`, `Action`, `Inject` classes [sdk/python/cubesandbox/_policy.py:1-12]() |
| **Snapshots** | Memory snapshotting, pausing, and resuming sandboxes. | `sandbox.pause()` [sdk/python/README.md:100-103](), `Sandbox.connect()` [sdk/python/README.md:106-107]() |

For a full list of projects and setup instructions, see **[End-to-End Example Projects](#5.2)**.

## Sandbox Templates

Templates are the blueprint for CubeSandbox instances. They are built from OCI (Docker) images and define the MicroVM's resource constraints and guest environment.

### Template Lifecycle
The `cubemastercli` tool converts standard container images into optimized MicroVM templates stored in the `TemplateCenter`. The SDKs reference these via `template_id` during sandbox creation [sdk/python/cubesandbox/sandbox.py:138-138]().

**Template Management System**
```mermaid
graph TD
    subgraph "Image_Registry"
        OCI_Image[OCI Image] -- "e.g., sandbox-code:latest" --> Registry_Server[Registry Server]
    end
    subgraph "CubeMaster_Orchestrator"
        TemplateCenter[Template Center] --> CubeDB_Metadata[CubeDB (Metadata)]
    end
    subgraph "CLI_Tooling"
        cubemastercli_tpl[cubemastercli tpl]
    end

    Registry_Server -- "pull image" --> cubemastercli_tpl
    cubemastercli_tpl -- "tpl create-from-image" --> TemplateCenter
    TemplateCenter -- "provides templateID" --> Sandbox_Creation[Sandbox.create(templateID)]
```
*Sources: [sdk/python/cubesandbox/sandbox.py:186-186](), [sdk/python/cubesandbox/_template.py:1-12](), [sdk/python/cubesandbox/_models.py:300-300]()*

### Key Template Concepts
*   **Base Image**: Images like `cubesandbox-base` or `sandbox-code` provide the minimal OS and `cube-agent` required for MicroVM operation.
*   **Writable Layers**: The writable layer sizing and XFS-reflink-backed CoW volumes are managed during template instantiation.
*   **Port Exposure**: Templates specify which ports are accessible via `CubeProxy`. Standard ports include `49999` for Jupyter/code-interpreter and `49983` for `envd` data-plane RPCs [sdk/python/cubesandbox/sandbox.py:27-27](), [sdk/python/cubesandbox/_commands.py:19-19]().
*   **Template Aliases**: Users can set an alias when creating a template and create sandboxes by specifying that alias.

For details on creating and managing templates, see **[Sandbox Templates](#5.3)**.

---

## Child Pages
- **[Python, Go & Node.js SDKs](#5.1)**: Detailed API reference for the native SDKs, covering lifecycle, streaming, and L7 egress policies.
- **[End-to-End Example Projects](#5.2)**: Walkthroughs of the `examples/` directory, including AI agent integrations (LangChain, Claude Code) and sidecar patterns.
- **[Sandbox Templates](#5.3)**: Technical guide to OCI-to-Template conversion, readiness probes, and the `cubemastercli` utility.
- **[Sandbox Lifecycle, Snapshots & Persistent Storage](#5.4)**: Guide to sandbox state management (running/paused/terminated), memory snapshots, and the Volume Plugin system.
- **[E2E Testing & SDK Compatibility](#5.5)**: Overview of the `tests/e2e/sdk_compat/` framework for validating the CubeSandbox implementation against the E2B SDK contract.

---

# Page: Python, Go & Node.js SDKs

# Python, Go & Node.js SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeEgress/lua/policy.lua](CubeEgress/lua/policy.lua)
- [CubeEgress/nginx.conf](CubeEgress/nginx.conf)
- [docs/guide/restrict-public-access.md](docs/guide/restrict-public-access.md)
- [docs/guide/security-proxy.md](docs/guide/security-proxy.md)
- [docs/zh/guide/restrict-public-access.md](docs/zh/guide/restrict-public-access.md)
- [docs/zh/guide/security-proxy.md](docs/zh/guide/security-proxy.md)
- [sdk/go/README.md](sdk/go/README.md)
- [sdk/go/aligned_test.go](sdk/go/aligned_test.go)
- [sdk/go/client.go](sdk/go/client.go)
- [sdk/go/commands.go](sdk/go/commands.go)
- [sdk/go/config.go](sdk/go/config.go)
- [sdk/go/connect.go](sdk/go/connect.go)
- [sdk/go/coverage_test.go](sdk/go/coverage_test.go)
- [sdk/go/envd.go](sdk/go/envd.go)
- [sdk/go/errors.go](sdk/go/errors.go)
- [sdk/go/files.go](sdk/go/files.go)
- [sdk/go/files_user_test.go](sdk/go/files_user_test.go)
- [sdk/go/go.mod](sdk/go/go.mod)
- [sdk/go/integration_test.go](sdk/go/integration_test.go)
- [sdk/go/models.go](sdk/go/models.go)
- [sdk/go/policy.go](sdk/go/policy.go)
- [sdk/go/pty.go](sdk/go/pty.go)
- [sdk/go/pty_test.go](sdk/go/pty_test.go)
- [sdk/go/sandbox.go](sdk/go/sandbox.go)
- [sdk/go/sdk_test.go](sdk/go/sdk_test.go)
- [sdk/go/snapshot.go](sdk/go/snapshot.go)
- [sdk/go/transport.go](sdk/go/transport.go)
- [sdk/go/volume.go](sdk/go/volume.go)
- [sdk/go/volume_integration_test.go](sdk/go/volume_integration_test.go)
- [sdk/go/volume_test.go](sdk/go/volume_test.go)
- [sdk/node/.gitignore](sdk/node/.gitignore)
- [sdk/node/README.md](sdk/node/README.md)
- [sdk/node/package-lock.json](sdk/node/package-lock.json)
- [sdk/node/package.json](sdk/node/package.json)
- [sdk/node/src/commands.ts](sdk/node/src/commands.ts)
- [sdk/node/src/config.ts](sdk/node/src/config.ts)
- [sdk/node/src/exceptions.ts](sdk/node/src/exceptions.ts)
- [sdk/node/src/filesystem.ts](sdk/node/src/filesystem.ts)
- [sdk/node/src/index.ts](sdk/node/src/index.ts)
- [sdk/node/src/models.ts](sdk/node/src/models.ts)
- [sdk/node/src/policy.ts](sdk/node/src/policy.ts)
- [sdk/node/src/sandbox.ts](sdk/node/src/sandbox.ts)
- [sdk/node/src/volume.ts](sdk/node/src/volume.ts)
- [sdk/node/test/commands.test.ts](sdk/node/test/commands.test.ts)
- [sdk/node/test/policy.test.ts](sdk/node/test/policy.test.ts)
- [sdk/node/test/sandbox.test.ts](sdk/node/test/sandbox.test.ts)
- [sdk/node/test/snapshots.test.ts](sdk/node/test/snapshots.test.ts)
- [sdk/node/test/volume-integration.test.ts](sdk/node/test/volume-integration.test.ts)
- [sdk/node/test/volume.test.ts](sdk/node/test/volume.test.ts)
- [sdk/python/.gitignore](sdk/python/.gitignore)
- [sdk/python/README.md](sdk/python/README.md)
- [sdk/python/README.zh.md](sdk/python/README.zh.md)
- [sdk/python/cubesandbox/__init__.py](sdk/python/cubesandbox/__init__.py)
- [sdk/python/cubesandbox/_commands.py](sdk/python/cubesandbox/_commands.py)
- [sdk/python/cubesandbox/_config.py](sdk/python/cubesandbox/_config.py)
- [sdk/python/cubesandbox/_exceptions.py](sdk/python/cubesandbox/_exceptions.py)
- [sdk/python/cubesandbox/_filesystem.py](sdk/python/cubesandbox/_filesystem.py)
- [sdk/python/cubesandbox/_models.py](sdk/python/cubesandbox/_models.py)
- [sdk/python/cubesandbox/_policy.py](sdk/python/cubesandbox/_policy.py)
- [sdk/python/cubesandbox/_stream.py](sdk/python/cubesandbox/_stream.py)
- [sdk/python/cubesandbox/_transport.py](sdk/python/cubesandbox/_transport.py)
- [sdk/python/cubesandbox/_volume.py](sdk/python/cubesandbox/_volume.py)
- [sdk/python/cubesandbox/sandbox.py](sdk/python/cubesandbox/sandbox.py)
- [sdk/python/docs/volume.md](sdk/python/docs/volume.md)
- [sdk/python/docs/volume.zh.md](sdk/python/docs/volume.zh.md)
- [sdk/python/pyproject.toml](sdk/python/pyproject.toml)
- [sdk/python/tests/conftest.py](sdk/python/tests/conftest.py)
- [sdk/python/tests/test_policy.py](sdk/python/tests/test_policy.py)
- [sdk/python/tests/test_sandbox.py](sdk/python/tests/test_sandbox.py)

</details>



The CubeSandbox SDKs for Python (`sdk/python/`), Go (`sdk/go/`), and Node.js/TypeScript (`sdk/node/`) provide high-level, idiomatic interfaces for managing the sandbox lifecycle and executing code. All three SDKs maintain alignment with the E2B SDK contract while extending support for Cube-specific features like L7 egress policies, memory snapshots, and direct proxy routing.

## SDK Configuration

SDKs are configured via environment variables or explicit `Config` objects. A key feature is `IPOverrideTransport` (Python) or `Transport` (Go), which allows the SDK to bypass DNS for `*.cube.app` and route data-plane traffic directly to a specific node IP while maintaining the correct `Host` header for `CubeProxy` [sdk/python/cubesandbox/_transport.py:43-49](), [sdk/go/transport.go:15-39]().

| Environment Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `CUBE_API_URL` | ✅ | `http://127.0.0.1:3000` | CubeAPI management plane address [sdk/python/cubesandbox/_config.py:21]() |
| `CUBE_TEMPLATE_ID` | ✅ | — | Default template for sandbox creation [sdk/python/cubesandbox/_config.py:22]() |
| `CUBE_PROXY_NODE_IP` | remote | — | Node IP for direct data-plane routing [sdk/python/cubesandbox/_config.py:23]() |
| `CUBE_SANDBOX_DOMAIN` | | `cube.app` | Domain suffix for sandbox hostnames [sdk/python/cubesandbox/_config.py:25]() |

Sources: [sdk/python/cubesandbox/_config.py:10-40](), [sdk/go/config.go:10-35](), [sdk/node/src/config.ts:7-30]()

---

## Sandbox Lifecycle & Execution

The `Sandbox` class/struct encapsulates the state and operations for a single MicroVM instance.

### Lifecycle Management
- **Create**: `Sandbox.create()` (Python), `Client.Create()` (Go), or `Sandbox.create()` (Node) sends a `POST /sandboxes` request to CubeAPI [sdk/python/cubesandbox/sandbox.py:185-210](), [sdk/go/client.go:66-78](), [sdk/node/src/sandbox.ts:216-250]().
    - The `timeout` parameter can be set to `NEVER_TIMEOUT` (Python) or `NeverTimeout` (Go) to disable idle timeout entirely, which is sent as `-1` to the CubeAPI [sdk/python/cubesandbox/sandbox.py:30](), [sdk/python/tests/test_sandbox.py:149-153](), [sdk/go/sdk_test.go:205-207]().
    - Environment variables can be passed via `env_vars` or `envs` (Python) [sdk/python/tests/test_sandbox.py:158-178]().
    - Metadata can be attached to the sandbox [sdk/python/tests/test_sandbox.py:181-185]().
    - `distribution_scope` allows restricting scheduling to specific compute node IDs or host IPs [sdk/python/README.md:110-113]().
- **Connect**: Resumes a paused sandbox or attaches to a running one via `POST /sandboxes/:id/connect` [sdk/python/cubesandbox/sandbox.py:347-360](), [sdk/go/client.go:80-90]().
- **Pause**: Triggers a memory snapshot via `POST /sandboxes/:id/pause` and polls until the state is `paused` [sdk/python/cubesandbox/sandbox.py:406-425](), [sdk/go/sandbox.go:54-101]().
- **Kill**: Terminates the sandbox via `DELETE /sandboxes/:id` [sdk/python/cubesandbox/sandbox.py:399-404](), [sdk/go/sandbox.go:174-187]().

### Code Execution & Streaming
Execution is performed via the `run_code` method, which communicates with the in-guest Jupyter-compatible kernel (port 49999) or `envd` agent [sdk/python/cubesandbox/sandbox.py:27](), [sdk/go/sandbox.go:21]().
- **Streaming**: Supports real-time output via `on_stdout` and `on_stderr` callbacks [sdk/python/README.md:62-67](), [sdk/go/sandbox.go:201-230]().
- **Persistence**: Variables assigned in one `run_code` call persist for the sandbox lifetime [sdk/python/README.md:82-92]().

### Commands & Filesystem
SDKs provide high-level abstractions for interacting with the guest OS:
- **Commands**: `sb.commands.run(cmd)` uses the `envd` process API (port 49983) to execute shell commands, defaulting to the `root` user for compatibility [sdk/python/cubesandbox/_commands.py:19-25](), [sdk/python/cubesandbox/_commands.py:39-49](). The Python SDK uses `e2b.envd.process` if available, otherwise falls back to a hand-written Connect protocol implementation [sdk/python/cubesandbox/_commands.py:64-79](). The Go SDK implements the Connect protocol directly [sdk/go/envd.go:74-115]().
- **Filesystem**: `sb.files.read(path)` and `sb.files.write(path, data)` utilize the `envd` HTTP file API for I/O [sdk/python/cubesandbox/_filesystem.py:14-44](), [sdk/go/envd.go:117-184](). The Go SDK's `writeFile` includes a fallback from raw octet-stream to multipart upload for compatibility [sdk/go/envd.go:152-184]().
- **PTY Support**: `sb.pty.create()` opens a pseudo-terminal for interactive sessions, utilizing `process.Process/Start` with PTY configuration [sdk/go/pty.go:20-50](), [sdk/python/cubesandbox/_pty.py:10-40](). The Go SDK provides methods for `SendStdin`, `Resize`, `Kill`, `Connect`, and `Wait` for PTY handles [sdk/go/README.md:112-122]().

Sources: [sdk/python/cubesandbox/sandbox.py:112-450](), [sdk/go/sandbox.go:25-230](), [sdk/python/cubesandbox/_commands.py:35-80](), [sdk/node/src/sandbox.ts:252-400](), [sdk/go/envd.go:20-115](), [sdk/python/cubesandbox/_commands.py:19-25](), [sdk/python/cubesandbox/_commands.py:64-79](), [sdk/go/envd.go:152-184](), [sdk/go/pty.go:20-50](), [sdk/python/cubesandbox/_pty.py:10-40](), [sdk/go/README.md:112-122]()

---

## Advanced Features

### L7 Egress Network Policy
CubeSandbox extends standard L3/L4 CIDR filtering with L7 rules enforced by `CubeEgress`. SDKs support the `Rule`, `Match`, `Action`, and `Inject` data models [sdk/python/cubesandbox/_policy.py:10-50](), [sdk/go/policy.go:10-40]().
- **`allow_out` / `deny_out`**: L3/L4 CIDR or hostname lists [sdk/python/README.md:125]().
- **`rules`**: L7 rules for host/path/SNI matching, audit, and credential injection [sdk/python/README.md:126-157]().
- **`mask_request_host`**: Customizes the `Host` header CubeProxy forwards to user services [sdk/python/README.md:130-134]().
- **E2B Compatibility**: The `network["rules"]` also accepts a host-keyed mapping for E2B compatibility, where `transform.headers` are converted into `CubeEgress` L7 rules [sdk/python/README.md:173-196]().
- **Validation**: The Go SDK performs client-side validation for `Rule` fields like `Port` and `Secret` size to prevent invalid requests from reaching the server [sdk/go/aligned_test.go:107-179](). The maximum secret size is 2048 bytes [sdk/go/aligned_test.go:168](), aligning with `CubeEgress/nginx.conf`'s `policy_store` size [CubeEgress/nginx.conf:27]().

```python
rules = [
    Rule(
        name="deepseek_api",
        match=Match(host="api.deepseek.com", scheme="https", path="/v1/chat"),
        action=Action(
            allow=True,
            inject=[Inject(header="Authorization", format="Bearer ${SECRET}", secret="sk_...")]
        )
    )
]
sb = Sandbox.create(network={"rules": rules})
```
Sources: [sdk/python/README.md:126-148](), [sdk/go/policy.go:10-40](), [sdk/node/src/policy.ts:10-50](), [sdk/python/cubesandbox/_policy.py:10-50](), [sdk/python/README.md:125](), [sdk/python/README.md:126-157](), [sdk/python/README.md:130-134](), [sdk/python/README.md:173-196](), [sdk/go/aligned_test.go:107-179](), [sdk/go/aligned_test.go:168](), [CubeEgress/nginx.conf:27]()

### Snapshot, Clone, & Rollback
The SDKs provide explicit support for advanced volume management:
- **Snapshot**: `sb.create_snapshot()` creates a filesystem snapshot via `POST /sandboxes/:id/snapshots` [sdk/python/cubesandbox/sandbox.py:427-433](), [sdk/go/snapshot.go:15-38]().
- **Rollback**: `sb.rollback(snapshot_id)` reverts the sandbox to a previous state and restarts the process [sdk/go/snapshot.go:40-60]().
- **Clone**: `Sandbox.clone(snapshot_id)` creates a new sandbox from an existing snapshot [sdk/python/cubesandbox/sandbox.py:435-450](). The Python SDK includes a `_CloneCleanup` mechanism to manage temporary snapshots created during cloning [sdk/python/cubesandbox/sandbox.py:32-63]().
- **Lifecycle Config**: Supports `on_timeout` ("kill" or "pause") and `auto_resume` flags [sdk/python/cubesandbox/sandbox.py:89-108]().

Sources: [sdk/python/cubesandbox/sandbox.py:427-433](), [sdk/go/snapshot.go:15-38](), [sdk/go/snapshot.go:40-60](), [sdk/python/cubesandbox/sandbox.py:435-450](), [sdk/python/cubesandbox/sandbox.py:32-63](), [sdk/python/cubesandbox/sandbox.py:89-108]()

## Implementation Details

### Data Plane Transport
The SDKs use a custom transport mechanism to handle the `<port>-<sandboxID>.<domain>` hostname format and proxy routing.

**Diagram: Data Plane Flow**
```mermaid
graph TD
    subgraph "SDK_Client" ["SDK Client"]
        SC["Sandbox.run_code()"]
        IOT["IPOverrideTransport (Python) / Transport (Go)"]
    end

    subgraph "Network"
        CP["CubeProxy (Node IP)"]
    end

    subgraph "MicroVM"
        EA["envd / Jupyter Agent"]
    end

    SC -->|HTTP Request| IOT
    IOT -->|TCP Connect to CUBE_PROXY_NODE_IP| CP
    CP -->|Route by Host Header| EA
```
Sources: [sdk/python/cubesandbox/_transport.py:13-41](), [sdk/go/transport.go:15-39](), [sdk/node/src/transport.ts:10-40]()

### Code Entity Mapping

The following diagram maps SDK abstractions to the internal components and API endpoints they target.

**Diagram: SDK to System Mapping**
```mermaid
graph LR
    subgraph "SDK_Abstractions" ["SDK Abstractions"]
        PY_SB["class Sandbox (Python)"]
        GO_CL["type Client (Go)"]
        NODE_SB["class Sandbox (Node.js)"]
        CMD_IF["Commands Interface"]
        FS_IF["Filesystem Interface"]
        PTY_IF["Pty Interface"]
    end

    subgraph "Internal_Components" ["Internal Components"]
        C_API["CubeAPI (Rust)"]
        ENVD_AGENT["envd Agent (Guest)"]
        JUPYTER_KERNEL["Jupyter Kernel (Guest)"]
        MASTER["CubeMaster (Go)"]
        CUBE_EGRESS["CubeEgress (OpenResty/Lua)"]
    end

    PY_SB -- "REST (Management)" --> C_API
    GO_CL -- "REST (Management)" --> C_API
    NODE_SB -- "REST (Management)" --> C_API

    CMD_IF -- "Connect Protocol (Port 49983)" --> ENVD_AGENT
    FS_IF -- "HTTP (Port 49983)" --> ENVD_AGENT
    PTY_IF -- "Connect Protocol (Port 49983)" --> ENVD_AGENT

    PY_SB -- "HTTP (Port 49999)" --> JUPYTER_KERNEL
    GO_CL -- "HTTP (Port 49999)" --> JUPYTER_KERNEL
    NODE_SB -- "HTTP (Port 49999)" --> JUPYTER_KERNEL

    C_API -- "gRPC" --> MASTER
    C_API -- "L7 Policy Update" --> CUBE_EGRESS
```

| Natural Language | Python Entity | Go Entity | Node.js Entity | CubeAPI Endpoint |
| :--- | :--- | :--- | :--- | :--- |
| Create Sandbox | `Sandbox.create` | `Client.Create` | `Sandbox.create` | `POST /sandboxes` [sdk/python/cubesandbox/sandbox.py:185]() |
| Connect Sandbox | `Sandbox.connect` | `Client.Connect` | `Sandbox.connect` | `POST /sandboxes/:id/connect` [sdk/python/cubesandbox/sandbox.py:347]() |
| Pause Sandbox | `sb.pause` | `sb.Pause` | `sb.pause` | `POST /sandboxes/:id/pause` [sdk/python/cubesandbox/sandbox.py:406]() |
| Kill Sandbox | `sb.kill` | `sb.Kill` | `sb.kill` | `DELETE /sandboxes/:id` [sdk/python/cubesandbox/sandbox.py:399]() |
| Run Code | `sb.run_code` | `sb.RunCode` | `sb.runCode` | `POST /sandboxes/:id/code/execute` [sdk/python/cubesandbox/sandbox.py:500]() |
| Execute Shell Command | `sb.commands.run` | `sb.Commands().Run` | `sb.commands.run` | `POST /process.Process/Start` (envd RPC) [sdk/python/cubesandbox/_commands.py:175]() |
| Read File | `sb.files.read` | `sb.Files().Read` | `sb.files.read` | `GET /files` (envd HTTP) [sdk/python/cubesandbox/_filesystem.py:16]() |
| Write File | `sb.files.write` | `sb.Files().Write` | `sb.files.write` | `POST /files` (envd HTTP) [sdk/python/cubesandbox/_filesystem.py:26]() |
| Create PTY | `sb.pty.create` | `sb.Pty().Create` | `sb.pty.create` | `POST /process.Process/Start` (envd RPC with PTY) [sdk/go/pty.go:20]() |
| Create Snapshot | `sb.create_snapshot` | `sb.CreateSnapshot` | `sb.createSnapshot` | `POST /sandboxes/:id/snapshots` [sdk/python/cubesandbox/sandbox.py:427]() |
| Rollback Snapshot | `sb.rollback` | `sb.Rollback` | `sb.rollback` | `POST /sandboxes/:id/rollback` [sdk/go/snapshot.go:40]() |
| Clone Sandbox | `Sandbox.clone` | `Client.Clone` | `Sandbox.clone` | `POST /sandboxes/:id/clone` [sdk/python/cubesandbox/sandbox.py:435]() |
| Update Network Policy | `sb.update_network` | `sb.UpdateNetwork` | `sb.updateNetwork` | `PUT /sandboxes/:id/network` [sdk/go/sandbox.go:145]() |
| Set Sandbox Timeout | `sb.set_timeout` | `sb.SetTimeout` | `sb.setTimeout` | `POST /sandboxes/:id/timeout` [sdk/go/sandbox.go:121]() |

Sources: [sdk/python/cubesandbox/sandbox.py:112](), [sdk/go/client.go:66](), [sdk/python/cubesandbox/_commands.py:35](), [sdk/python/cubesandbox/_filesystem.py:14](), [sdk/go/sandbox.go:54](), [sdk/go/envd.go:123](), [sdk/node/src/sandbox.ts:216](), [sdk/node/src/commands.ts:10](), [sdk/node/src/filesystem.ts:10](), [sdk/node/src/pty.ts:10](), [sdk/go/pty.go:20](), [sdk/python/cubesandbox/sandbox.py:500](), [sdk/go/snapshot.go:40](), [sdk/go/sandbox.go:145](), [sdk/go/sandbox.go:121]()

---

# Page: End-to-End Example Projects

# End-to-End Example Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/integrations/index.md](docs/guide/integrations/index.md)
- [docs/guide/integrations/openai-agents-sdk.md](docs/guide/integrations/openai-agents-sdk.md)
- [docs/zh/guide/integrations/index.md](docs/zh/guide/integrations/index.md)
- [docs/zh/guide/integrations/openai-agents-sdk.md](docs/zh/guide/integrations/openai-agents-sdk.md)
- [examples/browser-sandbox/.env.example](examples/browser-sandbox/.env.example)
- [examples/browser-sandbox/README.md](examples/browser-sandbox/README.md)
- [examples/browser-sandbox/README_zh.md](examples/browser-sandbox/README_zh.md)
- [examples/browser-sandbox/browser.py](examples/browser-sandbox/browser.py)
- [examples/browser-sandbox/requirements.txt](examples/browser-sandbox/requirements.txt)
- [examples/code-sandbox-quickstart/README.md](examples/code-sandbox-quickstart/README.md)
- [examples/code-sandbox-quickstart/README_zh.md](examples/code-sandbox-quickstart/README_zh.md)
- [examples/cube-bench/.gitignore](examples/cube-bench/.gitignore)
- [examples/cube-bench/Makefile](examples/cube-bench/Makefile)
- [examples/cube-bench/README.md](examples/cube-bench/README.md)
- [examples/cube-bench/go.mod](examples/cube-bench/go.mod)
- [examples/cube-bench/go.sum](examples/cube-bench/go.sum)
- [examples/cube-bench/main.go](examples/cube-bench/main.go)
- [examples/cube-bench/main_test.go](examples/cube-bench/main_test.go)
- [examples/cube-bench/report.go](examples/cube-bench/report.go)
- [examples/cube-bench/runner.go](examples/cube-bench/runner.go)
- [examples/cube-bench/runner_test.go](examples/cube-bench/runner_test.go)
- [examples/openclaw-integration/README.md](examples/openclaw-integration/README.md)
- [examples/openclaw-integration/README_zh.md](examples/openclaw-integration/README_zh.md)
- [examples/pi-agent-integration/.env.example](examples/pi-agent-integration/.env.example)
- [examples/pi-agent-integration/Dockerfile.warmup](examples/pi-agent-integration/Dockerfile.warmup)
- [examples/pi-agent-integration/README.md](examples/pi-agent-integration/README.md)
- [examples/pi-agent-integration/README_zh.md](examples/pi-agent-integration/README_zh.md)
- [examples/pi-agent-integration/env_utils.py](examples/pi-agent-integration/env_utils.py)
- [examples/pi-agent-integration/pi_warmup_adapter.mjs](examples/pi-agent-integration/pi_warmup_adapter.mjs)
- [examples/pi-agent-integration/requirements.txt](examples/pi-agent-integration/requirements.txt)
- [examples/pi-agent-integration/run_pi_agent.py](examples/pi-agent-integration/run_pi_agent.py)
- [examples/pi-agent-integration/run_pi_warmup.py](examples/pi-agent-integration/run_pi_warmup.py)
- [examples/volume/cos/README.md](examples/volume/cos/README.md)
- [examples/volume/cos/README.zh.md](examples/volume/cos/README.zh.md)
- [examples/volume/cos/binary/README.md](examples/volume/cos/binary/README.md)
- [examples/volume/cos/binary/README.zh.md](examples/volume/cos/binary/README.zh.md)
- [examples/volume/cos/install-deps.sh](examples/volume/cos/install-deps.sh)
- [examples/volume/cos/rpc/README.md](examples/volume/cos/rpc/README.md)
- [examples/volume/cos/rpc/README.zh.md](examples/volume/cos/rpc/README.zh.md)
- [examples/volume/s3/README.md](examples/volume/s3/README.md)
- [examples/volume/s3/README.zh.md](examples/volume/s3/README.zh.md)
- [examples/volume/s3/volume-s3.conf.example](examples/volume/s3/volume-s3.conf.example)

</details>



This page details the end-to-end example projects located in the `examples/` directory. These projects demonstrate how to leverage the CubeSandbox ecosystem—from basic code execution using the E2B SDK to complex scenarios like AI agents, persistent storage via COS, and high-performance benchmarking.

The examples serve as both functional tests and integration patterns for the CubeSandbox architecture, showcasing the interaction between the SDK, the `CubeAPI` gateway, and the underlying `Cubelet` managed MicroVMs.

### 1. code-sandbox-quickstart: SDK Fundamentals

This project demonstrates the core lifecycle of a sandbox using the E2B-compatible Python SDK. It serves as the primary entry point for developers [examples/code-sandbox-quickstart/README.md:5-7]().

#### Implementation and Data Flow
The quickstart follows a split-plane architecture [examples/code-sandbox-quickstart/README.md:10-14]():
1.  **Control Plane**: Manages lifecycle. `Sandbox.create()` boots a MicroVM in <50ms. Commands flow through `CubeAPI` -> `CubeMaster` -> `Cubelet`.
2.  **Data Plane**: Handles high-frequency execution. Traffic routes via `CubeProxy` to the `envd` agent inside the VM.

**Diagram: Quickstart Control vs Data Plane**
```mermaid
graph TD
    subgraph "Client_Space"
        UserScript["User Script (E2B SDK)"]
        UserScript -->| "Sandbox.create()" | ControlFlow["Control Plane"]
        UserScript -->| "run_code(), commands.run(), files.read/write" | DataFlow["Data Plane"]
    end

    subgraph "CubeSandbox_Infrastructure"
        ControlFlow -->| "REST API (Port 3000)" | CubeAPI["CubeAPI"]
        DataFlow -->| "WSS / HTTP" | CubeProxy["CubeProxy"]
        CubeAPI --> CubeMaster["CubeMaster"]
        CubeMaster --> Cubelet["Cubelet"]
    end

    subgraph "KVM_MicroVM_Guest"
        Cubelet -->| "Lifecycle Commands" | CubeAgent["cube-agent (PID 1)"]
        CubeProxy -->| "Data Traffic" | Envd["envd"]
        CubeAgent --> Envd
        Envd --> CodeInterpreter["Code Interpreter / envd"]
    end
```
Sources:
- `examples/code-sandbox-quickstart/README.md:10-39`

**Key Examples Included:**
- `exec_code.py`: Demonstrates `sandbox.run_code()` for Python execution [examples/code-sandbox-quickstart/README.md:122]().
- `pause.py`: Shows manual `sandbox.pause()` and `sandbox.connect()` for snapshot/restore [examples/code-sandbox-quickstart/README.md:127]().
- `auto-resume.py`: Configures `lifecycle={"on_timeout": "pause", "auto_resume": True}` for transparent idle management [examples/code-sandbox-quickstart/README.md:128]().
- `network_allowlist.py`: Implements egress filtering via `allow_out` CIDR lists [examples/code-sandbox-quickstart/README.md:131]().

Sources:
- `examples/code-sandbox-quickstart/README.md:10-39` (Architecture and plane definitions)
- `examples/code-sandbox-quickstart/README.md:120-134` (Script index)
- `examples/code-sandbox-quickstart/README.md:165-190` (Pause and Auto-resume implementation)

---

### 2. Browser Sandbox: Playwright & CDP

The `examples/browser-sandbox/` project demonstrates how to run a headless browser inside a MicroVM and control it from a local machine using the Chrome DevTools Protocol (CDP) [examples/browser-sandbox/browser.py:21-26]().

#### Implementation Details
1.  **Template Setup**: Requires a template with Chromium installed and port `9000` exposed for CDP traffic.
2.  **Connection**: The SDK retrieves the sandbox host for port `9000`, and Playwright connects via `playwright.chromium.connect_over_cdp(cdp_url)` [examples/browser-sandbox/browser.py:21-26]().
3.  **Security**: The example handles TLS certificates via `ignore_https_errors=True` to work with CubeSandbox's internal CA [examples/browser-sandbox/browser.py:27]().

Sources:
- `examples/browser-sandbox/browser.py:18-31` (Playwright integration logic)

---

### 3. Persistent Storage: COS Volume Plugin

The `examples/volume/cos/` directory provides a complete implementation of a persistent storage driver using Tencent Cloud COS [examples/volume/cos/README.md:1-5]().

#### Lifecycle Hooks
The plugin manages volumes independently of sandbox instances using a hook-based system [examples/volume/cos/binary/README.md:47-54]():

| Phase | Hook Type | Component | Action |
|:---|:---|:---|:---|
| **Create** | Controller | `CubeMaster` | `coscmd` creates `volumes/<id>/.keep` on COS [examples/volume/cos/binary/README.md:51](). |
| **Attach** | Node | `Cubelet` | `cosfs` FUSE-mounts COS subpath to `host_path` [examples/volume/cos/binary/README.md:52](). |
| **Detach** | Node | `Cubelet` | `fusermount` unmounts when the last sandbox exits [examples/volume/cos/binary/README.md:53](). |
| **Destroy**| Controller | `CubeMaster` | `coscmd` recursively deletes COS directory [examples/volume/cos/binary/README.md:54](). |

**Diagram: COS Volume Plugin Data Flow**
```mermaid
graph TD
    subgraph "User_Interaction"
        PythonSDK["Python SDK"]
    end

    subgraph "CubeSandbox_Control_Plane"
        CubeMaster["CubeMaster"]
        CubeMasterConfig["CubeMaster conf.yaml"]
    end

    subgraph "CubeSandbox_Compute_Node"
        Cubelet["Cubelet"]
        CubeletConfig["Cubelet config.toml"]
    end

    subgraph "COS_Volume_Plugin_Binary"
        CubeVolumeCosSh["cube-volume-cos.sh"]
        VolumeCosConf["volume-cos.conf"]
    end

    subgraph "Tencent_Cloud_COS"
        COSBucket["COS Bucket"]
    end

    PythonSDK -- "Volume.create('my-vol')" --> CubeMaster
    CubeMaster -- "Calls binary_path" --> CubeVolumeCosSh
    CubeVolumeCosSh -- "Reads credentials" --> VolumeCosConf
    CubeVolumeCosSh -- "Executes coscmd create" --> COSBucket
    COSBucket -- "Creates volumes/my-vol/.keep" --> COSBucket

    PythonSDK -- "Sandbox.create(volume_mounts={'/mnt/data': vol})" --> Cubelet
    Cubelet -- "Calls binary_path" --> CubeVolumeCosSh
    CubeVolumeCosSh -- "Reads credentials" --> VolumeCosConf
    CubeVolumeCosSh -- "Executes cosfs mount" --> COSBucket
    COSBucket -- "FUSE mounts volumes/my-vol" --> Cubelet

    Cubelet -- "Sandbox files.write('/mnt/data/hello.txt')" --> COSBucket
    Cubelet -- "Sandbox files.read('/mnt/data/hello.txt')" --> COSBucket

    PythonSDK -- "Volume.destroy('my-vol')" --> CubeMaster
    CubeMaster -- "Calls binary_path" --> CubeVolumeCosSh
    CubeVolumeCosSh -- "Executes coscmd rm -r" --> COSBucket
    COSBucket -- "Deletes volumes/my-vol/" --> COSBucket

    style PythonSDK fill:#f9f,stroke:#333,stroke-width:2px
    style CubeMaster fill:#ccf,stroke:#333,stroke-width:2px
    style Cubelet fill:#cfc,stroke:#333,stroke-width:2px
    style CubeVolumeCosSh fill:#ffc,stroke:#333,stroke-width:2px
    style COSBucket fill:#fcc,stroke:#333,stroke-width:2px
```
Sources:
- `examples/volume/cos/README.md:38-50` (Dependency distribution)
- `examples/volume/cos/binary/README.md:35-43` (COS bucket layout)
- `examples/volume/cos/binary/README.md:172-201` (Python SDK usage for volumes)
- `examples/volume/cos/README.md:164-172` (CubeMaster config)
- `examples/volume/cos/README.md:193-199` (Cubelet config)
- `examples/volume/cos/binary/cube-volume-cos.sh` (Binary plugin script)

---

### 4. Custom Base Images: cubesandbox-base-nginx

The `examples/cubesandbox-base-nginx` project demonstrates how to build custom templates by extending the official `cubesandbox-base` image [docs/guide/tutorials/bring-your-own-image.md:22-33]().

#### `envd` Injection and Entrypoint
For a custom image to work with the SDK, it must run the `envd` agent [docs/guide/tutorials/bring-your-own-image.md:9-18]().
- **Base Image**: `ghcr.io/tencentcloud/cubesandbox-base` provides `envd` at `/usr/bin/envd` [docs/guide/tutorials/bring-your-own-image.md:24-25]().
- **Entrypoint**: The `cube-entrypoint.sh` script starts `envd` in the background (port 49983) and then `exec`s the user's `CMD` [docs/guide/tutorials/bring-your-own-image.md:160-167]().
- **Manual Pattern**: If a custom entrypoint is used, it must manually start `/usr/bin/envd -port 49983 -isnotfc` [docs/guide/tutorials/bring-your-own-image.md:180-196]().

Sources:
- `docs/guide/tutorials/bring-your-own-image.md:35-50` (Dockerfile example)
- `docs/guide/tutorials/bring-your-own-image.md:170-176` (envd environment variables)
- `docs/zh/guide/tutorials/template-build-practice.md:27-40` (Local build practice)

---

### 5. AI Agent Integrations

CubeSandbox provides specialized examples for integrating with popular AI frameworks:

*   **OpenClaw**: Demonstrates using sandboxes as tool-use environments with network policies and host mounts [examples/openclaw-integration/README.md:8-13]().
*   **Pi-Agent**: Integration with the Pi coding agent, including a "warmup" adapter to pre-provision sandboxes for lower latency [examples/pi-agent-integration/README.md:1-10]().
*   **LangChain**: Documentation on using CubeSandbox as a tool provider within LangChain chains [docs/guide/integrations/langchain.md]() [docs/zh/guide/integrations/index.md:52]().
*   **Claude Code**: Integration patterns for Anthropic's Claude-based coding tools [docs/guide/integrations/claude-code.md]() [docs/zh/guide/integrations/index.md:51]().
*   **OpenAI Agents SDK**: Integration guide for the OpenAI Agents SDK [docs/guide/integrations/openai-agents-sdk.md]() [docs/zh/guide/integrations/openai-agents-sdk.md]().

**Diagram: AI Agent Integration Overview**
```mermaid
graph TD
    subgraph "AI_Agent_Frameworks"
        OpenClaw["OpenClaw"]
        PiAgent["Pi Agent"]
        LangChain["LangChain"]
ClaudeCode["Claude Code"]
OpenAIAgentsSDK["OpenAI Agents SDK"]
    end

    subgraph "CubeSandbox_Ecosystem"
        CubeSandboxAPI["CubeSandbox API"]
        SandboxInstance["Sandbox Instance (MicroVM)"]
        NetworkPolicy["Network Policy (CubeEgress)"]
        HostMount["Host Mount / Volume Plugin"]
        WarmupAdapter["Warmup Adapter"]
    end

    OpenClaw --> CubeSandboxAPI
    OpenClaw --> NetworkPolicy
    OpenClaw --> HostMount

    PiAgent --> CubeSandboxAPI
    PiAgent --> WarmupAdapter

    LangChain --> CubeSandboxAPI
    ClaudeCode --> CubeSandboxAPI
    OpenAIAgentsSDK --> CubeSandboxAPI

    CubeSandboxAPI --> SandboxInstance
    NetworkPolicy --> SandboxInstance
    HostMount --> SandboxInstance
    WarmupAdapter --> SandboxInstance

    style OpenClaw fill:#f9f,stroke:#333,stroke-width:2px
    style PiAgent fill:#f9f,stroke:#333,stroke-width:2px
    style LangChain fill:#f9f,stroke:#333,stroke-width:2px
    style ClaudeCode fill:#f9f,stroke:#333,stroke-width:2px
    style OpenAIAgentsSDK fill:#f9f,stroke:#333,stroke-width:2px
    style CubeSandboxAPI fill:#ccf,stroke:#333,stroke-width:2px
    style SandboxInstance fill:#cfc,stroke:#333,stroke-width:2px
    style NetworkPolicy fill:#ffc,stroke:#333,stroke-width:2px
    style HostMount fill:#ffc,stroke:#333,stroke-width:2px
    style WarmupAdapter fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- `examples/openclaw-integration/README.md:8-13`
- `examples/pi-agent-integration/README.md:1-10`
- `docs/guide/integrations/langchain.md`
- `docs/guide/integrations/claude-code.md`
- `docs/guide/integrations/openai-agents-sdk.md`

---

### 6. Performance & Load Testing: cube-bench

`cube-bench` is a Go-based load testing tool used to measure cluster performance [examples/cube-bench/README.md:1-10]().

#### Key Features
- **Concurrent Execution**: Uses goroutines to flood `CubeAPI` with sandbox creation requests [examples/cube-bench/runner.go:152-174]().
- **TUI Interface**: Built with `bubbletea` for real-time progress monitoring [examples/cube-bench/main.go:14-15]().
- **Reporting**: Generates detailed reports including P50, P95, and P99 latencies for sandbox startup [examples/cube-bench/report.go]().
- **Network Policy Testing**: Supports specifying network policies (`none` or `rules`) during sandbox creation to benchmark their impact [examples/cube-bench/main.go:113-115]().
- **Host Mount Testing**: Allows passing host mount configurations as a JSON array to test performance with mounted volumes [examples/cube-bench/main.go:113]().

Sources:
- `examples/cube-bench/main.go` (Entry point and TUI)
- `examples/cube-bench/runner.go` (Load generation logic)
- `examples/cube-bench/main.go:113-115` (Network policy and host mount flags)

---

### 7. State Management Benchmarks

The `examples/snapshot-rollback-clone/` directory contains stress tests for the `cubecow` storage engine:
- **`bench_snapshot_concurrency.py`**: Measures memory snapshot latency under high load.
- **`bench_rollback_concurrency.py`**: Evaluates the speed of reverting sandboxes to previous states.
- **`bench_clone_concurrency.py`**: Tests O(1) sandbox cloning via XFS reflink.

Sources:
- `examples/snapshot-rollback-clone/bench_snapshot_concurrency.py:1-10`()
- `examples/snapshot-rollback-clone/bench_rollback_concurrency.py:1-10`()

---

### Summary of Configuration Variables

Common environment variables used across examples:

| Variable | Description | Default / Example |
|:---|:---|:---|
| `E2B_API_URL` | CubeAPI gateway endpoint | `http://<node-ip>:3000` [examples/code-sandbox-quickstart/README.md:85]() |
| `E2B_API_KEY` | Authentication key | `e2b_000000` [examples/code-sandbox-quickstart/README.md:84]() |
| `CUBE_TEMPLATE_ID`| The ID of the MicroVM template | `tpl-01adfa...` [examples/code-sandbox-quickstart/README.md:86]() |
| `SSL_CERT_FILE` | Path to `mkcert` CA for SDK TLS | `~/.local/share/mkcert/rootCA.pem` [examples/code-sandbox-quickstart/README.md:89]() |

Sources:
- `examples/code-sandbox-quickstart/README.md:81-90` (SDK setup)
- `examples/code-sandbox-quickstart/README_zh.md:78-85` (SSL configuration)

---

# Page: Sandbox Templates

# Sandbox Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-envd-base-image.yml](.github/workflows/build-envd-base-image.yml)
- [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template.go)
- [CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go](CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go)
- [CubeMaster/docker/Dockerfile.cubemastercli](CubeMaster/docker/Dockerfile.cubemastercli)
- [CubeOps/Makefile](CubeOps/Makefile)
- [CubeOps/cmd/cubeopscli/app/app_test.go](CubeOps/cmd/cubeopscli/app/app_test.go)
- [CubeOps/cmd/cubeopscli/app/main.go](CubeOps/cmd/cubeopscli/app/main.go)
- [CubeOps/cmd/cubeopscli/commands/version/version.go](CubeOps/cmd/cubeopscli/commands/version/version.go)
- [CubeOps/cmd/cubeopscli/commands/version/version_test.go](CubeOps/cmd/cubeopscli/commands/version/version_test.go)
- [CubeOps/internal/version/version.go](CubeOps/internal/version/version.go)
- [docker/Dockerfile.cube-base](docker/Dockerfile.cube-base)
- [docker/README.md](docker/README.md)
- [docker/cube-entrypoint.sh](docker/cube-entrypoint.sh)
- [docs/architecture/overview.md](docs/architecture/overview.md)
- [docs/guide/cli-tools.md](docs/guide/cli-tools.md)
- [docs/guide/snapshot-rollback-clone.md](docs/guide/snapshot-rollback-clone.md)
- [docs/guide/templates.md](docs/guide/templates.md)
- [docs/guide/tutorials/bring-your-own-image.md](docs/guide/tutorials/bring-your-own-image.md)
- [docs/guide/tutorials/template-from-image.md](docs/guide/tutorials/template-from-image.md)
- [docs/zh/architecture/overview.md](docs/zh/architecture/overview.md)
- [docs/zh/guide/cli-tools.md](docs/zh/guide/cli-tools.md)
- [docs/zh/guide/snapshot-rollback-clone.md](docs/zh/guide/snapshot-rollback-clone.md)
- [docs/zh/guide/templates.md](docs/zh/guide/templates.md)
- [docs/zh/guide/tutorials/bring-your-own-image.md](docs/zh/guide/tutorials/bring-your-own-image.md)
- [docs/zh/guide/tutorials/template-build-practice.md](docs/zh/guide/tutorials/template-build-practice.md)
- [docs/zh/guide/tutorials/template-from-image.md](docs/zh/guide/tutorials/template-from-image.md)
- [examples/cubesandbox-base-nginx/Dockerfile](examples/cubesandbox-base-nginx/Dockerfile)
- [examples/cubesandbox-base-nginx/README.md](examples/cubesandbox-base-nginx/README.md)
- [examples/cubesandbox-base-nginx/requirements.txt](examples/cubesandbox-base-nginx/requirements.txt)
- [examples/cubesandbox-base-nginx/test_files.py](examples/cubesandbox-base-nginx/test_files.py)
- [examples/mini-rl-training/envd-inject/Dockerfile](examples/mini-rl-training/envd-inject/Dockerfile)

</details>



Sandbox Templates in CubeSandbox define the blueprint for MicroVM instances. They encapsulate the root filesystem (derived from OCI images), resource constraints, networking policies, and readiness probes. Templates allow for sub-100ms boot times by pre-distributing snapshot data across the cluster nodes.

## Template Lifecycle and Management

The template system is managed primarily by **CubeMaster**, which coordinates with **Cubelet** on individual nodes to pull images and prepare local execution environments.

### Implementation Overview
Templates are represented by the `templateSummary` and `templateResponse` structures in the orchestration layer [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:41-75](). The core logic for template operations resides in the `templatecenter` package. CubeMaster maintains a `TemplateDefinition` in the database to track the logical state and metadata of each template.

### Template Creation Flow (create-from-image)
Creating a template from an OCI image via `tpl create-from-image` is an asynchronous pipeline managed by `SubmitTemplateFromImage`.

1.  **Request Normalization**: The incoming request is validated. Default values like `InstanceType_cubebox` and `NetworkType_tap` are applied if not specified. Writable layer sizes are validated (e.g., "20Gi") [CubeMaster/pkg/templatecenter/template_image_test.go:39-40]().
2.  **Job Record Creation**: A `TemplateImageJob` is created with an initial phase of `JobPhasePulling`.
3.  **Rootfs Construction**: CubeMaster instructs the image builder to convert the OCI image into an `ext4` rootfs image. The `createExt4ImageStreaming` function uses loop-mounts to stream exports directly into an ext4 image to avoid intermediate directories.
4.  **Distribution & Snapshotting**: The artifact is distributed to target nodes. CubeMaster then triggers a boot and snapshot sequence on the node to create the CoW (Copy-on-Write) base layer.

### Template Command Interaction
The following diagram illustrates how the `cubemastercli` interacts with the system to manage templates.

**Diagram: Template Management CLI to Code Mapping**
```mermaid
graph TD
    subgraph "CLI Layer (Go)"
        A["cubemastercli tpl"] --> B["TemplateCreateFromImageCommand"]
        A --> C["TemplateListCommand"]
        A --> D["TemplatePreviewCommand"]
        A --> Redo["TemplateRedoCommand"]
        A --> Commit["TemplateCommitCommand"]
        A --> Merge["TemplateMergeCommand"]
        A --> Delete["TemplateDeleteCommand"]
    end

    subgraph "Logic & Types (CubeMaster)"
        B --> E["types.CreateTemplateFromImageReq"]
        E --> F["SubmitTemplateFromImage"]
        F --> G["normalizeTemplateImageRequest"]
        Redo --> H["SubmitRedoTemplateFromImage"]
        D --> I["sandboxPreviewResponse"]
        Commit --> J["SubmitTemplateCommit"]
        Merge --> K["SubmitTemplateMigrate"]
        Delete --> L["SubmitTemplateDelete"]
    end

    subgraph "Network & Storage (Cubelet)"
        F --> M["runTemplateImageJob"]
        M --> N["ImageService.PullImage"]
    end
```
Sources: [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:109-115](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:122-127](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:129-132](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go:24-38](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template_test.go:89-108]()

## Technical Specifications

### Resource Overrides and Sizing
Templates support granular resource overrides during creation. Writable layers can be sized explicitly to provide scratch space on top of the immutable rootfs. During normalization, the `WritableLayerSize` is validated and stored in the job record.

| Feature | Default | Configuration Flag |
| :--- | :--- | :--- |
| **Instance Type** | `cubebox` | `--instance-type` |
| **Network Type** | `tap` | `--network-type` |
| **Writable Layer** | 1Gi (if omitted) | `--writable-layer-size` |
| **Storage Backend** | `cubecow` | `--backend` (e.g., `s3`) |

Sources: [docs/guide/tutorials/template-from-image.md:32-40](), [docs/zh/guide/tutorials/template-from-image.md:32-40]()

### Networking & Port Exposure
Networking configuration is defined during template creation and persisted in the `TemplateDefinition`.
*   **Internet Access**: Controlled via `AllowInternetAccess` in the network config [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:130-154]().
*   **Egress Rules**: CIDR-based allow/deny lists (`AllowOut`, `DenyOut`) are validated. For example, domain-based `AllowOut` requires a `0.0.0.0/0` deny rule to be effective.
*   **Port Exposure**: Users can expose custom ports via `ExposedPorts`. These are deduplicated and sorted during request normalization.

Sources: [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:130-154]()

### Readiness Probes
Templates can specify a `probePort` and `probePath` [docs/guide/tutorials/template-from-image.md:32-38](). During the template creation or commit process, CubeMaster performs readiness checks to ensure the MicroVM is functional before marking the template as `READY`.

Sources: [docs/guide/tutorials/template-from-image.md:32-38](), [docs/zh/guide/tutorials/template-from-image.md:32-38]()

## Template Center and Redo Operations

The `templatecenter` manages the persistence and recovery of template builds. If a build fails on specific nodes, the `redo` command allows for targeted retries. Redo operations can resume from specific phases such as `JobPhasePulling`, `JobPhaseBuildingExt4`, or `JobPhaseDistributing`.

**Diagram: Template Redo and Distribution Flow**
```mermaid
sequenceDiagram
    participant CLI as cubemastercli
    participant CM as CubeMaster
    participant DB as CubeDB
    participant CL as Cubelet
    
    CLI->>CM: tpl redo --template-id <id> [--node <node>]
    CM->>DB: Query TemplateImageJob for <id>
    CM->>CM: Determine redo scope (e.g., failed replicas, specific nodes)
    CM->>DB: Update TemplateImageJob status (e.g., to JobPhaseRedoing)
    CM->>CL: gRPC RunTemplateImageJob (for each target node)
    CL->>CL: Pull image layers (if needed)
    CL->>CL: Build rootfs (if needed)
    CL->>CL: Boot temporary MicroVM
    CL->>CL: Wait for readiness probe
    CL->>CL: Take MicroVM snapshot
    CL-->>CM: Report replica status (READY/FAILED)
    CM->>DB: Update TemplateReplicaStatus
    CM-->>CLI: Job status update
```
Sources: [docs/guide/cli-tools.md:46-49](), [docs/zh/guide/cli-tools.md:46-49]()

## The Foundation: `cubesandbox-base` and Bring-Your-Own-Image

The `cubesandbox-base` image (e.g., `ghcr.io/tencentcloud/cubesandbox-base:latest`) serves as the foundation for templates [docs/guide/tutorials/template-from-image.md:16-23]().

**Key Characteristics:**
*   **Guest Agent Compatibility**: Designed to work with the `cube-agent` (PID 1) for lifecycle management.
*   **envd Integration**: Typically includes `envd` listening on port `49983`, which provides a `/health` endpoint for readiness probes [docs/guide/tutorials/template-from-image.md:20-23]().
*   **Shared Memory**: Supports `ivshmem` (Inter-VM Shared Memory) for high-performance host-guest communication.

### Bring Your Own Image (BYOI)
Users can bring their own OCI images and integrate `envd` in several ways:

1.  **Build on `cubesandbox-base`**: The simplest method is to use `ghcr.io/tencentcloud/cubesandbox-base` as the base image in your `Dockerfile`. This image already includes `envd` and a generic entrypoint (`cube-entrypoint.sh`) that runs `envd` in the background while executing your application's `CMD` [docs/guide/tutorials/bring-your-own-image.md:23-50]().
    *   `cube-entrypoint.sh` ensures `envd` starts in the background and handles the `CMD` or `ENTRYPOINT` of the user's image. It also automatically appends `-isnotfc` to `envd` arguments to skip Firecracker MMDS queries, which are not relevant for CubeSandbox [docs/zh/guide/tutorials/bring-your-own-image.md:193-199]().
2.  **Inject `envd` in Dockerfile**: For existing images, `envd` and `cube-entrypoint.sh` can be copied from `cubesandbox-base` using a `COPY --from=` stage in your `Dockerfile` [docs/guide/tutorials/bring-your-own-image.md:88-108]().
3.  **Inject `envd` during template creation**: If modifying the `Dockerfile` is not an option, `cubemastercli` can inject an `envd` binary into the template rootfs during `create-from-image` using the `--enable-inject-envd` flag. The CLI can use an embedded `envd` or one specified via `--envd-path` [docs/guide/tutorials/bring-your-own-image.md:134-152](). CubeMaster validates the uploaded binary and writes it to `/usr/local/bin/envd`. For `cubebox` instance types, CubeMaster automatically wraps the main container's startup command to run `envd` in the background and expose port `49983` [docs/zh/guide/tutorials/bring-your-own-image.md:163-165]().

Sources: [docs/guide/tutorials/template-from-image.md:16-23](), [docs/zh/guide/tutorials/template-from-image.md:16-23](), [docs/guide/tutorials/bring-your-own-image.md:23-50](), [docs/zh/guide/tutorials/bring-your-own-image.md:23-50](), [docs/guide/tutorials/bring-your-own-image.md:88-108](), [docs/zh/guide/tutorials/bring-your-own-image.md:88-108](), [docs/guide/tutorials/bring-your-own-image.md:134-152](), [docs/zh/guide/tutorials/bring-your-own-image.md:134-152](), [docs/zh/guide/tutorials/bring-your-own-image.md:163-165](), [docs/zh/guide/tutorials/bring-your-own-image.md:193-199]()

## Template Inspection and Preview

Developers can inspect the state and configuration of templates before instantiation.

*   **Replica Status**: `templateReplicaStatus` returns the status of a template across all nodes, including node ID, IP, instance type, snapshot path, and phase [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:30-39]().
*   **Sandbox Preview**: The `sandboxPreviewResponse` allows users to see the merged request, including `CubeletRequest` (the actual gRPC payload) that will be sent to the node [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:114-120](). This is useful for understanding how template parameters combine with sandbox creation parameters [docs/guide/tutorials/template-from-image.md:169-175]().
*   **Template Metadata**: The `templateResponse` struct provides comprehensive details including storage backend, job ID, and `CubeEgress` CA fingerprint metadata [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:41-60]().
*   **Aliases**: Templates can be assigned aliases for easier referencing.

Sources: [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:30-39](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:41-60](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:114-120](), [docs/guide/tutorials/template-from-image.md:149-173](), [docs/zh/guide/tutorials/template-from-image.md:149-173]()

## Template Storage Migration (`tpl merge`)

The `tpl merge` command (API path `/cube/template/migrate`) is used to migrate historical template artifacts from CubeMaster's local disk to a cluster-shared S3-backed storage. This is particularly relevant when a cluster transitions to `s3Backed=true` after templates have already been created.

**Diagram: Template Merge (Migration) Flow**
```mermaid
sequenceDiagram
    participant CLI as cubemastercli
    participant CM as CubeMaster
    participant DB as CubeDB
    participant S3 as S3-backed Storage
    
    CLI->>CM: tpl merge <template-id> [--detach]
    CM->>DB: Query TemplateImageJob for <template-id>
    CM->>CM: Check if artifact is already in S3 or needs migration
    alt If migration needed
        CM->>CM: Read local artifact data
        CM->>S3: Upload artifact to S3
        CM->>DB: Update TemplateImageJob with new S3 artifact path/metadata
    else If no migration needed or already in S3
        CM->>CM: No-op or verify S3 presence
    end
    CM-->>CLI: Migration job status (or success/failure)
```
Sources: [docs/guide/tutorials/template-from-image.md:178-183](), [docs/zh/guide/tutorials/template-from-image.md:175-181](), [docs/guide/cli-tools.md:58-60](), [docs/zh/guide/cli-tools.md:58-61](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:129-132]()

It's important to distinguish `tpl merge` (artifact storage migration) from `tpl redo` (node-side redistribution/rebuild). If both storage migration and node repopulation are needed, `tpl merge` should be executed first, followed by `tpl redo` [docs/guide/tutorials/template-from-image.md:183-183](), [docs/zh/guide/tutorials/template-from-image.md:199-204]().

## Deleting Templates

The `tpl delete` command removes template metadata and all artifact replicas from nodes. While existing sandboxes based on the template remain unaffected, new sandboxes cannot be created from a deleted template [docs/guide/tutorials/template-from-image.md:220](). Multiple template IDs can be provided for batch deletion [docs/guide/tutorials/template-from-image.md:216-218]().

Sources: [docs/guide/tutorials/template-from-image.md:213-220](), [docs/zh/guide/tutorials/template-from-image.md:213-231](), [CubeMaster/cmd/cubemastercli/commands/cubebox/template.go:122-127]()

---

# Page: Sandbox Lifecycle, Snapshots & Persistent Storage

# Sandbox Lifecycle, Snapshots & Persistent Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go](CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go](CubeMaster/pkg/service/httpservice/cube/snapshot_test.go)
- [CubeMaster/pkg/service/httpservice/cube/volume_test.go](CubeMaster/pkg/service/httpservice/cube/volume_test.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go](CubeMaster/pkg/service/sandbox/hostdir_mount.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount_test.go](CubeMaster/pkg/service/sandbox/hostdir_mount_test.go)
- [CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go](CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go)
- [CubeMaster/pkg/service/sandbox/sandbox_resume_pause.go](CubeMaster/pkg/service/sandbox/sandbox_resume_pause.go)
- [CubeMaster/pkg/service/sandbox/sandbox_timeout.go](CubeMaster/pkg/service/sandbox/sandbox_timeout.go)
- [CubeMaster/pkg/service/sandbox/sandbox_timeout_test.go](CubeMaster/pkg/service/sandbox/sandbox_timeout_test.go)
- [CubeMaster/pkg/service/sandbox/sandbox_update.go](CubeMaster/pkg/service/sandbox/sandbox_update.go)
- [CubeMaster/pkg/service/sandbox/sandbox_update_timeout_test.go](CubeMaster/pkg/service/sandbox/sandbox_update_timeout_test.go)
- [CubeMaster/pkg/service/sandbox/types/types.go](CubeMaster/pkg/service/sandbox/types/types.go)
- [CubeMaster/pkg/service/sandbox/util.go](CubeMaster/pkg/service/sandbox/util.go)
- [CubeMaster/pkg/service/sandbox/util_test.go](CubeMaster/pkg/service/sandbox/util_test.go)
- [CubeMaster/pkg/templatecenter/job_dto.go](CubeMaster/pkg/templatecenter/job_dto.go)
- [CubeMaster/pkg/templatecenter/job_dto_test.go](CubeMaster/pkg/templatecenter/job_dto_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops.go](CubeMaster/pkg/templatecenter/snapshot_ops.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops_test.go](CubeMaster/pkg/templatecenter/snapshot_ops_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler.go](CubeMaster/pkg/templatecenter/snapshot_reconciler.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go](CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go)
- [Cubelet/services/cubebox/cleanup_template_keep_test.go](Cubelet/services/cubebox/cleanup_template_keep_test.go)
- [Cubelet/services/cubebox/cube_container_create.go](Cubelet/services/cubebox/cube_container_create.go)
- [Cubelet/services/cubebox/pause_cow.go](Cubelet/services/cubebox/pause_cow.go)
- [Cubelet/services/cubebox/pause_cow_test.go](Cubelet/services/cubebox/pause_cow_test.go)
- [Cubelet/services/cubebox/service_test.go](Cubelet/services/cubebox/service_test.go)
- [Cubelet/services/cubebox/snapshot_base_memory.go](Cubelet/services/cubebox/snapshot_base_memory.go)
- [Cubelet/services/cubebox/snapshot_base_memory_fallback_test.go](Cubelet/services/cubebox/snapshot_base_memory_fallback_test.go)
- [Cubelet/services/cubebox/template_ops.go](Cubelet/services/cubebox/template_ops.go)
- [Cubelet/storage/local.go](Cubelet/storage/local.go)
- [cube-lifecycle-manager/Dockerfile](cube-lifecycle-manager/Dockerfile)
- [cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go](cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go)
- [cube-lifecycle-manager/internal/config/config.go](cube-lifecycle-manager/internal/config/config.go)
- [cube-lifecycle-manager/internal/cubemasterclient/client.go](cube-lifecycle-manager/internal/cubemasterclient/client.go)
- [cube-lifecycle-manager/internal/httpapi/server.go](cube-lifecycle-manager/internal/httpapi/server.go)
- [cube-lifecycle-manager/internal/lifecycle/parity_test.go](cube-lifecycle-manager/internal/lifecycle/parity_test.go)
- [cube-lifecycle-manager/internal/lifecycle/schema.go](cube-lifecycle-manager/internal/lifecycle/schema.go)
- [cube-lifecycle-manager/internal/proxypush/client.go](cube-lifecycle-manager/internal/proxypush/client.go)
- [cube-lifecycle-manager/internal/redisstream/stream.go](cube-lifecycle-manager/internal/redisstream/stream.go)
- [cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go](cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go)
- [cube-lifecycle-manager/internal/registry/registry.go](cube-lifecycle-manager/internal/registry/registry.go)
- [cube-lifecycle-manager/internal/resumer/resumer.go](cube-lifecycle-manager/internal/resumer/resumer.go)
- [cube-lifecycle-manager/internal/resumer/resumer_test.go](cube-lifecycle-manager/internal/resumer/resumer_test.go)
- [cube-lifecycle-manager/internal/sweeper/iface.go](cube-lifecycle-manager/internal/sweeper/iface.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper.go](cube-lifecycle-manager/internal/sweeper/sweeper.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper_test.go](cube-lifecycle-manager/internal/sweeper/sweeper_test.go)
- [docs/guide/lifecycle.md](docs/guide/lifecycle.md)
- [docs/zh/guide/lifecycle.md](docs/zh/guide/lifecycle.md)
- [tests/e2e/sdk_compat/adapters/base.py](tests/e2e/sdk_compat/adapters/base.py)
- [tests/e2e/sdk_compat/adapters/cubesandbox_adapter.py](tests/e2e/sdk_compat/adapters/cubesandbox_adapter.py)
- [tests/e2e/sdk_compat/adapters/e2b_adapter.py](tests/e2e/sdk_compat/adapters/e2b_adapter.py)
- [tests/e2e/sdk_compat/adapters/tracing_adapter.py](tests/e2e/sdk_compat/adapters/tracing_adapter.py)

</details>



This page details the mechanisms CubeSandbox uses to manage the execution state of sandboxes, provide hardware-level persistence through snapshots, and integrate external storage via the Volume Plugin system.

## Sandbox Lifecycle & State Machine

CubeSandbox implements a robust state machine that allows sandboxes to transition between active execution and resource-efficient suspension. This is primarily managed by `Cubelet` and coordinated at the cluster level by `CubeMaster` and `cube-lifecycle-manager` (CLM).

### State Model

A sandbox is always in exactly one of these states [docs/guide/lifecycle.md:9-17]():

| State | Meaning | Trigger |
| :--- | :--- | :--- |
| `running` | Active. Real CPU/memory in use. Accepts requests and executes code. | `create()` or `connect()` |
| `pausing` | Platform is taking the VM snapshot (transient). | `timeout` or `pause()` |
| `paused` | Snapshot persisted to disk. **Zero** CPU/memory cost. Full state preserved. | `task.Pause()` success |
| `resuming` | Platform is restoring the snapshot (transient). | `connect()` or traffic |
| `terminated` | Killed (`kill()`) or reaped after `on_timeout="kill"`. Cannot be brought back. | `kill()` |

### Lifecycle Control Parameters
Two primary settings drive transitions [docs/guide/lifecycle.md:19-22]():
- **`timeout`**: Seconds of **idle** time before a timeout fires. A value of `-1` (`NEVER_TIMEOUT`) disables idle reclamation [docs/guide/lifecycle.md:21-31](). The `types.NeverTimeout` constant is defined in [CubeMaster/pkg/service/sandbox/types/types.go:17]().
- **`on_timeout`**: The action taken at timeout—either `"kill"` (default) or `"pause"` (suspends the VM to disk) [docs/guide/lifecycle.md:22-31]().

### Sandbox Lifecycle State Diagram
The following diagram illustrates the state transitions of a sandbox:

```mermaid
stateDiagram-v2
    direction LR
    state "running" as Running
    state "pausing" as Pausing
    state "paused" as Paused
    state "resuming" as Resuming
    state "terminated" as Terminated

    [*] --> Running: create()
    Running --> Pausing: timeout & on_timeout="pause"
    Running --> Pausing: sandbox.pause()
    Pausing --> Paused: snapshot complete
    Paused --> Resuming: connect() or auto_resume-triggered request
    Resuming --> Running: restore complete
    Running --> Terminated: timeout & on_timeout="kill"
    Running --> Terminated: sandbox.kill()
    Paused --> Terminated: timeout & on_timeout="kill"
    Paused --> Terminated: sandbox.kill()
    Terminated --> [*]
```
Sources: [docs/guide/lifecycle.md:36-52]()

### Auto-Pause and Auto-Resume (CLM)
To optimize costs, CubeSandbox includes `cube-lifecycle-manager` (CLM).
1. **Request-Driven Resume**: When `CubeProxy` receives traffic for a `paused` sandbox, it triggers CLM. If `auto_resume` is enabled, the platform transparently wakes the sandbox [docs/guide/lifecycle.md:173-176](). The `AutoResume` field in `types.CreateCubeSandboxReq` controls this behavior [CubeMaster/pkg/service/sandbox/types/types.go:81-84]().
2. **Coalescing**: CLM uses a `Resumer` to ensure that concurrent requests for the same paused sandbox share a single `Resume` RPC call to `CubeMaster` [cube-lifecycle-manager/internal/resumer/resumer.go:36-45](). The `Resumer.Resume` method handles this by checking for in-flight calls [cube-lifecycle-manager/internal/resumer/resumer.go:86-98]().

For more detailed information on the `cube-lifecycle-manager` service, including its Redis-stream event bus, resumer and sweeper loops, and leader election, see [cube-lifecycle-manager — Auto-Pause & Auto-Resume](#5.4.1).

Sources: [docs/guide/lifecycle.md:7-49](), [cube-lifecycle-manager/internal/resumer/resumer.go:70-98](), [cube-lifecycle-manager/internal/resumer/resumer.go:100-181](), [CubeMaster/pkg/service/sandbox/types/types.go:81-84]()

---

## Snapshots, Rollback & Cloning

CubeSandbox provides sub-100ms snapshot and rollback capabilities using the `CubeCoW` engine [README.md:119-122](). The `cubecow.Engine` is managed by the `local` storage plugin in `Cubelet` [Cubelet/storage/local.go:70]().

### Snapshot Operations
The `Cubelet` service exposes gRPC methods for snapshot management:
- `CommitSandbox`: Creates a new template (snapshot) from a running sandbox [Cubelet/services/cubebox/template_ops.go:31-37](). This involves committing the rootfs and memory artifacts [Cubelet/services/cubebox/template_ops.go:134-171]().
- `CreateSandbox` (from snapshot): Restores a sandbox from a previously committed snapshot. This is handled by the `Create` method in the `local` storage plugin [Cubelet/services/cubebox/cube_container_create.go:120-123]().

### Cross-Node Snapshots (S3 Backend)
While the default `xfs` backend keeps snapshots on the local node, the `s3` backend (managed by `CubeS3lvol`) enables cross-node mobility [docs/guide/cross-node-snapshot.md:3-10](). The `local` storage plugin in `Cubelet` can be configured to use `cubecow` with an S3 backend [Cubelet/storage/local.go:150-151]().

- **S3 Storage**: Pause packages (rootfs, memory, and metadata) are uploaded to cluster-shared S3 [docs/guide/cross-node-snapshot.md:13-15]().
- **Scheduling**: The scheduler (`restoreplace`) prefers the origin node but can move the sandbox to a compatible peer if the origin is unavailable [docs/guide/cross-node-snapshot.md:46-68](). The `decideRestorePlacementFn` in `CubeMaster` is responsible for this [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go:34]().
- **Compatibility Gates**: Cross-node restore requires an exact match on `cpuid_hash` and `host_kernel_release` to ensure memory state integrity [docs/guide/cross-node-snapshot.md:86-103]().

### CubeS3lvol Architecture
`CubeS3lvol` provides block storage on S3 using an NVMe/TCP target [CubeS3lvol/README.md:1-4]().

| Component | Role |
| :--- | :--- |
| `wal_bdev.img` | Local sparse file (default 512 GiB) for Journal, WAL, and Chunk Cache [CubeS3lvol/README.md:89-105](). |
| `rcow_*` RPCs | Custom JSON-RPC methods (e.g., `rcow_create_snapshot`, `rcow_create_clone`) [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-30](). |
| `s3.cfg` | Configuration for S3 endpoint and credentials [CubeS3lvol/README.md:124-135](). |

Sources: [docs/guide/cross-node-snapshot.md:1-112](), [CubeS3lvol/README.md:1-165](), [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:4-34](), [Cubelet/storage/local.go:70](), [Cubelet/storage/local.go:150-151](), [Cubelet/services/cubebox/template_ops.go:31-37](), [Cubelet/services/cubebox/template_ops.go:134-171](), [Cubelet/services/cubebox/cube_container_create.go:120-123](), [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go:34]()

---

## Persistent Storage & Volumes

CubeSandbox provides two primary ways to persist data outside the sandbox lifecycle: **Host Mounts** and the **Volume Plugin System**.

### 1. Host Mounts (Node-Local)
Host mounts allow mapping a directory on the `Cubelet` host into the sandbox. This is configured via the `AnnotationHostDirMount` annotation in the sandbox creation request [CubeMaster/pkg/service/sandbox/hostdir_mount.go:26-27](). The `injectHostDirMounts` function in `CubeMaster` processes this annotation to create corresponding volumes and volume mounts [CubeMaster/pkg/service/sandbox/hostdir_mount.go:77-127]().

A sandbox with a host-mount is pinned to its origin node and cannot participate in cross-node restore [docs/guide/cross-node-snapshot.md:70](). The `createRequestHasHostMount` function checks for the presence of host mounts to enforce this constraint [CubeMaster/pkg/service/sandbox/hostdir_mount.go:39-68]().

### 2. Volume Plugin System (E2B-Compatible)
The Volume Plugin system allows CubeSandbox to interface with external storage like Tencent Cloud COS or NFS [README.md:78-82]().

#### COS Volume Plugin Implementation
The COS plugin uses `cosfs` (FUSE) to mount buckets into the host, which are then bind-mounted into the MicroVM.

```mermaid
sequenceDiagram
    participant SDK as "Python/JS SDK"
    participant CM as "CubeMaster (Controller)"
    participant CL as "Cubelet (Node Agent)"
    participant COS as "Tencent Cloud COS"

    SDK->>CM: "Volume.create(name='my-vol', driver='cos')"
    CM->>CM: "Invoke Plugin Hook: create"
    CM->>COS: "Create directory 'volumes/my-vol/'"
    CM-->>SDK: "volume_id"

    SDK->>CM: "Sandbox.create(mounts={'/data': 'my-vol'})"
    CM->>CL: "CreateSandbox (with volume metadata)"
    CL->>CL: "Invoke Plugin Hook: attach"
    CL->>COS: "cosfs mount BUCKET:/volumes/my-vol to host"
    CL->>CL: "Bind mount host path to Sandbox Rootfs"
    CL-->>SDK: "Sandbox Ready"
```
Sources: [examples/volume/cos/binary/README.md:49-54](), [examples/volume/cos/binary/cube-volume-cos.sh:31-41](), [docs/zh/index.md:26-27]()

For a comprehensive overview of the Volume plugin system, including its API, hooks, and example plugins, see [Volume Framework & Plugins](#5.4.2).

Sources: [CubeMaster/pkg/service/sandbox/hostdir_mount.go:26-27](), [CubeMaster/pkg/service/sandbox/hostdir_mount.go:39-68](), [CubeMaster/pkg/service/sandbox/hostdir_mount.go:77-127]()

---

## Observability & Security

### Sandbox Logs
Users can retrieve logs for sandboxes using `cubecli logs`. Sandbox logs are managed within the `containerd` state directory [Cubelet/cmd/cubecli/commands/cubebox/logs.go:27-28](). The `cubecli` tool uses `nsenter` to access the correct mount namespace before reading files [Cubelet/cmd/cubecli/commands/cubebox/logs.go:51-54]().

### Restricting Public Access
To prevent unauthorized access, CubeSandbox supports `traffic_access_token` validation. This ensures that only clients possessing the correct token can communicate with the sandbox via `CubeProxy` [README.md:92-93](). The `AllowPublicTraffic` field in `types.CubeNetworkConfig` controls this behavior [CubeMaster/pkg/service/sandbox/types/types.go:142-146](). If set to `false`, `CreateCubeSandboxRes` will return a `TrafficAccessToken` [CubeMaster/pkg/service/sandbox/types/types.go:120-121]().

Sources: [Cubelet/cmd/cubecli/commands/cubebox/logs.go:25-54](), [docs/zh/guide/lifecycle.md:143-153](), [CubeMaster/pkg/service/sandbox/types/types.go:120-121](), [CubeMaster/pkg/service/sandbox/types/types.go:142-146]()

---

# Page: cube-lifecycle-manager — Auto-Pause & Auto-Resume

# cube-lifecycle-manager — Auto-Pause & Auto-Resume

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/pkg/lifecycle/init.go](CubeMaster/pkg/lifecycle/init.go)
- [CubeMaster/pkg/lifecycle/schema.go](CubeMaster/pkg/lifecycle/schema.go)
- [CubeMaster/pkg/lifecycle/store.go](CubeMaster/pkg/lifecycle/store.go)
- [CubeMaster/pkg/lifecycle/store_test.go](CubeMaster/pkg/lifecycle/store_test.go)
- [CubeMaster/pkg/service/sandbox/runtime_ref_hook.go](CubeMaster/pkg/service/sandbox/runtime_ref_hook.go)
- [CubeMaster/pkg/service/sandbox/runtime_ref_hook_test.go](CubeMaster/pkg/service/sandbox/runtime_ref_hook_test.go)
- [cube-lifecycle-manager/Dockerfile](cube-lifecycle-manager/Dockerfile)
- [cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go](cube-lifecycle-manager/cmd/cube-lifecycle-manager/main.go)
- [cube-lifecycle-manager/internal/config/config.go](cube-lifecycle-manager/internal/config/config.go)
- [cube-lifecycle-manager/internal/cubemasterclient/client.go](cube-lifecycle-manager/internal/cubemasterclient/client.go)
- [cube-lifecycle-manager/internal/httpapi/server.go](cube-lifecycle-manager/internal/httpapi/server.go)
- [cube-lifecycle-manager/internal/lifecycle/parity_test.go](cube-lifecycle-manager/internal/lifecycle/parity_test.go)
- [cube-lifecycle-manager/internal/lifecycle/schema.go](cube-lifecycle-manager/internal/lifecycle/schema.go)
- [cube-lifecycle-manager/internal/proxypush/client.go](cube-lifecycle-manager/internal/proxypush/client.go)
- [cube-lifecycle-manager/internal/redisstream/stream.go](cube-lifecycle-manager/internal/redisstream/stream.go)
- [cube-lifecycle-manager/internal/redisstream/stream_test.go](cube-lifecycle-manager/internal/redisstream/stream_test.go)
- [cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go](cube-lifecycle-manager/internal/redisstream/transactions_redis_test.go)
- [cube-lifecycle-manager/internal/registry/registry.go](cube-lifecycle-manager/internal/registry/registry.go)
- [cube-lifecycle-manager/internal/resumer/resumer.go](cube-lifecycle-manager/internal/resumer/resumer.go)
- [cube-lifecycle-manager/internal/resumer/resumer_test.go](cube-lifecycle-manager/internal/resumer/resumer_test.go)
- [cube-lifecycle-manager/internal/statesync/handler.go](cube-lifecycle-manager/internal/statesync/handler.go)
- [cube-lifecycle-manager/internal/statesync/handler_test.go](cube-lifecycle-manager/internal/statesync/handler_test.go)
- [cube-lifecycle-manager/internal/statesync/iface.go](cube-lifecycle-manager/internal/statesync/iface.go)
- [cube-lifecycle-manager/internal/sweeper/iface.go](cube-lifecycle-manager/internal/sweeper/iface.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper.go](cube-lifecycle-manager/internal/sweeper/sweeper.go)
- [cube-lifecycle-manager/internal/sweeper/sweeper_test.go](cube-lifecycle-manager/internal/sweeper/sweeper_test.go)
- [docs/guide/lifecycle.md](docs/guide/lifecycle.md)
- [docs/zh/guide/lifecycle.md](docs/zh/guide/lifecycle.md)

</details>



The **cube-lifecycle-manager** service orchestrates the automatic lifecycle management of sandboxes within the CubeSandbox platform, primarily handling **auto-pause** and **auto-resume** features. It acts as the control plane component lying between key subsystems: CubeMaster (the scheduler and orchestrator), CubeProxy (the reverse proxy for sandbox traffic), and Redis (which serves as a distributed event bus and state store).  

This page provides a detailed technical overview of the cube-lifecycle-manager (CLM) service implementation, focusing on its role in managing sandbox lifecycle events—especially auto-pause and auto-resume flows through Redis-stream events, periodic sweeper and resumer loops, leader election, service discovery/registry, proxy state push synchronization, and lifecycle configuration. It also covers the shared lifecycle schema with CubeMaster that ensures state consistency across distributed components.

---

## Purpose and Scope

- **Auto-Pause**: Detect idle sandboxes exceeding their configured timeout and trigger a pause lifecycle action to minimize resource usage by snapshotting the sandbox VM state while saving CPU/memory.
- **Auto-Resume**: On an incoming request to a paused sandbox, transparently drive a resume lifecycle action to restore and wake the sandbox VM before forwarding the request.
- **Redis-stream Event Bus**: Maintain a low-latency stream of lifecycle events via Redis for distributed coordination and state synchronization.
- **Resumer and Sweeper Loops**: Concurrent background workers perform pause and resume operations reliably and serially across sandbox replicas.
- **Leader Election and Discovery/Registry**: Elect a cluster leader to perform destructive or singleton maintenance work; track and maintain accurate sandbox metadata in an in-memory registry.
- **Proxy Push and State Sync**: Push lifecycle state changes to CubeProxy instances, ensuring routing aligns with current sandbox states to prevent stale connections.
- **Shared Lifecycle Schema**: Use a byte-compatible lifecycle metadata and state schema with CubeMaster to maintain protocol conformity without heavy dependencies.

---

## 1. Lifecycle Schema and Redis Event Bus

### Shared Lifecycle Schema

The lifecycle schema is implemented in Go structs under `internal/lifecycle/schema.go`. This schema mirrors CubeMaster's lifecycle metadata byte-for-byte to maintain compatibility without importing CubeMaster’s heavy dependencies like MySQL or gRPC [cube-lifecycle-manager/internal/lifecycle/schema.go:20-121]().  

Key constants and types:

| Constant/Type          | Description                                                                                         |
|-----------------------|----------------------------------------------------------------------------------------------------|
| `MetaKey`             | Redis Hash key storing a snapshot of all sandbox lifecycle metadata (`cube:v1:shared:sandbox:lifecycle:meta`) |
| `EventStreamKey`      | Redis stream key for lifecycle create/update/delete events (`cube:v1:shared:sandbox:lifecycle:events`) |
| `StateKey(sandboxID)` | Per-sandbox Redis key for lifecycle state coordination with typical values: `running`, `paused`, etc.  |
| `SandboxLifecycleMeta`| Metadata for each sandbox: ID, template, host info, auto-pause/resume flags, timeout, creation time |
| `StatePaused` / `StateRunning` | Terminal lifecycle states                                 |
| `StateNotify`          | Best-effort Pub/Sub hint type for notifying state changes                                            |

This schema defines the foundation for event-driven state transitions and metadata synchronization between CubeMaster and CLM.

---

### Redis-Stream Event Consumption

The `redisstream` package (`internal/redisstream/stream.go`) encapsulates all interaction with Redis for lifecycle purposes. It handles:

- Retrieving/bootstrapping the entire sandbox metadata hash.
- Reading from the append-only lifecycle events stream.
- Setting and obtaining atomic states per sandbox using Redis SETNX with TTL locking semantics.
- Publishing best-effort Pub/Sub notifications (state change hints) to reduce latency across CLM replicas.

The stream consumer thread uses stream cursors to ensure exactly-once processing of sandbox lifecycle events, recovering gracefully on trimming or disconnections [internal/redisstream/stream.go:20-191]().

---

## 2. The Registry: In-Memory Metadata Mirror

CLM maintains an in-memory registry (`internal/registry/registry.go`) mapping sandbox IDs to `SandboxLifecycleMeta` entries plus runtime activity metadata such as last active timestamps.

- The registry is updated by bootstrapping from Redis meta hash and by consuming live event stream updates.
- It is the single source of truth for the local CLM instance's view of sandbox lifecycle meta.
- Acts as the input source for both the sweeper and resumer logic [cmd/cube-lifecycle-manager/main.go:70-176]().

---

## 3. Auto-Pause with the Sweeper Loop

The **Sweeper** (`internal/sweeper/sweeper.go`) implements the **auto-pause** logic by scanning the registry at configured intervals:

- It calculates sandbox idle time as the duration since the last active event or creation time (whichever is more recent).
- Compares idle time against sandbox configured `timeout` (or uses CLM’s default).
- Skips sandboxes already in terminal states or recently paused to avoid thrashing.
- For sandboxes exceeding idle timeout and with `auto_pause=true`, acquires a Redis lock on the sandbox lifecycle state and invokes CubeMaster's Pause RPC to snapshot the sandbox VM.
- After successful pause, updates Redis state to `paused` and pushes a corresponding state update to CubeProxy fleet so they don't route requests to paused sandboxes.
- Sandboxes with `on_timeout=kill` bypass auto-pause and are destroyed immediately.

The sweeper is leader-gated by distributed leader election to ensure a single replica performs destructive maintenance work, while other CLMs remain standby for state sync [internal/sweeper/sweeper.go:5-192]().

---

### Sweeper Decision Flow Mermaid Diagram

```mermaid
flowchart TD
    A["Registry Snapshots Sandboxes"]
    B["Calculate idle = now - max(LastActiveMs, CreatedAt)"]
    C{"Idle >= Timeout?"}
    D{"AutoPause enabled?"}
    E["Acquire Redis Lock for Pause"]
    F["Call CubeMaster.Pause(sandboxID)"]
    G["Set Redis State to 'paused'"]
    H["Push paused state to CubeProxy fleet"]
    I["Skip / Do Nothing"]
    J["Kill Sandbox (for on_timeout='kill')"]

    A --> B --> C
    C -->|No| I
    C -->|Yes| D
    D -->|Yes| E --> F --> G --> H
    D -->|No| J
```

Sources: `internal/sweeper/sweeper.go:5-192`, `internal/registry/registry.go`(implied), `internal/lifecycle/schema.go:20-122`

---

## 4. Auto-Resume with the Resumer Loop

The **Resumer** (`internal/resumer/resumer.go`) provides the **auto-resume** logic, triggered by incoming requests routed through CubeProxy to paused sandboxes:

- CubeProxy detects a paused sandbox, and makes a POST call to CLM’s internal HTTP `/internal/resume` endpoint with the sandbox ID.
- The Resumer serializes concurrent resume requests for the same sandbox using an in-flight call map, coalescing them so only one RPC is made to CubeMaster to resume a given sandbox.
- It atomically acquires a Redis lock with state `resuming` to ensure only a single CLM replica drives the operation.
- Verifies the sandbox has `auto_resume=true` before proceeding to call CubeMaster Resume RPC to restore the sandbox VM state.
- After successful resume, updates Redis state to `running`.
- Pushes a "running" state update to CubeProxy so the proxy switches routing from paused to active immediately.
- Updates registry LastActive timestamp to avoid immediate re-pause.
- Supports distributed wakeup via a Redis Pub/Sub event bus or falls back to polling Redis keys for state changes.

Retries and idempotency are supported to handle concurrent or redundant resume calls safely [internal/resumer/resumer.go:5-179]().

---

### Resumer Operation Mermaid Diagram

```mermaid
flowchart TD
    A["CubeProxy requests resume for sandboxID"]
    B["Resumer checks if resume call in-flight"]
    C{"Is resume already in-flight?"}
    D["Wait for in-flight call completion"]
    E["Acquire 'resuming' lock with Redis CAS"]
    F{"AutoResume enabled?"}
    G["Call CubeMaster.Resume(sandboxID)"]
    H["Update Redis state to 'running'"]
    I["Push running state to CubeProxy"]
    J["Clear 'resuming' lock"]
    K["Return error / exit if disabled"]

    A --> B --> C
    C -->|Yes| D --> K
    C -->|No| E --> F
    F -->|Yes| G --> H --> I --> J
    F -->|No| K
```

Sources: `internal/resumer/resumer.go:5-179`, `cmd/cube-lifecycle-manager/main.go:177-185`

---

## 5. The cube-lifecycle-manager Main Setup and Integration

The **main service** of the cube-lifecycle-manager (`cmd/cube-lifecycle-manager/main.go`) initializes and orchestrates all components:

- Loads runtime configuration from environment variables with sensible defaults (`internal/config/config.go`).
- Connects to Redis, creating a redisstream.Client for lifecycle event interaction.
- Initializes CubeMaster and CubeProxy clients for pause/resume RPCs and proxy push updates.
- Builds an in-memory registry, bootstrapping it by reading metadata hash and consuming from lifecycle event stream.
- Initializes the leader election client to gate singleton destructive actions like pause, kill, and proxy pruning.
- Creates an eventbus for low-latency Pub/Sub state notifications in Redis; falls back to polling if disabled.
- Creates and starts the periodic Sweeper and the Resumer service.
- Starts HTTP API listeners for internal `/internal/resume` endpoint and admin endpoints.
- Handles graceful shutdown on signals.

Importantly, discovery mechanisms for CubeProxy fleet endpoints support:

- **Static list mode** for single-host dev/testing.
- **Redis-backed service discovery** for dynamic clusters.
  
Replay of full registry metadata and paused/running states is pushed to newly joined CubeProxy instances to keep their routing tables consistent and up-to-date [cmd/cube-lifecycle-manager/main.go:30-190]().

---

## 6. Lifecycle State Synchronization with CubeProxy

CubeProxy holds a cache of sandbox states and routing info. The cube-lifecycle-manager pushes lifecycle state updates (`running`, `paused`, etc.) to the CubeProxy fleet synchronously or asynchronously using a **ProxyPush** client abstraction:

- After a pause or resume operation succeeds, a state update is pushed.
- When a sandbox is deleted or terminated, the state and metadata are removed from CubeProxy caches.
- This prevents routing requests to stale or paused sandboxes, avoiding proxy-level 504 errors.
- To ensure correctness, CubeMaster and CubeProxy must share a configured admin token for authorized API calls.

The cube-lifecycle-manager manages retries and error logging in this push path but treats pushes best-effort to prevent stall in lifecycle flows [internal/resumer/resumer.go:160-179], [internal/sweeper/sweeper.go:170-189]().

---

## 7. Leader Election for Singleton Maintenance

Many lifecycle management actions must be serialized cluster-wide to avoid conflicting actions (e.g., concurrent pause or kill commands). The cube-lifecycle-manager uses a Redis-based lease leader election protocol provided by the `leader` package (`internal/leader/leader.go`):

- Only the elected leader performs periodic sweeps for idle sandboxes.
- Only the leader performs pruning of CubeProxy's metadata for sandboxes terminated or no longer existing.
- Leader election operates using a single Redis key lease with renewals and retry intervals.
- Non-leader replicas run harmless background event sync and serve resume requests but do not perform destructive actions [cmd/cube-lifecycle-manager/main.go:90-105]().

---

## 8. Lifecycle Event and State Flow (Concept to Code Bridge)

```mermaid
flowchart LR
    subgraph User & API Layer
        User[User request → CubeProxy]
        APIResume[/internal/resume API/]
    end

    subgraph cube-lifecycle-manager
        Registry["registry.Registry (in-memory sandbox meta)"]
        Sweeper["sweeper.Sweeper (auto-pause loop)"]
        Resumer["resumer.Resumer (/internal/resume handler)"]
        RedisStream["redisstream.Client (event bus)"]
        Leader["leader.Lease (leader election)"]
        ProxyPush["proxypush.Client (push to CubeProxy)"]
        CubeMaster["cubemasterclient.Client (pause/resume RPC)"]
    end

    User -->|requests paused sandbox| APIResume
    APIResume --> Resumer
    Resumer --> Leader
    Leader -->|leader check| Sweeper

    Sweeper --> Registry
    Resumer --> Registry

    Sweeper --> RedisStream
    Resumer --> RedisStream

    Sweeper --> CubeMaster
    Resumer --> CubeMaster

    Sweeper --> ProxyPush
    Resumer --> ProxyPush
    ProxyPush --> CubeProxy["CubeProxy instances"]

    RedisStream --> Registry
    Leader --> RedisStream
```

This diagram illustrates how user requests received at CubeProxy may trigger an auto-resume via the internal API. The **resumer** and **sweeper** routines interact with the shared **registry**, **Redis-stream event bus**, **CubeMaster** RPCs, and push lifecycle states back to CubeProxy instances. The **leader** election component governs which CLM instance can run pausing or killing work.

Sources: `cmd/cube-lifecycle-manager/main.go:30-190`, `internal/resumer/resumer.go:5-179`, `internal/sweeper/sweeper.go:5-192`, `internal/lifecycle/schema.go:20-122`


---

## 9. Important Types and Key Functions (Identifiers)

| Component         | Type/Function                           | Description                                                       | File & Lines                        |
|-------------------|---------------------------------------|-------------------------------------------------------------------|-----------------------------------|
| Lifecycle Schema  | `SandboxLifecycleMeta`                 | Metadata for sandbox lifecycle, concurrency-safe ID/key fields    | `internal/lifecycle/schema.go:81-95` |
|                   | `StateKey(sandboxID string) string`   | Constructs Redis key for sandbox state                            | `internal/lifecycle/schema.go:56-58` |
| Redis Client      | `Client` struct                       | Redis wrapper providing lifecycle event methods                   | `internal/redisstream/stream.go:34-197` |
|                   | `Bootstrap(ctx) (map[string]SandboxLifecycleMeta, error)` | Redis meta bootstrap of sandbox metadata               | `internal/redisstream/stream.go:74-92` |
|                   | `AcquireResume(ctx, sandboxID, ttl)` | Atomically acquire resume lock with Redis SETNX                   | `internal/redisstream/stream.go:61-74` (impl detail) |
| Registry          | `Registry` type                       | Stores and merges sandbox lifecycle meta and activity state         | `internal/registry/registry.go` (not fully shown) |
| Sweeper           | `Sweeper` struct                     | Periodic idle checker that triggers pause or kill decisions         | `internal/sweeper/sweeper.go:66-192` |
|                   | `Run(ctx context.Context) error`     | Starts sweeper loop                                                 | `internal/sweeper/sweeper.go:86-99` |
| Resumer           | `Resumer` struct                     | Handles serialized pause-resume requests; coalesces concurrent calls | `internal/resumer/resumer.go:50-109` |
|                   | `Resume(ctx, sandboxID string) error`| Triggers resume process and state updates                           | `internal/resumer/resumer.go:81-109` |
| Leader Election   | `leader.Status` interface & `leader.New()` | Provides singleton leader election with Redis leases            | `internal/leader/leader.go` (not shown) |
| Proxy Push        | `proxypush.Client`                   | Push lifecycle states to CubeProxy fleet                            | `internal/proxypush/client.go` (not shown) |
| Main              | `main()`                            | Starts service, wires components, initializes eventbus and loop threads | `cmd/cube-lifecycle-manager/main.go:37-190` |

---

## 10. Operational Notes

- **Configuration**: The CLM runtime is configured via environment variables mapped flatly to the `Config` struct (`internal/config/config.go`). Important fields include Redis connection, CubeMaster/CubeProxy URLs, timeouts, intervals, and leader election flags.
- **Timeouts and Lifecycle Flags**: Sandboxes specify idle timeout (`timeout` in seconds) and `on_timeout` ("pause" or "kill"). Auto-pause/resume is opt-in via flags `auto_pause` and `auto_resume` in lifecycle meta. CLM falls back on cluster-wide defaults when these are unspecified.
- **EventBus Enablement**: Enabling internal Redis Pub/Sub notifications reduces resume latency by waking waiters across CLM replicas without polling.
- **Leader Election**: Leader must be enabled in production clusters to prevent concurrent conflicts; single-replica test setups disable it.
- **Proxy State Consistency**: CubeProxy admin token must be synchronized with CubeMaster and CLM for successful state push calls.
- **Cross-Node Resume**: S3-backed snapshots allow sandbox resume on a different node by sharing state via CubeS3lvol (covered elsewhere).
- **Instrumentation**: Metrics for pause success/failure, resume counts, and event latencies support monitoring.

---

# Summary

The **cube-lifecycle-manager** service implements the automatic pausing and resuming of sandboxes to optimize resource usage while preserving user experience. It integrates closely with Redis for distributed coordination, CubeMaster for sandbox control, and CubeProxy for request routing. Key components like the Redis-stream event bus, registry, resumer, and sweeper work in concert under leader election to provide a robust lifecycle platform consistent with the CubeMaster schema. This design enables transparent, event-driven lifecycle management following standard sandbox lifecycle semantics and e2b compatibility.

---

### References

- Sandbox lifecycle states and semantics: [docs/guide/lifecycle.md:1-134]()
- Registry and sweeper logic: [internal/sweeper/sweeper.go:1-192](), [internal/sweeper/sweeper_test.go]()
- Resumer serialization and resume code path: [internal/resumer/resumer.go:1-179](), [internal/resumer/resumer_test.go]()
- Redis schema and event streaming: [internal/redisstream/stream.go:1-191](), [internal/redisstream/transactions_redis_test.go]()
- Main integration wiring: [cmd/cube-lifecycle-manager/main.go:1-190]()
- Lifecycle schema: [internal/lifecycle/schema.go:1-122]()

---

This completes the detailed technical documentation wiki for section 5.4.1 "cube-lifecycle-manager — Auto-Pause & Auto-Resume."

---

# Page: Volume Framework & Plugins

# Volume Framework & Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go](CubeMaster/pkg/service/httpservice/cube/cubeboxutil.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview.go)
- [CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go](CubeMaster/pkg/service/httpservice/cube/sandbox_preview_test.go)
- [CubeMaster/pkg/service/httpservice/cube/snapshot_test.go](CubeMaster/pkg/service/httpservice/cube/snapshot_test.go)
- [CubeMaster/pkg/service/httpservice/cube/volume_test.go](CubeMaster/pkg/service/httpservice/cube/volume_test.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go](CubeMaster/pkg/service/sandbox/hostdir_mount.go)
- [CubeMaster/pkg/service/sandbox/hostdir_mount_test.go](CubeMaster/pkg/service/sandbox/hostdir_mount_test.go)
- [CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go](CubeMaster/pkg/service/sandbox/plugin_volume_annotation_test.go)
- [CubeMaster/pkg/templatecenter/job_dto.go](CubeMaster/pkg/templatecenter/job_dto.go)
- [CubeMaster/pkg/templatecenter/job_dto_test.go](CubeMaster/pkg/templatecenter/job_dto_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops.go](CubeMaster/pkg/templatecenter/snapshot_ops.go)
- [CubeMaster/pkg/templatecenter/snapshot_ops_test.go](CubeMaster/pkg/templatecenter/snapshot_ops_test.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler.go](CubeMaster/pkg/templatecenter/snapshot_reconciler.go)
- [CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go](CubeMaster/pkg/templatecenter/snapshot_reconciler_test.go)
- [Cubelet/services/cubebox/service_test.go](Cubelet/services/cubebox/service_test.go)
- [docs/guide/persistent-storage.md](docs/guide/persistent-storage.md)
- [docs/guide/s3-volume.md](docs/guide/s3-volume.md)
- [docs/guide/volume-plugin.md](docs/guide/volume-plugin.md)
- [docs/zh/guide/persistent-storage.md](docs/zh/guide/persistent-storage.md)
- [docs/zh/guide/s3-volume.md](docs/zh/guide/s3-volume.md)
- [docs/zh/guide/volume-plugin.md](docs/zh/guide/volume-plugin.md)
- [examples/host-mount/README.md](examples/host-mount/README.md)
- [examples/volume/cos/README.md](examples/volume/cos/README.md)
- [examples/volume/cos/README.zh.md](examples/volume/cos/README.zh.md)
- [examples/volume/cos/binary/README.md](examples/volume/cos/binary/README.md)
- [examples/volume/cos/binary/README.zh.md](examples/volume/cos/binary/README.zh.md)
- [examples/volume/cos/install-deps.sh](examples/volume/cos/install-deps.sh)
- [examples/volume/cos/rpc/README.md](examples/volume/cos/rpc/README.md)
- [examples/volume/cos/rpc/README.zh.md](examples/volume/cos/rpc/README.zh.md)

</details>



This page details CubeSandbox's Volume plugin system, which provides persistent storage for sandboxes. It covers the e2b-compatible `/volumes` API, the Create/Destroy/Attach/Detach hooks, binary and RPC plugin modes, and examples like the COS and S3 plugins. It also distinguishes between host mount and plugin volumes and offers guidance on persistent storage.

## Quick Start: Use Volume with `cubesandbox`

To get started with Volume plugins, follow these four steps. More details are provided in the sections below.

### Implement and Deploy the Plugin

Implement the `Create` and `Destroy` hooks for the Controller role, and `Attach` and `Detach` hooks for the Node role. The Controller-side plugin should be deployed to **CubeMaster** nodes, and the Node-side plugin to **Cubelet** nodes. A single binary or process can serve both roles [docs/guide/volume-plugin.md:37-41]().

For a reference implementation, see the [COS plugin](https://github.com/TencentCloud/CubeSandbox/blob/master/examples/volume/cos/README.md) [docs/guide/volume-plugin.md:41](). The one-click installer places binary plugins under `CubeMaster/plugin/` and `Cubelet/plugin/` [docs/guide/volume-plugin.md:41]().

### Configure CubeMaster / Cubelet and Restart

Configure both CubeMaster and Cubelet to use the same `driver` name for `volume_plugins`. Point `binary_path` or `socket_path` to your deployed plugin. After making these changes, restart CubeMaster and Cubelet for the configuration to take effect [docs/guide/volume-plugin.md:43-45]().

### Install the SDK

Install the `cubesandbox` Python SDK version 0.6.0 or higher:
```bash
pip install 'cubesandbox>=0.6.0'
```
For Go, use the `sdk/go` module:
```bash
go get github.com/tencentcloud/CubeSandbox/sdk/go
```
Note that the official e2b Python SDK cannot be used with CubeSandbox as it is hardcoded to the e2b.cloud backend. You must use the `cubesandbox` Python SDK or make raw REST calls to your CubeAPI instance [docs/guide/volume-plugin.md:29-30]().

Set `CUBE_API_URL`, `CUBE_TEMPLATE_ID`, and `CUBE_PROXY_NODE_IP` (for remote I/O) environment variables [docs/guide/volume-plugin.md:59]().

### Run the Demo

```python
from cubesandbox import Sandbox, Volume

vol = Volume.create("my-data")  # omit driver → first volume_plugins entry

with Sandbox.create(volume_mounts={"/workspace": vol}) as sb:
    sb.files.write("/workspace/hello.txt", "from volume")
    print(sb.files.read("/workspace/hello.txt"))

Volume.destroy(vol.volume_id)
```
This example demonstrates creating a volume, mounting it into a sandbox, writing to it, and then destroying the volume. For full lifecycle and multi-sandbox sharing, refer to the SDK Usage section. For end-to-end COS integration, including dependencies and credentials, see [`examples/volume/cos/README.md`](https://github.com/TencentCloud/CubeSandbox/blob/master/examples/volume/cos/README.md) [docs/guide/volume-plugin.md:75]().

Sources:
- [docs/guide/volume-plugin.md:37-75]()

## Core Concepts

Sandboxes require persistent data storage across restarts and instances, for example, for model weights or workspace files [docs/guide/volume-plugin.md:83-85](). The Cube platform manages the API, orchestration, and data forwarding. The **Volume Plugin** is responsible for mounting the actual storage backend (such as object storage or NFS) to a host `hostPath`, which Cubelet then exposes to the microVM via `virtiofs` [docs/guide/volume-plugin.md:85-87]().

### Dual-Role Model

Inspired by Kubernetes CSI, the Volume plugin system employs a dual-role model, separating hooks into **control plane** and **data plane** responsibilities. These roles are triggered by different processes, ensuring decoupled responsibilities [docs/guide/volume-plugin.md:88-91]().

| Role | Invoked by | Hooks | Responsibility |
|------|------------|-------|----------------|
| **Controller** | CubeMaster | Create / Destroy | Allocate / delete Volume resources in the backend [docs/guide/volume-plugin.md:93]() |
| **Node** | Cubelet | Attach / Detach | Mount / unmount on the host; produce `hostPath` [docs/guide/volume-plugin.md:94]() |

The same set of Hook protocols can be implemented using either **binary** or **RPC** plugin types. All four hooks can be implemented within a single plugin or split across multiple components [docs/guide/volume-plugin.md:95]().

#### Control Plane: Create / Destroy

The control plane handles the creation and deletion of volume resources in the storage backend. This is managed by CubeMaster, which interacts with the Controller-side of the Volume Plugin.

```mermaid
flowchart LR
    subgraph Cube["Cube platform"]
        SDK1["SDK"]
        API1["CubeAPI"]
        CM["CubeMaster"]
        SDK1 --> API1 --> CM
    end

    subgraph PluginC["Volume Plugin · Controller"]
        CH1["Create"]
        CH2["Destroy"]
    end

    BE["Storage backend"]

    CM -->|"POST /volumes"| CH1
    CM -->|"DELETE /volumes/:id"| CH2
    CH1 --> BE
    CH2 --> BE

    style PluginC fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Cube fill:#e3f2fd,stroke:#1565c0,stroke-width:1px
```
**Diagram: Control Plane Interaction**

Sources:
- [docs/guide/volume-plugin.md:98-123]()

#### Data Plane: Attach / Detach

The data plane manages the mounting and unmounting of volumes on the host. This is handled by Cubelet, which interacts with the Node-side of the Volume Plugin. The mounted `hostPath` is then exposed to the microVM via `virtiofs` [docs/guide/volume-plugin.md:85-87]().

```mermaid
flowchart LR
    subgraph Cube2["Cube platform"]
        CM2["CubeMaster"]
        CL["Cubelet"]
        VF["virtiofs\nbind-mount"]
        SB["microVM"]
        CM2 -->|"sandbox create"| CL
        CL --> VF --> SB
    end

    subgraph PluginN["Volume Plugin · Node"]
        NH1["Attach"]
        NH2["Detach"]
    end

    HP["hostPath"]

    CL -->|"sandbox create"| NH1
    CL -->|"sandbox destroy"| NH2
    NH1 --> HP
    NH2 --> HP
    HP --> VF

    style PluginN fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Cube2 fill:#e3f2fd,stroke:#1565c0,stroke-width:1px
```
**Diagram: Data Plane Interaction**

Whether a plugin is **binary** or **RPC**, it must implement the same Hook fields. For **binary** plugins, these map to CLI flags and stdout JSON (using `snake_case`). For **RPC** plugins, the same names are used in `volumeplugin.proto`. CubeMaster and Cubelet select the appropriate plugin based on the configured `driver` before invoking a Hook; the `driver` itself is not a Hook parameter [docs/guide/volume-plugin.md:154-156]().

Error handling for **binary** plugins involves a non-zero exit code and/or a non-empty `"error"` field in the stdout JSON. For **RPC** plugins, gRPC error statuses are used, and the response message does not contain an `error` field [docs/guide/volume-plugin.md:157-158]().

Sources:
- [docs/guide/volume-plugin.md:85-87]()
- [docs/guide/volume-plugin.md:98-158]()

### Plugin Types

Volume plugins can be implemented in two ways: **binary** or **RPC** [docs/guide/volume-plugin.md:161]().

| Type | Controller | Node | Description |
|------|------------|------|-------------|
| **binary** | ✅ | ✅ | External executable; each Hook forks a child process, uses CLI arguments and stdout JSON [docs/guide/volume-plugin.md:163]() |
| **rpc** | ✅ | ✅ | Long-running gRPC plugin; connects via `socket_path` (Unix socket or TCP) [docs/guide/volume-plugin.md:164]() |

The `type` configuration item selects the plugin type. The `name` (driver) must be consistent across CubeMaster and Cubelet [docs/guide/volume-plugin.md:166](). The RPC protocol definition can be found in `volumeplugin.proto` [docs/guide/volume-plugin.md:166]().

Sources:
- [docs/guide/volume-plugin.md:161-166]()

### Hook Definitions

The Volume plugin system defines four primary hooks, split between the Controller and Node roles [docs/guide/volume-plugin.md:169-176]():

| Hook | Role | Trigger |
|------|------|---------|
| **Create** | Controller | `POST /volumes` [docs/guide/volume-plugin.md:171]() |
| **Destroy** | Controller | `DELETE /volumes/:id` [docs/guide/volume-plugin.md:172]() |
| **Attach** | Node | Sandbox creation (`volumeMounts`) [docs/guide/volume-plugin.md:173]() |
| **Detach** | Node | Sandbox destruction or creation rollback [docs/guide/volume-plugin.md:174]() |

#### Create Hook

The `Create` hook is invoked by CubeMaster when a `POST /volumes` request is received. It is responsible for allocating volume resources in the backend.

| Direction | Field | Type | Description |
|-----------|-------|------|-------------|
| Input | `volumeID` | string | Stable ID (UUID or same as `name`) [docs/guide/volume-plugin.md:181]() |
| Input | `name` | string | Display name [docs/guide/volume-plugin.md:182]() |
| Output | `token` | string | Optional authentication token, returned to SDK [docs/guide/volume-plugin.md:183]() |
| Output | `private_data` | string | Plugin-private state (max **1024** bytes). Written to `t_cube_volume`, forwarded to `Attach` when sandbox is created. **Not** exposed to API/SDK. Can be empty. [docs/guide/volume-plugin.md:184]() |
| Output | `error` | string | `""` on success (binary stdout JSON only) [docs/guide/volume-plugin.md:185]() |

**Binary Example** [docs/guide/volume-plugin.md:187]()
Input (CLI):
```bash
/path/to/my-plugin --op create --volume-id my-vol --name my-vol
```
Output (stdout JSON, exit 0):
```json
{"token":"","private_data":"","error":""}
```

Sources:
- [docs/guide/volume-plugin.md:178-199]()

#### Destroy Hook

The `Destroy` hook is invoked by CubeMaster when a `DELETE /volumes/:id` request is received. It is responsible for deleting the volume resources from the backend. The plugin must locate the backend resource solely by `volumeID` (e.g., deleting a `volumes/<volumeID>/` prefix). `Destroy` does **not** automatically detach volumes from running sandboxes [docs/guide/volume-plugin.md:207-208]().

| Direction | Field | Type | Description |
|-----------|-------|------|-------------|
| Input | `volumeID` | string | Volume to delete from the backend [docs/guide/volume-plugin.md:205]() |
| Output | `error` | string | `""` on success (binary stdout JSON only) [docs/guide/volume-plugin.md:206]() |

**Binary Example** [docs/guide/volume-plugin.md:210]()
Input (CLI):
```bash
/path/to/my-plugin --op destroy --volume-id my-vol
```

Sources:
- [docs/guide/volume-plugin.md:202-214]()

## Host Mount vs. Plugin Volumes

CubeSandbox offers two primary mechanisms for persistent storage: **Host Mounts** and **Plugin Volumes**. While both provide persistent storage, they cater to different use cases and have distinct characteristics.

### Host Mounts

Host mounts allow you to bind existing directories on the Cubelet host node directly into a sandbox. This is a Cube-specific extension to the standard E2B API, requested via the `metadata` field of `Sandbox.create()` using the key `host-mount` [examples/host-mount/README.md:8-11]().

```
Cubelet host node
┌──────────────────────────────────────────────────────┐
│  /data/shared/rw  ───────────► /mnt/rw  (read-write) │
│  /data/shared/ro  ───────────► /mnt/ro  (read-only)  │
│                                                       │
│              KVM MicroVM (sandbox)                    │
└──────────────────────────────────────────────────────┘
```
**Diagram: Host Mount Mechanism**

The mount descriptor schema for host mounts is a JSON array of objects, each specifying `hostPath`, `mountPath`, and `readOnly` [examples/host-mount/README.md:23-31]():

| Field | Type | Description |
|-------|------|-------------|
| `hostPath` | string | Absolute path on the **Cubelet node** to bind-mount [examples/host-mount/README.md:36]() |
| `mountPath` | string | Target path inside the sandbox VM [examples/host-mount/README.md:37]() |
| `readOnly` | bool | `true` = read-only; `false` = read-write [examples/host-mount/README.md:38]() |

**Path Restriction:** For security, `hostPath` must be under one of the **allowed prefixes** configured in CubeMaster's `extra_conf.allowed_host_mount_prefixes` [examples/host-mount/README.md:45-57](). By default, only `/data/shared/` is permitted. Attempts to mount paths outside these prefixes (e.g., `/etc`, `/var`) or path traversal attempts (e.g., `/data/shared/../etc`) will be rejected [examples/host-mount/README.md:45-62]().

If a disallowed `hostPath` is specified, sandbox creation will fail with an `ApiError` (HTTP 400) [examples/host-mount/README.md:64-82]().

**Use Cases:**
- Providing large datasets without copying them into the sandbox image [examples/host-mount/README.md:98]()
- Sharing read-only model weights or configuration directories across multiple sandboxes [examples/host-mount/README.md:99]()
- Writing sandbox outputs directly to a host path for easy retrieval [examples/host-mount/README.md:100]()
- Mounting a source-code workspace for on-demand code execution [examples/host-mount/README.md:101]()

**Implementation Details:**
When `Sandbox.create(metadata={"host-mount": ...})` is called, CubeAPI lifts the `host-mount` metadata onto the sandbox annotation. CubeMaster then validates the mount list against allowed prefixes and injects the volumes/volume-mounts into the sandbox specification. Cubelet performs the bind-mounts before booting the VM, and `virtiofs` exposes these paths inside the sandbox. Read-only mounts are enforced by the kernel using `MS_RDONLY` [examples/host-mount/README.md:175-195]().

The `injectHostDirMounts` function in `CubeMaster/pkg/service/sandbox/hostdir_mount.go` is responsible for processing the `AnnotationHostDirMount` annotation and injecting the corresponding `Volume` and `VolumeMount` objects into the sandbox creation request [CubeMaster/pkg/service/sandbox/hostdir_mount.go:77-78](). It validates `hostPath` and `mountPath` to be absolute paths and cleans `hostPath` to prevent path traversal [CubeMaster/pkg/service/sandbox/hostdir_mount.go:100-113](). The `validateHostPath` function ensures that the `hostPath` falls under one of the configured allowed prefixes [CubeMaster/pkg/service/sandbox/hostdir_mount.go:205-206]().

The `createRequestHasHostMount` function checks if a sandbox creation request contains host directory mounts, which is used to pin placement to the origin node during resume operations [CubeMaster/pkg/service/sandbox/hostdir_mount.go:39-42]().

Sources:
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go:39-42]()
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go:77-78]()
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go:100-113]()
- [CubeMaster/pkg/service/sandbox/hostdir_mount.go:205-206]()
- [examples/host-mount/README.md:8-11]()
- [examples/host-mount/README.md:23-31]()
- [examples/host-mount/README.md:36-38]()
- [examples/host-mount/README.md:45-62]()
- [examples/host-mount/README.md:64-82]()
- [examples/host-mount/README.md:98-101]()
- [examples/host-mount/README.md:175-195]()

### Plugin Volumes

Plugin volumes, such as S3 Volumes, provide user-level persistent storage managed by the Volume plugin system. These volumes are created and destroyed on demand, managed across sandbox lifecycles, and backed by object storage [docs/zh/guide/s3-volume.md:159-161]().

**Key Capabilities:**
- **Cross-sandbox persistence:** Data remains after sandbox destruction and can be remounted by new sandboxes [docs/guide/s3-volume.md:15]().
- **Multi-sandbox sharing:** A single volume can be mounted by multiple sandboxes concurrently [docs/guide/s3-volume.md:16]().
- **Read-only mounts:** Each mount can be configured as read-only, suitable for sharing models or datasets [docs/guide/s3-volume.md:17]().
- **S3-compatible backends:** Supports various S3-compatible object storage services like AWS S3, Tencent Cloud COS, Cloudflare R2, and MinIO [docs/guide/s3-volume.md:18]().
- **Credential isolation:** Credentials for the storage backend remain on the host (CubeMaster/Cubelet) and are not exposed to the sandbox [docs/guide/s3-volume.md:19]().

**Lifecycle of an S3 Volume:**
- `Volume.create`: Creates a `volumes/<id>/` prefix in the backend [docs/zh/guide/s3-volume.md:173]().
- Sandbox mount (refCount 0→1): Cubelet uses `s3fs` to mount the prefix to the host, then exposes it to the microVM [docs/zh/guide/s3-volume.md:174]().
- Sandbox mount (refCount >0): Reuses existing mount, no duplicate mounting [docs/zh/guide/s3-volume.md:175]().
- Sandbox destroy (refCount >1): Decrements reference count, does not unmount [docs/zh/guide/s3-volume.md:176]().
- Sandbox destroy (refCount →0): Unmounts using `fusermount -u`, **backend data is retained** [docs/zh/guide/s3-volume.md:177]().
- `Volume.destroy`: Deletes the entire `volumes/<id>/` prefix, **irreversible** [docs/zh/guide/s3-volume.md:178]().

If `Volume.create(...)` omits the `driver`, CubeMaster uses the **first item** in the `volume_plugins` list [docs/zh/guide/s3-volume.md:163](). The default installation places `s3` as the first item, so omitting `driver` defaults to S3 [docs/zh/guide/s3-volume.md:163]().

**Cross-Node Snapshots with S3 Volumes:**
S3 Volumes can be reattached when a sandbox is restored on a different node because their data resides in shared object storage. This is distinct from the VM snapshot backend. To use this feature:
- Build the sandbox template with `--backend s3` and ensure the snapshot's `remote_status` is `ready` [docs/guide/s3-volume.md:88]().
- Configure the same `s3` Volume driver, `CUBE_S3_*` connection details, and `s3fs` dependency on all eligible Cubelet nodes [docs/guide/s3-volume.md:89]().
- `FromSnap` restores the VM/rootfs state from the VM snapshot package and then attaches the existing Volume ID. The Volume data is not rewound; the restored sandbox sees the Volume's current contents [docs/guide/s3-volume.md:90]().
- If the Volume is deleted, the target driver is missing, or S3 attach fails, sandbox creation will fail before the VM starts [docs/guide/s3-volume.md:91]().

Sources:
- [docs/guide/s3-volume.md:15-19]()
- [docs/guide/s3-volume.md:88-91]()
- [docs/zh/guide/s3-volume.md:159-163]()
- [docs/zh/guide/s3-volume.md:173-178]()

## S3 Volume Configuration

The default CubeSandbox installation (one-click / Helm) includes a bundled MinIO and pre-configured S3 Volume plugin. Manual configuration is only necessary if you wish to use an external S3-compatible backend [docs/guide/s3-volume.md:4-7]().

### One-Click Deployment

To use an external S3 backend with a one-click deployment, modify the `.one-click.env` (or `env.example`) file. Disable the bundled MinIO by setting `CUBE_SANDBOX_MINIO_ENABLED=0` and provide your S3 endpoint, access key ID, secret access key, and bucket name using `CUBE_S3_*` variables [docs/guide/s3-volume.md:103-110](). Re-run `install.sh` to generate the `volume-s3.conf` file [docs/guide/s3-volume.md:103]().

For compute nodes, copy the `CUBE_S3_*` variables from the control node's `.one-click.env` [docs/guide/s3-volume.md:115-119](). If these variables are missing, the S3 volume plugin will be unavailable [docs/guide/s3-volume.md:122-123]().

Sources:
- [docs/guide/s3-volume.md:4-7]()
- [docs/guide/s3-volume.md:103-110]()
- [docs/guide/s3-volume.md:115-119]()
- [docs/guide/s3-volume.md:122-123]()

### Helm Deployment

For Helm deployments, disable MinIO in your `values.yaml` by setting `minio.enabled: false`. Configure your S3 details under `volumeS3.*` or point `volumeS3.existingSecret` to an existing Kubernetes Secret. After `helm upgrade`, the chart will render the `volume-s3.conf` Secret [docs/guide/s3-volume.md:129-139]().

Sources:
- [docs/guide/s3-volume.md:129-139]()

### Manual Deployment

For manual deployments (not one-click or Helm), you will need to manually deploy the plugin and create `volume-s3.conf`. Detailed instructions are available in [`examples/volume/s3/README.md`](https://github.com/TencentCloud/CubeSandbox/blob/master/examples/volume/s3/README.md). For Tencent Cloud COS, a dedicated `cos` driver plugin is available, with setup instructions in [`examples/volume/cos/README.md`](https://github.com/TencentCloud/CubeSandbox/blob/master/examples/volume/cos/README.md) [docs/guide/s3-volume.md:143-145]().

Sources:
- [docs/guide/s3-volume.md:143-145]()

### Common S3 Backends

| Provider | `ENDPOINT` | `REGION` |
|----------|-----------|----------|
| AWS S3 | `https://s3.<region>.amazonaws.com` | the bucket's region [docs/guide/s3-volume.md:150]() |
| Tencent Cloud COS | `https://cos.<region>.myqcloud.com` | the bucket's region (e.g. `ap-guangzhou`) [docs/guide/s3-volume.md:151]() |
| Cloudflare R2 | `https://<account-id>.r2.cloudflarestorage.com` | `auto` [docs/guide/s3-volume.md:152]() |
| MinIO | `http://<minio-host>:9000` | any value [docs/guide/s3-volume.md:153]() |

Sources:
- [docs/guide/s3-volume.md:150-153]()

## Persistent Storage Guidance

When choosing between Host Mounts and Plugin Volumes, consider their distinct characteristics:

- **Host Mounts** are suitable for sharing existing directories on the node locally. They are ideal for scenarios where data is already present on the Cubelet host and needs to be accessed by sandboxes [docs/zh/guide/s3-volume.md:159-161]().
- **Plugin Volumes** (like S3 Volumes) are designed for user-level persistent storage. They are created and destroyed on demand, managed across sandbox lifecycles, and backed by object storage. This is suitable for scenarios where each user or task requires an independent persistent volume [docs/zh/guide/s3-volume.md:159-161]().

These two mechanisms are complementary, addressing different persistent storage needs within CubeSandbox [docs/zh/guide/s3-volume.md:159-161]().

Sources:
- [docs/zh/guide/s3-volume.md:159-161]()

---

# Page: E2E Testing & SDK Compatibility

# E2E Testing & SDK Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/e2e/sdk_compat/README.md](tests/e2e/sdk_compat/README.md)
- [tests/e2e/sdk_compat/README_zh.md](tests/e2e/sdk_compat/README_zh.md)
- [tests/e2e/sdk_compat/cases/framework/test_parallel.py](tests/e2e/sdk_compat/cases/framework/test_parallel.py)
- [tests/e2e/sdk_compat/cases/framework/test_reporting.py](tests/e2e/sdk_compat/cases/framework/test_reporting.py)
- [tests/e2e/sdk_compat/cases/lifecycle/test_auto_lifecycle.py](tests/e2e/sdk_compat/cases/lifecycle/test_auto_lifecycle.py)
- [tests/e2e/sdk_compat/cases/lifecycle/test_create.py](tests/e2e/sdk_compat/cases/lifecycle/test_create.py)
- [tests/e2e/sdk_compat/cases/network/test_dns_allow.py](tests/e2e/sdk_compat/cases/network/test_dns_allow.py)
- [tests/e2e/sdk_compat/cases/network/test_l7_egress.py](tests/e2e/sdk_compat/cases/network/test_l7_egress.py)
- [tests/e2e/sdk_compat/cases/network/test_mask_request_host.py](tests/e2e/sdk_compat/cases/network/test_mask_request_host.py)
- [tests/e2e/sdk_compat/cases/network/test_policy.py](tests/e2e/sdk_compat/cases/network/test_policy.py)
- [tests/e2e/sdk_compat/cases/network/test_template_network_merge.py](tests/e2e/sdk_compat/cases/network/test_template_network_merge.py)
- [tests/e2e/sdk_compat/cases/templates/__init__.py](tests/e2e/sdk_compat/cases/templates/__init__.py)
- [tests/e2e/sdk_compat/cases/templates/test_alias.py](tests/e2e/sdk_compat/cases/templates/test_alias.py)
- [tests/e2e/sdk_compat/cases/volume/__init__.py](tests/e2e/sdk_compat/cases/volume/__init__.py)
- [tests/e2e/sdk_compat/cases/volume/test_bind_unbind.py](tests/e2e/sdk_compat/cases/volume/test_bind_unbind.py)
- [tests/e2e/sdk_compat/cases/volume/test_crud.py](tests/e2e/sdk_compat/cases/volume/test_crud.py)
- [tests/e2e/sdk_compat/cases/volume/test_read_only.py](tests/e2e/sdk_compat/cases/volume/test_read_only.py)
- [tests/e2e/sdk_compat/conftest.py](tests/e2e/sdk_compat/conftest.py)
- [tests/e2e/sdk_compat/docs/case-authoring.md](tests/e2e/sdk_compat/docs/case-authoring.md)
- [tests/e2e/sdk_compat/docs/framework-design.md](tests/e2e/sdk_compat/docs/framework-design.md)
- [tests/e2e/sdk_compat/docs/test-coverage.md](tests/e2e/sdk_compat/docs/test-coverage.md)
- [tests/e2e/sdk_compat/docs/zh/case-authoring.md](tests/e2e/sdk_compat/docs/zh/case-authoring.md)
- [tests/e2e/sdk_compat/docs/zh/framework-design.md](tests/e2e/sdk_compat/docs/zh/framework-design.md)
- [tests/e2e/sdk_compat/docs/zh/test-coverage.md](tests/e2e/sdk_compat/docs/zh/test-coverage.md)
- [tests/e2e/sdk_compat/env.example](tests/e2e/sdk_compat/env.example)
- [tests/e2e/sdk_compat/framework/auth.py](tests/e2e/sdk_compat/framework/auth.py)
- [tests/e2e/sdk_compat/framework/build_throttle.py](tests/e2e/sdk_compat/framework/build_throttle.py)
- [tests/e2e/sdk_compat/framework/capabilities.py](tests/e2e/sdk_compat/framework/capabilities.py)
- [tests/e2e/sdk_compat/framework/config.py](tests/e2e/sdk_compat/framework/config.py)
- [tests/e2e/sdk_compat/framework/l7_egress.py](tests/e2e/sdk_compat/framework/l7_egress.py)
- [tests/e2e/sdk_compat/framework/network_probe.py](tests/e2e/sdk_compat/framework/network_probe.py)
- [tests/e2e/sdk_compat/framework/parallel.py](tests/e2e/sdk_compat/framework/parallel.py)
- [tests/e2e/sdk_compat/framework/volume_hints.py](tests/e2e/sdk_compat/framework/volume_hints.py)
- [tests/e2e/sdk_compat/pytest.ini](tests/e2e/sdk_compat/pytest.ini)

</details>





The `tests/e2e/sdk_compat/` framework is a specialized end-to-end test suite designed to validate CubeSandbox against the E2B SDK contract. It ensures that CubeSandbox remains a "drop-in" replacement for E2B while also verifying Cube-specific extensions like host-path mounting, template aliases, and platform-managed lifecycle transitions [tests/e2e/sdk_compat/README.md:1-8]().

## Framework Architecture

The framework utilizes an **Adapter Pattern** to execute the same backend-neutral test cases against different SDK implementations. This allows developers to verify that a feature works identically whether using the native `cubesandbox` SDK or the original `e2b` SDK [tests/e2e/sdk_compat/README.md:3-8]().

### The Adapter Pattern
The `SandboxAdapter` abstract base class defines the standard interface for sandbox operations. Specific implementations wrap the underlying SDKs and normalize their outputs into shared models like `CommandResult` and `CodeResult` [tests/e2e/sdk_compat/adapters/base.py:13-51]().

*   **`CubeSandboxAdapter`**: Wraps `sdk/python/cubesandbox` [tests/e2e/sdk_compat/adapters/cubesandbox_adapter.py]().
*   **`E2BAdapter`**: Wraps the official `e2b` or `e2b-code-interpreter` packages [tests/e2e/sdk_compat/adapters/e2b_adapter.py]().
*   **`TracingSandboxAdapter`**: A decorator that wraps another adapter to provide detailed operation logging, timing, and secret redaction for debugging failed tests [tests/e2e/sdk_compat/adapters/tracing_adapter.py](), [tests/e2e/sdk_compat/framework/trace.py:72-74]().

### Logic Flow: Test Execution
The following diagram illustrates how a single test case is dispatched across different SDK backends.

**Dual-SDK Dispatch Flow**
```mermaid
graph TD
    subgraph "Pytest_Runner"
        [pytest_generate_tests] --> [sdk_backend_Fixture]
    end

    subgraph "Framework_Layer"
        [sdk_backend_Fixture] --> [create_adapter_with_capacity_retry]
        [create_adapter_with_capacity_retry] --> [TracingSandboxAdapter_Wrapper]
    end

    subgraph "Adapter_Layer"
        [TracingSandboxAdapter_Wrapper] --> [CubeSandboxAdapter]
        [TracingSandboxAdapter_Wrapper] --> [E2BAdapter]
    end

    subgraph "Target_SDKs"
        [CubeSandboxAdapter] --> [sdk_python_cubesandbox]
        [E2BAdapter] --> [pip_install_e2b]
    end

    [sdk_python_cubesandbox] --> [CubeAPI_/_CubeProxy]
    [pip_install_e2b] --> [CubeAPI_/_CubeProxy]
```
**Sources:** [tests/e2e/sdk_compat/conftest.py:19-37](), [tests/e2e/sdk_compat/adapters/base.py:13-17](), [tests/e2e/sdk_compat/README.md:3-8]()

## Capability-Based Testing

Because CubeSandbox supports features beyond the standard E2B contract (and vice-versa), the framework uses a **Capability System**. Tests are marked with `requires_capability(name)`, and the fixture automatically skips tests if the current backend does not support that feature [tests/e2e/sdk_compat/framework/capabilities.py:83-85](), [tests/e2e/sdk_compat/conftest.py:152-162]().

### Capability Matrix
| Capability | Description | E2B | Cube |
| :--- | :--- | :---: | :---: |
| `lifecycle` | Basic create/kill | Yes | Yes |
| `pause_resume` | Manual pause/resume API | Yes | Yes |
| `network_allow_deny` | Egress L3/L4 policy | Yes | Yes |
| `rollback_clone` | Snapshot rollback and branching | No | Yes |
| `platform_lifecycle` | Auto-pause/resume via Proxy | No | Yes |
| `host_mount` | Node-local directory mounting | No | Yes |
| `volume_plugin` | Remote volume CRUD/Mount | No | Yes |
| `auth_simple_key` | `CUBE_API_KEY` authentication | No | Yes |

**Sources:** [tests/e2e/sdk_compat/framework/capabilities.py:6-33](), [tests/e2e/sdk_compat/framework/capabilities.py:39-72]()

## Test Case Authoring

Test cases are located in `tests/e2e/sdk_compat/cases/` and categorized by domain. Authors must use the `sdk_sandbox` fixture, which provides the normalized adapter instance [tests/e2e/sdk_compat/conftest.py:146-163](), [tests/e2e/sdk_compat/docs/zh/case-authoring.md:122-139]().

### Domain Structure
*   `commands/`: Standard I/O, exit codes, and timeouts [tests/e2e/sdk_compat/pytest.ini:15-15]().
*   `lifecycle/`: Sandbox state transitions (Create, Pause, Resume, Kill) and auto-lifecycle [tests/e2e/sdk_compat/docs/test-coverage.md:28-40]().
*   `network/`: L7 egress policies, dynamic policy updates, and public ingress access [tests/e2e/sdk_compat/docs/test-coverage.md:105-144]().
*   `host_mount/`: Validation of the `host-mount` metadata extension [tests/e2e/sdk_compat/pytest.ini:20-20]().
*   `templates/`: Template CRUD, build, and alias lifecycle [tests/e2e/sdk_compat/cases/templates/test_alias.py:3-9]().
*   `volume/`: Volume Plugin CRUD and bind/unbind compatibility [tests/e2e/sdk_compat/pytest.ini:21-21]().

### Marker Usage
Tests use Pytest markers to define execution scope and requirements:
*   `@pytest.mark.smoke`: Minimum environment validation [tests/e2e/sdk_compat/pytest.ini:5-5]().
*   `@pytest.mark.sandbox_create_options(...)`: Passes specific configuration (e.g., `lifecycle`, `network`) to the sandbox creation call [tests/e2e/sdk_compat/pytest.ini:25-25]().
*   `@pytest.mark.sandbox_template_id(...)`: Overrides the default template for a specific test [tests/e2e/sdk_compat/pytest.ini:26-26]().
*   `@pytest.mark.requires_internet`: Skips the test if the runner lacks public egress [tests/e2e/sdk_compat/pytest.ini:28-28]().

**Sources:** [tests/e2e/sdk_compat/pytest.ini:4-29](), [tests/e2e/sdk_compat/conftest.py:146-162]()

## Key Test Suites

### Lifecycle & Platform Coordination
Tests in `cases/lifecycle/test_auto_lifecycle.py` validate the full platform chain: CubeProxy, Redis, `cube-lifecycle-manager`, CubeMaster, and Cubelet. They verify that sandboxes automatically pause after an idle timeout and resume when new traffic arrives [tests/e2e/sdk_compat/docs/test-coverage.md:39-40](), [tests/e2e/sdk_compat/README.md:145-157]().

### Template Alias Lifecycle
`cases/templates/test_alias.py` verifies the Cube-specific template management API. It covers:
*   **Build & Wait**: Building a template from an image and waiting for `READY` status with specific timeout scaling for parallel runs [tests/e2e/sdk_compat/cases/templates/test_alias.py:53-84]().
*   **Advanced Options**: Ensuring that `exposed_ports`, `probe_port`, and `envs` are correctly persisted in the template metadata [tests/e2e/sdk_compat/cases/templates/test_alias.py:137-185]().
*   **Dedicated Lookup**: Validating that the `/templates/aliases/:alias` endpoint rejects invalid formats [tests/e2e/sdk_compat/cases/templates/test_alias.py:194-203]().

### Network Policy & Dynamic Updates
The suite covers both create-time and runtime network isolation:
1.  **Static Policy**: `allow_out` punching through `deny_out=0.0.0.0/0` and restricted public URL access using `e2b-traffic-access-token` [tests/e2e/sdk_compat/docs/test-coverage.md:97-106]().
2.  **Dynamic Update**: In-place egress policy replacement on a running sandbox, including the re-evaluation and teardown of already-established connections [tests/e2e/sdk_compat/docs/test-coverage.md:108-129]().
3.  **DNS Learning**: CubeVS domain allow-out rules combined with DNS A-record learning [tests/e2e/sdk_compat/framework/capabilities.py:22-23]().

### Volume Plugin Compatibility
Validates the `/volumes` API for CRUD operations and binding/unbinding volumes to sandboxes. It ensures that a Volume cannot be deleted while bound and supports read-only multi-mount scenarios [tests/e2e/sdk_compat/docs/test-coverage.md:158-160]().

**Sources:** [tests/e2e/sdk_compat/docs/test-coverage.md:97-160](), [tests/e2e/sdk_compat/cases/templates/test_alias.py:137-185]()

## Code Entity Mapping

The following diagram maps the test framework's logic to the specific code entities responsible for execution.

**Framework Entity Map**
```mermaid
classDiagram
    class pytest_conftest {
        +pytest_addoption()
        +pytest_cmdline_main()
        +sdk_sandbox fixture
    }
    class SdkE2EConfig {
        +cube_api_url
        +cube_template_id
        +create_capacity_retries
    }
    class SandboxAdapter {
        <<interface>>
        +run_command()
        +run_code()
        +pause()
        +resume_or_connect()
    }
    class TracingSandboxAdapter {
        +record_operation()
        +redact_secrets()
    }
    class JsonlReporter {
        +on_test_start()
        +on_test_end()
    }

    pytest_conftest --> SdkE2EConfig : "loads .env via _load_dotenv"
    pytest_conftest --> SandboxAdapter : "creates via create_adapter_with_capacity_retry"
    SandboxAdapter <.. TracingSandboxAdapter : "wraps for telemetry"
    pytest_conftest --> JsonlReporter : "emits events to SDK_E2E_REPORT_DIR"
```
**Sources:** [tests/e2e/sdk_compat/conftest.py:40-143](), [tests/e2e/sdk_compat/adapters/base.py:13-51](), [tests/e2e/sdk_compat/framework/config.py](), [tests/e2e/sdk_compat/framework/reporting.py]()

## Running the Suite

The suite is opt-in and requires a live cluster.

### 1. Environment Configuration
Create a `.env` file in `tests/e2e/sdk_compat/` based on `env.example` [tests/e2e/sdk_compat/env.example:1-5]().
```bash
CUBE_API_URL=http://127.0.0.1:3000
CUBE_TEMPLATE_ID=tpl-xxxxxxxxxxxx
SDK_E2E_BACKENDS=cubesandbox,e2b
SDK_E2E_WORKERS=auto
```

### 2. Prepare Template
Before running live E2E tests, a Code Interpreter capable template must be prepared. This template needs to expose `envd` (port `49983`) and Jupyter/Code Interpreter (port `49999`).
```bash
cubemastercli tpl create-from-image \
  --image cube-sandbox-cn.tencentcloudcr.com/cube-sandbox/sandbox-code:latest \
  --writable-layer-size 1G \
  --expose-port 49999 \
  --expose-port 49983 \
  --probe 49999
```
The generated template ID should be used as `CUBE_TEMPLATE_ID` [tests/e2e/sdk_compat/README.md:50-61]().

### 3. Execution Commands
```bash
# Run all smoke tests against the local CubeSandbox SDK
pytest --run-e2e -m smoke

# Run dual-SDK compatibility regression for P0/P1 cases
SDK_E2E_BACKENDS=e2b,cubesandbox pytest --run-e2e -m "p0 or p1"

# Run platform lifecycle tests (requires opt-in)
export SDK_E2E_PLATFORM_LIFECYCLE=true
pytest --run-e2e cases/lifecycle/test_auto_lifecycle.py
```

### 4. Parallel Execution
The suite supports `pytest-xdist` for parallel execution. Every test provisions its own per-UUID sandbox to ensure isolation [tests/e2e/sdk_compat/conftest.py:98-100](). Template builds are throttled via `SDK_E2E_TEMPLATE_BUILD_CONCURRENCY` to prevent overloading the scheduler during parallel runs [tests/e2e/sdk_compat/env.example:94-97]().

**Sources:** [tests/e2e/sdk_compat/README.md:72-108](), [tests/e2e/sdk_compat/conftest.py:96-143](), [tests/e2e/sdk_compat/env.example:37-56]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CubeS3lvol/README.md](CubeS3lvol/README.md)
- [CubeS3lvol/make_release.sh](CubeS3lvol/make_release.sh)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol.h)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c)
- [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_xfer.c](CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_xfer.c)
- [CubeS3lvol/scripts/rcow_common.sh](CubeS3lvol/scripts/rcow_common.sh)
- [CubeS3lvol/scripts/rcow_cpumask.sh](CubeS3lvol/scripts/rcow_cpumask.sh)
- [CubeS3lvol/scripts/rcow_start.sh](CubeS3lvol/scripts/rcow_start.sh)
- [CubeS3lvol/test/README.md](CubeS3lvol/test/README.md)
- [CubeS3lvol/test/dataplane/run_activation_test.sh](CubeS3lvol/test/dataplane/run_activation_test.sh)
- [CubeS3lvol/test/dataplane/run_pending_delete_test.sh](CubeS3lvol/test/dataplane/run_pending_delete_test.sh)
- [CubeS3lvol/test/run_all.sh](CubeS3lvol/test/run_all.sh)
- [CubeS3lvol/test/tools/s3lvol_rpc.py](CubeS3lvol/test/tools/s3lvol_rpc.py)
- [CubeS3lvol/test/tools/test_tgt_cpumask.sh](CubeS3lvol/test/tools/test_tgt_cpumask.sh)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh](deploy/kubernetes/images/scripts/cube-s3lvol-entrypoint.sh)
- [docs/.vitepress/config.mjs](docs/.vitepress/config.mjs)
- [docs/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md](docs/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md)
- [docs/blog/posts/2026-08-20-lenovo-cloud-agent.md](docs/blog/posts/2026-08-20-lenovo-cloud-agent.md)
- [docs/blog/posts/2026-08-28-cubesandbox-v0.7.0-release.md](docs/blog/posts/2026-08-28-cubesandbox-v0.7.0-release.md)
- [docs/blog/posts/2026-08-28-horizon-insights.md](docs/blog/posts/2026-08-28-horizon-insights.md)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/01-agent-execution-flow.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/01-agent-execution-flow.jpg)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/02-das-distribution.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/02-das-distribution.jpg)
- [docs/blog/posts/assets/2026-08-28-horizon-insights/03-cubeegress-credential.jpg](docs/blog/posts/assets/2026-08-28-horizon-insights/03-cubeegress-credential.jpg)
- [docs/guide/bare-metal-deploy.md](docs/guide/bare-metal-deploy.md)
- [docs/guide/cross-node-snapshot.md](docs/guide/cross-node-snapshot.md)
- [docs/guide/introduction.md](docs/guide/introduction.md)
- [docs/guide/pvm-deploy.md](docs/guide/pvm-deploy.md)
- [docs/guide/quickstart.md](docs/guide/quickstart.md)
- [docs/guide/roadmap.md](docs/guide/roadmap.md)
- [docs/guide/usecases/horizon-insights.md](docs/guide/usecases/horizon-insights.md)
- [docs/guide/usecases/index.md](docs/guide/usecases/index.md)
- [docs/zh/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md](docs/zh/blog/posts/2026-07-24-cubesandbox-v0.6.0-release.md)
- [docs/zh/blog/posts/2026-08-20-lenovo-cloud-agent.md](docs/zh/blog/posts/2026-08-20-lenovo-cloud-agent.md)
- [docs/zh/blog/posts/2026-08-28-horizon-insights.md](docs/zh/blog/posts/2026-08-28-horizon-insights.md)
- [docs/zh/guide/bare-metal-deploy.md](docs/zh/guide/bare-metal-deploy.md)
- [docs/zh/guide/cross-node-snapshot.md](docs/zh/guide/cross-node-snapshot.md)
- [docs/zh/guide/introduction.md](docs/zh/guide/introduction.md)
- [docs/zh/guide/pvm-deploy.md](docs/zh/guide/pvm-deploy.md)
- [docs/zh/guide/quickstart.md](docs/zh/guide/quickstart.md)
- [docs/zh/guide/roadmap.md](docs/zh/guide/roadmap.md)
- [docs/zh/guide/usecases/index.md](docs/zh/guide/usecases/index.md)

</details>



This page provides definitions for the core technical terms, architectural components, and domain-specific concepts used throughout the CubeSandbox codebase. It serves as a reference for onboarding engineers to bridge the gap between conceptual terminology and implementation.

## Core System Components

| Term | Description | Primary Language | Implementation Pointer |
| :--- | :--- | :--- | :--- |
| **CubeAPI** | The E2B-compatible REST gateway that handles user requests, authentication, and rate limiting. | Rust | `CubeAPI/src/` [CubeAPI/src/services/sandboxes.rs:65-82]() |
| **CubeMaster** | The central cluster orchestrator responsible for scheduling sandboxes, managing node metadata, and template distribution. | Go | `CubeMaster/` [CubeMaster/pkg/templatecenter/template_image.go:5-20]() |
| **Cubelet** | The node-local agent that manages the lifecycle of sandboxes (MicroVMs), image management, and interacts with the container runtime. | Go | `Cubelet/` [Cubelet/network/plugin_tap.go:24-41]() |
| **CubeShim** | A containerd v2 shim implementation that translates OCI runtime commands into MicroVM operations. | Rust | `CubeShim/` |
| **cube-agent** | The init process (PID 1) running inside the guest MicroVM, responsible for setting up the container environment. | Rust | `agent/` |
| **CubeVS** | The eBPF-based network virtualization layer providing hardware-level isolation and egress filtering. | C / Go | `CubeNet/` [CubeNet/src/mvmtap.bpf.c:30-93]() |
| **network-agent** | A node-level service that manages host network resources (TAP devices, eBPF maps) for sandboxes. | Go | `network-agent/` |
| **cubecow** | A Copy-on-Write Rust library for XFS-reflink-backed O(1) snapshot and cloning. | Rust | [README.md:120-121]() |
| **CubeEgress** | An L7 egress policy engine (OpenResty/Lua) for credential injection and domain filtering. | Lua | [README.md:92-93]() |
| **CubeProxy** | Reverse proxy that routes SDK requests to sandboxes based on the `<port>-<sandbox_id>.<domain>` Host header format. | Lua / Nginx | [deploy/one-click/scripts/one-click/up-cube-proxy.sh:23-30]() |
| **cube-lifecycle-manager** | Coordinates auto-pause and auto-resume of idle sandboxes to optimize resource density. | Go | [deploy/one-click/scripts/one-click/up-cube-lifecycle-manager.sh:5-15]() |
| **CubeOps** | The management and operations backend for cluster-level node administration. | Go | [README.md:63-65]() |
| **CubeS3lvol** | An NVMe-over-TCP target that stores volume data in S3 object storage, enabling cross-node pause/resume and snapshots. | C | [CubeS3lvol/README.md:1-5]() |

**Sources:**
- `README.md:45-121` [README.md:45-121]()
- `CubeAPI/src/services/sandboxes.rs:65-82` [CubeAPI/src/services/sandboxes.rs:65-82]()
- `deploy/one-click/scripts/one-click/up-cube-proxy.sh:23-30` [deploy/one-click/scripts/one-click/up-cube-proxy.sh:23-30]()
- `CubeS3lvol/README.md:1-5` [CubeS3lvol/README.md:1-5]()

---

## Domain Concepts & Abbreviations

### Sandbox Lifecycle
- **Sandbox**: A secure, isolated execution environment backed by a KVM MicroVM [README.md:45]().
- **Template**: A pre-configured sandbox state created from an OCI image [docs/guide/quickstart.md:201-210]().
- **Template Alias**: A user-defined name for a template, allowing sandboxes to be created by specifying the alias instead of the full image name [README.md:79]().
- **Snapshot**: A captured state of a running sandbox (memory + disk) allowing for instant rollback or cloning [sdk/python/cubesandbox/sandbox.py:30-41]().
- **AutoPause / AutoResume**: A feature where idle sandboxes automatically suspend to disk and wake up upon the next network request [README.md:92-93]().
- **NEVER_TIMEOUT**: A sentinel value (`-1`) used to create sandboxes that do not expire due to inactivity [sdk/python/cubesandbox/sandbox.py:23](), [sdk/python/cubesandbox/sandbox.py:149-156]().

### Networking Terms
- **L7 Egress Rules**: Policies defined in `SandboxNetworkConfig` to control outbound traffic via `match` (SNI, host, path) and `action` (allow, audit, inject) [CubeMaster/pkg/templatecenter/template_image.go:200-207]().
- **Credential Injection**: The process of automatically injecting secrets (e.g., API keys) into outbound HTTPS headers so they are never visible to code inside the sandbox [README.md:106-108]().
- **Traffic Access Token**: A per-sandbox token used to authenticate requests to a sandbox's public URL when public access is restricted [sdk/python/cubesandbox/sandbox.py:164-170]().
- **ARP Proxy**: A technique used by CubeVS (`mvmtap.bpf.c`) to answer ARP requests from the sandbox with the gateway MAC address [CubeNet/src/mvmtap.bpf.c:22-30]().

### Storage Terms
- **Volume**: An E2B-compatible persistent storage unit that can be mounted into one or more sandboxes [README.md:78-79]().
- **XFS reflink**: The underlying filesystem mechanism used by CubeSandbox for O(1) space-efficient cloning [docs/guide/quickstart.md:41]().
- **lvstore**: A logical volume store managed by `s3lvol` that holds the data for volumes. It uses a WAL (Write-Ahead Log) and metadata journal. [CubeS3lvol/README.md:88-90]()
- **rcow_***: A prefix used for JSON-RPC methods exposed by the `s3lvol` block storage target, indicating operations related to Copy-on-Write volumes. Examples include `rcow_create_lvstore`, `rcow_attach_lvstore`, `rcow_create_lvol`, `rcow_create_snapshot`, etc. [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-28]()
- **WAL (Write-Ahead Log)**: A component of `s3lvol` that records all changes before they are applied to the main data store, ensuring data consistency and durability. The WAL is backed by a local `wal_bdev.img` file. [CubeS3lvol/README.md:88-90]()
- **Host Mount**: A mechanism to mount a directory from the host machine directly into a sandbox. Sandboxes with host mounts are "pinned" to their origin node and cannot be migrated cross-node. [docs/guide/cross-node-snapshot.md:74-75]()

### Virtualization & Environment
- **PVM (Pagetable-based Virtual Machine)**: A page-table-based nested virtualization framework built on top of KVM. It allows CubeSandbox to run MicroVMs on standard cloud servers where `/dev/kvm` might not be directly exposed by the cloud provider. PVM achieves this by handling privilege-level transitions and memory virtualization transparently to the host hypervisor. [docs/guide/pvm-deploy.md:20-24]()
- **envd**: A tool used in the CubeSandbox image build pipeline, particularly for creating the base sandbox image. [docs/zh/guide/quickstart.md:201-210]() (Implied by `sandbox-code` image, which is built with `envd`).

**Sources:**
- `README.md:45` [README.md:45]()
- `docs/guide/quickstart.md:201-210` [docs/guide/quickstart.md:201-210]()
- `README.md:79` [README.md:79]()
- `sdk/python/cubesandbox/sandbox.py:30-41` [sdk/python/cubesandbox/sandbox.py:30-41]()
- `README.md:92-93` [README.md:92-93]()
- `sdk/python/cubesandbox/sandbox.py:23` [sdk/python/cubesandbox/sandbox.py:23]()
- `sdk/python/cubesandbox/sandbox.py:149-156` [sdk/python/cubesandbox/sandbox.py:149-156]()
- `CubeMaster/pkg/templatecenter/template_image.go:200-207` [CubeMaster/pkg/templatecenter/template_image.go:200-207]()
- `README.md:106-108` [README.md:106-108]()
- `sdk/python/cubesandbox/sandbox.py:164-170` [sdk/python/cubesandbox/sandbox.py:164-170]()
- `docs/guide/pvm-deploy.md:20-24` [docs/guide/pvm-deploy.md:20-24]()
- `CubeNet/src/mvmtap.bpf.c:22-30` [CubeNet/src/mvmtap.bpf.c:22-30]()
- `README.md:78-79` [README.md:78-79]()
- `docs/guide/quickstart.md:41` [docs/guide/quickstart.md:41]()
- `CubeS3lvol/README.md:88-90` [CubeS3lvol/README.md:88-90]()
- `CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-28` [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-28]()
- `docs/guide/cross-node-snapshot.md:74-75` [docs/guide/cross-node-snapshot.md:74-75]()

---

## Technical Mapping: Logic to Code

The following diagrams illustrate how high-level system concepts map to specific code entities and data structures.

### Diagram 1: Sandbox Template Creation Flow
This diagram shows how a user request to create a template from an OCI image is handled by CubeMaster's Template Center.

```mermaid
graph TD
    subgraph "Client_Space"
        CLI["cubemastercli tpl create-from-image"]
    end

    subgraph "CubeMaster_Internal"
        TC["templatecenter::normalizeTemplateImageRequest"]
        Req["types::CreateTemplateFromImageReq"]
        Store["templatecenter::Store"]
    end

    subgraph "Data_Entities"
        M_Tpl["models::Template"]
        M_Job["models::TemplateJob"]
    end

    CLI -- "Sends gRPC/REST" --> Req
    Req -- "Validated by" --> TC
    TC -- "Persisted via" --> Store
    Store -- "Creates" --> M_Tpl
    Store -- "Triggers" --> M_Job
```
**Sources:**
- `CubeMaster/pkg/templatecenter/template_image.go:5-20` [CubeMaster/pkg/templatecenter/template_image.go:5-20]()
- `CubeMaster/pkg/templatecenter/template_image_test.go:34-59` [CubeMaster/pkg/templatecenter/template_image_test.go:34-59]()

### Diagram 2: SDK to API Interaction
Mapping the Python SDK methods to the corresponding CubeAPI REST endpoints and internal execution flow.

```mermaid
graph LR
    subgraph "Python_SDK"
        SBC["Sandbox.create()"]
        SBT["Sandbox.create(template='...')"]
        SBA["Sandbox.create(envs={...})"]
    end

    subgraph "CubeAPI_Endpoints"
        R_POST_SB["POST /sandboxes"]
    end

    subgraph "SDK_Internal_Mapping"
        M_Data["SANDBOX_DATA"]
        M_Cfg["Config"]
    end

    SBC -- "Constructs" --> M_Data
    SBT -- "Populates templateID" --> R_POST_SB
    SBA -- "Populates envVars" --> R_POST_SB
    R_POST_SB -- "Uses" --> M_Cfg
```
**Sources:**
- `sdk/python/tests/test_sandbox.py:116-168` [sdk/python/tests/test_sandbox.py:116-168]()
- `sdk/python/cubesandbox/sandbox.py:185-210` [sdk/python/cubesandbox/sandbox.py:185-210]()

### Diagram 3: CubeS3lvol RPC Interaction
This diagram illustrates how `rcow_*` JSON-RPC calls interact with the `s3lvol` module to manage logical volumes and snapshots.

```mermaid
graph TD
    subgraph "Client_Side"
        CLI_RPC["s3lvol_rpc.py (Python client)"]
        RCOW_START["rcow_start.sh (Shell script)"]
    end

    subgraph "CubeS3lvol_Target"
        S3LVOL_TGT["bin/s3lvol_tgt (SPDK application)"]
        RPC_HANDLER["vbdev_s3lvol_rpc.c (JSON-RPC handler)"]
        LVSTORE_MOD["vbdev_s3lvol_lvstore.c (lvstore operations)"]
        LVOL_MOD["vbdev_s3lvol_lvol.c (lvol operations)"]
        S3_EXPORT["s3_export.h (S3 export logic)"]
    end

    CLI_RPC -- "Calls rcow_create_lvstore" --> S3LVOL_TGT
    RCOW_START -- "Calls rcow_attach_lvstore" --> S3LVOL_TGT
    S3LVOL_TGT -- "Dispatches to" --> RPC_HANDLER
    RPC_HANDLER -- "Invokes lvstore ops" --> LVSTORE_MOD
    RPC_HANDLER -- "Invokes lvol ops" --> LVOL_MOD
    LVOL_MOD -- "Uses for S3 interaction" --> S3_EXPORT
```
**Sources:**
- `CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-28` [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_rpc.c:21-28]()
- `CubeS3lvol/scripts/rcow_start.sh` [CubeS3lvol/scripts/rcow_start.sh]()
- `CubeS3lvol/test/tools/s3lvol_rpc.py` [CubeS3lvol/test/tools/s3lvol_rpc.py]()
- `CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c` [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_lvstore.c]()
- `CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c` [CubeS3lvol/module/bdev/s3lvol/vbdev_s3lvol_exports.c]()

---

## Infrastructure & Tooling Definitions

### Build System
- **vmlinux**: The Linux kernel binary. CubeSandbox uses a custom build pipeline to produce optimized kernels for MicroVMs [deploy/one-click/README.md:48-58]().
- **cubemastercli**: The command-line tool for administrative tasks such as creating templates from OCI images [docs/guide/quickstart.md:205-211]().
- **cube-init**: The lightweight guest PID 1 binary that bootstraps the VM environment [deploy/one-click/README.md:31]().

### Deployment & CI
- **One-Click Install**: The `online-install.sh` script that automates the deployment of the entire stack on a single node [docs/guide/quickstart.md:176-188]().
- **Terraform Deployer**: A tool for provisioning production-grade CubeSandbox clusters on Tencent Cloud (TKE + CVM) [deploy/one-click/terraform/tencentcloud/create.sh:3-26]().
- **PVM Host Kernel**: A specific kernel version (`*.cubesandbox.pvm.host*`) required to run CubeSandbox on standard cloud VMs that do not support nested virtualization. This kernel includes the `kvm_pvm` module. [docs/guide/quickstart.md:73-80](), [docs/guide/pvm-deploy.md:149-151]()

**Sources:**
- `docs/guide/quickstart.md:17-190` [docs/guide/quickstart.md:17-190]()
- `deploy/one-click/README.md:31-67` [deploy/one-click/README.md:31-67]()
- `deploy/one-click/terraform/tencentcloud/create.sh:3-26` [deploy/one-click/terraform/tencentcloud/create.sh:3-26]()
- `docs/guide/pvm-deploy.md:149-151` [docs/guide/pvm-deploy.md:149-151]()