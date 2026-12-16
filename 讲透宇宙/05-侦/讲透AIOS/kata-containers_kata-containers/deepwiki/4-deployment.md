<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 4 Deployment · fetched 2026-11-16 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Documentation-Requirements.md](docs/Documentation-Requirements.md)
- [docs/helm-configuration.md](docs/helm-configuration.md)
- [docs/runtime-configuration.md](docs/runtime-configuration.md)
- [mkdocs.yaml](mkdocs.yaml)
- [tests/functional/kata-deploy/kata-deploy-scheduling.bats](tests/functional/kata-deploy/kata-deploy-scheduling.bats)
- [tools/packaging/kata-deploy/binary/Cargo.toml](tools/packaging/kata-deploy/binary/Cargo.toml)
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs](tools/packaging/kata-deploy/binary/src/artifacts/install.rs)
- [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs](tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs)
- [tools/packaging/kata-deploy/binary/src/config.rs](tools/packaging/kata-deploy/binary/src/config.rs)
- [tools/packaging/kata-deploy/binary/src/main.rs](tools/packaging/kata-deploy/binary/src/main.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/containerd.rs](tools/packaging/kata-deploy/binary/src/runtime/containerd.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/crio.rs](tools/packaging/kata-deploy/binary/src/runtime/crio.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs](tools/packaging/kata-deploy/binary/src/runtime/lifecycle.rs)
- [tools/packaging/kata-deploy/binary/src/runtime/manager.rs](tools/packaging/kata-deploy/binary/src/runtime/manager.rs)
- [tools/packaging/kata-deploy/binary/src/utils/dbus.rs](tools/packaging/kata-deploy/binary/src/utils/dbus.rs)
- [tools/packaging/kata-deploy/binary/src/utils/logging.rs](tools/packaging/kata-deploy/binary/src/utils/logging.rs)
- [tools/packaging/kata-deploy/binary/src/utils/mod.rs](tools/packaging/kata-deploy/binary/src/utils/mod.rs)
- [tools/packaging/kata-deploy/binary/src/utils/system.rs](tools/packaging/kata-deploy/binary/src/utils/system.rs)
- [tools/packaging/kata-deploy/binary/src/utils/systemd.rs](tools/packaging/kata-deploy/binary/src/utils/systemd.rs)
- [tools/packaging/kata-deploy/binary/src/utils/toml.rs](tools/packaging/kata-deploy/binary/src/utils/toml.rs)
- [tools/packaging/kata-deploy/binary/src/utils/yaml.rs](tools/packaging/kata-deploy/binary/src/utils/yaml.rs)
- [tools/packaging/kata-deploy/helm-chart/README.md](tools/packaging/kata-deploy/helm-chart/README.md)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-monitor.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml)

</details>



This page provides a high-level overview of how Kata Containers is deployed in container environments, primarily focusing on Kubernetes. It covers the deployment architecture, supported distributions, and the mechanisms used to integrate Kata as a secure container runtime.

## Deployment Architecture

Kata Containers is typically deployed as a set of artifacts (binaries, kernels, and VM images) on Kubernetes worker nodes. The deployment process automates the installation of these artifacts and the configuration of the host's Container Runtime Interface (CRI) shim (e.g., containerd or CRI-O).

### From Code to Cluster

The following diagram illustrates how the deployment entities defined in the codebase translate to a running environment.

**Diagram: Deployment Entity Mapping**

```mermaid
flowchart TD
    subgraph "Codebase Entities"
        HelmChart["Helm Chart\ntools/packaging/kata-deploy/helm-chart/"]
        DaemonSetTemplate["DaemonSet Template\ntools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml"]
        RuntimeClassTemplate["RuntimeClass Template\ntools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml"]
        KataDeployBinary["kata-deploy Rust Binary\ntools/packaging/kata-deploy/binary/src/main.rs"]
    end

    subgraph "Kubernetes Control Plane"
        RuntimeClassObjects["RuntimeClass Objects\n(kata-qemu, kata-clh, etc.)"]
    end

    subgraph "Worker Node"
        subgraph "Host OS"
            CRIRuntime["CRI Runtime\n(containerd/CRI-O)"]
            Kubelet["Kubelet"]
            KataInstallDir["/opt/kata/\n(binaries, kernels, images)"]
            CRIConfig["CRI Runtime Configuration\n(e.g., /etc/containerd/config.toml)"]
        end
        
        subgraph "Kata Sandbox"
            KataShim["kata-shim-v2"]
            Hypervisor["Hypervisor (VMM)"]
            GuestVM["Guest VM"]
        end
    end

    HelmChart -->|renders| DaemonSetTemplate
    HelmChart -->|renders| RuntimeClassTemplate
    DaemonSetTemplate -->|deploys DaemonSet running| KataDeployBinary
    KataDeployBinary -->|installs artifacts to| KataInstallDir
    KataDeployBinary -->|configures| CRIConfig
    RuntimeClassTemplate -->|creates| RuntimeClassObjects
    Kubelet -->|references| RuntimeClassObjects
    Kubelet -->|calls| CRIRuntime
    CRIRuntime -->|executes| KataShim
    KataShim -->|launches| Hypervisor
    Hypervisor -->|runs| GuestVM
```

Sources:
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/kata-deploy.yaml:21-140]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:5-56]()
- [tools/packaging/kata-deploy/binary/src/main.rs:55-97]()
- [tools/packaging/kata-deploy/binary/src/config.rs:131-131]()

## kata-deploy System

The `kata-deploy` system is the primary vehicle for installing Kata Containers into an existing Kubernetes cluster. It is delivered as a container image containing all necessary Kata components (shims, hypervisors, kernels, and rootfs) and a Rust binary installer.

Key features include:
- **Deployment Modes**: Supports both a long-running `DaemonSet` (default) and a `Job`-based deployment mode. The `DaemonSet` installs Kata on every matching node and reverts it on pod termination [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:1-4](). The `Job` mode uses a dispatcher to create per-node install Jobs, with no always-on component after installation [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml:4-10]().
- **Multi-Arch Support**: Supports `amd64`, `arm64`, `s390x`, and `ppc64le` [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl:210-213]() based on the `shims.supportedArches` configuration.
- **Rust Binary Installer**: The core logic for installing, configuring, and cleaning up Kata artifacts on the host is implemented in the `kata-deploy` Rust binary [tools/packaging/kata-deploy/binary/src/main.rs:10-11](). This binary handles artifact extraction, permission setting, and CRI runtime configuration [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:81-129]().
- **Helm Chart**: The deployment is orchestrated via a Helm chart, which allows for extensive configuration of shims, custom runtimes, snapshotters, and Kubernetes distribution specifics [tools/packaging/kata-deploy/helm-chart/README.md:3]().

For details on the installer binary, Helm chart configuration, and artifact management, see [kata-deploy System](#4.1).

## Kubernetes Integration

Kata Containers integrates with Kubernetes via the standard `RuntimeClass` resource. This allows users to specify `runtimeClassName: kata-qemu` (or other variants) in their Pod spec to opt-in to hardware-virtualized isolation.

### Runtime Configuration Highlights
- **RuntimeClasses**: `kata-deploy` automatically creates `RuntimeClass` objects for each enabled shim, including default overheads for CPU and memory [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml:48-87]().
- **CRI Configuration**: The `kata-deploy` binary modifies the `containerd` or `CRI-O` configuration to register Kata runtime handlers. It supports various Kubernetes distributions like K3s, RKE2, k0s, and MicroK8s, adapting to their specific configuration paths and formats [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/_helpers.tpl:58-90]().
- **Snapshotters**: Integration with snapshotters like `nydus` and `erofs` is supported to optimize image pulling and storage for Kata Containers. This includes setting up proxy plugins and configuring their behavior [tools/packaging/kata-deploy/binary/src/config.rs:23-24](). The `configure_erofs_snapshotter` function [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs:27-161]() and `configure_nydus_snapshotter` function [tools/packaging/kata-deploy/binary/src/artifacts/snapshotters.rs:164-170]() handle the specific configuration for these snapshotters.
- **Custom Runtimes**: The Helm chart allows defining custom runtime configurations by overlaying existing shim configurations with user-provided settings, including custom `RuntimeClass` definitions and CRI-specific options [docs/helm-configuration.md:81-114]().

For details on configuring specific Kubernetes distributions (K3s, RKE2, MicroK8s) and snapshotter integration, see [Kubernetes Integration](#4.2).

## Supported Hypervisors and Shims

The deployment system allows enabling or disabling specific hypervisor backends. The following diagram illustrates the relationship between the `kata-deploy` binary, the configured shims, and the underlying hypervisors.

**Diagram: Shim to Hypervisor Mapping**

```mermaid
graph TD
    KD_Binary["kata-deploy Binary\n(tools/packaging/kata-deploy/binary/src/artifacts/install.rs)"]
    
    subgraph "Configured Shims (config.shims_for_arch)"
        ShimQEMU["qemu"]
        ShimCLH["clh"]
        ShimDragonball["dragonball"]
        ShimFC["fc"]
        ShimQEMURS["qemu-runtime-rs"]
        ShimQEMUNvidiaGPU["qemu-nvidia-gpu"]
        ShimQEMUNvidiaGPUSNP["qemu-nvidia-gpu-snp"]
        ShimQEMUNvidiaGPUTDX["qemu-nvidia-gpu-tdx"]
    end

    subgraph "Hypervisors"
        QEMU["QEMU"]
        CloudHypervisor["Cloud Hypervisor (CLH)"]
        Dragonball["Dragonball"]
        Firecracker["Firecracker (FC)"]
    end

    KD_Binary -->|configures| ShimQEMU
    KD_Binary -->|configures| ShimCLH
    KD_Binary -->|configures| ShimDragonball
    KD_Binary -->|configures| ShimFC
    KD_Binary -->|configures| ShimQEMURS
    KD_Binary -->|configures| ShimQEMUNvidiaGPU
    KD_Binary -->|configures| ShimQEMUNvidiaGPUSNP
    KD_Binary -->|configures| ShimQEMUNvidiaGPUTDX

    ShimQEMU -->|uses| QEMU
    ShimCLH -->|uses| CloudHypervisor
    ShimDragonball -->|uses| Dragonball
    ShimFC -->|uses| Firecracker
    ShimQEMURS -->|uses| QEMU
    ShimQEMUNvidiaGPU -->|uses| QEMU
    ShimQEMUNvidiaGPUSNP -->|uses| QEMU
    ShimQEMUNvidiaGPUTDX -->|uses| QEMU
```

The `kata-deploy` binary determines the hypervisor name from the shim name using `get_hypervisor_name()` [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:63-79]().

| Shim Name | Hypervisor / VMM | Primary Use Case |
| :--- | :--- | :--- |
| `qemu` | QEMU | General purpose, high compatibility [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:31]() |
| `clh` | Cloud Hypervisor | Modern, Rust-based VMM [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:22]() |
| `dragonball` | Dragonball | Built-in Kata VMM [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:28]() |
| `fc`, `firecracker` | Firecracker | Serverless, microVM workloads [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:29]() |
| `qemu-runtime-rs` | QEMU | Rust-based runtime implementation [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:43]() |
| `qemu-nvidia-gpu` | QEMU | NVIDIA GPU support [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:36]() |
| `qemu-nvidia-gpu-snp` | QEMU | NVIDIA GPU with AMD SEV-SNP Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:39]() |
| `qemu-nvidia-gpu-tdx` | QEMU | NVIDIA GPU with Intel TDX Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:41]() |
| `qemu-se` | QEMU | IBM Secure Execution / SEL Confidential Computing [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:44]() |

Sources:
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:21-50]()
- [tools/packaging/kata-deploy/binary/src/artifacts/install.rs:63-79]()
- [docs/helm-configuration.md:60-70]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-gpu.values.yaml:44-156]()
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-tee.values.yaml]()

---

