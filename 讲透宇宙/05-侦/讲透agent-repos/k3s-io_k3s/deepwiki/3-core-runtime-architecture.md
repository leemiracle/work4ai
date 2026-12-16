<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 3 Core Runtime Architecture · fetched 2026-11-19 -->

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/daemons/executor/executor.go](pkg/daemons/executor/executor.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/executor/embed/embed.go](pkg/executor/embed/embed.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)
- [pkg/vpn/vpn.go](pkg/vpn/vpn.go)

</details>



## Purpose and Scope

This page provides a high-level overview of k3s's runtime architecture, describing how the core components (server, agent, etcd, and containerd) interact during normal cluster operation. It focuses on component structure, communication patterns, and lifecycle orchestration.

Since this is a parent page, it provides a summary of each subsystem and links to its respective child page for deep technical details:
- **Server Components & Lifecycle**: For server startup flow, control plane initialization, and component orchestration, see [Server Components & Lifecycle](#3.1).
- **Agent Components & Lifecycle**: For agent startup, configuration retrieval, and kubelet/kube-proxy initialization, see [Agent Components & Lifecycle](#3.2).
- **Remote Dialer Tunnel System**: For WebSocket tunnel architecture, CIDR authorization, and bi-directional communication, see [Remote Dialer Tunnel System](#3.3).
- **ETCD Cluster Management**: For embedded etcd, cluster formation, learner promotion, and member management, see [ETCD Cluster Management](#3.4).
- **Bootstrap & Certificate System**: For bootstrap data storage/encryption, certificate generation, and node authentication, see [Bootstrap & Certificate System](#3.5).
- **Container Runtime Integration**: For containerd lifecycle, configuration generation, image preloading, and CRI integration, see [Container Runtime Integration](#3.6).
- **Network Architecture**: For Flannel setup, network configuration flow, CNI integration, and dual-stack support, see [Network Architecture](#3.7).

For build-time architecture, including the multicall binary mechanism and dependency management, see [Build System & Infrastructure](#5).

Sources: [pkg/cli/server/server.go:46-48](), [pkg/cli/agent/agent.go:31-33]()

---

## Runtime Component Overview

k3s organizes its runtime components into two primary node types: **server nodes** (running control plane components) and **agent nodes** (running workload components). Both roles are executed from a single multicall binary entry point `k3s`.

### k3s Binary Execution Paths

```mermaid
graph TB
    K3S["k3s binary<br/>(multicall entry point)"]
    
    SERVER_CMD["k3s server<br/>pkg/cli/server/server.go:Run()"]
    AGENT_CMD["k3s agent<br/>pkg/cli/agent/agent.go:Run()"]
    
    SERVER_PREP["PrepareServer()<br/>pkg/server/server.go:51"]
    SERVER_START["StartServer()<br/>pkg/server/server.go:72"]
    
    AGENT_RUN["agent.run()<br/>pkg/agent/run.go:55"]
    
    CONTROL_PREP["control.Prepare()<br/>pkg/daemons/control/server.go:40"]
    CONTROL_SERVER["control.Server()<br/>pkg/daemons/control/server.go:69"]
    
    AGENT_DAEMON["agent.Agent()<br/>pkg/daemons/agent/agent.go:35"]
    
    K3S --> SERVER_CMD
    K3S --> AGENT_CMD
    
    SERVER_CMD --> SERVER_PREP
    SERVER_PREP --> SERVER_START
    
    SERVER_PREP --> CONTROL_PREP
    SERVER_START --> CONTROL_SERVER
    
    AGENT_CMD --> AGENT_RUN
    AGENT_RUN --> AGENT_DAEMON
```

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:51-78](), [pkg/daemons/control/server.go:40-106](), [pkg/agent/run.go:55-178](), [pkg/daemons/agent/agent.go:35-56]()

---

## 3.1. Server Components & Lifecycle

Server nodes initialize the Kubernetes control plane (`apiServer`, `scheduler`, `controllerManager`, and `cloudControllerManager`) and manage datastore connections (such as embedded etcd or external kine/SQL). The server bootstrap workflow orchestrates state loading, certificate validation, and request handlers.

For detailed documentation on startup flows, control plane initialization, and component orchestration, see [Server Components & Lifecycle](#3.1).

Sources: [pkg/daemons/control/server.go:40-106](), [pkg/server/server.go:51-98]()

---

## 3.2. Agent Components & Lifecycle

Agent nodes retrieve configuration and certificates from the server supervisor via `agent/config.Get()`, establish remote tunnel connections, and launch container runtimes alongside `kubelet` and `kube-proxy`.

For detailed documentation on agent startup, configuration retrieval, and component initialization, see [Agent Components & Lifecycle](#3.2).

Sources: [pkg/agent/config/config.go:56-75](), [pkg/agent/run.go:55-178](), [pkg/daemons/agent/agent.go:35-56]()

---

## 3.3. Remote Dialer Tunnel System

To allow the control plane to communicate with node-level services (like `kubelet` and container runtimes) behind NAT or firewalls, k3s implements a WebSocket-based tunneling mechanism using `remotedialer`. The server runs a tunnel handler (`setupTunnel`), while agent nodes establish an outbound tunnel connection.

For detailed documentation on tunnel architecture, CIDR authorization modes (`agent`, `cluster`, `pod`, `disabled`), and bi-directional communication, see [Remote Dialer Tunnel System](#3.3).

Sources: [pkg/daemons/control/server.go:46-50](), [pkg/agent/tunnel/tunnel.go]()

---

## 3.4. ETCD Cluster Management

When run in embedded HA mode (`--cluster-init` or joining an etcd cluster), k3s manages an embedded `etcd` instance via the `managed.Driver` interface (`pkg/etcd/etcd.go`). This includes membership handling, periodic snapshots, learner node promotions, and health testing.

For detailed documentation on embedded etcd cluster formation, learner promotion, and member management, see [ETCD Cluster Management](#3.4).

Sources: [pkg/etcd/etcd.go:106-119](), [pkg/etcd/etcd.go:162-215]()

---

## 3.5. Bootstrap & Certificate System

New servers and agents bootstrap by authenticating against existing control plane nodes using shared tokens or client certificates. The bootstrap process ensures secure certificate generation, node password validation (`ensureNodePassword`), and secrets encryption setup.

For detailed documentation on bootstrap data storage, encryption, certificate generation, and node authentication, see [Bootstrap & Certificate System](#3.5).

Sources: [pkg/cluster/bootstrap.go:37-84](), [pkg/agent/config/config.go:138-192]()

---

## 3.6. Container Runtime Integration

k3s natively integrates with `containerd`, managing its configuration generation (`config_linux.go`), socket endpoints, airgap image preloading, and runtime lifecycle. Alternatively, it supports `cri-dockerd` or external CRI endpoints.

For detailed documentation on containerd lifecycle, configuration templates, and CRI integration, see [Container Runtime Integration](#3.6).

Sources: [pkg/agent/containerd/containerd.go:58-90](), [pkg/agent/containerd/config_linux.go:8-30]()

---

## 3.7. Network Architecture

Networking in k3s is primarily driven by `Flannel` for pod networking, supporting multiple backends (such as vxhost, host-gw, wireguard, and tailscale). CNI configuration files are automatically generated during agent startup, and network policies are managed by the built-in controller.

For detailed documentation on Flannel setup, network configuration flow, CNI plugin integration, and dual-stack support, see [Network Architecture](#3.7).

Sources: [pkg/agent/flannel/setup.go:68-126]()

---

