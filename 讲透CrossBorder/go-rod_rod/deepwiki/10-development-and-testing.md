<!-- source: DeepWiki mcp.deepwiki.com · repo go-rod/rod · page 10 Development and Testing · fetched 2026-11-17 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-examples.yml](.github/workflows/check-examples.yml)
- [.github/workflows/check-issues.yml](.github/workflows/check-issues.yml)
- [.github/workflows/check-revision.yml](.github/workflows/check-revision.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/test-linux.yml](.github/workflows/test-linux.yml)
- [.github/workflows/test-other-platforms.yml](.github/workflows/test-other-platforms.yml)
- [.golangci.yml](.golangci.yml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [go.work](go.work)
- [setup_test.go](setup_test.go)

</details>



This document provides an overview of the development infrastructure used to build, test, and validate the Rod library. It covers the internal testing framework, CI/CD pipeline, and Docker image generation. For details on specific testing subsystems, see [Testing Framework](#10.1), [CI/CD Pipeline](#10.2), and [Docker Images](#10.3).

## Test Infrastructure Architecture

The Rod library employs a comprehensive testing infrastructure built around browser instance pooling, CDP traffic interception, and goroutine leak detection. The system is designed to support parallel test execution while maintaining isolation between test cases.

```mermaid
graph TB
    subgraph "Test Entry Point"
        TestMain["TestMain()<br/>setup_test.go:43-58"]
        GoroutineCheck["gotrace.Check()<br/>Leak Detection"]
    end
    
    subgraph "Test Execution"
        SetupFunc["setup(t)<br/>setup_test.go:114-133"]
        TesterPool["testerPool<br/>rod.Pool[G]<br/>setup_test.go:41"]
        NewTester["newTester()<br/>setup_test.go:91-112"]
    end
    
    subgraph "Test State"
        GStruct["G struct<br/>setup_test.go:61-77"]
        Browser["browser *rod.Browser"]
        Page["page *rod.Page"]
        MockClient["mc *MockClient"]
    end
    
    subgraph "CDP Interception"
        MockClientStruct["MockClient<br/>setup_test.go:216-224"]
        StubCounter["stubCounter()<br/>setup_test.go:290-305"]
        Stub["stub()<br/>setup_test.go:311-335"]
        StubErr["stubErr()<br/>setup_test.go:339-343"]
        PrincipalClient["principal *cdp.Client"]
    end
    
    subgraph "Test Utilities"
        CheckLeaking["checkLeaking()<br/>setup_test.go:173-210"]
        EnableLog["enableCDPLog()"]
        HTMLHelper["html()<br/>blank()<br/>srcFile()"]
    end
    
    TestMain --> TesterPool
    TestMain --> GoroutineCheck
    
    SetupFunc --> TesterPool
    TesterPool --> NewTester
    NewTester --> GStruct
    
    GStruct --> Browser
    GStruct --> Page
    GStruct --> MockClient
    GStruct --> CheckLeaking
    
    MockClient --> MockClientStruct
    MockClientStruct --> PrincipalClient
    MockClientStruct --> StubCounter
    MockClientStruct --> Stub
    MockClientStruct --> StubErr
    
    SetupFunc --> HTMLHelper
    SetupFunc --> EnableLog
```

Sources: [setup_test.go:1-376]()

## Test Lifecycle and Browser Pooling

The test system uses a pool-based approach to reuse browser instances across test cases, significantly reducing total test execution time. Each test receives a pre-initialized browser and page from the pool, uses it during execution, and returns it to the pool upon completion.

```mermaid
sequenceDiagram
    participant T as "Test Function"
    participant Setup as "setup(t)"
    participant Pool as "testerPool<br/>rod.Pool[G]"
    participant New as "newTester()"
    participant G as "G struct"
    participant Cleanup as "Test Cleanup"
    
    T->>Setup: Call setup(t)
    Setup->>Pool: MustGet(newTester)
    
    alt Pool has available tester
        Pool-->>Setup: Return cached G
    else Pool needs new tester
        Pool->>New: Create new tester
        New->>New: Launch browser via launcher.New()
        New->>New: Create MockClient
        New->>New: Connect rod.Browser
        New-->>Pool: Return new G
        Pool-->>Setup: Return new G
    end
    
    Setup->>G: Initialize got.G, mc.t, mc.log
    Setup->>G: checkLeaking() setup
    Setup->>G: Navigate to blank page
    Setup-->>T: Return initialized G
    
    T->>T: Execute test logic
    
    T->>Cleanup: t.Cleanup() triggered
    Cleanup->>G: Close extra pages
    Cleanup->>G: Verify no leaking state
    Cleanup->>G: Reset MockClient call
    Cleanup->>Pool: Put(tester) back to pool
    
    Note over Pool: Browser instance reused<br/>for next test
```

Sources: [setup_test.go:80-89](), [setup_test.go:91-112](), [setup_test.go:114-133]()

## MockClient CDP Interception System

The `MockClient` provides three mechanisms for intercepting and controlling CDP traffic during tests: `stubCounter` for discovering which calls to intercept, `stub` for replacing call responses, and `stubErr` for injecting errors.

| Method | Purpose | Usage |
|--------|---------|-------|
| `stubCounter()` | Log all CDP calls with counts | Identify the nth call to intercept |
| `stub(nth, proto, fn)` | Replace nth call with custom response | Control exact CDP response data |
| `stubErr(nth, proto)` | Inject error on nth call | Test error handling paths |

### MockClient Structure

```mermaid
graph LR
    subgraph "MockClient Fields"
        ID["id string<br/>Unique test ID"]
        T["t got.Testable<br/>Test context"]
        Log["log *log.Logger<br/>CDP log file"]
        Principal["principal *cdp.Client<br/>Real CDP client"]
        Call["call Call<br/>Interceptor function"]
    end
    
    subgraph "Call Flow"
        GetCall["getCall()<br/>setup_test.go:253-261"]
        SetCall["setCall(fn)<br/>setup_test.go:263-272"]
        ResetCall["resetCall()<br/>setup_test.go:274-278"]
    end
    
    subgraph "Stubbing Methods"
        Counter["stubCounter()<br/>Count and log all calls"]
        StubMethod["stub(nth, proto, fn)<br/>Replace nth call"]
        StubErrMethod["stubErr(nth, proto)<br/>Error on nth call"]
    end
    
    GetCall --> Call
    SetCall --> Call
    ResetCall --> Call
    
    Counter --> SetCall
    StubMethod --> SetCall
    StubErrMethod --> StubMethod
    
    Call --> Principal
```

Sources: [setup_test.go:216-343]()

### Example: Using stubCounter

The `stubCounter` method logs all CDP calls to stdout, helping developers identify which call to intercept:

```
[stubCounter] begin
[stubCounter] 1, proto.DOMResolveNode{}
[stubCounter] 1, proto.RuntimeCallFunctionOn{}
[stubCounter] 2, proto.RuntimeCallFunctionOn{}
```

This output indicates that the 2nd `RuntimeCallFunctionOn` call is the one to intercept.

Sources: [setup_test.go:280-305]()

## Goroutine Leak Detection

The test framework enforces strict goroutine discipline using the `gotrace` library. Both `TestMain` and individual test cases check for leaked goroutines.

```mermaid
graph TB
    subgraph "Global Leak Check"
        TestMain2["TestMain<br/>setup_test.go:43-58"]
        GlobalCheck["gotrace.Check(0)<br/>After all tests"]
        IgnorePollWait["Ignore internal/poll.runtime_pollWait"]
    end
    
    subgraph "Per-Test Leak Check"
        CheckLeaking2["checkLeaking()<br/>setup_test.go:173-210"]
        TraceSetup["gotrace.CheckLeak(g.Testable)"]
        TimeoutCheck["DoAfter(*TimeoutEach)<br/>Panic after timeout"]
        CleanupCheck["Cleanup: close extra pages<br/>verify no FetchEnable leak"]
    end
    
    subgraph "Leak Detection Rules"
        IgnoreCurrent["gotrace.IgnoreCurrent()<br/>Ignore test goroutine"]
        IgnoreNonChildren["gotrace.IgnoreNonChildren()<br/>Only check children"]
    end
    
    TestMain2 --> GlobalCheck
    GlobalCheck --> IgnorePollWait
    
    CheckLeaking2 --> TraceSetup
    CheckLeaking2 --> TimeoutCheck
    CheckLeaking2 --> CleanupCheck
    
    TraceSetup --> IgnoreCurrent
    TraceSetup --> IgnoreNonChildren
    
    CleanupCheck --> FetchEnableCheck["Check LoadState(FetchEnable)<br/>setup_test.go:203-206"]
```

Sources: [setup_test.go:43-58](), [setup_test.go:173-210](), [go.mod:9-12]()

## CI/CD Pipeline Architecture

The Rod project uses GitHub Actions for continuous integration across multiple platforms, with separate workflows for different validation tasks.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to any branch"]
        PR["Pull Request"]
        Schedule["Scheduled Cron Jobs"]
        IssueEvent["Issue Opened/Edited"]
    end
    
    subgraph "Test Workflows"
        LinuxTest["test-linux.yml<br/>Race, Coverage<br/>Go 1.22"]
        MacTest["test-other-platforms.yml<br/>macOS Tests<br/>Go 1.22"]
        WindowsTest["test-other-platforms.yml<br/>Windows Tests<br/>Go 1.22"]
        OldGoTest["test-other-platforms.yml<br/>Go 1.18 Compat"]
    end
    
    subgraph "Build Workflows"
        DockerAMD["docker.yml<br/>AMD64 Build"]
        DockerARM["docker.yml<br/>ARM Build"]
    end
    
    subgraph "Validation Workflows"
        CheckExamples["check-examples.yml<br/>Daily: 3:23 AM"]
        CheckRevision["check-revision.yml<br/>Monthly: 1st day"]
        CheckIssues["check-issues.yml<br/>On issue events"]
    end
    
    subgraph "Artifacts"
        Coverage["coverage.out"]
        CDPLogs["tmp/cdp-log<br/>Debug logs"]
        DockerImages["ghcr.io/go-rod/rod<br/>:latest, :dev"]
        FontsPDF["tmp/fonts.pdf<br/>Font review"]
    end
    
    Push --> LinuxTest
    Push --> MacTest
    Push --> WindowsTest
    Push --> DockerAMD
    Push --> DockerARM
    
    PR --> LinuxTest
    PR --> MacTest
    PR --> WindowsTest
    
    Schedule --> CheckExamples
    Schedule --> CheckRevision
    
    IssueEvent --> CheckIssues
    
    LinuxTest --> Coverage
    LinuxTest --> CDPLogs
    MacTest --> CDPLogs
    WindowsTest --> CDPLogs
    
    DockerAMD --> DockerImages
    DockerAMD --> FontsPDF
    DockerARM --> DockerImages
```

Sources: [.github/workflows/test-linux.yml:1-37](), [.github/workflows/test-other-platforms.yml:1-59](), [.github/workflows/docker.yml:1-58](), [.github/workflows/check-examples.yml:1-23](), [.github/workflows/check-revision.yml:1-21](), [.github/workflows/check-issues.yml:1-25]()

## Linux Test Workflow Details

The primary test workflow runs on Linux with race detection and enforces 100% code coverage.

| Step | Command | Purpose |
|------|---------|---------|
| Setup Go | `actions/setup-go@v5` | Install Go 1.22 |
| Generate | `go generate` | Generate protocol definitions |
| Test | `go run ./lib/utils/ci-test` | Run tests with race detector |
| Coverage Check | `go run github.com/ysmood/got/cmd/check-cov` | Enforce 100% coverage |
| Upload Artifacts | `actions/upload-artifact@v4` | Save CDP logs and coverage |

The test command targets multiple packages:

```
-race -coverprofile=coverage.out -run=^Test . ./lib/utils ./lib/proto ./lib/cdp ./lib/defaults ./lib/devices ./lib/launcher ./lib/input
```

Sources: [.github/workflows/test-linux.yml:14-37]()

## Multi-Platform Testing

The `test-other-platforms.yml` workflow ensures Rod works correctly across operating systems and Go versions.

```mermaid
graph TB
    subgraph "macOS Job"
        MacSetup["Setup Go 1.22"]
        MacTest["ci-test -timeout-each=2m"]
        MacArtifact["Upload cdp-log-macos"]
    end
    
    subgraph "Windows Job"
        WinSetup["Setup Go 1.22"]
        WinTest["ci-test -timeout-each=2m"]
        WinArtifact["Upload cdp-log-windows"]
    end
    
    subgraph "Old Go Job"
        OldGoSetup["Setup Go 1.18"]
        OldGoBuild["go build lib/examples/translator"]
        Note["Build-only validation<br/>No test execution"]
    end
    
    MacSetup --> MacTest
    MacTest --> MacArtifact
    
    WinSetup --> WinTest
    WinTest --> WinArtifact
    
    OldGoSetup --> OldGoBuild
    OldGoBuild --> Note
```

Sources: [.github/workflows/test-other-platforms.yml:11-59]()

## Docker Build System

The Docker workflow builds multi-architecture images for both AMD64 and ARM platforms. Images are published to GitHub Container Registry.

| Architecture | Runner | Build Tool | Tag Strategy |
|--------------|--------|------------|--------------|
| AMD64 | ubuntu-22.04 | `go run ./lib/docker` | Based on `$GITHUB_REF` |
| ARM | ubuntu-22.04 | `go run ./lib/docker` (ARCH=arm) | Based on `$GITHUB_REF` |

Image tags:
- `latest` - Built from main branch
- Semver tags - Built from git tags (e.g., `v1.2.3`)
- `dev` - Development builds

The build process:
1. Sets up Go 1.22 and QEMU for cross-platform building
2. Runs `go run ./lib/docker $GITHUB_REF` with GitHub token
3. Publishes images to `ghcr.io/go-rod/rod`
4. Uploads `tmp/fonts.pdf` for font validation
5. Uploads CDP logs for debugging

Sources: [.github/workflows/docker.yml:1-58]()

## Scheduled Validation Jobs

The project runs three scheduled jobs to maintain code quality and detect issues early.

```mermaid
graph LR
    subgraph "check-examples.yml"
        ExamplesCron["Daily: 3:23 AM UTC"]
        ExamplesRun["go test -run Example ./..."]
        E2ETest["go test ./lib/examples/e2e-testing"]
    end
    
    subgraph "check-revision.yml"
        RevisionCron["Monthly: 1st day"]
        RevisionCheck["go run ./lib/launcher/revision"]
        RevisionGen["go generate"]
    end
    
    subgraph "check-issues.yml"
        IssueTrigger["On issue opened/edited"]
        IssueCheck["cd lib/utils/check-issue && go run ."]
    end
    
    ExamplesCron --> ExamplesRun
    ExamplesRun --> E2ETest
    
    RevisionCron --> RevisionCheck
    RevisionCheck --> RevisionGen
    
    IssueTrigger --> IssueCheck
```

Sources: [.github/workflows/check-examples.yml:1-23](), [.github/workflows/check-revision.yml:1-21](), [.github/workflows/check-issues.yml:1-25]()

## Development Dependencies

The Rod library depends on several testing and development libraries maintained by the same author.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/ysmood/got` | v0.40.0 | Testing framework with parallel execution |
| `github.com/ysmood/gotrace` | v0.6.0 | Goroutine leak detection |
| `github.com/ysmood/leakless` | v0.9.0 | Browser process management |
| `github.com/ysmood/gson` | v0.7.3 | JSON manipulation for CDP |
| `github.com/ysmood/fetchup` | v0.2.3 | Download utilities for launcher |
| `github.com/ysmood/goob` | v0.4.0 | Utilities |

Sources: [go.mod:1-15](), [go.sum:1-15]()

## Code Quality Tools

The project uses `golangci-lint` with a comprehensive linter configuration.

### Enabled Linters

The configuration enables all linters by default, then explicitly disables:
- Development-specific linters (`gochecknoinits`, `paralleltest`, `testpackage`)
- Opinionated style linters (`wsl`, `nlreturn`, `varnamelen`)
- Context-aware linters that conflict with Rod's design (`wrapcheck`, `gosec`, `contextcheck`)

### Complexity Limits

| Metric | Limit | Purpose |
|--------|-------|---------|
| Cyclomatic Complexity | 15 | Maximum function complexity |
| Nested If Depth | 6 | Maximum nesting level |
| Function Length | 120 lines | Maximum function size |

### Path-Specific Exclusions

- `_test.go`: Exempt from `lll`, `funlen`, `dupword`, `goconst`
- `lib/proto/`: Generated code, exempt from most linters
- `lib/examples/`: Exempt from `forbidigo`, `noctx`, `gocritic`
- `examples_test.go`: Exempt from `forbidigo`, `noctx`, `gocritic`

Sources: [.golangci.yml:1-111]()

## Workspace Configuration

The project uses Go workspaces to manage multiple modules:

```
go 1.22

use (
    .
    ./lib/examples/custom-websocket
    ./lib/examples/e2e-testing
    ./lib/utils/check-issue
)
```

This allows the main Rod module and example modules to be developed together while maintaining separate `go.mod` files.

Sources: [go.work:1-9]()

## Test Logging and Debugging

Each test execution generates detailed CDP logs organized by mock client ID and test name.

### Log Directory Structure

```
tmp/cdp-log/
└── 2024-01-02_15-04-05/
    ├── 01/
    │   ├── _.log
    │   └── TestBrowserPages.log
    ├── 02/
    │   ├── _.log
    │   └── TestPageNavigate.log
    └── ...
```

- Directory name: Timestamp of test run
- Subdirectories: Mock client ID (01, 02, etc.)
- `_.log`: Initial connection log
- `TestName.log`: Per-test CDP traffic

The logs capture all CDP communication, making it easy to debug failed tests or understand browser behavior.

Sources: [setup_test.go:31-32](), [setup_test.go:126](), [setup_test.go:228-239]()

## Test Parallelization

The test framework supports configurable parallelization with automatic detection:

```go
parallel := got.Parallel()
if parallel == 0 {
    parallel = runtime.GOMAXPROCS(0)
}
```

The tester pool size matches the parallel execution count, ensuring each parallel test has a dedicated browser instance. Individual tests call `t.Parallel()` unless running with `got.Parallel() == 1`.

Sources: [setup_test.go:80-89](), [setup_test.go:117-119]()

## Coverage Enforcement

The Linux test workflow enforces 100% code coverage using `github.com/ysmood/got/cmd/check-cov`. The coverage report is generated with:

```
-coverprofile=coverage.out
```

And validated by running:

```
go run github.com/ysmood/got/cmd/check-cov@latest
```

This strict requirement ensures all code paths are tested, including error handling.

Sources: [.github/workflows/test-linux.yml:26-28]()

---

