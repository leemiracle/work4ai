<!-- source: DeepWiki mcp.deepwiki.com · repo dstackai/dstack · page 10 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)
- [src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2](src/dstack/_internal/proxy/gateway/resources/nginx/service.jinja2)
- [src/dstack/_internal/proxy/gateway/routers/registry.py](src/dstack/_internal/proxy/gateway/routers/registry.py)
- [src/dstack/_internal/proxy/gateway/schemas/registry.py](src/dstack/_internal/proxy/gateway/schemas/registry.py)
- [src/dstack/_internal/proxy/gateway/services/nginx.py](src/dstack/_internal/proxy/gateway/services/nginx.py)
- [src/dstack/_internal/proxy/gateway/services/registry.py](src/dstack/_internal/proxy/gateway/services/registry.py)
- [src/dstack/_internal/proxy/lib/models.py](src/dstack/_internal/proxy/lib/models.py)
- [src/dstack/_internal/proxy/lib/services/service_connection.py](src/dstack/_internal/proxy/lib/services/service_connection.py)
- [src/dstack/_internal/server/services/gateways/client.py](src/dstack/_internal/server/services/gateways/client.py)
- [src/dstack/_internal/server/services/proxy/repo.py](src/dstack/_internal/server/services/proxy/repo.py)
- [src/dstack/_internal/server/services/services/__init__.py](src/dstack/_internal/server/services/services/__init__.py)
- [src/dstack/_internal/server/services/ssh.py](src/dstack/_internal/server/services/ssh.py)
- [src/tests/_internal/proxy/gateway/routers/test_registry.py](src/tests/_internal/proxy/gateway/routers/test_registry.py)

</details>



This page covers advanced usage patterns and optimization techniques in dstack, including multi-node distributed training, production model serving, on-premise infrastructure management, and GPU-level optimization.

For foundational concepts, see:
- [Runs](#6.1) for basic run configurations
- [Runs](#6.1) for single-node job submission  
- [Jobs](#6.2) for service deployment basics
- [Fleets](#6.3) for standard fleet configuration

---

## Distributed Training

Distributed training in dstack enables multi-node jobs for training large models across multiple GPUs and instances. The system automatically handles cluster formation, network configuration, and environment variable injection for distributed frameworks.

### Multi-Node Job Configuration

Multi-node jobs are specified using the `nodes` field in task configurations. Each node becomes a separate job within the same replica, coordinated during provisioning.

**Key Configuration Fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `nodes` | Number of nodes in the cluster | `4` |
| `jobs_per_replica` | Derived from nodes count | Set to `nodes` value |
| `replica_num` | Identifies job replicas | `0`, `1`, etc. |
| `job_num` | Node index within replica | `0` (master), `1`, `2`, etc. |

The `JobSpec` model stores the job structure with `jobs_per_replica` indicating multi-node setups and `job_num` identifying individual nodes within the cluster.

Sources: [src/dstack/_internal/core/models/runs.py:248-285](), [src/dstack/_internal/core/models/configurations.py:400-450]()

### Cluster Formation and Synchronization

**Cluster Formation Process:**

```mermaid
sequenceDiagram
    participant BG as "process_submitted_jobs"
    participant Master as "Master Job (job_num=0)"
    participant Worker as "Worker Job (job_num>0)"
    participant Fleet as "FleetModel"
    
    BG->>Master: "Process first (job_num=0)"
    Master->>Fleet: "Assign to/create fleet"
    Master->>Master: "Provision instance"
    Master->>Master: "Set job_provisioning_data"
    
    BG->>Worker: "Process worker"
    Worker->>Worker: "Check master provisioning"
    alt "Master not provisioned"
        Worker->>Worker: "Wait, update last_processed_at"
    else "Master provisioned"
        Worker->>Fleet: "Use same fleet as run"
        Worker->>Worker: "Provision with master_job_provisioning_data"
        Worker->>Worker: "Configure cluster networking"
    end
```

Sources: [src/dstack/_internal/server/background/tasks/process_submitted_jobs.py:192-217]()

The master job (`job_num=0`) is always processed first. Worker jobs wait for the master's `job_provisioning_data` to be available before provisioning. This ensures all nodes have the master's network information for cluster setup.

**Implementation Details:**

In `process_submitted_jobs._process_submitted_job()`:

1. **Master Job Selection**: Jobs with `job_num != 0` check for master job provisioning data.
2. **Fleet Assignment**: Worker jobs inherit `fleet_id` from `run_model.fleet_id` set by master.
3. **Synchronization**: Workers poll until master's `job_provisioning_data` is non-None.

Sources: [src/dstack/_internal/server/background/tasks/process_submitted_jobs.py:192-217]()

### Cluster Networking and Environment Variables

**Cluster Information Structure:**

```mermaid
graph TB
    ClusterInfo["ClusterInfo"]
    ClusterInfo --> job_ips["job_ips: List[str]<br/>All node IPs in order"]
    ClusterInfo --> master_job_ip["master_job_ip: str<br/>Master node IP"]
    ClusterInfo --> gpus_per_job["gpus_per_job: int<br/>GPUs per node"]
    
    JobRuntimeData["JobRuntimeData"]
    JobRuntimeData --> network_mode["network_mode: NetworkMode<br/>HOST or BRIDGE"]
    JobRuntimeData --> gpu["gpu: Optional[int]<br/>GPU count for container"]
```

Sources: [src/dstack/_internal/core/models/runs.py:348-352](), [src/dstack/_internal/core/models/runs.py:321-346]()

The `ClusterInfo` object is constructed in `process_running_jobs._get_cluster_info()` and contains private IPs of all nodes and the master node. Standard distributed training environment variables like `DSTACK_NODE_RANK` and `DSTACK_MASTER_NODE_IP` are automatically set.

Sources: [src/dstack/_internal/server/background/tasks/process_running_jobs.py:191-196]()

---

## Model Serving

Model serving in dstack deploys models as production endpoints with auto-scaling, health checks, and optional OpenAI-compatible APIs.

### Service Architecture and Proxying

Services use a proxy architecture to route traffic to replicas. This can happen either via an in-server proxy or a standalone gateway.

**Proxy Component Interaction:**

```mermaid
graph TB
    subgraph "Server Space"
        RunModel["RunModel"]
        JobModel["JobModel"]
        ServerProxyRepo["ServerProxyRepo"]
    end

    subgraph "Proxy Space"
        ServiceConnectionPool["ServiceConnectionPool"]
        SSHTunnel["SSHTunnel"]
        ServiceClient["ServiceClient"]
    end

    ServerProxyRepo -- "select(JobModel)" --> JobModel
    ServiceConnectionPool -- "get_or_add" --> SSHTunnel
    SSHTunnel -- "forwarded_sockets" --> ServiceClient
```

Sources: [src/dstack/_internal/server/services/proxy/repo.py:38-42](), [src/dstack/_internal/proxy/lib/services/service_connection.py:38-72](), [src/dstack/_internal/proxy/lib/services/service_connection.py:108-115]()

### Gateway Integration

When a service is registered with a gateway, the server communicates with the gateway's API to manage routing and SSL certificates.

**Gateway Registration Flow:**

1. `register_service` in the server determines if a gateway is required [src/dstack/_internal/server/services/services/__init__.py:49-86]().
2. The `GatewayClient` calls the gateway's `/api/registry/{project}/services/register` endpoint [src/dstack/_internal/server/services/gateways/client.py:37-70]().
3. The gateway uses `Nginx` to update site configurations and `certbot` for HTTPS [src/dstack/_internal/proxy/gateway/services/nginx.py:107-112]().

Sources: [src/dstack/_internal/server/services/services/__init__.py:87-97](), [src/dstack/_internal/proxy/gateway/routers/registry.py:20-44](), [src/dstack/_internal/proxy/gateway/services/nginx.py:88-106]()

### Model Routers (SGLang)

For advanced model serving, dstack supports specialized routers like `SGLang`. The gateway can allocate specific ports and manage worker URLs for these routers, supporting features like PD disaggregation [src/dstack/_internal/proxy/gateway/services/nginx.py:153-163]().

Sources: [src/dstack/_internal/proxy/gateway/services/nginx.py:114-146](), [src/dstack/_internal/core/models/routers.py:23-27]()

---

## SSH Fleet Management

SSH fleets allow `dstack` to orchestrate workloads on pre-existing servers (on-prem or other clouds) by connecting via SSH.

### SSH Connectivity and Tunnels

The proxy layer uses `SSHTunnel` to establish secure connections to service replicas. It supports multiple proxy hops, including a "head proxy" (bastion) and an instance-level proxy [src/dstack/_internal/proxy/lib/services/service_connection.py:51-72]().

**Replica Connection Model:**
- **ssh_destination**: The final target (e.g., `root@localhost` for dockerized jobs) [src/dstack/_internal/proxy/lib/models.py:24-25]().
- **ssh_proxy**: The intermediate jump host [src/dstack/_internal/proxy/lib/models.py:26]().
- **ssh_head_proxy**: An optional top-level bastion host [src/dstack/_internal/proxy/lib/models.py:30]().

Sources: [src/dstack/_internal/proxy/lib/services/service_connection.py:38-79](), [src/dstack/_internal/proxy/lib/models.py:21-33]()

---

## GPU Optimization

dstack supports `NVIDIA`, `AMD`, `Google TPU`, and `Tenstorrent` accelerators [README.md:21-23](). Optimization involves hardware-specific device mapping and monitoring.

### DCGM and Metrics

For NVIDIA GPUs, the system can monitor health and performance using DCGM. The `ServiceStats` and `StatsCollector` in the gateway/proxy layers help track service-level metrics which can be used for auto-scaling decisions.

Sources: [src/dstack/_internal/server/services/gateways/client.py:14-15](), [src/dstack/_internal/proxy/gateway/services/registry.py:32-33]()

---

## Proxy Architecture

The `dstack-proxy` is a core component that facilitates communication between the user/gateway and the service replicas running on instances.

### Connection Pooling

The `ServiceConnectionPool` manages active `ServiceConnection` objects. It prevents leaking resources by clearing cookies and reusing tunnels for requests to the same replica [src/dstack/_internal/proxy/lib/services/service_connection.py:32-35]().

**Proxy Logic Flow:**
1. A request arrives for a service.
2. The proxy looks up the service and its replicas in the `BaseProxyRepo` [src/dstack/_internal/proxy/lib/repo.py:29-30]().
3. A connection is retrieved or created in the `ServiceConnectionPool` [src/dstack/_internal/proxy/lib/services/service_connection.py:108-115]().
4. The request is forwarded over a Unix socket that is tunneled to the replica's app port [src/dstack/_internal/proxy/lib/services/service_connection.py:65-70]().

Sources: [src/dstack/_internal/proxy/lib/services/service_connection.py:100-139](), [src/dstack/_internal/proxy/lib/services/service_connection.py:140-163](), [src/dstack/_internal/server/services/proxy/repo.py:38-45]()

For more details, see the child pages:
- [Distributed Training](#10.1)
- [Model Serving](#10.2)
- [SSH Fleet Management](#10.3)
- [GPU Optimization](#10.4)
- [Proxy Architecture](#10.5)

---

