<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · page 6 Glossary · fetched 2026-11-13 -->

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