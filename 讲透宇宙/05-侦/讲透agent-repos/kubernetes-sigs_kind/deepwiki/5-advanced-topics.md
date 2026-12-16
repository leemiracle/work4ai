<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 5 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/docs/contributing/development.md](site/content/docs/contributing/development.md)
- [site/content/docs/user/configuration.md](site/content/docs/user/configuration.md)
- [site/content/docs/user/ingress.md](site/content/docs/user/ingress.md)
- [site/content/docs/user/known-issues.md](site/content/docs/user/known-issues.md)
- [site/content/docs/user/loadbalancer.md](site/content/docs/user/loadbalancer.md)
- [site/content/docs/user/resources.md](site/content/docs/user/resources.md)
- [site/content/docs/user/rootless.md](site/content/docs/user/rootless.md)
- [site/content/docs/user/using-wsl2.md](site/content/docs/user/using-wsl2.md)
- [site/content/docs/user/working-offline.md](site/content/docs/user/working-offline.md)
- [site/static/examples/ingress/usage.yaml](site/static/examples/ingress/usage.yaml)
- [site/static/examples/loadbalancer/usage.yaml](site/static/examples/loadbalancer/usage.yaml)

</details>



This page covers advanced usage scenarios and features of KIND (Kubernetes IN Docker) that go beyond basic cluster creation. These topics include high-level networking integrations, environment-specific configurations like WSL2, and specialized operation modes such as rootless or offline usage.

For specific detailed guides on these topics, refer to the following child pages:
- [Setting Up Ingress](#5.1) — Configuring Ingress controllers and port mappings.
- [Using KIND with WSL2](#5.2) — Running KIND on Windows Subsystem for Linux 2.
- [Using Load Balancers](#5.3) — Implementing `LoadBalancer` services via `cloud-provider-kind`.
- [Rootless and Offline Usage](#5.4) — Running without root privileges or internet access.

## Multi-Node and High Availability Clusters

KIND supports creating clusters with multiple nodes, including high-availability (HA) control plane configurations.

### Multi-Node Cluster Configuration

You can create a multi-node cluster by specifying multiple nodes in your cluster configuration file:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: worker
- role: worker
```

This creates a cluster with one control plane node and two worker nodes. While these additional nodes don't add more real compute capacity (as they all run on the same host), they are useful for testing Kubernetes features like scheduling, node affinity, and rolling updates.

Sources: [site/content/docs/user/configuration.md:21-27](), [site/content/docs/user/configuration.md:39-40]()

### High Availability Control Plane

For testing HA configurations, you can create a cluster with multiple control plane nodes. KIND handles the automated setup of an external load balancer (based on HAProxy) to front the API servers when multiple control plane nodes are detected.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
- role: control-plane
- role: control-plane
- role: worker
```

Sources: [site/content/docs/user/configuration.md:163-167]()

## Advanced Networking and Service Exposure

KIND offers several advanced networking options for specific use cases, ranging from IP family selection to custom CNI implementations.

### IP Family Configuration

By default, KIND uses IPv4. However, you can configure IPv6-only or dual-stack clusters by setting the `ipFamily` under the `networking` field in the `v1alpha4` configuration.

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
networking:
  ipFamily: dual # Options: ipv4, ipv6, dual
```

Sources: [site/content/docs/user/configuration.md:104-106](), [site/content/docs/user/configuration.md:143-151]()

### Customizing Service Exposure

KIND allows you to map ports from the host to the KIND nodes using `extraPortMappings`. This is essential for exposing services like Ingress controllers on ports 80 and 443.

```yaml
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 80
    hostPort: 80
    protocol: TCP
```

For details on integrating with external traffic, see [Setting Up Ingress](#5.1) and [Using Load Balancers](#5.3).

Sources: [site/content/docs/user/configuration.md:155-167](), [site/content/docs/user/ingress.md:14-22]()

### Networking Component Relationship

The following diagram bridges the high-level networking concepts to the specific configuration entities used in the KIND codebase.

**Diagram: Networking Entity Mapping**
```mermaid
graph TD
    subgraph "Cluster Configuration (v1alpha4)"
        Config["Cluster Struct"]
        NetOpts["Networking Struct"]
        PortMap["ExtraPortMapping Struct"]
    end

    subgraph "Code Implementation"
        Kindnetd["kindnetd (CNI)"]
        KubeProxy["kube-proxy (iptables/ipvs/nftables)"]
        LB["cloud-provider-kind"]
    end

    Config -->|"contains"| NetOpts
    NetOpts -->|"ipFamily"| Kindnetd
    NetOpts -->|"kubeProxyMode"| KubeProxy
    PortMap -->|"hostPort mapping"| DockerRuntime["Container Runtime Port Forwarding"]
    LB -.->|"provisions"| ExternalLB["LoadBalancer Service"]

```
Sources: [site/content/docs/user/configuration.md:39-40](), [site/content/docs/user/configuration.md:99-106](), [site/content/docs/user/configuration.md:200-216]()

## Environment-Specific Usage

### WSL2 (Windows Subsystem for Linux)
KIND is fully compatible with WSL2, but users may need to address kernel module limitations (e.g., `xt_recent` for session affinity) by building custom kernels. For details, see [Using KIND with WSL2](#5.2).

Sources: [site/content/docs/user/using-wsl2.md:9-12](), [site/content/docs/user/using-wsl2.md:96-100]()

### Rootless Operation
KIND supports Rootless Docker, Podman, and nerdctl. This requires a host with cgroup v2 and specific systemd configurations to delegate controllers to the user session. For details, see [Rootless and Offline Usage](#5.4).

Sources: [site/content/docs/user/rootless.md:9-15](), [site/content/docs/user/rootless.md:19-32]()

## Troubleshooting and Diagnostics

When working with advanced configurations, the primary diagnostic tool is the log export command.

```bash
kind export logs
```

If a cluster fails to start during complex provisioning (e.g., custom `kubeadmConfigPatches`), use the `--retain` flag to keep the failed node containers alive for manual inspection via `docker exec`.

Sources: [site/content/docs/user/known-issues.md:46-49]()

### Advanced Workflow Visualization

This diagram illustrates how advanced user configurations (like patches and mounts) flow through the KIND provisioner to the final Kubernetes components.

**Diagram: Configuration Injection Flow**
```mermaid
graph LR
    subgraph "Input Space"
        YAML["Cluster Config (YAML)"]
        Patches["kubeadmConfigPatches"]
        Mounts["extraMounts"]
    end

    subgraph "KIND Internal Logic"
        Provisioner["Cluster Provisioner"]
        Kubeadm["kubeadm init/join"]
    end

    subgraph "Resulting Node"
        Kubelet["kubelet.service"]
        APIServer["kube-apiserver.yaml"]
        StaticPods["/etc/kubernetes/manifests"]
    end

    YAML --> Provisioner
    Patches --> Kubeadm
    Mounts --> Provisioner
    Provisioner --> Kubeadm
    Kubeadm --> APIServer
    Provisioner --> Kubelet
    Provisioner --> StaticPods
```
Sources: [site/content/docs/user/configuration.md:292-304](), [site/content/docs/user/configuration.md:413-428]()

---

