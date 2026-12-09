<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 8 Administration and Debugging · fetched 2026-11-28 -->

# Administration and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [src/client/admin.go](src/client/admin.go)
- [src/client/debug.go](src/client/debug.go)
- [src/enterprise/enterprise.pb.go](src/enterprise/enterprise.pb.go)
- [src/enterprise/enterprise.proto](src/enterprise/enterprise.proto)
- [src/internal/config/config.pb.go](src/internal/config/config.pb.go)
- [src/internal/config/config.proto](src/internal/config/config.proto)
- [src/internal/testutil/BUILD.bazel](src/internal/testutil/BUILD.bazel)
- [src/server/admin/cmds/cmds.go](src/server/admin/cmds/cmds.go)
- [src/server/admin/server/api_server.go](src/server/admin/server/api_server.go)
- [src/server/auth/cmds/configure.go](src/server/auth/cmds/configure.go)
- [src/server/auth/server/testing/BUILD.bazel](src/server/auth/server/testing/BUILD.bazel)
- [src/server/auth/server/testing/config_test.go](src/server/auth/server/testing/config_test.go)
- [src/server/auth/server/testing/oidc_test.go](src/server/auth/server/testing/oidc_test.go)
- [src/server/config/cmds.go](src/server/config/cmds.go)
- [src/server/config/cmds_test.go](src/server/config/cmds_test.go)
- [src/server/debug/cmds/cmds.go](src/server/debug/cmds/cmds.go)
- [src/server/debug/server/server.go](src/server/debug/server/server.go)
- [src/server/debug/server/server_test.go](src/server/debug/server/server_test.go)
- [src/server/enterprise/cmds/cmds.go](src/server/enterprise/cmds/cmds.go)
- [src/server/enterprise/server/api_server.go](src/server/enterprise/server/api_server.go)
- [src/server/license/cmds/cmds.go](src/server/license/cmds/cmds.go)
- [src/server/license/server/api_server.go](src/server/license/server/api_server.go)
- [src/server/transaction/cmds/cmds.go](src/server/transaction/cmds/cmds.go)
- [src/server/transaction/cmds/cmds_test.go](src/server/transaction/cmds/cmds_test.go)
- [src/server/transaction/server/api_server.go](src/server/transaction/server/api_server.go)

</details>



This document covers the tools and commands available for administering and debugging a Pachyderm cluster. It explains how to inspect cluster state, collect diagnostic information, manage configurations, and troubleshoot common issues in a Pachyderm deployment.

## Cluster Administration

Pachyderm provides several commands and APIs for cluster administration tasks such as inspecting cluster state, managing configurations, and restarting components.

### Inspecting Cluster State

You can inspect the state of your Pachyderm cluster using the `pachctl inspect cluster` command, which provides information about the cluster ID, deployment ID, and other metadata.

```bash
pachctl inspect cluster
```

For more detailed information in a structured format:

```bash
pachctl inspect cluster --output json
```

Sources: [src/server/admin/cmds/cmds.go:16-74](), [src/client/admin.go:1-28]()

### Cluster Restart

When necessary, you can restart all Pachyderm pods using the admin API:

```bash
pachctl restart cluster --reason "Brief explanation of restart reason"
```

This operation schedules all Pachyderm pods to restart as soon as possible. Note that all ongoing work will be lost.

Sources: [src/server/admin/cmds/cmds.go:50-71](), [src/server/admin/server/api_server.go:175-196]()

## Debug Tools

Pachyderm includes a comprehensive set of debugging tools to help diagnose and troubleshoot issues.

### Debug Architecture

```mermaid
graph TD
    Client["pachctl debug commands"]
    DebugClient["debug.DebugClient"]
    DebugServer["debugServer (implements debug.DebugServer)"]
    
    subgraph "Debugging Components"
        Profile["Profile Collection (CPU, heap, etc.)"]
        Binary["Binary Collection"]
        Dump["Dump Generation"]
        Logs["Log Collection"]
        Trace["Trace Collection"]
    end
    
    Client -->|"RPC calls"| DebugClient
    DebugClient -->|"gRPC"| DebugServer
    DebugServer -->|"implements"| Profile
    DebugServer -->|"implements"| Binary
    DebugServer -->|"implements"| Dump
    DebugServer -->|"implements"| Logs
    DebugServer -->|"implements"| Trace
    
    Profile -->|"collects from"| PachdPods["Pachd & Worker Pods"]
    Binary -->|"collects from"| PachdPods
    Dump -->|"collects from"| PachdPods
    Logs -->|"collects from"| PachdPods
    Logs -->|"integrates with"| Loki["Loki (if configured)"]
```

Sources: [src/server/debug/server/server.go:65-108](), [src/server/debug/cmds/cmds.go:27-394]()

### Debug Dumps

The debug dump functionality creates a comprehensive archive of diagnostic information from a Pachyderm cluster:

```bash
pachctl debug dump output.tgz
```

This collects:
- Version information
- Database dumps
- Source repositories
- Helm configuration
- Profiles (CPU, memory, etc.)
- Logs
- Kubernetes resource descriptions

For a customized set of debugging information:

```bash
pachctl debug template > debug-template.yaml
# Edit debug-template.yaml to customize
pachctl debug dump --template debug-template.yaml output.tgz
```

Sources: [src/server/debug/cmds/cmds.go:107-195](), [src/server/debug/server/server.go:111-204]()

### Profiling

You can collect performance profiles of Pachyderm components:

```bash
# Collect a CPU profile from pachd
pachctl debug profile cpu --pachd cpu.tgz

# Collect a heap profile from a specific worker
pachctl debug profile heap --worker worker-pod-name heap.tgz

# Collect a profile from a specific pipeline
pachctl debug profile goroutine --pipeline pipeline-name goroutine.tgz
```

Available profile types include:
- `cpu` - CPU utilization profile (requires duration)
- `heap` - Memory allocation profile
- `goroutine` - Running goroutines
- `block` - Blocking operations
- `mutex` - Mutex contention

Sources: [src/server/debug/cmds/cmds.go:39-77](), [src/server/debug/server/server.go:792-907]()

### Binary Collection

For advanced debugging, you can retrieve the binaries running in Pachyderm pods:

```bash
pachctl debug binary --pachd pachd-binary.tgz
pachctl debug binary --worker worker-pod-name worker-binary.tgz
```

Sources: [src/server/debug/cmds/cmds.go:79-105](), [src/server/debug/server/server.go:909-928]()

### Log Level Adjustment

You can dynamically change log levels to get more detailed information for troubleshooting:

```bash
# Set pachd logs to debug level for 5 minutes
pachctl debug log-level debug --duration 5m

# Set gRPC logs to info level for 10 minutes
pachctl debug log-level info --grpc --duration 10m
```

Sources: [src/server/debug/cmds/cmds.go:267-316]()

### Go Traces

For advanced debugging of performance issues:

```bash
pachctl debug trace trace-output.out
```

This will collect a Go execution trace, which can be analyzed with the Go trace tools.

Sources: [src/server/debug/cmds/cmds.go:318-387]()

## Configuration Management

Pachyderm uses contexts to manage connections to different clusters. This section covers how to manage these configurations.

### Configuration Architecture

```mermaid
graph TD
    subgraph "Client Configuration"
        ConfigFile["~/.pachyderm/config.json"]
        Contexts["Contexts Map"]
        ActiveContext["Active Context"]
        EnterpriseContext["Enterprise Context"]
    end
    
    subgraph "Context Contents"
        PachdAddress["pachd_address"]
        ClusterName["cluster_name"]
        AuthInfo["auth_info"]
        Namespace["namespace"]
        Project["project"]
        ServerCAs["server_cas"]
        ClusterDeploymentID["cluster_deployment_id"]
    end
    
    ConfigFile -->|"contains"| Contexts
    ConfigFile -->|"references"| ActiveContext
    ConfigFile -->|"references"| EnterpriseContext
    Contexts -->|"contains"| Context1["Context 1"]
    Contexts -->|"contains"| Context2["Context 2"]
    Context1 -->|"contains"| PachdAddress
    Context1 -->|"contains"| ClusterName
    Context1 -->|"contains"| AuthInfo
    Context1 -->|"contains"| Namespace
    Context1 -->|"contains"| Project
    Context1 -->|"contains"| ServerCAs
    Context1 -->|"contains"| ClusterDeploymentID
    
    PachctlCmd["pachctl Commands"] -->|"reads/writes"| ConfigFile
    PachctlCmd -->|"uses active context for"| PachydermCluster["Pachyderm Cluster"]
```

Sources: [src/server/config/cmds.go:10-611](), [src/internal/config/config.proto:1-171]()

### Managing Contexts

Connect to a Pachyderm cluster:

```bash
pachctl connect host:port
# Or with an alias
pachctl connect host:port --alias my-cluster
```

List available contexts:

```bash
pachctl config list context
```

Get the active context:

```bash
pachctl config get active-context
```

Set the active context:

```bash
pachctl config set active-context my-cluster
```

Get information about a specific context:

```bash
pachctl config get context my-cluster
```

Update a context:

```bash
pachctl config update context my-cluster --pachd-address newhost:port
pachctl config update context my-cluster --project myproject
```

Delete a context:

```bash
pachctl config delete context my-cluster
```

Sources: [src/server/config/cmds.go:55-178](), [src/server/config/cmds.go:245-497]()

### Managing Metrics

You can enable or disable metrics collection:

```bash
# Check current metrics setting
pachctl config get metrics

# Enable metrics
pachctl config set metrics true

# Disable metrics
pachctl config set metrics false
```

Sources: [src/server/config/cmds.go:114-151]()

## Transaction Management

Transactions allow you to perform multiple operations atomically. This section covers commands for managing transactions.

### Transaction Commands

Start a new transaction:

```bash
pachctl start transaction
```

Stop modifying the current transaction:

```bash
pachctl stop transaction
```

Execute and clear the current transaction:

```bash
pachctl finish transaction
```

Cancel and delete a transaction:

```bash
pachctl delete transaction
```

Inspect transaction details:

```bash
pachctl inspect transaction
```

List transactions:

```bash
pachctl list transaction
```

Sources: [src/server/transaction/cmds/cmds.go:18-330](), [src/server/transaction/server/api_server.go:1-83]()

## Troubleshooting

This section covers common troubleshooting scenarios and techniques.

### Debugging Connectivity Issues

If you're having trouble connecting to your Pachyderm cluster:

1. Verify the active context:
   ```bash
   pachctl config get active-context
   ```

2. Inspect the context configuration:
   ```bash
   pachctl config get context <context-name>
   ```

3. Check if the cluster is accessible:
   ```bash
   pachctl version
   ```

4. Inspect the cluster state:
   ```bash
   pachctl inspect cluster
   ```

### Kubernetes Debugging

Pachyderm runs on Kubernetes, so many issues can be diagnosed using Kubernetes tools:

```bash
# Get all Pachyderm pods
kubectl get pods -l suite=pachyderm

# Get logs from pachd pod
kubectl logs -l app=pachd

# Describe pachd pod
kubectl describe pod -l app=pachd
```

For a comprehensive dump of Kubernetes resources:

```bash
pachctl debug dump kube-debug.tgz
```

Sources: [etc/testing/circle/kube_debug.sh:1-62]()

### Common Issues and Solutions

#### Pipelines Stuck in Starting State

If pipelines are stuck in a starting state:

1. Check the worker pods:
   ```bash
   kubectl get pods -l app=pipeline
   ```

2. Examine the worker logs:
   ```bash
   kubectl logs <worker-pod-name>
   ```

3. Collect a debug dump focused on the pipeline:
   ```bash
   pachctl debug dump --pipeline <pipeline-name> pipeline-debug.tgz
   ```

#### Cluster Performance Issues

For performance issues:

1. Collect CPU profiles from pachd:
   ```bash
   pachctl debug profile cpu --pachd --duration 2m cpu-profile.tgz
   ```

2. Check resource utilization:
   ```bash
   kubectl top pods -l suite=pachyderm
   ```

3. Monitor Pachyderm metrics (if enabled):
   ```bash
   curl http://<minikube-ip>:30656/metrics
   ```

#### Database Issues

For database-related issues:

1. Include database information in a debug dump:
   ```bash
   pachctl debug dump --database db-debug.tgz
   ```

2. Check PostgreSQL logs:
   ```bash
   kubectl logs postgres-0
   ```

Sources: [src/server/debug/server/server.go:375-389]()

## Additional Resources

- For information about auth-related debugging, see Authentication and Authorization
- For pipeline debugging, see Pipeline Processing System (PPS)
- For deployment issues, see Deployment and Configuration

## Appendix: Key Components

### Admin API Server

The Admin API Server provides administrative functions for managing Pachyderm clusters.

| Method | Description |
|--------|-------------|
| `InspectCluster` | Returns information about the Pachyderm cluster, including ID, deployment ID, metadata, and version compatibility |
| `RestartPachyderm` | Schedules all Pachyderm pods to restart as soon as possible |

Sources: [src/server/admin/server/api_server.go:1-196]()

### Debug Server

The Debug Server provides comprehensive debugging capabilities.

| Method | Description |
|--------|-------------|
| `Profile` | Collects performance profiles (CPU, heap, etc.) |
| `Binary` | Collects binary executables from Pachyderm components |
| `DumpV2` | Generates comprehensive debugging archives |
| `SetLogLevel` | Adjusts log verbosity levels |
| `Trace` | Collects Go execution traces |

Sources: [src/server/debug/server/server.go:65-944]()

### Debug Commands

The pachctl debug commands interface with the Debug Server.

| Command | Description |
|---------|-------------|
| `debug profile` | Collects performance profiles |
| `debug binary` | Collects binary executables |
| `debug template` | Creates a customizable debugging template |
| `debug dump` | Collects comprehensive debugging information |
| `debug log-level` | Adjusts log levels |
| `debug trace` | Collects Go execution traces |
| `debug analyze` | Analyzes debug dumps |

Sources: [src/server/debug/cmds/cmds.go:27-394]()

### Configuration Commands

The pachctl config commands manage Pachyderm configurations.

| Command | Description |
|---------|-------------|
| `config get` | Gets configuration values |
| `config set` | Sets configuration values |
| `config update` | Updates configurations |
| `config delete` | Deletes configurations |
| `config list` | Lists configurations |
| `connect` | Connects to a Pachyderm cluster |

Sources: [src/server/config/cmds.go:55-576]()

---

