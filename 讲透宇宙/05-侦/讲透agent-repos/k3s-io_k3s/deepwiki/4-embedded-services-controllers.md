<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 4 Embedded Services & Controllers · fetched 2026-11-19 -->

# Embedded Services & Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/ccm.yaml](manifests/ccm.yaml)
- [manifests/coredns.yaml](manifests/coredns.yaml)
- [manifests/local-storage.yaml](manifests/local-storage.yaml)
- [manifests/metrics-server/aggregated-metrics-reader.yaml](manifests/metrics-server/aggregated-metrics-reader.yaml)
- [manifests/metrics-server/metrics-server-deployment.yaml](manifests/metrics-server/metrics-server-deployment.yaml)
- [manifests/metrics-server/metrics-server-service.yaml](manifests/metrics-server/metrics-server-service.yaml)
- [manifests/metrics-server/resource-reader.yaml](manifests/metrics-server/resource-reader.yaml)
- [manifests/traefik.yaml](manifests/traefik.yaml)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)
- [pkg/util/net.go](pkg/util/net.go)
- [scripts/airgap/image-list.txt](scripts/airgap/image-list.txt)
- [tests/integration/localstorage/testdata/localstorage_pod.yaml](tests/integration/localstorage/testdata/localstorage_pod.yaml)

</details>



K3s provides several built-in services and controllers that deliver essential Kubernetes functionality out of the box, eliminating the need for separate installation and configuration of common cluster components. These embedded systems include manifest deployment management, service load balancing, cloud provider integration, helm chart management, registry mirroring, and core cluster services like DNS and ingress.

This is a parent page providing a high-level overview of the embedded services and controllers architecture. For deep technical details, implementation specifics, and configuration guides, please refer to the respective child pages linked below.

For information about the overall K3s runtime architecture, see [Core Runtime Architecture](#3). For CLI commands used to manage operations, see [CLI Interface & Commands](#7).

```mermaid
graph TB
    subgraph "Embedded Services & Controllers"
        DEPLOY["`watcher
        pkg/deploy/controller.go`"]
        SERVICELB["`k3s struct
        pkg/cloudprovider/servicelb.go`"]
        COREDNS["`Corefile
        manifests/coredns.yaml`"]
        TRAEFIK["`HelmChart
        manifests/traefik.yaml`"]
        LOCALSTORAGE["`local-path
        manifests/local-storage.yaml`"]
        METRICS["`metrics-server
        manifests/metrics-server/`"]
    end
    
    DEPLOY --> COREDNS
    DEPLOY --> TRAEFIK
    DEPLOY --> LOCALSTORAGE
    DEPLOY --> METRICS
    SERVICELB --> TRAEFIK
    
    style DEPLOY fill:#e1f5fe
    style SERVICELB fill:#e8f5e8
    style COREDNS fill:#fff3e0
```

Sources: [pkg/deploy/controller.go:48-83](), [pkg/cloudprovider/servicelb.go:39-81](), [manifests/coredns.yaml:50-78]()

---

## 4.1 Core Kubernetes Services

K3s bundles critical cluster infrastructure services directly into the distribution, deploying them automatically via static manifests or Helm charts during cluster bootstrap. These services include **CoreDNS** for cluster name resolution, **Traefik** as the default Ingress controller, **Local Path Provisioner** for dynamic local storage provisioning, and **Metrics Server** for resource metrics collection.

Each service is pre-configured with appropriate security contexts, `system-cluster-critical` or `system-node-critical` priority classes, and control plane tolerations to ensure high availability and robust scheduling across nodes.

For detailed deployment parameters, Corefile options, storage configuration maps, and tuning instructions, see [Core Kubernetes Services](#4.1).

Sources: [manifests/coredns.yaml:50-224](), [manifests/traefik.yaml:1-44](), [manifests/local-storage.yaml:1-133](), [manifests/metrics-server/metrics-server-deployment.yaml:1-89]()

---

## 4.2 Manifest Deployment Controller

The manifest deployment controller (implemented via `watcher` in `pkg/deploy/controller.go`) monitors directories such as `/var/lib/rancher/k3s/server/manifests` for static YAML manifests and custom resources [pkg/deploy/controller.go:48-83](). It automatically applies these resources to the Kubernetes API server, handles checksum comparisons to avoid redundant updates, and supports `.skip` and disable mechanisms for lifecycle management.

```mermaid
graph LR
    subgraph "Code Entity Space"
        WATCHER["watcher struct\npkg/deploy/controller.go:71-83"]
        LISTFILES["listFilesIn()\npkg/deploy/controller.go:116-170"]
        DEPLOY["deploy()\npkg/deploy/controller.go:214-222"]
        ADDON["Addon CRD\nk3s.cattle.io/v1"]
    end
    
    WATCHER --> LISTFILES
    LISTFILES --> DEPLOY
    DEPLOY --> ADDON
    
    style WATCHER fill:#e1f5fe
    style ADDON fill:#e8f5e8
```

Sources: [pkg/deploy/controller.go:48-83](), [pkg/deploy/controller.go:116-170](), [pkg/deploy/controller.go:214-222]()

For complete details on recursive directory traversal, symlink handling, and `Addon` resource tracking, see [Manifest Deployment Controller](#4.2).

---

## 4.3 Helm Chart Management

K3s utilizes a custom `HelmChart` CRD (`helm.cattle.io/v1`) along with the embedded `klipper-helm` controller to manage Helm-based charts natively. This allows system components like Traefik—as well as user-defined charts placed in the manifests directory—to be declared, upgraded, rolled back, and reconciled declaratively without requiring an external Helm CLI binary [manifests/traefik.yaml:2-20]().

For deeper documentation on chart download workflows, `HelmChart` specification options, and value templating, see [Helm Chart Management](#4.3).

Sources: [manifests/traefik.yaml:2-20]()

---

## 4.4 Cloud Provider Integration & ServiceLB

K3s implements an integrated cloud provider (`pkg/cloudprovider/cloudprovider.go`) that manages node metadata, internal/external IP addresses, and hostname annotations. Additionally, it embeds **ServiceLB** (`klipper-lb`), which uses `DaemonSet` controllers to implement `LoadBalancer` services across agent nodes without requiring an external cloud provider infrastructure [pkg/cloudprovider/servicelb.go:39-81]().

```mermaid
graph TB
    subgraph "ServiceLB Controller Architecture"
        K3S_STRUCT["k3s struct\npkg/cloudprovider/servicelb.go:39-51"]
        WORKQUEUE["workqueue\nRateLimitingInterface"]
        POD_HANDLER["onChangePod()\npkg/cloudprovider/servicelb.go:120-141"]
        NODE_HANDLER["onChangeNode()\npkg/cloudprovider/servicelb.go:145-158"]
        EPS_HANDLER["onChangeEndpointSlice()\npkg/cloudprovider/servicelb.go:162-174"]
    end
    
    POD_HANDLER --> WORKQUEUE
    NODE_HANDLER --> WORKQUEUE
    EPS_HANDLER --> WORKQUEUE
    WORKQUEUE --> K3S_STRUCT
    
    style K3S_STRUCT fill:#e1f5fe
    style WORKQUEUE fill:#e8f5e8
```

Sources: [pkg/cloudprovider/cloudprovider.go:1-50](), [pkg/cloudprovider/servicelb.go:39-174]()

For comprehensive details on dual-stack IP processing, ServiceLB node selectors, and cloud provider metadata mapping, see [Cloud Provider Integration](#4.4).

---

## 4.5 Embedded Registry Mirror (Spegel)

K3s features an embedded distributed registry mirror built upon **Spegel**. This controller enables peer-to-peer container image discovery and pulling across cluster nodes directly through containerd, reducing external registry bandwidth and accelerating pod startup times in airgapped or bandwidth-constrained environments.

For information regarding Spegel bootstrap mechanics, peer discovery protocols, HTTPS endpoints, and metrics collection, see [Embedded Registry Mirror (Spegel)](#4.5).

Sources: [scripts/airgap/image-list.txt:1-8]()

---

