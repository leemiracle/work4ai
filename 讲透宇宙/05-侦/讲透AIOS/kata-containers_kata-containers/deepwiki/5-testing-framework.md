<!-- source: DeepWiki mcp.deepwiki.com · repo kata-containers/kata-containers · page 5 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/mkdocs-docs/SKILL.md](.claude/skills/mkdocs-docs/SKILL.md)
- [.github/workflows/basic-ci-amd64.yaml](.github/workflows/basic-ci-amd64.yaml)
- [.github/workflows/basic-ci-s390x.yaml](.github/workflows/basic-ci-s390x.yaml)
- [.github/workflows/build-checks-preview-riscv64.yaml](.github/workflows/build-checks-preview-riscv64.yaml)
- [.github/workflows/build-checks.yaml](.github/workflows/build-checks.yaml)
- [.github/workflows/darwin-tests.yaml](.github/workflows/darwin-tests.yaml)
- [.github/workflows/gatekeeper-skipper.yaml](.github/workflows/gatekeeper-skipper.yaml)
- [.github/workflows/gatekeeper.yaml](.github/workflows/gatekeeper.yaml)
- [.github/workflows/govulncheck.yaml](.github/workflows/govulncheck.yaml)
- [.github/workflows/run-cri-containerd-tests.yaml](.github/workflows/run-cri-containerd-tests.yaml)
- [.github/workflows/run-k8s-tests-on-free-runner.yaml](.github/workflows/run-k8s-tests-on-free-runner.yaml)
- [.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml](.github/workflows/run-k8s-tests-on-nvidia-cpu-arm64.yaml)
- [.github/workflows/run-kata-monitor-tests.yaml](.github/workflows/run-kata-monitor-tests.yaml)
- [.github/workflows/static-checks.yaml](.github/workflows/static-checks.yaml)
- [ci/darwin-test.sh](ci/darwin-test.sh)
- [tests/common.bash](tests/common.bash)
- [tests/functional/vfio-ap/Dockerfile](tests/functional/vfio-ap/Dockerfile)
- [tests/functional/vfio-ap/run.sh](tests/functional/vfio-ap/run.sh)
- [tests/functional/vfio-ap/sandbox-config.json](tests/functional/vfio-ap/sandbox-config.json)
- [tests/govulncheck-runner.sh](tests/govulncheck-runner.sh)
- [tests/install_rust.sh](tests/install_rust.sh)
- [tests/integration/docker/gha-run.sh](tests/integration/docker/gha-run.sh)
- [tests/integration/nerdctl/gha-run.sh](tests/integration/nerdctl/gha-run.sh)
- [tests/stability/agent_stability_test.sh](tests/stability/agent_stability_test.sh)
- [tests/stability/cassandra_stress.sh](tests/stability/cassandra_stress.sh)
- [tests/stability/gha-run.sh](tests/stability/gha-run.sh)
- [tests/stability/soak_parallel_rm.sh](tests/stability/soak_parallel_rm.sh)
- [tests/stability/stressng.sh](tests/stability/stressng.sh)
- [tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml](tools/packaging/kata-deploy/helm-chart/kata-deploy/try-kata-nvidia-cpu.values.yaml)
- [tools/testing/gatekeeper/jobs.py](tools/testing/gatekeeper/jobs.py)
- [tools/testing/gatekeeper/required-tests.yaml](tools/testing/gatekeeper/required-tests.yaml)
- [tools/testing/gatekeeper/skips.py](tools/testing/gatekeeper/skips.py)

</details>





This document provides an overview of the Kata Containers testing framework, designed to validate functionality, ensure compatibility across multiple architectures and hypervisors, and measure performance. The framework spans static analysis, unit tests, integration tests (Kubernetes and CRI), and performance metrics.

## Overview of Testing Framework

The Kata Containers testing framework is composed of several key components that provide comprehensive validation. These include common shell utilities, integration tests focused on Kubernetes and CRI-containerd, performance/metrics tests, and a robust CI/CD pipeline integrated with GitHub Actions and OpenShift CI.

```mermaid
graph TD
    subgraph "Testing Framework"
        CommonUtils["Common Utilities<br/>tests/common.bash"]
        K8sCommon["K8s Common Functions<br/>tests/integration/kubernetes/tests_common.sh"]
        
        subgraph "Integration Suites"
            K8sTests["Kubernetes BATS Tests<br/>tests/integration/kubernetes/"]
            CRITests["CRI-containerd Tests<br/>tests/integration/cri-containerd/"]
            DockerTests["Docker Tests<br/>tests/integration/docker/"]
            NerdctlTests["Nerdctl Tests<br/>tests/integration/nerdctl/"]
            NydusTests["Nydus Tests<br/>tests/integration/nydus/"]
            StabilityTests["Stability & Stress Tests<br/>tests/stability/"]
            KataMonitorTests["Kata Monitor Tests<br/>tests/functional/kata-monitor/"]
            VfioApTests["VFIO-AP Tests<br/>tests/functional/vfio-ap/"]
        end
        
        subgraph "Metrics & Performance"
            MetricsTests["Performance Tests<br/>tests/metrics/"]
            Checkmetrics["Checkmetrics Tool<br/>cmd/checkmetrics/"]
        end
        
        subgraph "CI/CD Orchestration"
            GHA["GitHub Actions<br/>.github/workflows/"]
            GHARunK8s["K8s GHA Runner<br/>tests/integration/kubernetes/gha-run.sh"]
            GHARunCRI["CRI GHA Runner<br/>tests/integration/cri-containerd/gha-run.sh"]
            GHARunDocker["Docker GHA Runner<br/>tests/integration/docker/gha-run.sh"]
            GHARunNerdctl["Nerdctl GHA Runner<br/>tests/integration/nerdctl/gha-run.sh"]
            GHARunNydus["Nydus GHA Runner<br/>tests/integration/nydus/gha-run.sh"]
            GHARunKataMonitor["Kata Monitor GHA Runner<br/>tests/functional/kata-monitor/gha-run.sh"]
            GHARunVfioAp["VFIO-AP GHA Runner<br/>tests/functional/vfio-ap/run.sh"]
        end
        
        CommonUtils --> IntegrationSuites
        K8sCommon --> K8sTests
        GHARunK8s --> K8sTests
        GHARunCRI --> CRITests
        GHARunDocker --> DockerTests
        GHARunNerdctl --> NerdctlTests
        GHARunNydus --> NydusTests
        GHARunKataMonitor --> KataMonitorTests
        GHARunVfioAp --> VfioApTests

        GHA --> GHARunK8s
        GHA --> GHARunCRI
        GHA --> GHARunDocker
        GHA --> GHARunNerdctl
        GHA --> GHARunNydus
        GHA --> GHARunKataMonitor
        GHA --> GHARunVfioAp

        MetricsTests --> Checkmetrics
    end
```

Sources:
- [tests/common.bash:1-20]()
- [tests/integration/kubernetes/tests_common.sh:1-12]()
- [tests/integration/kubernetes/gha-run.sh:1-20]()
- [tests/integration/cri-containerd/gha-run.sh:1-16]()
- [tests/integration/docker/gha-run.sh:1-16]()
- [tests/integration/nerdctl/gha-run.sh:1-16]()
- [tests/integration/nydus/gha-run.sh:1-16]()
- [tests/functional/kata-monitor/gha-run.sh:1-16]()
- [tests/functional/vfio-ap/run.sh:1-16]()
- [.github/workflows/basic-ci-amd64.yaml:1-20]()
- [.github/workflows/run-kata-monitor-tests.yaml:1-23]()

## Common Testing Utilities

The framework provides shared utilities in `tests/common.bash` and `tests/integration/kubernetes/tests_common.sh` to standardize environment setup, container management, and diagnostic reporting.

### Key Common Utilities

| Function | Purpose | Location |
|----------|---------|----------|
| `die` | Prints an error message and exits with status 1. | [tests/common.bash:38-70]() |
| `warn` | Prints a warning message. | [tests/common.bash:72-75]() |
| `info` | Prints an informational message. | [tests/common.bash:77-80]() |
| `bats_unbuffered_info` | Prints an informational message immediately, bypassing BATS buffering. | [tests/common.bash:82-86]() |
| `setup_genpolicy_registry_auth` | Configures Docker registry authentication for `genpolicy`. | [tests/common.bash:98-123]() |
| `handle_error` | Trap handler for `ERR` signal, logs command that failed. | [tests/common.bash:125-130]() |
| `kubectl_retry` | Wrapper for `kubectl` commands with retry logic. | [tests/common.bash:139-165]() |
| `waitForProcess` | Waits for a command to succeed within a timeout. | [tests/common.bash:167-180]() |
| `waitForCmdWithAbortCmd` | Waits for a command to succeed or an abort command to succeed. | [tests/common.bash:182-198]() |
| `is_a_kata_runtime` | Checks if a given string is a known Kata runtime name. | [tests/common.bash:204-210]() |
| `extract_kata_env` | Extracts Kata component versions and paths from `kata-env`. | [tests/common.bash:213-243]() |
| `setup_common` | Picks a Kata-labeled node and prepares the environment. | [tests/integration/kubernetes/tests_common.sh:53-64]() |
| `get_one_kata_node` | Identifies a worker node with `katacontainers.io/kata-runtime=true`. | [tests/integration/kubernetes/tests_common.sh:72-77]() |
| `is_coco_platform` | Detects if the current hypervisor is a TEE (TDX, SNP, etc). | [tests/integration/kubernetes/tests_common.sh:83-91]() |
| `install_bats` | Automates BATS installation on supported distributions. | [tests/integration/kubernetes/gha-run.sh:123-138]() |

Sources:
- [tests/common.bash:38-243]()
- [tests/integration/kubernetes/tests_common.sh:53-124]()
- [tests/integration/kubernetes/gha-run.sh:123-138]()

## Integration Testing

Integration testing is the core of Kata Containers validation, primarily utilizing the Bash Automated Testing System (BATS). These tests exercise the full stack from Kubernetes YAML definitions down to the hypervisor.

### Kubernetes Integration Tests
The Kubernetes suite, orchestrated by `run_kubernetes_tests.sh`, categorizes tests into "unions" based on host capabilities (e.g., `K8S_TEST_SMALL_HOST_UNION` vs `K8S_TEST_NORMAL_HOST_UNION`). It covers volumes, networking, security contexts, and confidential computing features. For details, see [Integration Tests](#5.1).

### CRI-containerd Tests
The CRI-containerd suite validates the shim v2 interface directly using `crictl` and `cri-integration` tools, bypassing the full Kubernetes control plane when necessary for faster feedback. The `tests/integration/cri-containerd/integration-tests.sh` script handles the setup and execution of these tests, including configuring `containerd` with Kata runtimes and enabling debug logging [tests/integration/cri-containerd/integration-tests.sh:52-73]().

### Docker and Nerdctl Tests
The `tests/integration/docker/gha-run.sh` and `tests/integration/nerdctl/gha-run.sh` scripts provide smoke tests for Docker and Nerdctl environments, respectively. These tests verify basic container functionality with Kata Containers, including network connectivity and multi-network configurations for Nerdctl [tests/integration/nerdctl/gha-run.sh:117-125](). Debugging information, such as Docker runtime configuration and Kata shim logs, can be dumped for diagnostics [tests/integration/docker/gha-run.sh:35-80]().

### Nydus Tests
The `tests/integration/nydus/gha-run.sh` script focuses on testing Kata Containers integration with the Nydus image service. It ensures that Kata can correctly pull and run containers using Nydus snapshotters.

### Stability and Stress Tests
The `tests/stability/gha-run.sh` script orchestrates various stability and stress tests for Kata Containers. This includes soak tests (`soak_parallel_rm.sh`), `stressng` tests (`stressng.sh`), and general scalability tests (`scability_test.sh`). These tests are crucial for identifying resource leaks, race conditions, and performance degradation under heavy load [tests/stability/gha-run.sh:47-55]().

### Kata Monitor Tests
The `tests/functional/kata-monitor/kata-monitor-tests.sh` and `tests/functional/kata-monitor/kata-monitor.bats` scripts validate the functionality of the `kata-monitor` component, which is responsible for monitoring Kata Containers' health and performance. These tests can be run against a `kata-monitor` binary or a container image [tests/functional/kata-monitor/gha-run.sh:16-23]().

### VFIO-AP Tests
The `tests/functional/vfio-ap/run.sh` script provides functional tests for VFIO-AP (Virtual Function I/O - AP) device passthrough, specifically for s390x architecture. It includes setting up mediated devices and testing both coldplug and hotplug scenarios for VFIO devices [tests/functional/vfio-ap/run.sh:56-90]().

```mermaid
sequenceDiagram
    participant GHA as "GHA Workflow"
    participant Runner as "gha-run.sh"
    participant K8s as "run_kubernetes_tests.sh"
    participant BATS as "BATS Suite"
    participant K8sCluster as "K8s Cluster (kubeadm)"

    GHA->>Runner: deploy-k8s (kubeadm)
    Runner->>K8sCluster: Deploy Kubernetes
    GHA->>Runner: deploy-kata
    Runner->>K8sCluster: Deploy Kata via kata-deploy
    GHA->>Runner: run-tests
    Runner->>K8s: Execute test union
    loop Each .bats file
        K8s->>BATS: run_bats_tests
        BATS->>K8sCluster: kubectl apply -f workload.yaml
        K8sCluster-->>BATS: Status / Logs
        BATS->>K8sCluster: kubectl delete
    end
    Runner->>GHA: report-tests
```

Sources:
- [tests/integration/kubernetes/run_kubernetes_tests.sh:30-130]()
- [tests/integration/kubernetes/gha-run.sh:165-220]()
- [tests/integration/cri-containerd/integration-tests.sh:52-73]()
- [tests/integration/docker/gha-run.sh:35-80]()
- [tests/integration/nerdctl/gha-run.sh:117-125]()
- [tests/integration/nydus/gha-run.sh:56-62]()
- [tests/stability/gha-run.sh:47-55]()
- [tests/functional/kata-monitor/gha-run.sh:16-23]()
- [tests/functional/vfio-ap/run.sh:56-90]()
- [.github/workflows/run-k8s-tests-on-free-runner.yaml:120-142]()

## Performance Testing

Performance testing ensures that Kata Containers meets its goals for low overhead and high density. The framework measures boot times, memory footprint, storage I/O, and network throughput.

The `checkmetrics` tool is used to validate these results against defined baselines, failing the CI if a regression is detected. For details, see [Performance Testing](#5.2).

Sources:
- [.github/workflows/run-metrics.yaml:1-50]() (referenced by purpose)
- [tests/integration/kubernetes/gha-run.sh:181-183]() (nydus/erofs usage)

## CI/CD Pipeline

Kata Containers uses a complex CI/CD pipeline to handle the variety of supported architectures (x86_64, arm64, s390x, ppc64le) and hypervisors.

- **Static Checks**: Includes `actionlint`, `govulncheck`, and custom `static-checks` for kernel configurations and protobuf generation. The `static-checks` workflow [.github/workflows/static-checks.yaml:128-187]() runs various checks like `make static-checks` and `govulncheck` [tests/govulncheck-runner.sh:1-10]().
- **Build Checks**: The `.github/workflows/build-checks.yaml` workflow defines a matrix of components (e.g., `agent`, `runtime`, `runtime-rs`, `dragonball`, `genpolicy`) and commands (`make check`, `make test`) to ensure that all components build and pass their unit tests across different environments [.github/workflows/build-checks.yaml:26-83](). A specialized workflow, `.github/workflows/build-checks-preview-riscv64.yaml`, exists for RISC-V architecture [.github/workflows/build-checks-preview-riscv64.yaml:1-146]().
- **Gatekeeper**: A system to skip tests based on the files modified in a PR to optimize resource usage. The `tools/testing/gatekeeper/required-tests.yaml` file defines the required tests and regexps, and `tools/testing/gatekeeper/jobs.py` implements the logic for checking job statuses [tools/testing/gatekeeper/required-tests.yaml:1-10](), [tools/testing/gatekeeper/jobs.py:58-84]().
- **Cloud Integration**: Automated testing on Azure Kubernetes Service (AKS) and various TEE-enabled baremetal runners.
- **Basic CI Workflows**: Workflows like `.github/workflows/basic-ci-amd64.yaml` and `.github/workflows/basic-ci-s390x.yaml` define basic test matrices for different hypervisors and container runtimes (e.g., `containerd-sandboxapi`, `containerd-stability`, `nydus`, `docker`) [tests/common.bash:29-31](), [tests/common.bash:204-210](). These workflows use shared actions to install dependencies, download Kata artifacts, and run tests [tests/integration/cri-containerd/gha-run.sh:18-72](), [tests/integration/docker/gha-run.sh:82-86](), [tests/integration/nerdctl/gha-run.sh:18-59](), [tests/integration/nydus/gha-run.sh:18-54]().

For details, see [CI/CD Pipeline](#5.3).

```mermaid
flowchart TD
    PR["Pull Request"] --> Static["Static Checks<br/>.github/workflows/static-checks.yaml"]
    PR --> Skipper["Gatekeeper Skipper<br/>.github/workflows/gatekeeper-skipper.yaml"]
    Skipper --> Build["Build Assets<br/>.github/workflows/build-kata-static-tarball-amd64.yaml"]
    Build --> BasicCI["Basic CI Tests<br/>.github/workflows/basic-ci-amd64.yaml<br/>.github/workflows/basic-ci-s390x.yaml"]
    Build --> K8sTests["K8s Tests (AKS/TEE)<br/>.github/workflows/run-k8s-tests-on-aks.yaml"]
    Build --> CRITests["CRI Tests<br/>.github/workflows/run-cri-containerd-tests.yaml"]
    Build --> KataMonitorTests["Kata Monitor Tests<br/>.github/workflows/run-kata-monitor-tests.yaml"]
    BasicCI --> Report["Report Results"]
    K8sTests --> Report
    CRITests --> Report
    KataMonitorTests --> Report
```

Sources:
- [.github/workflows/basic-ci-amd64.yaml:1-20]()
- [.github/workflows/basic-ci-s390x.yaml:1-20]()
- [.github/workflows/run-kata-monitor-tests.yaml:1-23]()
- [tests/common.bash:29-31]()
- [tests/common.bash:204-210]()
- [tests/integration/cri-containerd/gha-run.sh:18-72]()
- [tests/integration/docker/gha-run.sh:82-86]()
- [tests/integration/nerdctl/gha-run.sh:18-59]()
- [tests/integration/nydus/gha-run.sh:18-54]()
- [.github/workflows/ci.yaml:50-110]()
- [.github/workflows/static-checks.yaml:128-187]()
- [.github/workflows/build-checks.yaml:26-83]()
- [.github/workflows/build-checks-preview-riscv64.yaml:1-146]()
- [tools/testing/gatekeeper/required-tests.yaml:1-10]()
- [tools/testing/gatekeeper/jobs.py:58-84]()
- [tests/govulncheck-runner.sh:1-10]()

## Child Pages
- [Integration Tests](#5.1) — Detail the integration testing system for Kubernetes environments, including BATS test suites for volumes, CPU/memory, networking, confidential containers, NVIDIA GPU, and policy enforcement.
- [Performance Testing](#5.2) — Explain the performance testing framework and metrics collection for Kata Containers, including density, network, storage, machine learning benchmarks, and the checkmetrics tooling.
- [CI/CD Pipeline](#5.3) — Describe the continuous integration and delivery pipeline for Kata Containers, including GitHub Actions workflows, the gatekeeper system, static checks, build checks, and OpenShift CI integration.

---

