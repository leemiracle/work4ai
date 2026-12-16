<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/Toolchain-Guidance.md](docs/Toolchain-Guidance.md)
- [docs/how-to/how-to-set-sandbox-config-kata.md](docs/how-to/how-to-set-sandbox-config-kata.md)
- [docs/quick-start-guide.md](docs/quick-start-guide.md)
- [src/agent/Cargo.toml](src/agent/Cargo.toml)
- [src/agent/rustjail/Cargo.toml](src/agent/rustjail/Cargo.toml)
- [src/agent/rustjail/src/container.rs](src/agent/rustjail/src/container.rs)
- [src/agent/rustjail/src/lib.rs](src/agent/rustjail/src/lib.rs)
- [src/agent/rustjail/src/mount.rs](src/agent/rustjail/src/mount.rs)
- [src/agent/rustjail/src/process.rs](src/agent/rustjail/src/process.rs)
- [src/agent/rustjail/src/validator.rs](src/agent/rustjail/src/validator.rs)
- [src/agent/src/config.rs](src/agent/src/config.rs)
- [src/agent/src/main.rs](src/agent/src/main.rs)
- [src/agent/src/mount.rs](src/agent/src/mount.rs)
- [src/agent/src/namespace.rs](src/agent/src/namespace.rs)
- [src/agent/src/netlink.rs](src/agent/src/netlink.rs)
- [src/agent/src/rpc.rs](src/agent/src/rpc.rs)
- [src/agent/src/sandbox.rs](src/agent/src/sandbox.rs)
- [src/agent/src/signal.rs](src/agent/src/signal.rs)
- [src/agent/src/uevent.rs](src/agent/src/uevent.rs)
- [src/runtime-rs/README.md](src/runtime-rs/README.md)
- [src/runtime-rs/crates/hypervisor/src/ch/mod.rs](src/runtime-rs/crates/hypervisor/src/ch/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs](src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs](src/runtime-rs/crates/hypervisor/src/dragonball/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/lib.rs](src/runtime-rs/crates/hypervisor/src/lib.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs](src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/inner.rs](src/runtime-rs/crates/hypervisor/src/qemu/inner.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/mod.rs](src/runtime-rs/crates/hypervisor/src/qemu/mod.rs)
- [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs](src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs)
- [src/runtime-rs/crates/hypervisor/src/utils.rs](src/runtime-rs/crates/hypervisor/src/utils.rs)
- [src/runtime-rs/crates/runtimes/common/src/message.rs](src/runtime-rs/crates/runtimes/common/src/message.rs)
- [src/runtime-rs/crates/runtimes/src/manager.rs](src/runtime-rs/crates/runtimes/src/manager.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/lib.rs](src/runtime-rs/crates/runtimes/virt_container/src/lib.rs)
- [src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs](src/runtime-rs/crates/runtimes/virt_container/src/sandbox.rs)
- [src/runtime-rs/crates/shim-ctl/README.md](src/runtime-rs/crates/shim-ctl/README.md)
- [src/runtime-rs/docs/images/crate-overview.drawio](src/runtime-rs/docs/images/crate-overview.drawio)
- [src/runtime-rs/docs/images/crate-overview.svg](src/runtime-rs/docs/images/crate-overview.svg)
- [src/runtime/pkg/katautils/config-settings.go.in](src/runtime/pkg/katautils/config-settings.go.in)
- [src/runtime/pkg/katautils/config.go](src/runtime/pkg/katautils/config.go)
- [src/runtime/pkg/katautils/config_test.go](src/runtime/pkg/katautils/config_test.go)
- [src/runtime/pkg/oci/utils.go](src/runtime/pkg/oci/utils.go)
- [src/runtime/pkg/oci/utils_test.go](src/runtime/pkg/oci/utils_test.go)
- [src/runtime/virtcontainers/clh.go](src/runtime/virtcontainers/clh.go)
- [src/runtime/virtcontainers/clh_test.go](src/runtime/virtcontainers/clh_test.go)
- [src/runtime/virtcontainers/documentation/api/1.0/api.md](src/runtime/virtcontainers/documentation/api/1.0/api.md)
- [src/runtime/virtcontainers/fc.go](src/runtime/virtcontainers/fc.go)
- [src/runtime/virtcontainers/hypervisor.go](src/runtime/virtcontainers/hypervisor.go)
- [src/runtime/virtcontainers/mock_hypervisor.go](src/runtime/virtcontainers/mock_hypervisor.go)
- [src/runtime/virtcontainers/mock_hypervisor_test.go](src/runtime/virtcontainers/mock_hypervisor_test.go)
- [src/runtime/virtcontainers/persist.go](src/runtime/virtcontainers/persist.go)
- [src/runtime/virtcontainers/persist/api/config.go](src/runtime/virtcontainers/persist/api/config.go)
- [src/runtime/virtcontainers/pkg/annotations/annotations.go](src/runtime/virtcontainers/pkg/annotations/annotations.go)
- [src/runtime/virtcontainers/qemu.go](src/runtime/virtcontainers/qemu.go)
- [src/runtime/virtcontainers/vm.go](src/runtime/virtcontainers/vm.go)
- [src/tools/genpolicy/Cargo.toml](src/tools/genpolicy/Cargo.toml)
- [src/tools/genpolicy/Makefile](src/tools/genpolicy/Makefile)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-cbl-mariner-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-aks-drop-in.json)
- [src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json](src/tools/genpolicy/drop-in-examples/10-non-coco-drop-in.json)
- [src/tools/genpolicy/genpolicy-settings.json](src/tools/genpolicy/genpolicy-settings.json)
- [src/tools/genpolicy/rules.rego](src/tools/genpolicy/rules.rego)
- [src/tools/genpolicy/src/lib.rs](src/tools/genpolicy/src/lib.rs)
- [src/tools/genpolicy/src/main.rs](src/tools/genpolicy/src/main.rs)
- [src/tools/genpolicy/src/mount_and_storage.rs](src/tools/genpolicy/src/mount_and_storage.rs)
- [src/tools/genpolicy/src/policy.rs](src/tools/genpolicy/src/policy.rs)
- [src/tools/genpolicy/src/registry.rs](src/tools/genpolicy/src/registry.rs)
- [src/tools/genpolicy/src/registry_containerd.rs](src/tools/genpolicy/src/registry_containerd.rs)
- [src/tools/genpolicy/src/settings.rs](src/tools/genpolicy/src/settings.rs)
- [src/tools/genpolicy/src/utils.rs](src/tools/genpolicy/src/utils.rs)
- [src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json](src/tools/genpolicy/tests/policy/testdata/createcontainer/security_context/fsgroup/testcases.json)
- [tests/README.md](tests/README.md)
- [tools/osbuilder/image-builder/Dockerfile](tools/osbuilder/image-builder/Dockerfile)
- [tools/osbuilder/image-builder/image_builder.sh](tools/osbuilder/image-builder/image_builder.sh)
- [tools/osbuilder/initrd-builder/initrd_builder.sh](tools/osbuilder/initrd-builder/initrd_builder.sh)
- [tools/osbuilder/rootfs-builder/alpine/Dockerfile.in](tools/osbuilder/rootfs-builder/alpine/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/centos/Dockerfile.in](tools/osbuilder/rootfs-builder/centos/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/debian/Dockerfile.in](tools/osbuilder/rootfs-builder/debian/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in](tools/osbuilder/rootfs-builder/nvidia/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_chroot.sh)
- [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh](tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh)
- [tools/osbuilder/rootfs-builder/rootfs.sh](tools/osbuilder/rootfs-builder/rootfs.sh)
- [tools/osbuilder/rootfs-builder/template/Dockerfile.template](tools/osbuilder/rootfs-builder/template/Dockerfile.template)
- [tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in](tools/osbuilder/rootfs-builder/ubuntu/Dockerfile.in)
- [tools/osbuilder/rootfs-builder/ubuntu/config.sh](tools/osbuilder/rootfs-builder/ubuntu/config.sh)
- [tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh](tools/osbuilder/rootfs-builder/ubuntu/rootfs_lib.sh)
- [tools/osbuilder/scripts/lib.sh](tools/osbuilder/scripts/lib.sh)
- [tools/packaging/guest-image/build_image.sh](tools/packaging/guest-image/build_image.sh)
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
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/values.yaml)
- [tools/packaging/kata-deploy/local-build/Makefile](tools/packaging/kata-deploy/local-build/Makefile)
- [tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile](tools/packaging/kata-deploy/local-build/dockerbuild/Dockerfile)
- [tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh](tools/packaging/kata-deploy/local-build/dockerbuild/install_oras.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries-in-docker.sh)
- [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh](tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh)
- [tools/packaging/kernel/build-kernel.sh](tools/packaging/kernel/build-kernel.sh)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.arm64.conf.in)
- [tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in](tools/packaging/kernel/configs/fragments/gpu/nvidia.x86_64.conf.in)
- [tools/packaging/kernel/kata_config_version](tools/packaging/kernel/kata_config_version)
- [tools/packaging/kernel/patches/5.16.x/no_patches.txt](tools/packaging/kernel/patches/5.16.x/no_patches.txt)
- [tools/packaging/static-build/kernel/Dockerfile](tools/packaging/static-build/kernel/Dockerfile)
- [tools/packaging/static-build/kernel/build.sh](tools/packaging/static-build/kernel/build.sh)
- [tools/packaging/static-build/kernel/install_yq.sh](tools/packaging/static-build/kernel/install_yq.sh)
- [tools/packaging/static-build/shim-v2/build.sh](tools/packaging/static-build/shim-v2/build.sh)
- [versions.yaml](versions.yaml)

</details>





This glossary defines technical terms, jargon, and domain-specific concepts used throughout the Kata Containers codebase. It provides mapping between high-level architectural concepts and the specific Rust and Go entities that implement them.

## Core Concepts

### Sandbox
The top-level execution environment in Kata. In Kubernetes terms, this corresponds to a Pod. It encapsulates one or more containers, a dedicated kernel, and a set of shared namespaces (Network, IPC, UTS).

*   **Go Implementation**: Represented by the `Sandbox` struct in [src/runtime/virtcontainers/hypervisor.go:105-113](). It manages the lifecycle of the VM and the containers within it.
*   **Agent Implementation**: Represented by the `Sandbox` struct in [src/agent/src/sandbox.rs:115-139](). It tracks guest-side resources like mounts, network interfaces, and container processes.

### Agent (kata-agent)
A process running inside the guest VM responsible for managing the container lifecycle and guest environment. It communicates with the host via a `ttrpc` or `gRPC` channel over `vsock`.

*   **Entry Point**: [src/agent/src/main.rs:187-236]() (`real_main`).
*   **Service Definition**: The `AgentService` handles incoming RPC requests from the runtime [src/agent/src/rpc.rs:191-195]().

### Rustjail
A library within the `kata-agent` that handles the low-level Linux container operations (namespaces, cgroups, capabilities) inside the guest VM. It is Kata's equivalent to `runc` but implemented in Rust.

*   **Container Logic**: Managed by `LinuxContainer` [src/agent/rustjail/src/container.rs:32]().
*   **Process Management**: Handled by the `Process` struct [src/agent/rustjail/src/process.rs:34]().

### Hypervisor
The component on the host that creates and manages the Virtual Machine. Kata supports multiple hypervisors including QEMU, Cloud Hypervisor, and Dragonball.

*   **QEMU Generator**: Logic for building QEMU command lines is located in [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:53-60]().
*   **Cloud Hypervisor**: Implemented by the `cloudHypervisor` struct [src/runtime/virtcontainers/clh.go:95]().
*   **Dragonball**: Implemented by the `Dragonball` struct [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs:40]().

Sources: [src/runtime/virtcontainers/hypervisor.go:105-113](), [src/agent/src/sandbox.rs:115-139](), [src/agent/src/main.rs:187-236](), [src/agent/src/rpc.rs:191-195](), [src/agent/rustjail/src/container.rs:32](), [src/agent/rustjail/src/process.rs:34](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:53-60](), [src/runtime/virtcontainers/clh.go:95](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs:40]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vsock** | Virtual Socket used for communication between the host and the guest VM. | [src/agent/src/main.rs:28-29]() |
| **ttrpc** | A lightweight GRPC-like protocol used for low-memory environments. | [src/agent/Cargo.toml:13]() |
| **OCI Spec** | Open Container Initiative runtime specification defining how containers should behave. | [src/agent/rustjail/src/container.rs:8-10]() |
| **Rootfs** | The guest operating system image that the VM boots into. | [src/agent/src/mount.rs:23]() |
| **Guest Pull** | The process of pulling container images directly inside the guest VM (used in Confidential Containers). | [tests/integration/kubernetes/k8s-guest-pull-image.bats]() |
| **Dragonball** | Kata's built-in VMM (Virtual Machine Monitor) implemented as a library. | [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs]() |
| **QMP** | QEMU Machine Protocol, a JSON-based protocol for controlling QEMU. | [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs:11]() |
| **Virtio-fs** | A shared file system that allows the guest to access files on the host. | [src/runtime/virtcontainers/qemu.go:98]() |
| **Jailer** | A process that isolates the hypervisor process from the host system. | [src/runtime/pkg/katautils/config.go:86]() |
| **RuntimeClass** | Kubernetes resource used to select the container runtime configuration. | [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml]() |
| **`versions.yaml`** | A central configuration file that specifies the versions of various components (hypervisors, kernels, images) used in Kata Containers builds. | [versions.yaml:7-34]() |
| **`kata-deploy-binaries.sh`** | A script used in the Kata Containers release process to create a tarball containing static binaries for various components. | [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:113-165]() |
| **`kata_config_version`** | A file specifying the version of the Kata kernel configuration. | [tools/packaging/kernel/kata_config_version:1]()

Sources: [src/agent/src/main.rs:28-29](), [src/agent/Cargo.toml:13](), [src/agent/rustjail/src/container.rs:8-10](), [src/agent/src/mount.rs:23](), [tests/integration/kubernetes/k8s-guest-pull-image.bats](), [src/runtime-rs/crates/hypervisor/src/dragonball/inner.rs](), [src/runtime-rs/crates/hypervisor/src/qemu/qmp.rs:11](), [src/runtime/virtcontainers/qemu.go:98](), [src/runtime/pkg/katautils/config.go:86](), [tools/packaging/kata-deploy/helm-chart/kata-deploy/templates/runtimeclasses.yaml](), [versions.yaml:7-34](), [tools/packaging/kata-deploy/local-build/kata-deploy-binaries.sh:113-165](), [tools/packaging/kernel/kata_config_version:1]()

---

## Component Interaction Diagrams

### Runtime to Agent Communication Flow
This diagram shows how a "Natural Language" request to start a container translates into specific code entities across the Host/Guest boundary.

Title: Container Creation Flow
```mermaid
graph TD
    subgraph Host_Space ["Host (Runtime-RS / Go)"]
        A["StartContainer Request"] --> B["virtcontainers.Sandbox"]
        B --> C["kata_agent.go: StartContainer"]
        C -- "ttrpc over vsock" --> D["Guest Boundary"]
    end

    subgraph Guest_Space ["Guest (kata-agent)"]
        D --> E["rpc.rs: AgentService.start_container"]
        E --> F["sandbox.rs: Sandbox.containers.get()"]
        F --> G["rustjail.LinuxContainer: start()"]
    end
```
Sources: [src/runtime/virtcontainers/hypervisor.go:105-113](), [src/runtime/virtcontainers/qemu.go:95](), [src/agent/src/rpc.rs:191-195](), [src/agent/src/sandbox.rs:115-139](), [src/agent/rustjail/src/container.rs:32]()

### Resource Management Entities
Mapping of system resources to the internal code structures that manage them.

Title: Code Entities for Resource Management
```mermaid
graph LR
    subgraph Storage ["Storage & Mounts"]
        S1["StorageState"] --> S2["src/agent/src/sandbox.rs"]
        M1["InitMount"] --> M2["src/agent/src/mount.rs"]
    end

    subgraph Networking ["Networking"]
        N1["Network"] --> N2["src/agent/src/network.rs"]
        H1["Handle (rtnetlink)"] --> H2["src/agent/src/netlink.rs"]
    end

    subgraph Compute ["CPU & Memory"]
        C1["Smp (QEMU)"] --> C2["src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs"]
        P1["Process"] --> P2["src/agent/rustjail/src/process.rs"]
    end
```
Sources: [src/agent/src/sandbox.rs:65-74](), [src/agent/src/mount.rs:26-31](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:153-155](), [src/agent/src/sandbox.rs:120](), [src/agent/src/netlink.rs:11](), [src/agent/rustjail/src/process.rs:34]()

---

## Domain Concepts

### Confidential Containers (CoCo)
A security feature set where the guest VM is encrypted and isolated from the host.
*   **Attestation Agent (AA)**: Manages hardware evidence and secret retrieval. Path: `/usr/local/bin/attestation-agent` [src/agent/src/main.rs:103](). Configuration path: `AA_CONFIG_PATH` [src/agent/src/main.rs:25]().
*   **Confidential Data Hub (CDH)**: Orchestrates storage and resource decryption. Path: `/usr/local/bin/confidential-data-hub` [src/agent/src/main.rs:108](). Configuration path: `CDH_CONFIG_PATH` [src/agent/src/main.rs:25]().
*   **Policy Enforcement**: The agent can enforce OPA policies to restrict what actions the runtime can perform inside the guest [src/agent/src/rpc.rs:101-102](). This feature is enabled by the `agent-policy` cargo feature [src/agent/Cargo.toml:109](). The `genpolicy` tool is used to generate these policies [src/tools/genpolicy/src/policy.rs:19]().
*   **SNP Guest Policy**: Configuration for AMD SEV-SNP guest policy [src/runtime/pkg/katautils/config.go:112]().
*   **TDX Quote Generation Service**: Port for Intel TDX Quote Generation Service [src/runtime/pkg/katautils/config.go:98]().

### Guest Image Building (osbuilder)
The process of creating the root filesystem (`rootfs`) and kernel used by the VM.
*   **`osbuilder`**: The tool used to create rootfs and initrd images [README.md:139]().
*   **`rootfs.sh`**: The main script for building and setting up a rootfs directory based on a specified OS distribution [tools/osbuilder/rootfs-builder/rootfs.sh:147]().
*   **Mounting Logic**: The agent performs a set of "base mounts" (proc, sys, dev) during its init phase [src/agent/src/mount.rs:56-64]().
*   **`INIT_ROOTFS_MOUNTS`**: Defines the initial mounts for the guest rootfs [src/agent/src/mount.rs:56-64]().
*   **NVIDIA GPU Rootfs**: Specific build variants for NVIDIA GPU support are handled by `nvidia_rootfs.sh` [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:78]().

### VMM (Virtual Machine Monitor)
The layer that interfaces with the host kernel (KVM) to run the VM.
*   **QMP (QEMU Machine Protocol)**: The JSON-based protocol used to control QEMU [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:34](). The socket path is defined by `QMP_SOCKET_FILE` [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:36]().
*   **Vhost-user**: A protocol for offloading virtio device processing to a separate process (e.g., `virtiofsd`).
*   **`HypervisorConfig`**: General configuration for hypervisors [src/libs/kata-types/src/config/hypervisor/mod.rs:11]().
*   **`QemuState`**: Stores the state of a QEMU VM [src/runtime/virtcontainers/qemu.go:80-91]().
*   **`clhClient`**: Interface for the Cloud Hypervisor API client [src/runtime/virtcontainers/clh.go:95-126]().

Sources: [src/agent/src/main.rs:25](), [src/agent/src/main.rs:103](), [src/agent/src/main.rs:108](), [src/agent/src/rpc.rs:101-102](), [src/agent/Cargo.toml:109](), [src/tools/genpolicy/src/policy.rs:19](), [src/runtime/pkg/katautils/config.go:112](), [src/runtime/pkg/katautils/config.go:98](), [README.md:139](), [tools/osbuilder/rootfs-builder/rootfs.sh:147](), [src/agent/src/mount.rs:56-64](), [tools/osbuilder/rootfs-builder/nvidia/nvidia_rootfs.sh:78](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:34](), [src/runtime-rs/crates/hypervisor/src/qemu/cmdline_generator.rs:36](), [src/libs/kata-types/src/config/hypervisor/mod.rs:11](), [src/runtime/virtcontainers/qemu.go:80-91](), [src/runtime/virtcontainers/clh.go:95-126]()