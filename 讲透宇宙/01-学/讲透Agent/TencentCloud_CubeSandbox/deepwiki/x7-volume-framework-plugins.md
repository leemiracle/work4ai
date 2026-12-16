<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/CubeSandbox · extra page Volume Framework & Plugins · fetched 2026-11-13 -->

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

