<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 9 Testing Framework · fetched 2026-11-19 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/content/en/docs/contrib/tests.en.md](site/content/en/docs/contrib/tests.en.md)
- [test/integration/addons_test.go](test/integration/addons_test.go)
- [test/integration/docker_test.go](test/integration/docker_test.go)
- [test/integration/functional_test.go](test/integration/functional_test.go)
- [test/integration/iso_test.go](test/integration/iso_test.go)
- [test/integration/start_stop_delete_test.go](test/integration/start_stop_delete_test.go)
- [test/integration/version_upgrade_test.go](test/integration/version_upgrade_test.go)
- [translations/de.json](translations/de.json)
- [translations/el.json](translations/el.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/id.json](translations/id.json)
- [translations/ja.json](translations/ja.json)
- [translations/ko.json](translations/ko.json)
- [translations/pl.json](translations/pl.json)
- [translations/ru.json](translations/ru.json)
- [translations/strings.txt](translations/strings.txt)
- [translations/zh-CN.json](translations/zh-CN.json)

</details>



This page documents the testing framework used in the Minikube project, covering the test structure, testing utilities, and how integration tests are organized and executed. For information about CI/CD pipelines, see [CI/CD Pipeline](#10).

## Overview of the Testing Framework

Minikube's testing framework is built on Go's standard testing package with additional utilities specifically designed to test Minikube's functionality. The framework enables comprehensive testing of Minikube's features, including cluster lifecycle management, addons, container runtime integration, and various commands.

```mermaid
graph TD
    subgraph "Test Framework Architecture"
        TestSuite["Test Suites"] --> TestHelpers["Test Helpers"]
        TestSuite --> TestTypes["Test Types"]
        TestHelpers --> RunUtilities["Run Utilities"]
        TestHelpers --> WaitUtilities["Wait Utilities"]
        TestHelpers --> CleanupUtilities["Cleanup Utilities"]
        TestTypes --> FunctionalTests["Functional Tests"]
        TestTypes --> AddonTests["Addon Tests"]
        TestTypes --> UpgradeTests["Upgrade Tests"]
        TestTypes --> LifecycleTests["Lifecycle Tests"]
    end
```

Sources: [test/integration/functional_test.go:75-195](), [test/integration/addons_test.go:48-188](), [test/integration/start_stop_delete_test.go:41-179](), [test/integration/version_upgrade_test.go:78-134]()

## Core Test Structure

Minikube tests are organized as integration tests that create real Minikube instances, execute commands, and validate the results. Each test follows a common pattern:

1. Create a unique profile name
2. Set up a test context with timeout
3. Execute Minikube commands
4. Validate the results
5. Clean up resources (delete the profile)

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Profile as "Profile Management"
    participant CMD as "Command Execution"
    participant Validation as "Result Validation"
    participant Cleanup as "Resource Cleanup"
    
    Test->>Profile: Create unique profile
    Test->>Test: Set timeout context
    Test->>CMD: Execute minikube commands
    CMD-->>Test: Return execution results
    Test->>Validation: Validate results
    Validation-->>Test: Validation status
    Test->>Cleanup: Clean up resources
    Note over Test,Cleanup: Defer cleanup to ensure it runs even on test failure
```

Sources: [test/integration/functional_test.go:93-107](), [test/integration/addons_test.go:49-52]()

## Key Testing Utilities

### Run Utilities

The `Run` function is a core component that executes shell commands and captures their output for validation.

```mermaid
classDiagram
    class RunResult {
        +Command() string
        +Output() string
        +Stdout bytes.Buffer
        +Stderr bytes.Buffer
        +ExitCode int
    }
    
    class RunUtilities {
        +Run(t *testing.T, cmd *exec.Cmd) (*RunResult, error)
        +Start(t *testing.T, cmd *exec.Cmd) (*StartSession, error)
        +RunResult
    }
    
    RunUtilities --> RunResult
```

Sources: [test/integration/functional_test.go:207-229](), [test/integration/docker_test.go:51-55]()

### Wait Utilities

Wait functions block test execution until certain conditions are met, such as pods becoming ready or PVCs being bound.

```mermaid
classDiagram
    class WaitUtilities {
        +PodWait(ctx context.Context, t *testing.T, profile string, namespace string, selector string, timeout time.Duration) ([]string, error)
        +PVCWait(ctx context.Context, t *testing.T, profile string, namespace string, name string, timeout time.Duration) error
        +VolumeSnapshotWait(ctx context.Context, t *testing.T, profile string, namespace string, name string, timeout time.Duration) error
    }
```

Sources: [test/integration/functional_test.go:250-256](), [test/integration/addons_test.go:496-497](), [test/integration/addons_test.go:516-518]()

### Cleanup Utilities

Cleanup functions ensure that test resources are properly cleaned up, even if a test fails.

```mermaid
classDiagram
    class CleanupUtilities {
        +Cleanup(t *testing.T, profile string, cancel context.CancelFunc)
        +CleanupWithLogs(t *testing.T, profile string, cancel context.CancelFunc)
        +PostMortemLogs(t *testing.T, profile string)
    }
```

Sources: [test/integration/functional_test.go:106-107](), [test/integration/version_upgrade_test.go:89]()

## Test Categories

### Functional Tests

Functional tests validate individual Minikube commands and features, such as `status`, `dashboard`, `docker-env`, etc.

```
TestFunctional
├── Serial Tests
│   ├── StartWithProxy
│   ├── AuditLog
│   ├── KubeContext
│   └── ...
└── Parallel Tests
    ├── ConfigCmd
    ├── DashboardCmd
    ├── DockerEnv
    └── ...
```

Sources: [test/integration/functional_test.go:75-95](), [test/integration/functional_test.go:109-193]()

### Addon Tests

Addon tests validate that Minikube addons can be enabled, configured, and function as expected.

```
TestAddons
├── PreSetup Tests
│   ├── EnablingAddonOnNonExistingCluster
│   └── DisablingAddonOnNonExistingCluster
├── Serial Tests
│   ├── Volcano
│   └── GCPAuth
└── Parallel Tests
    ├── Registry
    ├── Ingress
    ├── MetricsServer
    └── ...
```

Sources: [test/integration/addons_test.go:48-167]()

### Lifecycle Tests

Lifecycle tests verify Minikube's start, stop, and delete operations with various configurations.

```
TestStartStop
└── Tests for different configurations
    ├── old-k8s-version
    ├── newest-cni
    ├── default-k8s-diff-port
    └── ...
        └── Serial Tests for each configuration
            ├── FirstStart
            ├── DeployApp
            ├── Stop
            ├── SecondStart
            └── ...
```

Sources: [test/integration/start_stop_delete_test.go:41-179]()

### Upgrade Tests

Upgrade tests validate Minikube's version upgrade paths, both for Minikube itself and for Kubernetes.

```
├── TestRunningBinaryUpgrade
├── TestStoppedBinaryUpgrade
├── TestKubernetesUpgrade
└── TestMissingContainerUpgrade
```

Sources: [test/integration/version_upgrade_test.go:78-134](), [test/integration/version_upgrade_test.go:136-207](), [test/integration/version_upgrade_test.go:214-279]()

## Running Tests

### Local Test Execution

Integration tests can be executed locally using Go's testing framework. Tests are controlled through build tags and can be filtered by name.

```
go test -v -tags=integration ./test/integration -run=TestFunctional
```

Each test creates a unique profile to avoid conflicts with other tests. Most tests have built-in timeouts to prevent hanging.

### Common Test Flags

Tests support various flags that control test behavior:

```mermaid
graph LR
    subgraph "Test Flags"
        Cleanup["--cleanup (bool)"]
        StartArgs["--start-args (string)"]
        TestDataDir["--testdata-dir (string)"]
        Parallel["--parallel (bool)"]
    end
```

Sources: [test/integration/functional_test.go:98-100]()

## Test Implementation Patterns

### Validator Functions

Most tests use validator functions that encapsulate specific test logic:

```mermaid
classDiagram
    class validateFunc {
        <<function>>
        +func(context.Context, *testing.T, string)
    }
    
    class Test {
        +Run(name string, fn func(t *testing.T))
    }
    
    Test --> validateFunc: Uses
```

Sources: [test/integration/functional_test.go:65](), [test/integration/functional_test.go:113-126]()

### Test Annotations

Tests use comments prefixed with `docs:` to document the test steps, making it easier to understand test behavior:

```
// docs: Run `minikube status` to get the minikube status
rr, err := Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status"))
```

Sources: [test/integration/functional_test.go:512-513](), [test/integration/functional_test.go:524-525]()

### Skip Patterns

Tests that are not applicable to certain environments are skipped with descriptive messages:

```
// docs(skip): Skips on `none` driver as image loading is not supported
if NoneDriver() {
    t.Skip("image commands are not available on the none driver")
}
```

Sources: [test/integration/functional_test.go:307-310](), [test/integration/addons_test.go:473-475]()

## Profile Management

Tests create and manage profiles to isolate test environments. Each test gets a unique profile name to avoid conflicts.

```mermaid
graph TD
    subgraph "Profile Management"
        UniqueProfileName["UniqueProfileName(prefix string)"] --> Profile["Test-specific Profile"]
        Profile --> Start["minikube start -p profile"]
        Profile --> Commands["Test Commands"]
        Profile --> Cleanup["Delete Profile"]
    end
```

Sources: [test/integration/functional_test.go:93-94](), [test/integration/addons_test.go:49-52]()

## Practical Examples

### Testing a Minikube Command

```go
func validateStatusCmd(ctx context.Context, t *testing.T, profile string) {
    // Run minikube status
    rr, err := Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status"))
    if err != nil {
        t.Errorf("failed to run minikube status: %v", err)
    }
    
    // Validate custom format output
    rr, err = Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status", "-f", "host:{{.Host}},kublet:{{.Kubelet}},apiserver:{{.APIServer}},kubeconfig:{{.Kubeconfig}}"))
    if err != nil {
        t.Errorf("failed with custom format: %v", err)
    }
    
    // Check JSON output format
    rr, err = Run(t, exec.CommandContext(ctx, Target(), "-p", profile, "status", "-o", "json"))
    if err != nil {
        t.Errorf("failed with json output: %v", err)
    }
    
    // Validate JSON structure
    var jsonObject map[string]interface{}
    err = json.Unmarshal(rr.Stdout.Bytes(), &jsonObject)
    if err != nil {
        t.Errorf("failed to decode json: %v", err)
    }
}
```

Sources: [test/integration/functional_test.go:869-911]()

### Testing an Addon

```go
func validateRegistryAddon(ctx context.Context, t *testing.T, profile string) {
    // Wait for registry deployment to stabilize
    client, err := kapi.Client(profile)
    if err != nil {
        t.Fatalf("failed to get Kubernetes client: %v", err)
    }
    
    if err := kapi.WaitForDeploymentToStabilize(client, "kube-system", "registry", Minutes(6)); err != nil {
        t.Errorf("failed waiting for registry deployment: %v", err)
    }
    
    // Wait for registry pods
    if _, err := PodWait(ctx, t, profile, "kube-system", "actual-registry=true", Minutes(6)); err != nil {
        t.Fatalf("failed waiting for registry pod: %v", err)
    }
    
    // Test registry functionality
    rr, err := Run(t, exec.CommandContext(ctx, "kubectl", "--context", profile, "run", "--rm", "registry-test", "--restart=Never", "--image=gcr.io/k8s-minikube/busybox", "-it", "--", "sh", "-c", "wget --spider -S http://registry.kube-system.svc.cluster.local"))
    if err != nil {
        t.Errorf("failed to test registry: %v", err)
    }
}
```

Sources: [test/integration/addons_test.go:308-344]()

## Best Practices

1. **Isolation**: Each test should create and use its own profile to avoid conflicts
2. **Cleanup**: Always clean up resources, even in failure cases, using `defer Cleanup()`
3. **Timeouts**: Set appropriate timeouts to prevent tests from hanging
4. **Validation**: Validate results thoroughly using appropriate assertions
5. **Documentation**: Use `docs:` comments to document test steps
6. **Skip Appropriately**: Skip tests that don't apply to the current environment

Sources: [test/integration/functional_test.go:98-107](), [test/integration/addons_test.go:307-310]()

## Debugging Failed Tests

When tests fail, they generate post-mortem logs to help with diagnosis:

```mermaid
graph TD
    TestFailure["Test Failure"] --> PostMortemLogs["PostMortemLogs(t, profile)"]
    PostMortemLogs --> MinikubeLogs["minikube logs"]
    PostMortemLogs --> KubectlLogs["kubectl logs"]
    PostMortemLogs --> Status["minikube status"]
```

Sources: [test/integration/functional_test.go:233](), [test/integration/addons_test.go:195]()

In most tests, post-mortem logs are automatically captured via `defer PostMortemLogs(t, profile)` statements, ensuring diagnostic information is available even if a test fails.

---

