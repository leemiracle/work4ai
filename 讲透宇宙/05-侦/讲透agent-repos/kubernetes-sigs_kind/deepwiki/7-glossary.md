<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.go-version](.go-version)
- [Makefile](Makefile)
- [README.md](README.md)
- [hack/build/gotoolchain.sh](hack/build/gotoolchain.sh)
- [hack/build/setup-go.sh](hack/build/setup-go.sh)
- [hack/release/create.sh](hack/release/create.sh)
- [images/base/Dockerfile](images/base/Dockerfile)
- [images/base/README.md](images/base/README.md)
- [images/base/files/etc/containerd/config.toml](images/base/files/etc/containerd/config.toml)
- [images/base/files/usr/local/bin/entrypoint](images/base/files/usr/local/bin/entrypoint)
- [images/kindnetd/Dockerfile](images/kindnetd/Dockerfile)
- [images/kindnetd/cmd/kindnetd/cni.go](images/kindnetd/cmd/kindnetd/cni.go)
- [images/kindnetd/cmd/kindnetd/main.go](images/kindnetd/cmd/kindnetd/main.go)
- [images/kindnetd/cmd/kindnetd/masq.go](images/kindnetd/cmd/kindnetd/masq.go)
- [images/kindnetd/cmd/kindnetd/routes.go](images/kindnetd/cmd/kindnetd/routes.go)
- [images/kindnetd/go.mod](images/kindnetd/go.mod)
- [images/kindnetd/go.sum](images/kindnetd/go.sum)
- [images/node/README.md](images/node/README.md)
- [pkg/apis/config/defaults/image.go](pkg/apis/config/defaults/image.go)
- [pkg/apis/config/v1alpha4/default.go](pkg/apis/config/v1alpha4/default.go)
- [pkg/apis/config/v1alpha4/types.go](pkg/apis/config/v1alpha4/types.go)
- [pkg/build/nodeimage/const.go](pkg/build/nodeimage/const.go)
- [pkg/build/nodeimage/const_cni.go](pkg/build/nodeimage/const_cni.go)
- [pkg/build/nodeimage/const_storage.go](pkg/build/nodeimage/const_storage.go)
- [pkg/build/nodeimage/defaults.go](pkg/build/nodeimage/defaults.go)
- [pkg/build/nodeimage/doc.go](pkg/build/nodeimage/doc.go)
- [pkg/build/nodeimage/helpers.go](pkg/build/nodeimage/helpers.go)
- [pkg/cluster/internal/create/actions/kubeadminit/init.go](pkg/cluster/internal/create/actions/kubeadminit/init.go)
- [pkg/cluster/internal/create/actions/kubeadmjoin/join.go](pkg/cluster/internal/create/actions/kubeadmjoin/join.go)
- [pkg/cluster/internal/create/actions/waitforready/waitforready.go](pkg/cluster/internal/create/actions/waitforready/waitforready.go)
- [pkg/cluster/internal/kubeadm/config.go](pkg/cluster/internal/kubeadm/config.go)
- [pkg/cluster/internal/providers/docker/provider.go](pkg/cluster/internal/providers/docker/provider.go)
- [pkg/cluster/internal/providers/nerdctl/provider.go](pkg/cluster/internal/providers/nerdctl/provider.go)
- [pkg/cluster/internal/providers/podman/provider.go](pkg/cluster/internal/providers/podman/provider.go)
- [pkg/cluster/internal/providers/provider.go](pkg/cluster/internal/providers/provider.go)
- [pkg/cluster/provider.go](pkg/cluster/provider.go)
- [pkg/cmd/kind/version/version.go](pkg/cmd/kind/version/version.go)
- [pkg/cmd/kind/version/version_test.go](pkg/cmd/kind/version/version_test.go)
- [pkg/internal/apis/config/convert_v1alpha4.go](pkg/internal/apis/config/convert_v1alpha4.go)
- [pkg/internal/apis/config/default.go](pkg/internal/apis/config/default.go)
- [pkg/internal/apis/config/types.go](pkg/internal/apis/config/types.go)
- [pkg/internal/apis/config/validate.go](pkg/internal/apis/config/validate.go)
- [pkg/internal/apis/config/validate_test.go](pkg/internal/apis/config/validate_test.go)
- [pkg/internal/version/doc.go](pkg/internal/version/doc.go)
- [pkg/internal/version/version.go](pkg/internal/version/version.go)
- [pkg/internal/version/version_test.go](pkg/internal/version/version_test.go)
- [pkg/log/doc.go](pkg/log/doc.go)
- [pkg/log/types.go](pkg/log/types.go)
- [site/config.toml](site/config.toml)
- [site/content/_index.md](site/content/_index.md)
- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/quick-start.md](site/content/docs/user/quick-start.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This glossary defines technical terms, jargon, and domain-specific concepts used within the KIND (Kubernetes IN Docker) codebase. It provides an overview of how these concepts are implemented and links them to specific code entities.

## Core Concepts

### Node Image
A "Node Image" is a container image designed to act as a Kubernetes node. Unlike standard application containers, a KIND node image runs `systemd` as PID 1 to manage system services like `containerd`, `kubelet`, and `ssh`.

*   **Implementation**: Built using a multi-stage Dockerfile that installs essential networking tools (`iptables`, `iproute2`), container runtimes (`containerd`, `runc`), and Kubernetes binaries.
*   **Key Files**:
    *   `images/base/Dockerfile`: Defines the base OS (Debian) and systemd setup [images/base/Dockerfile:23-91]().
    *   `pkg/build/nodeimage/defaults.go`: Defines the default node image name `kindest/node:latest` [pkg/build/nodeimage/defaults.go:20-20]().
    *   `pkg/apis/config/defaults/image.go`: Defines the specific tagged version used by default [pkg/apis/config/defaults/image.go:21-21]().

Sources: [images/base/Dockerfile:23-91](), [pkg/build/nodeimage/defaults.go:20-20](), [pkg/apis/config/defaults/image.go:21-21]()

### Entrypoint
The script that serves as the `ENTRYPOINT` for the node container. It handles critical environment setup before handing control to `systemd`.

*   **Behavior**:
    1.  Detects if running in a User Namespace (Rootless) [images/base/files/usr/local/bin/entrypoint:35-39]().
    2.  Configures `containerd` snapshotters based on the underlying filesystem (e.g., using `fuse-overlayfs` for ZFS or rootless) [images/base/files/usr/local/bin/entrypoint:113-148]().
    3.  Applies proxy settings to the systemd environment [images/base/files/usr/local/bin/entrypoint:150-158]().
    4.  Fixes mount permissions for user namespace compatibility [images/base/files/usr/local/bin/entrypoint:160-187]().

Sources: [images/base/files/usr/local/bin/entrypoint:35-39](), [images/base/files/usr/local/bin/entrypoint:113-148](), [images/base/files/usr/local/bin/entrypoint:150-158](), [images/base/files/usr/local/bin/entrypoint:160-187]()

### Provider
An abstraction layer that allows KIND to interact with different container runtimes (Docker, Podman, or Nerdctl) to provision the "node" containers.

*   **Implementation**: Each provider implements logic to translate KIND cluster configurations into runtime-specific CLI arguments (e.g., `--privileged`, `--cgroupns=private`).
*   **Key Entities**:
    *   `planCreation`: Logic to determine which containers need to be created [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go]().
    *   `commonArgs`: Generates standard flags like `--detach` and `--net` [pkg/cluster/internal/providers/docker/provider.go]().

Sources: [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go]()

### Kindnetd
KIND's default CNI (Container Network Interface) implementation. It is a minimal daemonset that handles pod networking and basic network policy.

*   **Implementation**: Defined as a static manifest within the Go code.
*   **Key Entity**: `defaultCNIManifest` in `pkg/build/nodeimage/const_cni.go` [pkg/build/nodeimage/const_cni.go:28-160]().

Sources: [pkg/build/nodeimage/const_cni.go:28-160]()

---

## Technical Jargon & Implementation Mapping

### Node Provisioning Flow
The following diagram maps the natural language "Cluster Creation" process to the internal code entities and data structures.

**Diagram: Cluster Provisioning Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User runs 'kind create cluster'"]
        B["KIND determines Node Roles"]
        C["KIND creates Containers"]
        D["KIND runs Kubeadm"]
    end

    subgraph "Code Entity Space"
        A --> API["pkg/internal/apis/config.Cluster"]
        API --> PLAN["planCreation() in providers"]
        PLAN --> ARGS["runArgsForNode()"]
        ARGS --> EXEC["createContainerWithWaitUntilSystemdReachesMultiUserSystem()"]
        EXEC --> KUBEADM["pkg/cluster/internal/kubeadm.ConfigData"]
    end

    PLAN -- "Labels nodes" --> LABELS["clusterLabelKey / nodeRoleLabelKey"]
    KUBEADM -- "Generates" --> TEMPLATE["ConfigTemplateBetaV2"]
```
Sources: [pkg/cluster/internal/providers/docker/provider.go](), [pkg/cluster/internal/providers/podman/provider.go](), [pkg/cluster/internal/kubeadm/config.go:34-110]()

### Node Image Layers
KIND node images are constructed through several layers to ensure all dependencies for a Kubernetes node are present within a single container.

**Diagram: Node Image Hierarchy**
```mermaid
graph BT
    subgraph "Container Image Layers"
        BASE["Base Image (Debian Slim)"]
        SYS["Systemd & Basic Utils"]
        RUNTIME["Container Runtime (Containerd/Runc)"]
        K8S["Kubernetes Binaries (Kubelet/Kubeadm)"]
        FINAL["kindest/node Image"]
    end

    subgraph "Code Reference"
        BASE_FILE["images/base/Dockerfile"]
        GO_BUILD["go-build stage"]
        BIN_CONST["pkg/build/nodeimage/defaults.go"]
    end

    BASE --> SYS
    SYS --> RUNTIME
    RUNTIME --> K8S
    K8S --> FINAL

    BASE_FILE -. "defines" .-> BASE
    GO_BUILD -. "compiles" .-> RUNTIME
    BIN_CONST -. "names" .-> FINAL
```
Sources: [images/base/Dockerfile:23-141](), [pkg/build/nodeimage/defaults.go:20-25]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ControlPlaneEndpoint** | The address of the external load balancer or the bootstrap node for the API server. | [pkg/cluster/internal/kubeadm/config.go:39-39]() |
| **ExtraMounts** | User-defined host paths to be mounted into the node containers. | [pkg/apis/config/v1alpha4/types.go]() |
| **Implicit LoadBalancer** | An Envoy-based container automatically created when multiple control-plane nodes are defined. | [pkg/cluster/internal/providers/docker/provider.go]() |
| **Snapshotter** | The `containerd` mechanism for managing container filesystems (e.g., `overlayfs`, `fuse-overlayfs`). | [images/base/files/usr/local/bin/entrypoint:113-117]() |
| **UserNS (Rootless)** | Running KIND without root privileges, requiring specific cgroup and subuid/subgid mapping. | [images/base/files/usr/local/bin/entrypoint:35-39]() |
| **CgroupDriver** | The mechanism used to manage cgroups, defaulted to `systemd` in KIND. | [pkg/cluster/internal/kubeadm/config.go:121-121]() |

Sources: [pkg/cluster/internal/kubeadm/config.go:34-178](), [pkg/cluster/internal/providers/docker/provider.go](), [images/base/files/usr/local/bin/entrypoint:1-187](), [pkg/apis/config/v1alpha4/types.go]()