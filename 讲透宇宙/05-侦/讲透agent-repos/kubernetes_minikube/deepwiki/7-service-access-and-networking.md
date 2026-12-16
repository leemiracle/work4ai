<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 7 Service Access and Networking · fetched 2026-11-19 -->

# Tunneling and Service Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/minikube/cmd/start.go](cmd/minikube/cmd/start.go)
- [cmd/minikube/cmd/start_flags.go](cmd/minikube/cmd/start_flags.go)
- [deploy/addons/logviewer/logviewer-rbac.yaml](deploy/addons/logviewer/logviewer-rbac.yaml)
- [pkg/drivers/none/none.go](pkg/drivers/none/none.go)
- [pkg/minikube/bootstrapper/bootstrapper.go](pkg/minikube/bootstrapper/bootstrapper.go)
- [pkg/minikube/bootstrapper/certs.go](pkg/minikube/bootstrapper/certs.go)
- [pkg/minikube/bootstrapper/certs_test.go](pkg/minikube/bootstrapper/certs_test.go)
- [pkg/minikube/bootstrapper/kubeadm/kubeadm.go](pkg/minikube/bootstrapper/kubeadm/kubeadm.go)
- [pkg/minikube/cluster/cluster.go](pkg/minikube/cluster/cluster.go)
- [pkg/minikube/config/types.go](pkg/minikube/config/types.go)
- [pkg/minikube/constants/constants.go](pkg/minikube/constants/constants.go)
- [pkg/minikube/node/config.go](pkg/minikube/node/config.go)
- [pkg/minikube/node/start.go](pkg/minikube/node/start.go)
- [pkg/util/constants.go](pkg/util/constants.go)

</details>



This document explains how minikube provides access to Kubernetes services running inside the cluster, particularly focusing on the `minikube tunnel` command which enables LoadBalancer services to be accessible from the host machine. For information about general networking in minikube, see the Driver Architecture page [Driver Architecture](#3).

## Overview

In Kubernetes, services of type LoadBalancer typically require cloud provider integration to provision an external IP address. In local development environments like minikube, the `tunnel` command creates a network route to services deployed with type LoadBalancer and sets their Ingress to their ClusterIP, making them accessible as if they were exposed by a cloud provider's load balancer.

```mermaid
graph TD
    subgraph "Host Machine"
        User["User Application"]
        TunnelProcess["minikube tunnel process"]
    end
    
    subgraph "Minikube Cluster"
        LBService["LoadBalancer Service"]
        ClusterIP["ClusterIP Service"]
        Pods["Application Pods"]
    end
    
    User -->|"Access http://127.0.0.1:port"| TunnelProcess
    TunnelProcess -->|"SSH tunnel"| LBService
    LBService -->|"Route to"| ClusterIP
    ClusterIP -->|"Load balance to"| Pods
    
    style User fill:#f9f9f9
    style TunnelProcess fill:#f9f9f9
    style LBService fill:#f9f9f9
    style ClusterIP fill:#f9f9f9
    style Pods fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:51-55]()

## How Tunneling Works

The tunnel command creates a separate, long-running process that establishes network connectivity between your host and the minikube VM/container. This process must keep running in the terminal for the tunnel to work.

### Tunnel Implementation by Driver

Minikube uses different tunneling approaches depending on the driver:

```mermaid
flowchart TD
    Start["minikube tunnel"] --> DriverCheck{"What driver?"}
    
    DriverCheck -->|"Docker/Podman \nor Port Forward needed"| KIC["KIC SSH Tunnel"]
    DriverCheck -->|"VM Driver"| VMTunnel["Standard VM Tunnel"]
    
    KIC --> SSHPortForward["SSH Port-forwarding to services"]
    VMTunnel --> RouteSetup["Setup network routes"]
    
    SSHPortForward --> PatchService["Patch services with 127.0.0.1"]
    RouteSetup --> PatchService
    
    style Start fill:#f9f9f9
    style DriverCheck fill:#f9f9f9
    style KIC fill:#f9f9f9
    style VMTunnel fill:#f9f9f9
    style SSHPortForward fill:#f9f9f9
    style RouteSetup fill:#f9f9f9
    style PatchService fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:99-114](), [pkg/minikube/tunnel/kic/ssh_tunnel.go:33-47]()

### Tunnel Command Flow

When you run `minikube tunnel`, the following happens:

1. A lock is acquired to ensure only one tunnel process runs per profile
2. The command establishes a connection to the Kubernetes API server
3. For KIC drivers (Docker/Podman) or environments requiring port forwarding:
   - Creates SSH tunnel connections to forward ports
4. For VM-based drivers (VirtualBox, HyperKit, etc.):
   - Sets up network routes to the VM
5. Continuously monitors for new LoadBalancer services and Ingresses
6. Patches LoadBalancer services to assign them a routable IP address (usually 127.0.0.1)

Sources: [cmd/minikube/cmd/tunnel.go:52-122](), [test/integration/main_test.go:198-202]()

## SSH Tunneling for KIC Drivers

For Docker, Podman, or environments requiring port forwarding, minikube uses SSH tunneling to make services accessible.

```mermaid
classDiagram
    class SSHTunnel {
        ctx context.Context
        sshPort string
        sshKey string
        bindAddress string
        v1Core typed_core.CoreV1Interface
        v1Networking typed_networking.NetworkingV1Interface
        LoadBalancerEmulator tunnel.LoadBalancerEmulator
        conns map[string]*sshConn
        connsToStop map[string]*sshConn
        Start() error
    }
    
    class sshConn {
        name string
        service string
        cmd *exec.Cmd
        ports []int
        activeConn bool
        suppressStdOut bool
        startAndWait() error
        stop() error
    }
    
    SSHTunnel "1" --> "*" sshConn : manages
    
    style SSHTunnel fill:#f9f9f9
    style sshConn fill:#f9f9f9
```

The `SSHTunnel` implementation:

1. Continuously polls for services of type LoadBalancer and Ingress resources
2. For each discovered resource, creates an SSH connection that forwards ports
3. For LoadBalancer services, patches the service to set its external IP to 127.0.0.1
4. For Ingress resources, forwards ports 80 and 443 to enable HTTP/HTTPS access
5. Monitors for changes, creating new tunnels and stopping old ones as needed

Sources: [pkg/minikube/tunnel/kic/ssh_tunnel.go:35-215](), [pkg/minikube/tunnel/kic/ssh_conn.go:35-211]()

## Tunnel Single Instance Enforcement

Minikube ensures only one tunnel process runs per profile using a file lock mechanism:

```mermaid
sequenceDiagram
    participant User as User
    participant Tunnel as "minikube tunnel"
    participant Lock as "File Lock"
    participant K8s as "Kubernetes API"
    
    User->>Tunnel: Start tunnel
    Tunnel->>Lock: Try to acquire lock
    
    alt Lock is free
        Lock-->>Tunnel: Lock acquired
        Tunnel->>K8s: Create tunnels for services
        Tunnel-->>User: Tunnel started successfully
    else Lock already held
        Lock-->>Tunnel: Lock acquisition failed
        Tunnel-->>User: Error: Another tunnel process is already running
    end
    
    style User fill:#f9f9f9
    style Tunnel fill:#f9f9f9
    style Lock fill:#f9f9f9
    style K8s fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:134-145](), [test/integration/functional_test_tunnel_test.go:146-197]()

## Handling Privileged Ports

When a LoadBalancer service uses ports below 1024 (privileged ports), special handling is required:

- On Linux and macOS, `sudo` permission is requested to bind to these ports
- On Windows with older OpenSSH clients (before v8.1), access to ports below 1024 may fail
- The user is warned about these cases and informed about required permissions

Sources: [pkg/minikube/tunnel/kic/ssh_conn.go:80-104]()

## Bind Address Support

By default, minikube tunnel will bind to all network interfaces. You can use the `--bind-address` flag to specify which interface the tunnel should be accessible from:

```
minikube tunnel --bind-address=192.168.1.5
```

This is useful for:
- Security (limiting exposure)
- Multi-homed hosts (choosing specific network interfaces)
- Special networking environments

Sources: [cmd/minikube/cmd/tunnel.go:156]()

## DNS Resolution (Experimental)

Minikube tunnel can also optionally provide DNS resolution for cluster services from the host machine on supported platforms:

- Currently supported on macOS with the Hyperkit driver
- Enables using Kubernetes DNS names (like `service.namespace.svc.cluster.local`) from the host
- Not supported when using KIC drivers (Docker/Podman)

Sources: [test/integration/functional_test_tunnel_test.go:305-307](), [test/integration/functional_test_tunnel_test.go:367-370]()

## Example Usage Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Terminal as Terminal
    participant Minikube as Minikube
    participant K8s as Kubernetes
    
    User->>Terminal: kubectl apply -f service.yaml (LoadBalancer)
    Terminal->>K8s: Create LoadBalancer service
    K8s-->>Terminal: Service created (but no external IP)
    
    User->>Terminal: minikube tunnel
    Terminal->>Minikube: Start tunnel process
    Minikube->>K8s: Patch service with external IP
    Terminal-->>User: Tunnel started (process keeps running)
    
    User->>Terminal: curl http://localhost:80
    Terminal->>Minikube: Route traffic through tunnel
    Minikube->>K8s: Forward to LoadBalancer service
    K8s-->>User: Service response
    
    style User fill:#f9f9f9
    style Terminal fill:#f9f9f9
    style Minikube fill:#f9f9f9
    style K8s fill:#f9f9f9
```

Sources: [test/integration/functional_test_tunnel_test.go:124-253]()

## Common Use Cases

The tunnel functionality is particularly useful for:

1. **Local Development with LoadBalancer Services**: Test applications that expect LoadBalancer services without needing a cloud provider
2. **Ingress Testing**: Test Ingress resources locally by accessing them via localhost
3. **Application Integration**: Allow other applications on your host to communicate with services in minikube
4. **CI/CD Pipelines**: Automate testing of services that require LoadBalancer functionality

## Tunnel Cleanup

When minikube tunnel exits, it cleans up:

1. Network routes that were created
2. SSH tunnel processes
3. File locks

You can also explicitly run `minikube tunnel --cleanup` to clean up tunnels created by crashed or improperly terminated processes.

Sources: [cmd/minikube/cmd/tunnel.go:72-77]()

## Limitations and Considerations

1. The tunnel command must be kept running in a terminal window while you need to access LoadBalancer services
2. Requires administrator privileges on Windows and may require sudo on Linux/macOS
3. Different drivers have different tunneling implementations with slight behavior differences
4. The QEMU driver with the builtin network doesn't support tunnel functionality yet

Sources: [cmd/minikube/cmd/tunnel.go:64-70](), [cmd/minikube/cmd/tunnel.go:90-97]()

## Architecture Details

This diagram shows the underlying components and their interactions in the tunnel subsystem:

```mermaid
graph TD
    subgraph "User Interface"
        TunnelCmd["tunnelCmd (cmd/minikube/cmd/tunnel.go)"]
    end
    
    subgraph "Tunnel Core"
        Manager["tunnel.Manager"]
        LBEmulator["LoadBalancerEmulator"]
        Registry["tunnel.Registry"]
    end
    
    subgraph "KIC Implementation"
        SSHTunnel["kic.SSHTunnel"]
        ServiceTunnel["kic.ServiceTunnel"]
        SSHConn["kic.sshConn"]
    end
    
    subgraph "Kubernetes API"
        K8sClient["K8s Client"]
        Services["Services API"]
        Ingresses["Ingresses API"]
    end
    
    TunnelCmd -->|"Creates"| Manager
    TunnelCmd -->|"Creates (for KIC)"| SSHTunnel
    Manager -->|"Uses"| LBEmulator
    Manager -->|"Uses"| Registry
    
    SSHTunnel -->|"Creates"| SSHConn
    SSHTunnel -->|"Uses"| LBEmulator
    ServiceTunnel -->|"Creates"| SSHConn
    
    LBEmulator -->|"Patches"| Services
    SSHTunnel -->|"Watches"| Services
    SSHTunnel -->|"Watches"| Ingresses
    
    Manager -->|"Uses"| K8sClient
    SSHTunnel -->|"Uses"| K8sClient
    
    style TunnelCmd fill:#f9f9f9
    style Manager fill:#f9f9f9
    style LBEmulator fill:#f9f9f9
    style Registry fill:#f9f9f9
    style SSHTunnel fill:#f9f9f9
    style ServiceTunnel fill:#f9f9f9
    style SSHConn fill:#f9f9f9
    style K8sClient fill:#f9f9f9
    style Services fill:#f9f9f9
    style Ingresses fill:#f9f9f9
```

Sources: [cmd/minikube/cmd/tunnel.go:60-62](), [pkg/minikube/tunnel/kic/ssh_tunnel.go:48-61](), [pkg/minikube/tunnel/kic/service_tunnel.go:41-47]()

---

