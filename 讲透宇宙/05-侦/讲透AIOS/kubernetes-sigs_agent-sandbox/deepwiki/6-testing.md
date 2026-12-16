<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 6 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [dev/ci/periodics/test-load-test](dev/ci/periodics/test-load-test)
- [dev/ci/presubmits/test-e2e](dev/ci/presubmits/test-e2e)
- [dev/ci/presubmits/test-unit](dev/ci/presubmits/test-unit)
- [dev/ci/shared/runner.py](dev/ci/shared/runner.py)
- [dev/tools/build-date](dev/tools/build-date)
- [dev/tools/create-kind-cluster](dev/tools/create-kind-cluster)
- [dev/tools/deploy-to-kube](dev/tools/deploy-to-kube)
- [dev/tools/push-images](dev/tools/push-images)
- [dev/tools/requirements.txt](dev/tools/requirements.txt)
- [dev/tools/shared/utils.py](dev/tools/shared/utils.py)
- [dev/tools/test-e2e](dev/tools/test-e2e)
- [dev/tools/test-unit](dev/tools/test-unit)
- [dev/tools/test_unit_test.py](dev/tools/test_unit_test.py)
- [docs/testing.md](docs/testing.md)
- [examples/agent-sandbox-gymnasium/README.md](examples/agent-sandbox-gymnasium/README.md)
- [examples/agent-sandbox-gymnasium/rllib/README.md](examples/agent-sandbox-gymnasium/rllib/README.md)
- [examples/agent-sandbox-gymnasium/rllib/file_task_env.py](examples/agent-sandbox-gymnasium/rllib/file_task_env.py)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/Dockerfile.rllib](examples/agent-sandbox-gymnasium/rllib/kuberay/Dockerfile.rllib)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/checkpoint-pvc.yaml](examples/agent-sandbox-gymnasium/rllib/kuberay/checkpoint-pvc.yaml)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/namespace.yaml](examples/agent-sandbox-gymnasium/rllib/kuberay/namespace.yaml)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/rayjob.yaml](examples/agent-sandbox-gymnasium/rllib/kuberay/rayjob.yaml)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/rbac.yaml](examples/agent-sandbox-gymnasium/rllib/kuberay/rbac.yaml)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/requirements.lock](examples/agent-sandbox-gymnasium/rllib/kuberay/requirements.lock)
- [examples/agent-sandbox-gymnasium/rllib/kuberay/sandbox.yaml](examples/agent-sandbox-gymnasium/rllib/kuberay/sandbox.yaml)
- [examples/agent-sandbox-gymnasium/rllib/test_file_task_env.py](examples/agent-sandbox-gymnasium/rllib/test_file_task_env.py)
- [examples/agent-sandbox-gymnasium/rllib/train.py](examples/agent-sandbox-gymnasium/rllib/train.py)
- [examples/agent-sandbox-gymnasium/rllib/verify_sandbox_task.py](examples/agent-sandbox-gymnasium/rllib/verify_sandbox_task.py)
- [test/e2e/README.md](test/e2e/README.md)

</details>



This page provides an overview of the testing strategy for `agent-sandbox`. The project employs a multi-layered testing approach, ranging from local unit tests to complex end-to-end (E2E) scenarios, performance benchmarks, stress harnesses, and automated load testing, ensuring the reliability of the sandbox controller, its extensions, and client SDKs [dev/tools/test-unit:24-168]().

## Testing Strategy Overview

The testing infrastructure validates the system across different environments and languages. The primary entry point for running tests is the set of development tools under `dev/tools/` [dev/tools/test-unit:24-168]().

### Test Categories

| Category | Tooling | Purpose |
| :--- | :--- | :--- |
| **Unit Tests** | `go test`, `pytest`, `vitest` | Validates individual Go packages, Python SDK logic, and TypeScript SDK logic in isolation [dev/tools/test-unit:24-168](), [dev/tools/test_unit_test.py:32-72](), [dev/tools/test_unit_test.py:75-112](). |
| **Go E2E Tests** | `gotestsum`, `ClusterClient` | Validates CRD lifecycles and controller logic in a real Kubernetes cluster [dev/tools/test-e2e:26-51](). |
| **Python & TypeScript E2E** | `pytest`, `vitest` | Validates SDK interoperability and client functionality [dev/tools/test-e2e:157-179](), [dev/tools/test-e2e:182-183](). |
| **Benchmarks** | `go test -bench`, `benchstat` | Measures performance metrics like sandbox startup latency [dev/tools/test-e2e:54-97](). |
| **Stress & Load Tests** | `test/stress`, `clusterloader2` | Validates scalability, resource management, and failure modes under sustained load [dev/ci/periodics/test-load-test](). |

### Testing Architecture Mapping

The following diagram bridges testing concepts to specific scripts and runners in the codebase.

**Testing Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Unit Testing"]
        B["Go E2E Testing"]
        C["Benchmarks"]
        D["Load & Stress Testing"]
        E["Python E2E Testing"]
        F["TypeScript E2E Testing"]
    end

    subgraph "CodeEntitySpace"
        A -->|invokes| UA["dev/tools/test-unit"]
        B -->|invokes| E2E_SCRIPT["dev/tools/test-e2e"]
        C -->|invokes| E2E_SCRIPT
        D -->|invokes| LT["dev/ci/periodics/test-load-test"]
        E -->|invokes| E2E_SCRIPT
        F -->|invokes| E2E_SCRIPT
        
        E2E_SCRIPT -->|GoSuite| GS["test/e2e/..."]
        E2E_SCRIPT -->|PythonSuite| PS["test/e2e/clients/python"]
        E2E_SCRIPT -->|TypeScriptSuite| TS["test/e2e/clients/typescript"]
        UA -->|GoUnit| GUT["go test -race"]
        UA -->|PythonUnit| PUT["pytest"]
        UA -->|TypeScriptUnit| TSUT["vitest"]
    end
```
Sources: [dev/tools/test-unit:24-169](), [dev/tools/test_unit_test.py:32-112](), [dev/tools/test-e2e:26-51](), [dev/tools/test-e2e:54-97](), [dev/tools/test-e2e:157-179](), [dev/tools/test-e2e:182-183](), [dev/ci/periodics/test-load-test]().

---

## Go E2E Test Framework

The Go E2E test framework provides the core scaffolding for interacting with a Kubernetes cluster during tests. It centers around `ClusterClient` and `TestContext`, managing test lifecycles, artifact collection, and log dumping on failure. It also incorporates a `WatchSet` subscription model and predicate-based assertions. The `dev/tools/test-e2e` script orchestrates the execution of these tests [dev/tools/test-e2e:26-51]().

For details, see [Go E2E Test Framework](#6.1).

Sources: [dev/tools/test-e2e:26-51]().

---

## Go E2E Test Scenarios

The Go E2E test scenarios validate concrete use cases including basic sandbox smoke tests, operating-mode suspend/resume, shutdown and TTL expiry, volume claim templates, and Chrome sandbox latency benchmarks. These tests are located under `test/e2e/` and are executed as part of the E2E test suite [dev/tools/test-e2e:33-34]().

For details, see [Go E2E Test Scenarios](#6.2).

Sources: [dev/tools/test-e2e:33-34]().

---

## Python E2E Tests and Load Testing

Python E2E tests exercise the Python SDK against a live cluster via `pytest`. The `dev/tools/test-e2e` script includes logic to set up the Python SDK and run these tests [dev/tools/test-e2e:100-125](), [dev/tools/test-e2e:182-183](). The `dev/tools/test-unit` script also runs various Python unit test suites for client components and examples, such as command governance [dev/tools/test-unit:68-72](). Large-scale capacity and throughput testing are driven by load test recipes managed through dedicated runners like `dev/ci/periodics/test-load-test` [dev/ci/periodics/test-load-test]().

For details, see [Python E2E Tests and Load Testing](#6.3).

Sources: [dev/tools/test-e2e:100-125](), [dev/tools/test-e2e:182-183](), [dev/tools/test-unit:68-72](), [dev/ci/periodics/test-load-test]().

---

## Stress Harness, Benchmarks, and Reporting

Performance analysis and stress testing are performed using the Go stress harness and benchmark suites. The `dev/tools/test-e2e` script can run Go E2E benchmarks, saving the output for analysis with `benchstat` [dev/tools/test-e2e:54-97](). These tools capture metrics, generate flamegraphs, and run specialized phase configurations.

**Benchmark Execution Flow**
```mermaid
sequenceDiagram
    participant R as "Runner [dev/tools/test-e2e:54-97]"
    participant G as "GoTest [test/e2e/...]"
    participant S as "BenchstatTool"
    participant A as "ArtifactsDir"

    R->>G: "go test -bench=. -benchtime=1x -run=^$ ./test/e2e/..."
    G-->>R: "raw benchmark output"
    R->>A: "Save benchmarks-go.txt"
    R->>S: "benchstat -format csv benchmarks-go.txt"
    S->>A: "Save benchmarks.csv"
```
Sources: [dev/tools/test-e2e:54-97]().

For details, see [Stress Harness, Benchmarks, and Reporting](#6.4).

Sources: [dev/tools/test-e2e:54-97]().

---

