<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 12 Testing and Quality Assurance · fetched 2026-11-19 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-merge.yaml](.github/workflows/auto-merge.yaml)
- [.github/workflows/compat-checks.yaml](.github/workflows/compat-checks.yaml)
- [.github/workflows/flamegraph.yaml](.github/workflows/flamegraph.yaml)
- [.github/workflows/fuzz.yaml](.github/workflows/fuzz.yaml)
- [.github/workflows/generate-docs.yaml](.github/workflows/generate-docs.yaml)
- [.github/workflows/generate-pgo.yaml](.github/workflows/generate-pgo.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/perf-regression.yaml](.github/workflows/perf-regression.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/typos.yaml](.github/workflows/typos.yaml)
- [pkg/core/workflow_execute.go](pkg/core/workflow_execute.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache.go](pkg/protocols/common/hosterrorscache/hosterrorscache.go)
- [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go](pkg/protocols/common/hosterrorscache/hosterrorscache_test.go)
- [pkg/protocols/file/request.go](pkg/protocols/file/request.go)
- [pkg/protocols/http/request_test.go](pkg/protocols/http/request_test.go)
- [pkg/templates/cluster.go](pkg/templates/cluster.go)
- [pkg/templates/cluster_test.go](pkg/templates/cluster_test.go)
- [pkg/workflows/workflows.go](pkg/workflows/workflows.go)

</details>



This document describes Nuclei's testing infrastructure, quality assurance processes, and continuous integration pipeline. It provides an overview of the different test types, their purposes, and how they are orchestrated to ensure the reliability of the scanning engine.

For detailed guidance on writing integration tests, see [Integration Test Framework](#12.1). For instructions on running tests and writing test cases, see [Writing and Running Tests](#12.2).

---

## Testing Philosophy and Overview

Nuclei employs a multi-layered testing strategy to ensure reliability across different protocols (HTTP, DNS, TCP, etc.) and environments. The testing infrastructure is designed to:

- **Validate Protocol Handlers**: Ensure each protocol (HTTP, DNS, SSL, etc.) correctly executes requests and processes responses.
- **Detect Regressions**: Early detection through unit, integration, and functional tests.
- **Support Template Evolution**: Validate that engine changes do not break existing YAML templates via template validation.
- **Enforce Code Quality**: Use static analysis, race detection, and vulnerability scanning for dependencies.

The core testing logic is driven by the Go `testing` package and specialized shell scripts/tools orchestrated via GitHub Actions.

---

## CI/CD Pipeline Architecture

The testing pipeline is automated through GitHub Actions, primarily defined in `.github/workflows/tests.yaml` [.github/workflows/tests.yaml:1-205]().

### Primary Test Workflow

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(push, PR, dispatch)"]
    
    Lint["Lint Job<br/>golangci-lint & make vet"]
    
    Tests["Tests Job<br/>Matrix: OS (Ubuntu, Win, macOS)"]
    TestBuild["make build"]
    TestRun["Unit Tests (make test)"]
    ScaleReg["Scale Regression<br/>TestScaleRegression"]
    
    Integration["Integration Tests<br/>make integration"]
    Functional["Functional Tests<br/>make functional"]
    
    Validate["Template Validation<br/>make template-validate"]
    CodeQL["Security Analysis<br/>CodeQL & govulncheck"]
    
    Trigger --> Lint
    Lint --> Tests
    
    Tests --> TestBuild
    TestBuild --> TestRun
    TestRun --> ScaleReg
    
    Tests --> Integration
    Tests --> Functional
    Tests --> Validate
    Tests --> CodeQL
```

**Sources**: [.github/workflows/tests.yaml:20-160](), [.github/workflows/govulncheck.yaml:1-30]()

---

## Test Types and Coverage

### Unit and Race Tests
Unit tests cover individual components in isolation. Nuclei uses the Go race detector on Ubuntu runners to identify concurrency issues [.github/workflows/tests.yaml:60-64]().

### Integration and Functional Tests
Integration tests validate end-to-end functionality by running Nuclei against controlled targets. Functional tests specifically verify CLI behavior and flags. Both are run across a cross-platform matrix (Linux, Windows, macOS) [.github/workflows/tests.yaml:112-116, 132-136]().

### Scale Regression
A specialized "Scale Regression" suite stands up many loopback hosts to assert finding parity and connection-reuse efficiency under load [.github/workflows/tests.yaml:73-84](). This suite exercises diverse template sets including cookie-reuse and HTTP-to-HTTPS trackers [.github/workflows/tests.yaml:73-78]().

### Security and Compatibility
- **CodeQL**: Scans for code-level vulnerabilities, with custom filtering for the `fuzzplayground` mock server [.github/workflows/tests.yaml:160-201]().
- **govulncheck**: Weekly scans for known vulnerabilities in Go dependencies using `sarif` output for GitHub security alerts [.github/workflows/govulncheck.yaml:1-30]().
- **Spell Check**: Automated typo detection via `typos.yaml` [.github/workflows/typos.yaml:1-20]().

---

## Performance and Quality Infrastructure

### Profile-Guided Optimization (PGO)
Nuclei generates PGO profiles by running the scanner against a honey-target (`https://honey.scanme.sh`) with diverse protocols (code, dast, headless) enabled [.github/workflows/generate-pgo.yaml:15-45](). These profiles (`default.pgo`) are then used during the release build to optimize binary performance [.github/workflows/release.yaml:10-25]().

### Host Error Caching Quality
The `hosterrorscache` package includes extensive tests to ensure that the scanner correctly skips unresponsive hosts while avoiding false positives from transient network issues or parent context cancellations [pkg/protocols/common/hosterrorscache/hosterrorscache_test.go:19-120](). It handles normalization of cache keys for different URL formats [pkg/protocols/common/hosterrorscache/hosterrorscache.go:88-117]().

### Performance Regression Tracking
A dedicated workflow runs benchmarks (e.g., `RunEnumeration`) and tracks results over time using `github-action-benchmark` to detect speed regressions [.github/workflows/perf-regression.yaml:1-39]().

---

## Mapping Quality Processes to Code

The following diagrams map high-level QA concepts to specific code entities and CI triggers.

### System Quality Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Vulnerability Scanning"]
        B["Concurrency Safety"]
        C["Host Resilience"]
        D["Release Quality"]
    end

    subgraph "Code Entity Space"
        A1["govulncheck"]
        B1["make test RACE=true"]
        C1["hosterrorscache.Cache"]
        D1["default.pgo"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    A1 -->|".github/workflows/govulncheck.yaml"| CI
    B1 -->|".github/workflows/tests.yaml"| CI
    C1 -->|"pkg/protocols/common/hosterrorscache/"| CI
    D1 -->|".github/workflows/generate-pgo.yaml"| CI
```

### Protocol Execution Testing
```mermaid
graph LR
    subgraph "Natural Language Space"
        E["End-to-End Logic"]
        F["Clustering Logic"]
        G["Workflow Recursion"]
    end

    subgraph "Code Entity Space"
        E1["testutils.NewMockExecuterOptions"]
        F1["templates.Cluster"]
        G1["Engine.runWorkflowStep"]
    end

    E --- E1
    F --- F1
    G --- G1

    E1 -->|"pkg/protocols/http/request_test.go"| QA
    F1 -->|"pkg/templates/cluster.go"| QA
    G1 -->|"pkg/core/workflow_execute.go"| QA
```

**Sources**: [.github/workflows/tests.yaml:60-64](), [pkg/protocols/common/hosterrorscache/hosterrorscache.go:42-47](), [.github/workflows/generate-pgo.yaml:15](), [.github/workflows/govulncheck.yaml:1-5](), [pkg/protocols/http/request_test.go:78-81](), [pkg/templates/cluster.go:46](), [pkg/core/workflow_execute.go:50]()

---

## Debugging and Troubleshooting

Nuclei provides internal testing utilities and flags to assist in troubleshooting:
- **Mock Executer Options**: Used in tests to simulate a full execution environment [pkg/protocols/http/request_test.go:78-81]().
- **Interactive Testing**: Integration tests often use `httptest.NewServer` to provide dynamic responses for matcher and extractor validation [pkg/protocols/http/request_test.go:65-76]().
- **SDK Examples**: The CI pipeline validates that SDK examples in `examples/simple/` remain functional [.github/workflows/tests.yaml:86-106]().

For details, see [Integration Test Framework](#12.1) and [Writing and Running Tests](#12.2).

---

