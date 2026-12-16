<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 4 CI/CD and Testing · fetched 2026-11-12 -->

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cloudbuild.yaml
- cmd/controller/main.go
- install/helm/agones/defaultfeaturegates.yaml
- pkg/apis/agones/v1/gameserver.go
- pkg/apis/agones/v1/gameserver_test.go
- pkg/gameservers/controller.go
- pkg/gameservers/controller_test.go
- pkg/util/runtime/features.go
- site/content/en/docs/Guides/feature-stages.md
- site/content/en/docs/Reference/agones_crd_api_reference.html
- test/e2e/fleet_test.go
- test/e2e/framework/framework.go
- test/e2e/gameserver_test.go
- test/sdk/go/Makefile
- test/upgrade/Makefile
- test/upgrade/versionMap.yaml

</details>



This document describes Agones' continuous integration, continuous delivery, and testing infrastructure. It covers the Cloud Build pipeline configuration, feature gate system for controlling experimental functionality, and end-to-end testing framework.

For information about the build system and Makefile targets, see [Build System](#3.2). For information about the release process and artifact publishing, see [Release Process](#8).

---

## Cloud Build Pipeline Architecture

Agones uses Google Cloud Build for continuous integration and deployment. The pipeline is defined in [cloudbuild.yaml:1-467]() and orchestrates building, testing, and deploying all Agones components.

### Pipeline Overview

```mermaid
graph TB
    Start["PR Commit / Main Branch Update"]
    
    subgraph "Parallel: Setup & Cache Restore"
        Cancel["cancelot<br/>Cancel Previous Build"]
        RestoreHTML["Restore htmltest Cache"]
        RestoreCPP["Restore CPP SDK Cache"]
        RestoreRust["Restore Rust SDK Cache"]
        BuildDocker["Build make-docker<br/>Base Build Image"]
    end
    
    subgraph "Parallel: Base Image Preparation"
        PullBuild["pull-build-image"]
        PullSDKBase["pull-build-sdk-base-image"]
    end
    
    subgraph "Parallel: Code Generation Validation"
        TestSDKGen["test-gen-all-sdk-grpc<br/>Verify SDK Generation"]
        TestCRDGen["test-gen-crd-code<br/>Verify CRD Generation"]
    end
    
    Lint["lint<br/>Go Lint + Code Checks"]
    
    subgraph "Parallel: Push Base Images"
        PushBuild["push-build-image"]
        PushSDKBase["push-build-sdk-base-image"]
    end
    
    subgraph "Parallel: Build & Compile"
        BuildImages["build-images<br/>Controller, Allocator, etc."]
        BuildSDKs["build-sdks<br/>CPP, Rust, etc."]
    end
    
    PushImages["push<br/>Push All Images"]
    
    subgraph "Parallel: Testing"
        UnitTests["tests<br/>Unit Tests (Go, htmltest, etc.)"]
        SDKConformance["run-sdk-conformance-tests<br/>Test All SDK Implementations"]
    end
    
    BuildSGS["build-push-simple-game-server<br/>E2E Test Image"]
    
    SitePreview["site-static-preview<br/>Build Documentation Site"]
    DeploySite["deploy-site-static<br/>Deploy Preview"]
    
    WaitLeader["wait-to-become-leader<br/>Leader Election for E2E"]
    
    subgraph "Parallel: Integration Tests"
        UpgradeTests["submit-upgrade-test-cloud-build<br/>Test Upgrades from Base Version"]
        CancelOrphans["cancel-orphan-e2e-tests"]
        E2ETests["submit-e2e-test-cloud-build<br/>K8s 1.32, 1.33, 1.34<br/>Generic + GKE Autopilot<br/>Feature Gate Variations"]
    end
    
    subgraph "Parallel: Finalization"
        SaveCaches["Save Build Caches"]
        UploadArtifacts["Upload CPP SDK + SDK Server"]
        CleanupServices["Cleanup Old App Engine Versions"]
    end
    
    Start --> Cancel
    Start --> RestoreHTML
    Start --> RestoreCPP
    Start --> RestoreRust
    Start --> BuildDocker
    
    BuildDocker --> PullBuild
    BuildDocker --> PullSDKBase
    
    PullSDKBase --> TestSDKGen
    PullBuild --> TestCRDGen
    
    TestSDKGen --> Lint
    TestCRDGen --> Lint
    
    Lint --> PushBuild
    TestSDKGen --> PushSDKBase
    
    Lint --> BuildImages
    TestSDKGen --> BuildSDKs
    RestoreCPP --> BuildSDKs
    
    BuildImages --> PushImages
    
    RestoreHTML --> UnitTests
    Lint --> UnitTests
    BuildSDKs --> UnitTests
    
    PushImages --> SDKConformance
    UnitTests --> SDKConformance
    
    PushImages --> BuildSGS
    
    UnitTests --> SitePreview
    SitePreview --> DeploySite
    
    PushImages --> WaitLeader
    
    WaitLeader --> UpgradeTests
    WaitLeader --> CancelOrphans
    CancelOrphans --> E2ETests
    BuildSGS --> E2ETests
    
    BuildSDKs --> SaveCaches
    SDKConformance --> SaveCaches
    UnitTests --> SaveCaches
    
    BuildImages --> UploadArtifacts
    UnitTests --> UploadArtifacts
    
    WaitLeader --> CleanupServices
```

**Sources:** [cloudbuild.yaml:18-444]()

### Build Steps Detail

#### 1. Build Cancellation

The pipeline begins by canceling any previous builds for the same branch to conserve resources:

```yaml
- name: gcr.io/cloud-builders/gcloud-slim:latest
  id: cancelot
  entrypoint: bash
  args: [./ci/cancelot.sh, --current_build_id, $BUILD_ID]
```

**Sources:** [cloudbuild.yaml:20-25]()

#### 2. Cache Restoration

Build caches are restored to speed up compilation:

| Cache Type | Key Pattern | Purpose |
|------------|-------------|---------|
| htmltest | `htmltest-0.10.1` | URL validation cache |
| CPP SDK Build | `cpp-sdk-build-<checksum>` | CMake build artifacts |
| CPP SDK Conformance | `cpp-sdk-conformance-<checksum>` | Conformance test build |
| Rust SDK Build | `rust-sdk-build-<checksum>` | Cargo build cache |

**Sources:** [cloudbuild.yaml:37-59]()

#### 3. Image Build and Push

The pipeline builds Agones component images in parallel:

```mermaid
graph LR
    BuildImages["build-images<br/>-j 4 parallel"]
    Push["push<br/>-j 4 parallel"]
    
    subgraph "Component Images"
        Controller["agones-controller"]
        Allocator["agones-allocator"]
        SDK["agones-sdk"]
        Ping["agones-ping"]
        Extensions["agones-extensions"]
        Processor["agones-processor"]
    end
    
    BuildImages --> Push
    Push --> Controller
    Push --> Allocator
    Push --> SDK
    Push --> Ping
    Push --> Extensions
    Push --> Processor
```

The build uses `-j 4` for parallel execution across 4 jobs.

**Sources:** [cloudbuild.yaml:157-168](), [cloudbuild.yaml:456-463]()

#### 4. SDK Conformance Testing

SDK conformance tests verify that all language-specific SDKs implement the SDK protocol correctly:

```bash
make -j 5 --output-sync=target run-sdk-conformance-tests
```

This runs conformance tests for Go, C#, Rust, Node.js, C++, and Unity SDKs in parallel.

**Sources:** [cloudbuild.yaml:218-226]()

#### 5. Leader Election for E2E Tests

To prevent resource contention, builds wait to become the oldest running build before executing E2E tests:

```bash
while true; do
  BUILD_FILTER="status=WORKING AND tags='ci'"
  OLDEST=$(gcloud builds list --filter "${BUILD_FILTER}" --format="value(id,startTime)" --sort-by=startTime --limit=1)
  if echo ${OLDEST} | grep -q "${BUILD_ID}"; then
    break
  fi
  sleep 60
done
```

This ensures only one build runs E2E tests at a time across the entire project.

**Sources:** [cloudbuild.yaml:260-283]()

#### 6. E2E Test Parallelization

E2E tests run across multiple Kubernetes versions and cloud products in parallel:

```mermaid
graph TB
    Submit["submit-e2e-test-cloud-build"]
    
    subgraph "Kubernetes 1.32"
        G1_32["generic-1.32<br/>us-west1"]
        A1_32["gke-autopilot-1.32<br/>us-west1"]
    end
    
    subgraph "Kubernetes 1.33"
        G1_33["generic-1.33<br/>asia-east1"]
        A1_33["gke-autopilot-1.33<br/>asia-east1"]
    end
    
    subgraph "Kubernetes 1.34"
        G1_34["generic-1.34<br/>europe-west1"]
        A1_34["gke-autopilot-1.34<br/>europe-west1"]
    end
    
    Submit --> G1_32
    Submit --> A1_32
    Submit --> G1_33
    Submit --> A1_33
    Submit --> G1_34
    Submit --> A1_34
    
    G1_32 -.->|"Feature Gates:<br/>With + Without"| FG1["PlayerAllocationFilter=true<br/>FleetAutoscaleRequestMetaData=false<br/>..."]
    A1_32 -.->|"Feature Gates:<br/>With + Without"| FG1
```

Each test matrix entry runs with different feature gate configurations to ensure compatibility.

**Sources:** [cloudbuild.yaml:311-376]()

### Feature Gate Configuration in CI

E2E tests run with two feature gate configurations:

1. **With Feature Gates** (Alpha/Beta features enabled):
```bash
featureWithGate="PlayerAllocationFilter=true&FleetAutoscaleRequestMetaData=false&PlayerTracking=true&CountsAndLists=false&RollingUpdateFix=false&PortRanges=false&PortPolicyNone=false&ScheduledAutoscaler=false&GKEAutopilotExtendedDurationPods=false&SidecarContainers=false&WasmAutoscaler=true&Example=true"
```

2. **Without Feature Gates** (Default configuration):
```bash
featureWithoutGate=""
```

This ensures features work correctly both when enabled and disabled.

**Sources:** [cloudbuild.yaml:323-330]()

### Build Timeouts and Resources

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Global Timeout | 18000s (5h) | Maximum build duration |
| Queue TTL | 259200s (72h) | How long build can wait in queue |
| Machine Type | E2_HIGHCPU_32 | 32 vCPU high-CPU machine |
| Upgrade Test Timeout | 5400s (1.5h) | Per-upgrade test timeout |
| Leader Wait Timeout | 10800s (3h) | Maximum wait for leader election |

**Sources:** [cloudbuild.yaml:454-466]()

---

## Feature Gate System

Agones uses feature gates to control the availability of experimental features. This allows features to be developed, tested, and stabilized incrementally before becoming part of the stable API.

### Feature Stage Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Dev: New Feature
    Dev --> Alpha: Ready for CI Testing
    Alpha --> Beta: Stable, No Breaking Changes
    Beta --> GA: Production Ready
    GA --> [*]: Remove Gate
    
    note right of Dev
        Not in CI
        Not documented publicly
        Can change freely
    end note
    
    note right of Alpha
        In CI with gate=true
        Disabled by default
        May have breaking changes
        Documented as Alpha
    end note
    
    note right of Beta
        In CI with gate=true and gate=false
        Enabled by default
        Minimal breaking changes
        Documented as Beta
    end note
    
    note right of GA
        Always enabled
        Gate kept for compatibility
        No breaking changes
        Documented as Stable
    end note
```

**Sources:** [site/content/en/docs/Guides/feature-stages.md:57-99](), [pkg/util/runtime/features.go:96-176]()

### Feature Gate Implementation

Feature gates are defined in `pkg/util/runtime/features.go` and configured via environment variables or command-line flags:

| Feature Name | Gate String | Default | Stage | Since |
|-------------|-------------|---------|-------|-------|
| CountsAndLists | `CountsAndLists` | true | Beta | 1.41.0 |
| GKEAutopilotExtendedDurationPods | `GKEAutopilotExtendedDurationPods` | true | Beta | 1.44.0 |
| PortPolicyNone | `PortPolicyNone` | true | Beta | 1.49.0 |
| PortRanges | `PortRanges` | true | Beta | 1.49.0 |
| RollingUpdateFix | `RollingUpdateFix` | true | Beta | 1.50.0 |
| ScheduledAutoscaler | `ScheduledAutoscaler` | true | Beta | 1.51.0 |
| SidecarContainers | `SidecarContainers` | true | Beta | 1.56.0 |
| FleetAutoscaleRequestMetaData | `FleetAutoscaleRequestMetaData` | true | Beta | 1.54.0 |
| WasmAutoscaler | `WasmAutoscaler` | false | Alpha | 1.54.0 |
| PlayerAllocationFilter | `PlayerAllocationFilter` | false | Alpha | 1.14.0 |
| PlayerTracking | `PlayerTracking` | false | Alpha | 1.6.0 |
| DisableResyncOnSDKServer | `DisableResyncOnSDKServer` | true | Stable | 1.49.0 |
| AutopilotPassthroughPort | `AutopilotPassthroughPort` | true | Stable | 1.54.0 |

**Sources:** [pkg/util/runtime/features.go:27-93](), [site/content/en/docs/Guides/feature-stages.md:30-45]()

### Configuring Feature Gates

Feature gates are configured as URL-encoded query strings:

```bash
# Enable specific features
--feature-gates="PlayerTracking=true&WasmAutoscaler=true"

# Disable specific features
--feature-gates="CountsAndLists=false"

# Helm configuration
agones:
  featureGates: "PlayerTracking=true&WasmAutoscaler=true"
```

The feature gate parser validates that only known feature gates are specified:

**Sources:** [pkg/util/runtime/features.go:194-245]()

### Feature Promotion Process

To promote a feature through stages:

#### Dev → Alpha
1. Add to `ALPHA_FEATURE_GATES` in [build/Makefile]()
2. Add the inverse to e2e-runner config in [cloudbuild.yaml:325-326]()
3. Document in [site/content/en/docs/Guides/feature-stages.md]()
4. Add to [test/upgrade/versionMap.yaml]()

#### Alpha → Beta
1. Change from `false` to `true` in [pkg/util/runtime/features.go:149-176]()
2. Change from `false` to `true` in [install/helm/agones/defaultfeaturegates.yaml]()
3. Move from `ALPHA_FEATURE_GATES` to `BETA_FEATURE_GATES` in [build/Makefile]()
4. Invert in e2e-runner config in [cloudbuild.yaml:325-326]()
5. Update stage in [site/content/en/docs/Guides/feature-stages.md]()

#### Beta → GA (Stable)
1. Remove all feature gate checks, fold logic to always-enabled
2. Remove from e2e-runner config in [cloudbuild.yaml]()
3. Update to "Stable" in [site/content/en/docs/Guides/feature-stages.md]()
4. Remove from `BETA_FEATURE_GATES` in [build/Makefile]()
5. Move to "Stable features" section in [pkg/util/runtime/features.go]() and [install/helm/agones/defaultfeaturegates.yaml]()
6. Keep gate definition for upgrade compatibility (stable features cannot be disabled)

**Sources:** [pkg/util/runtime/features.go:96-147]()

### Checking Feature Gates in Code

```go
// Check if a feature is enabled
if runtime.FeatureEnabled(runtime.FeatureCountsAndLists) {
    // Feature-specific logic
}

// Enable all features (testing only)
runtime.EnableAllFeatures()

// Parse from environment
runtime.ParseFeaturesFromEnv()
```

**Sources:** [pkg/util/runtime/features.go:264-282]()

---

## End-to-End Testing Framework

Agones includes a comprehensive E2E testing framework that validates functionality across different Kubernetes versions, cloud providers, and feature configurations.

### E2E Framework Architecture

```mermaid
graph TB
    subgraph "Test Execution"
        TestMain["Test Main<br/>test/e2e/*_test.go"]
        Framework["Framework<br/>test/e2e/framework/framework.go"]
        TestLogger["TestLogger<br/>Per-test logging"]
    end
    
    subgraph "Cluster Setup"
        KubeConfig["Kubeconfig<br/>--kubeconfig flag"]
        ClientSetup["Kubernetes + Agones Clients<br/>kubernetes.Interface<br/>versioned.Interface"]
        Namespace["Test Namespace<br/>Per-test or shared"]
    end
    
    subgraph "Test Utilities"
        CreateGS["CreateGameServerAndWaitUntilReady"]
        WaitForState["WaitForGameServerState"]
        SendUDP["SendGameServerUDP"]
        CreateAllocation["CreateAndApplyAllocation"]
        AssertFleetCondition["AssertFleetCondition"]
        CycleAllocations["CycleAllocations"]
    end
    
    subgraph "Kubernetes Resources"
        GameServers["GameServers"]
        Fleets["Fleets"]
        Allocations["GameServerAllocations"]
        Pods["Pods"]
    end
    
    TestMain --> Framework
    Framework --> KubeConfig
    Framework --> ClientSetup
    Framework --> Namespace
    
    TestMain --> TestLogger
    
    ClientSetup --> CreateGS
    ClientSetup --> WaitForState
    ClientSetup --> SendUDP
    ClientSetup --> CreateAllocation
    ClientSetup --> AssertFleetCondition
    ClientSetup --> CycleAllocations
    
    CreateGS --> GameServers
    WaitForState --> GameServers
    CreateAllocation --> Allocations
    AssertFleetCondition --> Fleets
    
    GameServers --> Pods
```

**Sources:** [test/e2e/framework/framework.go:70-216]()

### Framework Initialization

The E2E framework is initialized with command-line flags:

```go
framework, err := framework.NewFromFlags()
```

Supported flags:

| Flag | Default | Purpose |
|------|---------|---------|
| `--kubeconfig` | `~/.kube/config` | Path to kubeconfig |
| `--gameserver-image` | `us-docker.pkg.dev/agones-images/examples/simple-game-server:0.40` | Test GameServer image |
| `--pullsecret` | `""` | Image pull secret |
| `--stress` | `0` | Stress test level (0-100) |
| `--perf-output` | `""` | Performance statistics output directory |
| `--version` | `""` | Agones version being tested |
| `--namespace` | `""` | Test namespace (for isolation) |
| `--cloud-product` | `"generic"` | Cloud product (`generic`, `gke-autopilot`) |
| `--feature-gates` | `""` | Feature gates to enable |

**Sources:** [test/e2e/framework/framework.go:114-216]()

### Writing E2E Tests

#### Basic GameServer Test

```go
func TestCreateConnect(t *testing.T) {
    t.Parallel()
    gs := framework.DefaultGameServer(framework.Namespace)
    readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, framework.Namespace, gs)
    if err != nil {
        t.Fatalf("Could not get a GameServer ready: %v", err)
    }
    
    assert.Equal(t, len(readyGs.Status.Ports), 1)
    assert.NotEmpty(t, readyGs.Status.Address)
    assert.Equal(t, readyGs.Status.State, agonesv1.GameServerStateReady)
    
    reply, err := framework.SendGameServerUDP(t, readyGs, "Hello World !")
    if err != nil {
        t.Fatalf("Could ping GameServer: %v", err)
    }
    assert.Equal(t, "ACK: Hello World !\n", reply)
}
```

**Sources:** [test/e2e/gameserver_test.go:55-85]()

#### Fleet Scaling Test

```go
func TestFleetScaleUpEditAndScaleDown(t *testing.T) {
    t.Parallel()
    ctx := context.Background()
    
    client := framework.AgonesClient.AgonesV1()
    flt := defaultFleet(framework.Namespace)
    flt.Spec.Replicas = 1
    flt, err := client.Fleets(framework.Namespace).Create(ctx, flt, metav1.CreateOptions{})
    require.NoError(t, err)
    defer client.Fleets(framework.Namespace).Delete(ctx, flt.ObjectMeta.Name, metav1.DeleteOptions{})
    
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(flt.Spec.Replicas))
    
    // Scale up to 3
    const targetScale = 3
    flt = scaleFleetPatch(ctx, t, flt, targetScale)
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(targetScale))
    
    // Allocate one
    gsa := framework.CreateAndApplyAllocation(t, flt)
    framework.AssertFleetCondition(t, flt, func(_ *logrus.Entry, fleet *agonesv1.Fleet) bool {
        return fleet.Status.AllocatedReplicas == 1
    })
    
    // Modify fleet (triggers rolling update)
    flt, err = client.Fleets(framework.Namespace).Get(ctx, flt.ObjectMeta.GetName(), metav1.GetOptions{})
    require.NoError(t, err)
    fltCopy := flt.DeepCopy()
    fltCopy.Spec.Template.Spec.Ports[0].ContainerPort++
    flt, err = client.Fleets(framework.Namespace).Update(ctx, fltCopy, metav1.UpdateOptions{})
    require.NoError(t, err)
    
    // Scale down to 1
    const scaleDownTarget = 1
    flt = scaleFleetPatch(ctx, t, flt, scaleDownTarget)
    framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(0))
}
```

**Sources:** [test/e2e/fleet_test.go:299-388]()

### Test Helpers

#### CreateGameServerAndWaitUntilReady

Creates a GameServer and waits for it to reach Ready state:

```go
readyGs, err := framework.CreateGameServerAndWaitUntilReady(t, framework.Namespace, gs)
```

This helper:
1. Creates the GameServer resource
2. Polls until state == Ready (with timeout based on cloud product)
3. Validates port count matches spec
4. Returns the ready GameServer or error

**Sources:** [test/e2e/framework/framework.go:218-252]()

#### WaitForGameServerState

Waits for a GameServer to reach a specific state:

```go
gs, err := framework.WaitForGameServerState(t, gs, agonesv1.GameServerStateAllocated, time.Minute)
```

This polls every second, checking if the GameServer has reached the target state or a terminal state.

**Sources:** [test/e2e/framework/framework.go:254-293]()

#### AssertFleetCondition

Asserts that a Fleet meets a condition within a timeout:

```go
framework.AssertFleetCondition(t, flt, e2e.FleetReadyCount(5))

// Or custom condition
framework.AssertFleetCondition(t, flt, func(_ *logrus.Entry, fleet *agonesv1.Fleet) bool {
    return fleet.Status.AllocatedReplicas == 3 && fleet.Status.ReadyReplicas == 2
})
```

**Sources:** [test/e2e/framework/framework.go]()

#### CycleAllocations

Repeatedly allocates and deallocates GameServers to simulate production load:

```go
go framework.CycleAllocations(ctx, t, flt, period, allocDuration)
```

This is used to test rolling updates under load.

**Sources:** [test/e2e/framework/framework.go:295-328]()

### Cloud Product-Specific Testing

Tests can skip execution on specific cloud products:

```go
func TestUnhealthyGameServersWithoutFreePorts(t *testing.T) {
    framework.SkipOnCloudProduct(t, "gke-autopilot", "does not support Static PortPolicy")
    // ... test code
}
```

Different cloud products have different timeouts:
- Generic: 5 minutes
- GKE Autopilot: 8 minutes (due to autoscaling)

**Sources:** [test/e2e/framework/framework.go:196-203](), [test/e2e/gameserver_test.go:262-263]()

### Running E2E Tests Locally

```bash
# Run all E2E tests
go test -v ./test/e2e/...

# Run specific test
go test -v ./test/e2e/ -run TestCreateConnect

# Run with custom image
go test -v ./test/e2e/ -gameserver-image=myregistry/gameserver:latest

# Run with feature gates
go test -v ./test/e2e/ -feature-gates="PlayerTracking=true&WasmAutoscaler=true"

# Run with stress test level
go test -v ./test/e2e/ -stress=50

# Run on specific cloud product
go test -v ./test/e2e/ -cloud-product=gke-autopilot
```

**Sources:** [test/e2e/framework/framework.go:146-216]()

### Upgrade Testing

Upgrade tests verify backward compatibility between Agones versions:

```mermaid
graph LR
    BaseVersion["Base Version<br/>(e.g., 1.56.0)"]
    DevVersion["Dev Version<br/>(current commit)"]
    
    BaseVersion -->|"Install"| BaseCluster["Test Cluster<br/>with Base Version"]
    BaseCluster -->|"Create Resources"| Resources["Fleets, GameServers<br/>Allocations"]
    Resources -->|"Upgrade Agones"| DevCluster["Test Cluster<br/>with Dev Version"]
    DevCluster -->|"Verify"| Verification["Resources Still Work<br/>New Features Work"]
```

The upgrade test controller is defined in [test/upgrade/]() and version mappings in [test/upgrade/versionMap.yaml:1-131]().

**Sources:** [test/upgrade/versionMap.yaml:1-131](), [cloudbuild.yaml:286-297]()

### SDK Conformance Testing

SDK conformance tests verify all language SDKs correctly implement the Agones SDK protocol. Each SDK must pass identical tests:

```go
// Go SDK conformance test
func TestSDKConformance(t *testing.T) {
    // Test Ready()
    // Test Allocate()
    // Test Shutdown()
    // Test SetLabel()
    // Test SetAnnotation()
    // Test Health()
    // Test Reserve()
    // Test counters and lists (if feature enabled)
}
```

Conformance tests run in [cloudbuild.yaml:218-226]() with:
```bash
make -j 5 --output-sync=target run-sdk-conformance-tests
```

**Sources:** [cloudbuild.yaml:218-226]()

---

## Test Organization

```mermaid
graph TB
    subgraph "Unit Tests"
        ControllerTest["pkg/gameservers/controller_test.go"]
        APITest["pkg/apis/agones/v1/gameserver_test.go"]
        AllocatorTest["pkg/gameserverallocations/allocator_test.go"]
    end
    
    subgraph "E2E Tests"
        GameServerE2E["test/e2e/gameserver_test.go"]
        FleetE2E["test/e2e/fleet_test.go"]
        AllocationE2E["test/e2e/allocator_test.go"]
        AutoscalerE2E["test/e2e/fleetautoscaler_test.go"]
    end
    
    subgraph "SDK Tests"
        SDKConformance["test/sdk/*/conformance_test"]
        GoSDK["test/sdk/go/"]
        CSharpSDK["test/sdk/csharp/"]
        RustSDK["test/sdk/rust/"]
    end
    
    subgraph "Upgrade Tests"
        UpgradeController["test/upgrade/"]
        VersionMap["test/upgrade/versionMap.yaml"]
    end
    
    CI["Cloud Build CI"]
    
    CI -->|"go test"| ControllerTest
    CI -->|"go test"| APITest
    CI -->|"go test"| AllocatorTest
    
    CI -->|"go test -tags=e2e"| GameServerE2E
    CI -->|"go test -tags=e2e"| FleetE2E
    CI -->|"go test -tags=e2e"| AllocationE2E
    CI -->|"go test -tags=e2e"| AutoscalerE2E
    
    CI -->|"make run-sdk-conformance-tests"| SDKConformance
    SDKConformance --> GoSDK
    SDKConformance --> CSharpSDK
    SDKConformance --> RustSDK
    
    CI -->|"submit-upgrade-test-cloud-build"| UpgradeController
    UpgradeController --> VersionMap
```

**Sources:** [cloudbuild.yaml:205-226](), [cloudbuild.yaml:286-297](), [cloudbuild.yaml:311-376]()

---

