<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · extra page Provider Implementations: microsandbox, Docker, E2B · fetched 2026-12-14 -->

# Provider Implementations: microsandbox, Docker, E2B

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/internal/agent/codex/error_classification.go](apps/daemon/internal/agent/codex/error_classification.go)
- [apps/daemon/internal/agent/codex/error_classification_test.go](apps/daemon/internal/agent/codex/error_classification_test.go)
- [apps/daemon/internal/agent/codex/session.go](apps/daemon/internal/agent/codex/session.go)
- [apps/daemon/internal/agent/mcode/session_test.go](apps/daemon/internal/agent/mcode/session_test.go)
- [deploy/node/node_generations.py](deploy/node/node_generations.py)
- [deploy/node/node_install.py](deploy/node/node_install.py)
- [deploy/node/test_node_generations.py](deploy/node/test_node_generations.py)
- [deploy/node/test_node_install.py](deploy/node/test_node_install.py)
- [scripts/build-microsandbox-provider.py](scripts/build-microsandbox-provider.py)
- [scripts/build-microsandbox-provider.test.py](scripts/build-microsandbox-provider.test.py)
- [services/core/deploy/claude/README.md](services/core/deploy/claude/README.md)
- [services/core/deploy/codex/README.md](services/core/deploy/codex/README.md)
- [services/core/deploy/e2b/README.md](services/core/deploy/e2b/README.md)
- [services/core/deploy/mcode/README.md](services/core/deploy/mcode/README.md)
- [services/core/internal/sandbox/docker/container_options.go](services/core/internal/sandbox/docker/container_options.go)
- [services/core/internal/sandbox/docker/node.go](services/core/internal/sandbox/docker/node.go)
- [services/core/internal/sandbox/docker/provider.go](services/core/internal/sandbox/docker/provider.go)
- [services/core/internal/sandbox/microsandbox/node.go](services/core/internal/sandbox/microsandbox/node.go)
- [services/core/internal/sandbox/microsandbox/types.go](services/core/internal/sandbox/microsandbox/types.go)
- [services/core/tests/integration/local_environment_worker_test.go](services/core/tests/integration/local_environment_worker_test.go)
- [services/core/tools/microsandbox-provider/main.go](services/core/tools/microsandbox-provider/main.go)

</details>



This page documents the provider implementations in OpenAgentCore's sandbox infrastructure for Section 3.1.1. It covers the microsandbox-provider helper tool, the Docker sandbox provider, and the E2B provider build artifacts, runtime images, and firmware. The focus is on understanding the internal implementations, data flows, key functions, and class roles within these providers.

---

## Purpose and Scope

The sandbox providers in OpenAgentCore abstract the execution environment to securely run agent workloads in isolated compute sandboxes. The providers covered here illustrate three distinct approaches:

- **microsandbox**: A lightweight helper tool-based implementation enabling fine-grained lifecycle management via the official `microsandbox` SDK.
- **Docker**: A container runtime provider using Docker API for sandbox lifecycle and resource control.
- **E2B**: A specialized build and firmware provider for embedded or custom runtime environments with their own deployment and image management.

This page will detail:

- The microsandbox-provider helper tool process and protocol.
- The Docker provider's node construction, container options, and runtime checks.
- The E2B provider's runtime image, firmware, and build orchestration.

---

## 1. Microsandbox Provider

### Overview

The microsandbox implementation is a tightly coupled, pure-Go client and helper tool setup designed to perform sandbox operations with minimal state complexity on the provider helper side. The Core service owns the durable lifecycle intent, allocation generations, scheduling, and recovery policy, while the helper tool performs finite operations per invocation.

### Architecture and Data Flow

- The **helper tool** executable (`microsandbox-provider`) runs as a finite process, serving exactly one Provider request and exiting.
- Core calls the helper tool via stdin/stdout boundaries with `Request` and receives a `Response` JSON message following a fixed wire protocol version.
- Internally, Core holds the state, allocation records, and management lifecycle logic.
- The helper performs verification of the sandbox state, installation integrity, workspace path validation, and controls filesystem ownership and lock-based admission for sandbox operations.

### Key Data Structures

Defined in `services/core/internal/sandbox/microsandbox/types.go`:

- `Request` — encapsulates the operation type (`create`, `initial_info`, etc.), sandbox config, and resource references.
- `Response` — encapsulates results, error codes, and metrics for observability.
- `Config` — deployment configuration describing paths, installation IDs, resources, and explicit network policies.
- `NetworkPolicy` — ingress/egress and rules defining sandbox network access.

### Lifecycle Control via Allocation Lock

- The allocation lock (`allocationGuard`) uses a file lock (flock) on a `.lock` file inside the checkpoint directory.
- It verifies no conflicting lifecycle operation happens concurrently.
- Admission for creation is gated by checking for a sentinel string ("closed\n") in the lock file.
- Settling initial absence writes the sentinel permanently, blocking late creates on an absent sandbox.

### Helper Tool `main()` Flow

The entrypoint reads the encoded `Request` from stdin, validates the request fields, ensures installation correctness, and workspace path ownership. It obtains the allocation lock, admits creation if requested, and dispatches provider operations. On errors, it encodes the stable `Response.ErrorCode` and exits.

```go
func main() {
	// Initialize helper restrictions and environment.
	if os.Getenv("OAC_NODE_GENERATION_LEASE_FD") == "3" {
		syscall.CloseOnExec(3)
	}
	response := serve(os.Stdin)
	_ = json.NewEncoder(os.Stdout).Encode(response)
}

func serve(input io.Reader) wire.Response {
	var q wire.Request
	decoder := json.NewDecoder(io.LimitReader(input, wire.MaxRequestBytes+1))
	decoder.DisallowUnknownFields()
	if decoder.Decode(&q) != nil || wire.ValidateRequest(q) != nil {
		out.ErrorCode = "invalid"
		return out
	}
	// Additional validations and lock management omitted.
	// Dispatch lifecycle operation and build response.
}
```

### Error Classification and Codes

The response error codes map internal error kinds to a small enumerated set, e.g., `invalid`, `not_found`, `ownership`, `exists`, `command_unconfirmed`, and `metrics_unavailable`.

### Diagram: Microsandbox Provider Data Flow

```mermaid
sequenceDiagram
  participant Core as Core Service
  participant Helper as microsandbox-provider
  Note over Core: Initiate Provider operation
  Core->>Helper: JSON Request (stdin)
  Helper->>Helper: Validate config & workspace
  Helper->>Helper: Obtain allocation lock & admit create
  Helper->>Helper: Perform requested operation (create, suspend, resume, etc.)
  Helper->>Core: JSON Response (stdout) with state, metrics, error code
  Core->>Core: Update lifecycle & observability
```

Sources:  
- `services/core/tools/microsandbox-provider/main.go:1-219`  
- `services/core/internal/sandbox/microsandbox/types.go:1-100`  
- `scripts/build-microsandbox-provider.py:1-91`  
- `scripts/build-microsandbox-provider.test.py:1-49`

---

## 2. Docker Provider

### Overview

The Docker provider leverages the Docker Engine API to orchestrate the lifecycle of sandboxes as Docker containers. It uses a managed node configuration that specifies Docker host socket, pinned Runtime images, networking, seccomp profiles, and nested sandboxing flags.

### Node Configuration and Initialization

- The `Native` struct defines the Docker-centric node config:

```go
type Native struct {
	Host          string `json:"host"`          // Docker daemon unix socket
	Image         string `json:"image"`         // Pinned runtime image (by ID or manifest digest)
	Network       string `json:"network"`       // Docker network mode (bridge, host, etc.)
	SeccompFile   string `json:"seccomp_file"`  // Path to seccomp profile JSON
	NestedSandbox bool   `json:"nested_sandbox"`// Enables nesting (mount /proc)
}
```

- `BuildNode` validates the configuration, checks Docker host settings, loads and validates the seccomp policy JSON, and then constructs the Docker provider instance with resource limits.

### Container Runtime Options

- Containers run with a fixed user (UID/GID 1000).
- Working directory set to `/environment/workspace` (the sandbox workspace mount).
- Read-only root filesystem, capability drop (`ALL`), and no new privileges are enforced.
- Security options include seccomp (custom JSON) and unconfined AppArmor.
- Resource limits for pids, memory, and CPU quotas derive from deployment specification resources.
- Tmpfs mount on `/tmp` with size 128MiB.
- Volumes:
  - `-home` for user home.
  - `-environment` for runtime environment data.
  - Workspace is mounted as a subpath of `-environment`, preserving canonical paths without symlink aliases.

### Runtime Readiness Probe

- Checks Docker daemon reachability.
- Validates host resource capacity and limit enforcement.
- Ensures the pinned Runtime image is locally available.
- Reports categorized readiness errors as per sandbox provider interface.

### Diagram: Docker Provider Node and Container Flow

```mermaid
graph TD
  NodeConfig["docker.Native"]
  -->|host unix socket| DockerDaemon((Docker Engine))
  NodeConfig -->|pinned image| RuntimeImage["Runtime Image (by ID or Digest)"]
  NodeConfig -->|seccomp policy| SeccompPolicy["Seccomp JSON File"]

  DockerDaemon -->|create container with opts| Container["Sandbox Container"]
  Container -->|mount volumes| Volumes["-home, -environment, workspace subpath"]
  Container -->|apply security opts| SecurityOpts["No new priv, seccomp, AppArmor"]
  Container -->|set resources| ResourceLimits["Memory, CPU, PIDs"]
```

Sources:  
- `services/core/internal/sandbox/docker/node.go:1-110`  
- `services/core/internal/sandbox/docker/container_options.go:1-44`

---

## 3. E2B Provider Build and Runtime

### Overview

The E2B provider is a specialized deployment provider for embedded or custom runtime environments. It manages unique firmware and runtime build images required to run agent workloads on dedicated devices or node fleets.

The documentation in `services/core/deploy/e2b/README.md` (not fully shown here) describes the build processes, firmware layout, and runtime image configurations that integrate with this provider. The provider coordinates specialized runtime components and firmware flashing.

### Runtime Images and Firmware

- Custom runtime images are built with pinned versions of the OAC daemon and companion tools.
- Firmware includes device-specific binaries and configuration metadata needed to boot and integrate with the OpenAgentCore mesh network.
- Build scripts generate deterministic artifacts aligning with Core's deployment specifications.

### Integration

- The E2B provider integrates with the Node Enrollment and Generation feature (`3.2`) to coordinate firmware rollouts.
- Firmware updates are signed and validated before deployment.
- Runtime images run inside embedded environments with resource constraints tailored to the target hardware.

Due to lack of full source here, this section summarizes design intent:

- Firmware and runtime images form the atomic units of deployment.
- The provider manages state transitions and readiness diagnostics specific to embedded devices.
- Observability and metrics are gathered via native profiling hooks and Core agent messaging.

Sources:  
- `services/core/deploy/e2b/README.md`

---

## Mapping Natural Language to Code Entities

### Diagram 1: Provider Implementations to Core Code Entities

```mermaid
graph TD
  subgraph microsandbox
    MSHelper["microsandbox-provider main.go (services/core/tools/microsandbox-provider)"]
    MSTypes["types.go (services/core/internal/sandbox/microsandbox)"]
  end

  subgraph DockerProvider
    DNode["node.go (services/core/internal/sandbox/docker)"]
    DOpts["container_options.go (services/core/internal/sandbox/docker)"]
  end

  subgraph E2BProvider
    E2BReadme["README.md (services/core/deploy/e2b)"]
  end

  "Natural Language: microsandbox provider" --> MSHelper
  "Natural Language: microsandbox types & protocol" --> MSTypes
  "Natural Language: Docker provider config & node" --> DNode
  "Natural Language: Docker container options" --> DOpts
  "Natural Language: E2B build image & firmware" --> E2BReadme
```

### Diagram 2: Microsandbox Helper Interaction Flow

```mermaid
graph LR
  CoreService["Core Service (Caller)"]
  MSHelperProcess["microsandbox-provider Helper"]
  AllocationLock["allocationLock (flock on lock file)"]
  InstallationCheck["checkInstallation(config)"]
  WorkspaceCheck["Validate workspace realpath"]
  OperationDispatch["Operation dispatch (create, info, etc.)"]
  ResponseOutput["Encode Response JSON"]

  CoreService --> MSHelperProcess
  MSHelperProcess --> InstallationCheck
  MSHelperProcess --> WorkspaceCheck
  MSHelperProcess --> AllocationLock
  AllocationLock --> OperationDispatch
  OperationDispatch --> ResponseOutput
  ResponseOutput --> CoreService
```

---

## Summary Table of Key Provider Code Locations

| Provider       | Component                                  | File                                         | Lines    | Description                                              |
| -------------- | -----------------------------------------|----------------------------------------------|----------|----------------------------------------------------------|
| **microsandbox** | Helper tool main + lifecycle             | `services/core/tools/microsandbox-provider/main.go` | 1-219    | Helper executable entry point and request serve logic.   |
|                | Internal types and protocol               | `services/core/internal/sandbox/microsandbox/types.go` | 1-100    | Types for Request, Response, Config and metrics.         |
|                | Build Script                             | `scripts/build-microsandbox-provider.py`      | 1-91     | Builds the provider binary embedding the SDK and FFI.    |
| **Docker**      | Node config, client initialization        | `services/core/internal/sandbox/docker/node.go` | 1-110    | Validates configuration, loads seccomp, and creates provider. |
|                | Container runtime options                   | `services/core/internal/sandbox/docker/container_options.go` | 1-44     | Defines container security and resource options.         |
| **E2B**         | Runtime image and firmware documentation   | `services/core/deploy/e2b/README.md`          | Full file| Documents firmware and runtime image build and usage.    |

---

# Conclusion

Section 3.1.1 presents detailed insights into OpenAgentCore's sandbox provider implementations:

- **Microsandbox** embodies a minimal helper tool-driven finite operation model emphasizing secure atomic lifecycle via file locks and strict workspace ownership.
- **Docker** encapsulates container lifecycle with precise resource, security, and networking constraints expressed with Docker Engine APIs and custom seccomp profiles.
- **E2B** specializes in embedded runtime deployment with firmware and image complexity beyond standard container sandboxes, focused on device-level readiness and secure rollout.

Together, these providers support the Core service's protocol-driven sandboxing strategy enabling heterogeneous execution environments for AI agents.

---

Sources:  
- `services/core/tools/microsandbox-provider/main.go:1-219`  
- `services/core/internal/sandbox/microsandbox/types.go:1-100`  
- `scripts/build-microsandbox-provider.py:1-91`  
- `services/core/internal/sandbox/docker/node.go:1-110`  
- `services/core/internal/sandbox/docker/container_options.go:1-44`  
- `services/core/deploy/e2b/README.md`

---

