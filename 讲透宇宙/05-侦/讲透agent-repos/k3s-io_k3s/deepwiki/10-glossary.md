<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [manifests/ccm.yaml](manifests/ccm.yaml)
- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/https/https.go](pkg/agent/https/https.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/etcd/snapshotmetrics/snapshotmetrics.go](pkg/etcd/snapshotmetrics/snapshotmetrics.go)
- [pkg/metrics/metrics.go](pkg/metrics/metrics.go)
- [pkg/profile/profile.go](pkg/profile/profile.go)
- [pkg/server/auth/auth.go](pkg/server/auth/auth.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/server/handlers/router.go](pkg/server/handlers/router.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/spegel/bootstrap.go](pkg/spegel/bootstrap.go)
- [pkg/spegel/spegel.go](pkg/spegel/spegel.go)
- [pkg/spegel/store.go](pkg/spegel/store.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/net.go](pkg/util/net.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)

</details>



## Purpose and Scope
This section defines k3s-specific terms, architectural jargon, abbreviations, and domain-specific concepts. Each entry bridges high-level domain concepts to their underlying code implementations, classes, functions, and file paths within the codebase.

---

## Term Definitions

### Multicall
* **Definition**: An architectural pattern where a single executable (`k3s`) inspects `os.Args[0]` or its symlinks to dispatch execution to different tools (such as `kubectl`, `crictl`, `ctr`, `server`, or `agent`). This minimizes binary size and simplifies distribution.
* **Code Implementation**: Dispatched via command-line entry points managed under `pkg/cli/` and auxiliary tool mappings.

Sources:
- `pkg/cli/server/server.go:51-65` [pkg/cli/server/server.go:51-65]()

---

### Supervisor
* **Definition**: A lightweight HTTP service running alongside the Kubernetes API server on control-plane nodes. It handles specialized k3s endpoints such as node registration, bootstrapping, dynamic certificate issuance (`/v1-k3s/serving-kubelet.crt`), and WebSocket tunnel coordination.
* **Code Implementation**: Initialized in `pkg/server/handlers/` and controlled via `pkg/daemons/control/`.

Sources:
- `pkg/server/server.go:51-70` [pkg/server/server.go:51-70]()
- `pkg/daemons/control/server.go:40-65` [pkg/daemons/control/server.go:40-65]()

---

### Kine
* **Definition**: A database shim (`github.com/k3s-io/kine`) that translates etcd v3 API requests from the Kubernetes API server into standard SQL database operations. This allows k3s to use lightweight relational databases (SQLite, MySQL, PostgreSQL) as a backend instead of running a full etcd cluster in single-node configurations.
* **Code Implementation**: Referenced and configured as the default datastore endpoint driver in `pkg/etcd/etcd.go`.

Sources:
- `pkg/etcd/etcd.go:35-37` [pkg/etcd/etcd.go:35-37]()
- `pkg/etcd/etcd.go:142-156` [pkg/etcd/etcd.go:142-156]()

---

### Remotedialer
* **Definition**: A bi-directional WebSocket tunneling library (`github.com/rancher/remotedialer`) used by k3s to establish secure connectivity between the server and agent nodes. It allows the control plane to initiate connections (such as `kubectl exec`, logs, or webhook calls) to agents running behind NAT or restrictive firewalls.
* **Code Implementation**: Setup and configured in `pkg/daemons/control/tunnel.go` and client-side agent runners `pkg/agent/tunnel/tunnel.go`.

Sources:
- `pkg/daemons/control/server.go:46-51` [pkg/daemons/control/server.go:46-51]()
- `pkg/agent/run.go:157-159` [pkg/agent/run.go:157-159]()

---

### Spegel
* **Definition**: An embedded distributed container image registry mirror (`github.com/spegel-org/spegel` via `github.com/k3s-io/spegel`) that turns cluster nodes into a peer-to-peer (P2P) registry cache. When enabled, nodes can pull container images directly from sibling nodes rather than fetching them from external container registries.
* **Code Implementation**: Managed and started via `pkg/spegel/spegel.go` and integrated into both server and agent run loops.

Sources:
- `pkg/cli/server/server.go:28-28` [pkg/cli/server/server.go:28-28]()
- `pkg/agent/run.go:117-125` [pkg/agent/run.go:117-125]()

---

### Klipper-LB (ServiceLB)
* **Definition**: The built-in service load balancer controller for k3s (`pkg/cloudprovider/servicelb.go`). Since k3s does not ship with a cloud provider controller by default, ServiceLB dynamically provisions lightweight DaemonSet-backed load balancer pods with host port bindings to allocate `LoadBalancer` IPs for Kubernetes Services.
* **Code Implementation**: Implemented under `pkg/cloudprovider/servicelb.go`.

Sources:
- `pkg/daemons/control/server.go:99-103` [pkg/daemons/control/server.go:99-103]()

---

### Addon
* **Definition**: Static manifests, Helm charts, or resource templates placed in predefined directories (e.g., `/var/lib/rancher/k3s/server/manifests/`) that are automatically deployed into the cluster during startup by k3s manifest deployment controllers.
* **Code Implementation**: Managed via controllers in `pkg/deploy/controller.go`.

Sources:
- `pkg/server/server.go:120-123` [pkg/server/server.go:120-123]()

---

### Tombstone
* **Definition**: A state tracking marker or cleanup pattern used across controllers to record deletion events, node cleanups, or token revocations before physical resource purging.

Sources:
- `pkg/etcd/etcd.go:80-118` [pkg/etcd/etcd.go:80-118]()

---

### LbPool
* **Definition**: A pool configuration mechanism utilized within load-balancing and networking components to allocate service ports and IP addresses across available nodes.

Sources:
- `pkg/cloudprovider/servicelb.go:1-50` [pkg/cloudprovider/servicelb.go:1-50]()

---

## Architecture to Code Mapping Diagrams

### Control Plane and Tunneling Architecture
The following diagram maps natural language control plane components to their underlying Go packages and code structures.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Multicall Dispatch"]
        B["Supervisor API"]
        C["Remote Dialer Tunnel"]
    end

    subgraph "CodeEntitySpace"
        D["pkg/cli/server/server.go:Run()"]
        E["pkg/server/handlers/router.go:NewHandler()"]
        F["pkg/daemons/control/tunnel.go:setupTunnel()"]
        G["pkg/agent/tunnel/tunnel.go"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
```
Sources:
- `pkg/cli/server/server.go:51-65` [pkg/cli/server/server.go:51-65]()
- `pkg/server/server.go:67-67` [pkg/server/server.go:67-67]()
- `pkg/daemons/control/tunnel.go:1-50` [pkg/daemons/control/tunnel.go:1-50]()
- `pkg/agent/run.go:157-159` [pkg/agent/run.go:157-159]()

---

### Storage, Datastore, and Registry Architecture
The following diagram maps storage layers, shims, and distributed mirrors to their corresponding source entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["Kine Datastore Shim"]
        I["Embedded Etcd"]
        J["Spegel P2P Registry"]
    end

    subgraph "CodeEntitySpace"
        K["github.com/k3s-io/kine/pkg/endpoint"]
        L["pkg/etcd/etcd.go:ETCD struct"]
        M["pkg/spegel/spegel.go:DefaultRegistry"]
    end

    H --> K
    I --> L
    J --> M
```
Sources:
- `pkg/etcd/etcd.go:35-37` [pkg/etcd/etcd.go:35-37]()
- `pkg/etcd/etcd.go:110-118` [pkg/etcd/etcd.go:110-118]()
- `pkg/agent/run.go:122-124` [pkg/agent/run.go:122-124]()