<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 10 Reference · fetched 2026-11-12 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- examples/crd-client/create-gs.yaml
- examples/fleet.yaml
- examples/fleetautoscaler.yaml
- examples/gameserver.yaml
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/tests/test-runner.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- pkg/util/webhooks/webhooks_test.go
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/docs/Reference/fleet.md
- site/content/en/docs/Reference/fleetautoscaler.md
- site/content/en/docs/Reference/gameserver.md
- test/load/allocation/fleet.yaml
- test/load/allocation/scenario-fleet.yaml

</details>



This page provides quick reference materials for common Agones tasks, configurations, and build operations. For detailed specifications of Custom Resource Definitions, see:
- GameServer specification: [GameServer](#2.2)
- Fleet specification: [Fleet](#2.2)
- FleetAutoscaler specification: [FleetAutoscaler](#2.2)

For deployment and installation instructions, see [Deployment and Installation](#5).

---

## Makefile Targets

Agones uses a comprehensive Makefile-based build system located at [build/Makefile:1-1769](). All build, test, and deployment operations are orchestrated through Make targets.

### Primary Build Targets

| Target | Description | Key Components Built |
|--------|-------------|---------------------|
| `build` | Build all images and SDKs | Calls `build-images` and `build-sdks` |
| `build-images` | Build all Docker images | Controller, extensions, SDK server, ping, allocator, processor |
| `build-sdks` | Build all SDK packages | Node.js, C#, Rust, Unity, Go SDKs |
| `build-chart` | Package Helm chart | Creates versioned chart in `install/helm/bin/` |
| `gen-install` | Generate install.yaml | Renders Helm chart to raw Kubernetes manifests |

**Sources:** [build/Makefile:288-300]()

### Component-Specific Build Targets

```mermaid
graph TB
    subgraph "Controller Component"
        build-controller-binary["build-controller-binary"]
        build-controller-image["build-controller-image"]
        push-controller-image["push-controller-image"]
    end
    
    subgraph "Extensions Component"
        build-extensions-binary["build-extensions-binary"]
        build-extensions-image["build-extensions-image"]
        push-extensions-image["push-extensions-image"]
    end
    
    subgraph "SDK Server Component"
        build-agones-sdk-binary["build-agones-sdk-binary"]
        build-agones-sdk-image["build-agones-sdk-image"]
        push-agones-sdk-image["push-agones-sdk-image"]
    end
    
    subgraph "Allocator Component"
        build-allocator-binary["build-allocator-binary"]
        build-allocator-image["build-allocator-image"]
        push-allocator-image["push-allocator-image"]
    end
    
    subgraph "Ping Component"
        build-ping-binary["build-ping-binary"]
        build-ping-image["build-ping-image"]
        push-ping-image["push-ping-image"]
    end
    
    subgraph "Processor Component"
        build-processor-binary["build-processor-binary"]
        build-processor-image["build-processor-image"]
        push-processor-image["push-processor-image"]
    end
    
    build-controller-binary --> build-controller-image
    build-extensions-binary --> build-extensions-image
    build-agones-sdk-binary --> build-agones-sdk-image
    build-allocator-binary --> build-allocator-image
    build-ping-binary --> build-ping-image
    build-processor-binary --> build-processor-image
```

**Component Build Targets**

| Component | Binary Target | Image Target | Push Target |
|-----------|--------------|--------------|-------------|
| Controller | `build-controller-binary` | `build-controller-image` | `push-controller-image` |
| Extensions | `build-extensions-binary` | `build-extensions-image` | `push-extensions-image` |
| SDK Server | `build-agones-sdk-binary` | `build-agones-sdk-image` | `push-agones-sdk-image` |
| Allocator | `build-allocator-binary` | `build-allocator-image` | `push-allocator-image` |
| Ping | `build-ping-binary` | `build-ping-image` | `push-ping-image` |
| Processor | `build-processor-binary` | `build-processor-image` | `push-processor-image` |

**Sources:** [build/Makefile:487-797]()

### Test Targets

| Target | Description | Scope |
|--------|-------------|-------|
| `test` | Run all tests | Go tests, SDK tests, install.yaml validation, site tests, lint |
| `test-go` | Run Go unit tests | All Go packages under `pkg/`, `sdks/`, `cmd/` |
| `test-sdks` | Run SDK conformance tests | All language SDKs |
| `test-e2e` | Run end-to-end tests | Integration, failure, HA, allocator crash tests |
| `test-e2e-integration` | Run integration E2E tests | Full feature testing with configurable feature gates |
| `test-e2e-failure` | Run controller failure tests | Controller resilience testing |
| `test-e2e-ha-extensions` | Run extensions HA tests | Extensions high availability testing |
| `stress-test-e2e` | Run stress tests | Load testing with configurable stress level |
| `lint` | Run linters | Go linting (golangci-lint) and YAML validation |

**Sources:** [build/Makefile:312-424]()

### Installation and Deployment Targets

| Target | Description | Configuration |
|--------|-------------|---------------|
| `install` | Install Agones via Helm | Deploys to `agones-system` namespace with development settings |
| `uninstall` | Uninstall Agones | Removes Helm release |
| `update-allocation-certs` | Update allocation certificates | Extracts certs to `build/allocation/` |
| `push` | Push all images | Pushes all component images to registry |
| `push-chart` | Push Helm chart | Uploads chart to `gs://agones-chart` |

**Sources:** [build/Makefile:438-486]()

### SDK Build Targets

| SDK | Build Target | Location |
|-----|-------------|----------|
| Node.js | `build-sdk-js` | `sdks/nodejs/` |
| C# | `build-sdk-csharp` | `sdks/csharp/` |
| Rust | `build-sdk-rust` | `sdks/rust/` |
| Unity | `build-sdk-unity` | `sdks/unity/` |
| Go | `build-sdk-go` | `sdks/go/` |
| REST API | `gen-sdk-grpc` | Protobuf generation |

**Sources:** [build/includes/sdk.mk:1-200]()

### Development Environment Targets

| Target | Description | Use Case |
|--------|-------------|----------|
| `minikube-test-cluster` | Create Minikube test cluster | Local development |
| `kind-test-cluster` | Create Kind test cluster | CI/local development |
| `gcloud-test-cluster` | Create GKE test cluster | Cloud testing |
| `minikube-shell` | Open shell in build container | Interactive development |
| `ensure-build-image` | Build/verify build image | Prerequisite for most targets |

**Sources:** [build/includes/minikube.mk:1-100](), [build/includes/kind.mk:1-100](), [build/includes/google-cloud.mk:1-200]()

### Release Targets

| Target | Description | Phase |
|--------|-------------|-------|
| `create-release-branch` | Create release branch | Pre-release |
| `pre-build-release` | Validate and prepare | Pre-release |
| `do-release` | Execute SDK publishing | Release |
| `post-build-release` | Build and push artifacts | Post-release |

**Sources:** [build/includes/release.mk:31-115]()

---

## Port Policies

GameServers support four port allocation policies that control how ports are exposed and allocated. Each policy serves different use cases and has different implications for port management.

```mermaid
graph TB
    subgraph "Dynamic Port Policy"
        Dynamic_Request["GameServer Spec<br/>portPolicy: Dynamic<br/>containerPort: 7654"]
        Dynamic_System["System Allocates<br/>Free hostPort<br/>e.g., hostPort: 7234"]
        Dynamic_Result["Pod Configuration<br/>containerPort: 7654<br/>hostPort: 7234"]
        
        Dynamic_Request --> Dynamic_System
        Dynamic_System --> Dynamic_Result
    end
    
    subgraph "Static Port Policy"
        Static_Request["GameServer Spec<br/>portPolicy: Static<br/>containerPort: 7654<br/>hostPort: 7777"]
        Static_System["System Validates<br/>Port Availability"]
        Static_Result["Pod Configuration<br/>containerPort: 7654<br/>hostPort: 7777"]
        
        Static_Request --> Static_System
        Static_System --> Static_Result
    end
    
    subgraph "Passthrough Port Policy"
        Passthrough_Request["GameServer Spec<br/>portPolicy: Passthrough<br/>containerPort: omitted"]
        Passthrough_System["System Allocates<br/>hostPort: 7234<br/>Sets containerPort = hostPort"]
        Passthrough_Result["Pod Configuration<br/>containerPort: 7234<br/>hostPort: 7234"]
        
        Passthrough_Request --> Passthrough_System
        Passthrough_System --> Passthrough_Result
    end
    
    subgraph "None Port Policy"
        None_Request["GameServer Spec<br/>portPolicy: None<br/>containerPort: 7654"]
        None_System["System Ignores hostPort<br/>Uses containerPort only"]
        None_Result["Pod Configuration<br/>containerPort: 7654<br/>No hostPort binding"]
        
        None_Request --> None_System
        None_System --> None_Result
    end
```

### Port Policy Comparison Table

| Policy | hostPort Behavior | containerPort Behavior | Use Case | Port Range Support |
|--------|------------------|----------------------|----------|-------------------|
| `Dynamic` (default) | System allocates free port from range | User-specified, fixed | Cloud environments, dynamic scaling | Yes (via `range` field) |
| `Static` | User-specified, must be available | User-specified, fixed | On-premise, specific port requirements | No |
| `Passthrough` | System allocates, same as containerPort | Auto-set to match hostPort | SDK-based port discovery | Yes (via `range` field) |
| `None` | Ignored, not bound | User-specified or optional | Service mesh, no direct external access | No |

**Sources:** [site/content/en/docs/Reference/gameserver.md:136-141](), [examples/gameserver.yaml:45-54]()

### Port Policy Configuration Examples

#### Dynamic Port Policy
```yaml
ports:
  - name: default
    portPolicy: Dynamic
    containerPort: 7654
    protocol: UDP
    range: default  # Optional: Beta feature (PortRanges)
```

**Behavior:** System allocates an available `hostPort` from the configured port range (default: 7000-8000). Game clients connect to the allocated `hostPort`. The game server listens on `containerPort` 7654.

**Sources:** [examples/gameserver.yaml:39-62](), [install/helm/agones/values.yaml:350-351]()

#### Static Port Policy
```yaml
ports:
  - name: default
    portPolicy: Static
    containerPort: 7654
    hostPort: 7777
    protocol: UDP
```

**Behavior:** System uses the specified `hostPort` 7777. User must ensure port availability. Game clients connect to port 7777. Suitable for on-premise deployments with fixed port assignments.

**Sources:** [site/content/en/docs/Reference/gameserver.md:32-38]()

#### Passthrough Port Policy
```yaml
ports:
  - name: default
    portPolicy: Passthrough
    # containerPort is NOT specified - will be set automatically
    protocol: UDP
    range: game  # Optional: Beta feature (PortRanges)
```

**Behavior:** System allocates a `hostPort` and sets `containerPort` to the same value. Game server must query the SDK to discover which port to listen on. Useful for flexible port allocation.

**Sources:** [site/content/en/docs/Reference/gameserver.md:139-140]()

#### None Port Policy (Beta)
```yaml
ports:
  - name: default
    portPolicy: None
    containerPort: 7654  # Optional
    protocol: UDP
```

**Behavior:** No `hostPort` binding. Only `containerPort` is configured on the Pod. Used for service mesh scenarios or when external access is not required.

**Sources:** [site/content/en/docs/Reference/gameserver.md:140-141](), [examples/gameserver.yaml:52-53]()

### Port Range Configuration (Beta)

When the `PortRanges` feature gate is enabled, additional port ranges can be configured:

```yaml
# values.yaml
gameservers:
  minPort: 7000
  maxPort: 8000
  additionalPortRanges:
    game: [9000, 10000]
    voice: [11000, 12000]
```

GameServers can then reference specific ranges:

```yaml
ports:
  - name: game
    portPolicy: Dynamic
    containerPort: 7654
    range: game  # Uses ports 9000-10000
  - name: voice
    portPolicy: Dynamic
    containerPort: 8000
    range: voice  # Uses ports 11000-12000
```

**Sources:** [install/helm/agones/values.yaml:352-354]()

---

## Environment Variables and Command-Line Flags

Agones components are configured through a combination of environment variables, command-line flags, and Helm values. This section documents the key configuration options.

### Version Variables

| Variable | Default | Location | Description |
|----------|---------|----------|-------------|
| `VERSION` | `$(base_version)-dev-$(git-hash)` | Makefile | Full version string used for image tags |
| `base_version` | `1.57.0` | Makefile | Base semantic version |
| `REGISTRY` | `local` | Makefile | Docker registry for images |

**Sources:** [build/Makefile:26-111]()

### Build Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `KUBECONFIG` | `~/.kube/config` | Kubectl configuration path |
| `GCP_CLUSTER_NAME` | `test-cluster` | GCP cluster name for testing |
| `GCP_CLUSTER_ZONE` | `us-west1-c` | GCP cluster zone |
| `MINIKUBE_PROFILE` | `agones` | Minikube profile name |
| `KIND_PROFILE` | `agones` | Kind cluster name |
| `GO_BUILD_TAGS` | `none` | Go build tags |
| `WITH_WINDOWS` | `1` | Build Windows images |
| `WITH_ARM64` | `1` | Build ARM64 images |

**Sources:** [build/Makefile:38-82]()

### Test Configuration Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GS_TEST_IMAGE` | `us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40` | Game server image for E2E tests |
| `STRESS_TEST_LEVEL` | `20` | Stress test intensity (1-100) |
| `BETA_FEATURE_GATES` | See below | Beta features enabled for testing |
| `ALPHA_FEATURE_GATES` | See below | Alpha features enabled for testing |
| `E2E_USE_GOTESTSUM` | unset | Use gotestsum for E2E tests |

**Beta Feature Gates (enabled in tests):**
```
CountsAndLists=true&
GKEAutopilotExtendedDurationPods=true&
PortPolicyNone=true&
PortRanges=true&
RollingUpdateFix=true&
ScheduledAutoscaler=true&
SidecarContainers=true&
FleetAutoscaleRequestMetaData=true
```

**Alpha Feature Gates (enabled in tests):**
```
PlayerAllocationFilter=true&
PlayerTracking=true&
WasmAutoscaler=true&
Example=true
```

**Sources:** [build/Makefile:69-77]()

### Controller Configuration

The `agones-controller` binary supports the following flags (configured via Helm values):

```mermaid
graph LR
    subgraph "Controller Flags"
        logLevel["--log-level<br/>Default: info"]
        numWorkers["--num-workers<br/>Default: 100"]
        apiServerQPS["--api-server-qps<br/>Default: 400"]
        apiServerQPSBurst["--api-server-qps-burst<br/>Default: 500"]
        certFile["--cert-file"]
        keyFile["--key-file"]
    end
    
    subgraph "Helm Values"
        helm_logLevel["agones.controller.logLevel"]
        helm_numWorkers["agones.controller.numWorkers"]
        helm_qps["agones.controller.apiServerQPS"]
        helm_burst["agones.controller.apiServerQPSBurst"]
        helm_generateTLS["agones.controller.generateTLS"]
    end
    
    helm_logLevel -.->|maps to| logLevel
    helm_numWorkers -.->|maps to| numWorkers
    helm_qps -.->|maps to| apiServerQPS
    helm_burst -.->|maps to| apiServerQPSBurst
    helm_generateTLS -.->|controls| certFile
    helm_generateTLS -.->|controls| keyFile
```

| Helm Value | Flag | Default | Description |
|------------|------|---------|-------------|
| `agones.controller.logLevel` | `--log-level` | `info` | Logging level: info, debug, error, trace |
| `agones.controller.numWorkers` | `--num-workers` | `100` | Number of worker goroutines |
| `agones.controller.apiServerQPS` | `--api-server-qps` | `400` | Kubernetes API QPS limit |
| `agones.controller.apiServerQPSBurst` | `--api-server-qps-burst` | `500` | Kubernetes API burst limit |
| `agones.controller.maxCreationParallelism` | `--max-creation-parallelism` | `16` | Max parallel GameServer creations |
| `agones.controller.maxGameServerCreationsPerBatch` | `--max-gameserver-creations-per-batch` | `64` | Max GameServers created per batch |
| `agones.controller.maxDeletionParallelism` | `--max-deletion-parallelism` | `64` | Max parallel GameServer deletions |
| `agones.controller.maxGameServerDeletionsPerBatch` | `--max-gameserver-deletions-per-batch` | `64` | Max GameServers deleted per batch |
| `agones.controller.maxPodPendingCount` | `--max-pod-pending-count` | `5000` | Max pending Pods before throttling |
| `agones.controller.allocationBatchWaitTime` | `--allocation-batch-wait-time` | `500ms` | Batch wait time for allocations |

**Sources:** [install/helm/agones/values.yaml:86-104]()

### Extensions Configuration

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.extensions.logLevel` | `info` | Logging level |
| `agones.extensions.numWorkers` | `100` | Number of worker goroutines |
| `agones.extensions.apiServerQPS` | `400` | Kubernetes API QPS limit |
| `agones.extensions.apiServerQPSBurst` | `500` | Kubernetes API burst limit |
| `agones.extensions.allocationBatchWaitTime` | `500ms` | Batch wait time for allocations |
| `agones.extensions.webhooks.port` | `8081` | Webhook server port |
| `agones.extensions.http.port` | `8080` | HTTP server port |
| `agones.extensions.hostNetwork` | `false` | Run in host network mode (for AWS EKS) |

**Sources:** [install/helm/agones/values.yaml:110-170]()

### Allocator Configuration

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.allocator.logLevel` | `info` | Logging level |
| `agones.allocator.apiServerQPS` | `400` | Kubernetes API QPS limit |
| `agones.allocator.apiServerQPSBurst` | `500` | Kubernetes API burst limit |
| `agones.allocator.remoteAllocationTimeout` | `10s` | Timeout for single remote allocation |
| `agones.allocator.totalRemoteAllocationTimeout` | `30s` | Total timeout for all remote allocations |
| `agones.allocator.allocationBatchWaitTime` | `500ms` | Batch wait time for allocations |
| `agones.allocator.disableMTLS` | `false` | Disable mutual TLS |
| `agones.allocator.disableTLS` | `false` | Disable TLS entirely |

**Sources:** [install/helm/agones/values.yaml:219-290]()

### SDK Server Configuration

The SDK Server sidecar is configured via the GameServer spec:

| Field | Default | Description |
|-------|---------|-------------|
| `sdkServer.logLevel` | `Info` | Log level: Info, Debug, Error, Trace |
| `sdkServer.grpcPort` | `9357` | gRPC server port |
| `sdkServer.httpPort` | `9358` | HTTP gateway port |

Global SDK configuration via Helm:

| Helm Value | Default | Description |
|------------|---------|-------------|
| `agones.sdkServer.requestsRateLimit` | `500ms` | Rate limit for SDK requests |
| `agones.image.sdk.cpuRequest` | `30m` | CPU request for SDK sidecar |
| `agones.image.sdk.cpuLimit` | `0` | CPU limit (0 = unlimited) |
| `agones.image.sdk.memoryRequest` | `0` | Memory request (0 = unlimited) |
| `agones.image.sdk.memoryLimit` | `0` | Memory limit (0 = unlimited) |
| `agones.image.sdk.alwaysPull` | `false` | Always pull SDK sidecar image |

**Sources:** [site/content/en/docs/Reference/gameserver.md:64-78](), [install/helm/agones/values.yaml:56-57, 331-337]()

### GameServer Configuration

| Field | Default | Description |
|-------|---------|-------------|
| `gameservers.namespaces` | `["default"]` | Namespaces where GameServers can be created |
| `gameservers.minPort` | `7000` | Minimum port in default range |
| `gameservers.maxPort` | `8000` | Maximum port in default range |
| `gameservers.podPreserveUnknownFields` | `false` | Preserve unknown fields in Pod spec |
| `gameservers.lists.maxItems` | `1000` | Maximum items in a List |

**Sources:** [install/helm/agones/values.yaml:347-357]()

### Feature Gates Configuration

Feature gates are configured via the `agones.featureGates` Helm value as a string of key-value pairs:

```yaml
agones:
  featureGates: "CountsAndLists=true&PlayerTracking=false&WasmAutoscaler=true"
```

**Available Feature Gates:**

| Feature Gate | Stage | Default | Description |
|--------------|-------|---------|-------------|
| `CountsAndLists` | Beta | `true` | Generic tracking (counters, lists) |
| `GKEAutopilotExtendedDurationPods` | Beta | `true` | GKE Autopilot extended duration |
| `PortPolicyNone` | Beta | `true` | None port policy |
| `PortRanges` | Beta | `true` | Additional port ranges |
| `RollingUpdateFix` | Beta | `true` | Rolling update improvements |
| `ScheduledAutoscaler` | Beta | `true` | Schedule-based autoscaling |
| `SidecarContainers` | Beta | `true` | Sidecar container support |
| `FleetAutoscaleRequestMetaData` | Beta | `true` | Fleet metadata in webhook requests |
| `PlayerAllocationFilter` | Alpha | `false` | Player-based allocation filtering |
| `PlayerTracking` | Alpha | `false` | Player capacity tracking |
| `WasmAutoscaler` | Alpha | `false` | WebAssembly autoscaling |
| `Example` | Alpha | `false` | Example feature for testing |

**Sources:** [build/Makefile:71-77](), [install/helm/agones/values.yaml:18]()

---

## SDK Versioning

All SDKs are versioned synchronously with the core Agones release. The version is managed in multiple locations and must be kept in sync.

```mermaid
graph TB
    subgraph "Version Source"
        Makefile["build/Makefile<br/>base_version = 1.57.0"]
    end
    
    subgraph "SDK Versions"
        NodeJS["sdks/nodejs/package.json<br/>version: 1.57.0-dev"]
        CSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>Version: 1.57.0-dev"]
        Rust["sdks/rust/Cargo.toml<br/>version = 1.57.0-dev"]
        Unity["sdks/unity/package.json<br/>version: 1.57.0-dev"]
    end
    
    subgraph "Helm Chart"
        HelmChart["install/helm/agones/Chart.yaml<br/>version: 1.57.0-dev<br/>appVersion: 1.57.0-dev"]
    end
    
    subgraph "Container Images"
        Images["Image Tags<br/>agones-controller:1.57.0-dev<br/>agones-sdk:1.57.0-dev<br/>etc."]
    end
    
    Makefile -.->|synced with| NodeJS
    Makefile -.->|synced with| CSharp
    Makefile -.->|synced with| Rust
    Makefile -.->|synced with| Unity
    Makefile -.->|synced with| HelmChart
    Makefile -.->|synced with| Images
```

### Version Synchronization Table

| Location | Field | Example Value |
|----------|-------|---------------|
| `build/Makefile` | `base_version` | `1.57.0` |
| `build/Makefile` | `VERSION` | `1.57.0-dev-a1b2c3d` |
| `sdks/nodejs/package.json` | `version` | `1.57.0-dev` |
| `sdks/csharp/sdk/csharp-sdk.csproj` | `<Version>` | `1.57.0-dev` |
| `sdks/csharp/sdk/AgonesSDK.nuspec` | `<version>` | `1.57.0-dev` |
| `sdks/rust/Cargo.toml` | `version` | `1.57.0-dev` |
| `sdks/unity/package.json` | `version` | `1.57.0-dev` |
| `install/helm/agones/Chart.yaml` | `version` | `1.57.0-dev` |
| `install/helm/agones/Chart.yaml` | `appVersion` | `1.57.0-dev` |
| `install/helm/agones/values.yaml` | `agones.image.tag` | `1.57.0-dev` |

**Sources:** [build/Makefile:27-36](), [sdks/nodejs/package.json:29](), [sdks/csharp/sdk/csharp-sdk.csproj:16](), [sdks/csharp/sdk/AgonesSDK.nuspec:5](), [sdks/rust/Cargo.toml:17](), [sdks/unity/package.json:3](), [install/helm/agones/Chart.yaml:18-19](), [install/helm/agones/values.yaml:324]()

### Container Image Registry

| Image | Registry Path | Purpose |
|-------|--------------|---------|
| Controller | `us-docker.pkg.dev/agones-images/release/agones-controller` | GameServer lifecycle management |
| Extensions | `us-docker.pkg.dev/agones-images/release/agones-extensions` | Webhooks and validations |
| SDK Server | `us-docker.pkg.dev/agones-images/release/agones-sdk` | SDK sidecar container |
| Allocator | `us-docker.pkg.dev/agones-images/release/agones-allocator` | GameServer allocation service |
| Ping | `us-docker.pkg.dev/agones-images/release/agones-ping` | UDP/HTTP ping service |
| Processor | `us-docker.pkg.dev/agones-images/release/agones-processor` | External allocation processor |

**Sources:** [install/helm/agones/values.yaml:323-346](), [build/Makefile:111-116]()

---

## Common Configuration Patterns

### Multi-Architecture Image Build

Agones builds images for multiple architectures (amd64, arm64, Windows):

```mermaid
graph LR
    subgraph "Build Process"
        Binary_AMD64["build-*-binary-linux-amd64"]
        Binary_ARM64["build-*-binary-linux-arm64"]
        Binary_Windows["build-*-binary-windows"]
        
        Image_AMD64["build-*-image-amd64"]
        Image_ARM64["build-*-image-arm64"]
        Image_Windows["build-*-image-windows-*"]
        
        Push_AMD64["push-*-image-amd64"]
        Push_ARM64["push-*-image-arm64"]
        
        Manifest["docker buildx imagetools create<br/>Multi-arch manifest"]
    end
    
    Binary_AMD64 --> Image_AMD64
    Binary_ARM64 --> Image_ARM64
    Binary_Windows --> Image_Windows
    
    Image_AMD64 --> Push_AMD64
    Image_ARM64 --> Push_ARM64
    
    Push_AMD64 --> Manifest
    Push_ARM64 --> Manifest
```

**Architecture Support Flags:**
- `WITH_WINDOWS=1` - Build Windows images (default)
- `WITH_ARM64=1` - Build ARM64 images (default)

**Sources:** [build/Makefile:79-81, 118-144, 275-285]()

### Local Development Override

```bash
# Use local Go toolchain instead of Docker
export LOCAL_GO=1

# Use local zip instead of Docker
export LOCAL_ZIP=1

# Skip race detector (faster builds)
export NO_RACE_DETECTOR=1
```

**Sources:** [build/Makefile:203-219]()

### Custom Registry Configuration

```bash
# Use custom registry
export REGISTRY=myregistry.com/agones

# Use custom Helm chart registry
export CHARTS_REGISTRY=myregistry.com/charts

# Build and push to custom registry
make build push
```

**Sources:** [build/Makefile:105-106]()

---

