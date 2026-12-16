<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Kubernetes Helm Chart Deployment · fetched 2026-11-19 -->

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

