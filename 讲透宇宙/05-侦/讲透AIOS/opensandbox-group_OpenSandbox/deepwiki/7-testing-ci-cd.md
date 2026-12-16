<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 7 Testing & CI/CD · fetched 2026-11-16 -->

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/detect-changes.yml](.github/workflows/detect-changes.yml)
- [.github/workflows/pr-label-check.yml](.github/workflows/pr-label-check.yml)
- [.github/workflows/real-e2e.yml](.github/workflows/real-e2e.yml)
- [.github/workflows/release-preflight.yml](.github/workflows/release-preflight.yml)
- [.github/workflows/runner-system-prune.yml](.github/workflows/runner-system-prune.yml)
- [.github/workflows/server-test.yml](.github/workflows/server-test.yml)
- [components/execd/configs/isolation.custom.toml](components/execd/configs/isolation.custom.toml)
- [components/execd/native/launcher.c](components/execd/native/launcher.c)
- [components/execd/pkg/ebpf/audit.go](components/execd/pkg/ebpf/audit.go)
- [components/execd/pkg/runtime/exit_error.go](components/execd/pkg/runtime/exit_error.go)
- [components/execd/pkg/runtime/hardening_linux.go](components/execd/pkg/runtime/hardening_linux.go)
- [components/execd/pkg/runtime/hardening_linux_test.go](components/execd/pkg/runtime/hardening_linux_test.go)
- [components/execd/pkg/runtime/initmode_linux_test.go](components/execd/pkg/runtime/initmode_linux_test.go)
- [components/execd/pkg/runtime/initmode_other.go](components/execd/pkg/runtime/initmode_other.go)
- [components/execd/pkg/runtime/isolated_session_initmode_linux_test.go](components/execd/pkg/runtime/isolated_session_initmode_linux_test.go)
- [examples/host-volume-mount/README.md](examples/host-volume-mount/README.md)
- [examples/host-volume-mount/main.py](examples/host-volume-mount/main.py)
- [oseps/0018-execd-as-sandbox-init.md](oseps/0018-execd-as-sandbox-init.md)
- [scripts/csharp-e2e.sh](scripts/csharp-e2e.sh)
- [scripts/execd-ebpf-smoke.sh](scripts/execd-ebpf-smoke.sh)
- [scripts/java-e2e.sh](scripts/java-e2e.sh)
- [scripts/javascript-e2e.sh](scripts/javascript-e2e.sh)
- [scripts/python-e2e.sh](scripts/python-e2e.sh)
- [scripts/python-execd-hardening-e2e.sh](scripts/python-execd-hardening-e2e.sh)
- [scripts/python-k8s-execd-init-e2e.sh](scripts/python-k8s-execd-init-e2e.sh)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/internal/ThrowableUtils.kt)
- [server/tests/smoke.sh](server/tests/smoke.sh)
- [tests/go/code_interpreter_e2e_test.go](tests/go/code_interpreter_e2e_test.go)
- [tests/go/scenario_agent_e2e_test.go](tests/go/scenario_agent_e2e_test.go)
- [tests/java/build.gradle.kts](tests/java/build.gradle.kts)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/BaseE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolAcquireLifecycleE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SandboxPoolStagedWarmupE2ETest.java)
- [tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java](tests/java/src/test/java/com/alibaba/opensandbox/e2e/SnapshotE2ETest.java)
- [tests/python/tests/test_execd_hardening_e2e.py](tests/python/tests/test_execd_hardening_e2e.py)
- [tests/python/tests/test_execd_init_e2e.py](tests/python/tests/test_execd_init_e2e.py)
- [tests/python/tests/test_execd_k8s_restart_recycle_e2e.py](tests/python/tests/test_execd_k8s_restart_recycle_e2e.py)

</details>



## Purpose & Scope

This page provides an overview of the testing strategy, validation suites, and CI/CD pipelines used across the OpenSandbox codebase `[.github/workflows/real-e2e.yml:1-37]`, `[.github/workflows/server-test.yml:1-18]`. OpenSandbox employs a multi-layered testing architecture covering unit tests, component smoke tests, Kubernetes controller tests, PostgreSQL integration tests, and end-to-end (E2E) suites across all supported SDK languages `[.github/workflows/kubernetes-test.yml:27-74]`, `[.github/workflows/server-test.yml:1-174]`, `[.github/workflows/real-e2e.yml:1-37]`.

As a parent page, this document outlines the high-level testing structure, conditional change detection logic, and release automation pipelines. For deep technical details, please refer to the following child pages:

- [End-to-End Testing](#7.1) — How E2E tests work across Python, Java/Kotlin, JS/TS, C#, and Go, including infrastructure setup (Kind clusters, `execd` images, PVC seeding), lifecycle validation, code interpreter, egress enforcement, and pool tests.
- [Component Tests (egress, execd, ingress)](#7.2) — Unit and smoke tests for Go components, including egress DNS/nft smoke tests, benchmarks, `execd` smoke API tests, SIGTERM forwarding, and ingress proxy tests.
- [Publishing & Release Automation](#7.3) — How artifacts are published (server image, Helm charts, SDKs, CLI, component images), release scripts, version bumping, publish workflows, docs deploy, and umbrella release governance (OSEP-0016).

Sources: `[.github/workflows/real-e2e.yml:1-37]()`, `[.github/workflows/server-test.yml:1-18]()`, `[.github/workflows/detect-changes.yml:1-134]()`

---

## Testing Strategy Overview

The OpenSandbox verification pipeline is structured to catch regressions early across different layers, from individual unit modules to distributed container environments and Kubernetes clusters.

### Component & Unit Testing

Individual modules and services run specialized test suites across different runtimes:

- **Server & CLI**: Validated using `pytest` within the `server/` and `cli/` directories, with strict static checks and coverage requirements enforced in the server CI workflow `[.github/workflows/server-test.yml:21-63]()`. PostgreSQL repository and migration integration tests are also included in these pipelines `[.github/workflows/server-test.yml:129-169]()`.
- **execd & Components**: The Go `execd` daemon is tested for its core execution logic, signal forwarding, eBPF audit instrumentation (`scripts/execd-ebpf-smoke.sh`), and container isolation features `[scripts/execd-ebpf-smoke.sh:1-42]()`. Egress and ingress components have dedicated unit and smoke tests covering DNS proxying, traffic filtering (`nftables`), and secure reverse proxy behavior `[.github/workflows/detect-changes.yml:92-120]()`.
- **Kubernetes Controller**: The controller manager and BatchSandbox reconcilers are verified through Go unit tests and integration tests, executed via `make test` from the `kubernetes` directory `[.github/workflows/detect-changes.yml:56-61]()`.

Sources: `[.github/workflows/server-test.yml:21-169]()`, `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[.github/workflows/detect-changes.yml:56-120]()`

### Integration & End-to-End (E2E) Testing

E2E tests exercise complete sandbox lifecycles and cross-SDK interoperability involving complex infrastructure setups. These include:

- **Infrastructure Setup**: Utilizing Kind clusters for Kubernetes-based tests, local Docker bridge networks, building local `opensandbox/execd` and `opensandbox/egress` images, and seeding persistent volumes for PVC tests `[.github/workflows/real-e2e.yml:30-108]()`, `[scripts/python-e2e.sh:20-69]()`.
- **SDK Multi-language Support**: Each supported SDK language (Python, Java/Kotlin, JavaScript/TypeScript, C#, Go) has E2E test scripts that prepare environments, spawn local servers, run tests, and manage logs `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`.

Sources: `[.github/workflows/real-e2e.yml:30-108]()`, `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`

### Smoke Tests

Smoke tests provide a quick health check for essential components, such as the server running in minimal Docker network configurations (`host` and `bridge`), verifying basic API responsiveness and sandbox lifecycle `[server/tests/smoke.sh:1-136]()`, `[.github/workflows/server-test.yml:64-128]()`.

Sources: `[server/tests/smoke.sh:1-136]()`, `[.github/workflows/server-test.yml:64-128]()`

---

## CI/CD Pipeline Architecture

The CI/CD workflows connect developer contributions to automated verification gates, area-based change matchers, and artifact publication channels. These pipelines enforce quality gates on pull requests and automate release publishing.

### PR Validation and Change Detection Architecture

Title: "PR Validation and Change Detection Flow"
```mermaid
graph TD
    PR["PullRequestEvent"] --> DETECT["Workflow: detect-changes.yml"]
    DETECT -->|AreaMatch: server| SERV_TEST["Workflow: server-test.yml"]
    DETECT -->|AreaMatch: real-e2e| REAL_E2E["Workflow: real-e2e.yml"]
    DETECT -->|AreaMatch: kubernetes| K8S_TEST["Workflow: kubernetes-test.yml"]

    SERV_TEST -->|Runs| PYTEST["pytest server/tests/"]
    REAL_E2E -->|Runs| PY_E2E["scripts/python-e2e.sh"]
    K8S_TEST -->|Calls| K8S_MAKE["kubernetes Makefile tests"]
```
Sources: `[.github/workflows/server-test.yml:1-174]()`, `[.github/workflows/real-e2e.yml:1-37]()`, `[.github/workflows/detect-changes.yml:1-55]()`

---

## Detailed Testing Sub-pages

### [End-to-End Testing](#7.1)

This child page covers real E2E environment orchestration across Python, Java/Kotlin, JS/TS, C#, and Go SDKs. Infrastructure setup includes creating Kind Kubernetes clusters, building local `opensandbox/execd` and `opensandbox/egress` Docker images, and seeding Persistent Volume Claims (PVCs). It validates sandbox lifecycle management, code interpreter functionality, egress enforcement, and client-side pool tests.

For comprehensive test cases, command usage, and technical detail, see [End-to-End Testing](#7.1).

Sources: `[scripts/java-e2e.sh:1-92]()`, `[scripts/python-e2e.sh:1-96]()`, `[tests/python/tests/test_execd_init_e2e.py:1-50]()`

---

### [Component Tests (egress, execd, ingress)](#7.2)

This page details unit and smoke tests for core Go components: egress DNS and `nftables` smoke tests, performance benchmarks, `execd` smoke API tests, SIGTERM forwarding validation, ingress proxy functionality, eBPF audit verification scripts (`scripts/execd-ebpf-smoke.sh`), and the corresponding GitHub Actions testing workflows.

See [Component Tests (egress, execd, ingress)](#7.2) for test commands, API coverage, and workflow integration.

Sources: `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[.github/workflows/detect-changes.yml:92-120]()`

---

### [Publishing & Release Automation](#7.3)

Publishing and release automation workflows manage container images (`opensandbox/server`, `opensandbox/controller`, `opensandbox/execd`, `opensandbox/egress`, `opensandbox/ingress`), Helm charts, multi-language SDK binaries and packages, CLI tools, release version management, and documentation deployment.

This page also covers OSEP-0016 umbrella release governance, scripted version bumps, and publishing workflows.

For full release process and automation details, see [Publishing & Release Automation](#7.3).

Sources: `[.github/workflows/real-e2e.yml:1-187]()`

---

## Appendix: Mapping Natural Language to Code Entities in Test Pipelines

Title: "Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TD
    NL1["Python E2E Test Suite"] -->|"Executes"| SCRIPT1["scripts/python-e2e.sh"]
    NL2["Java E2E Test Suite"] -->|"Executes"| SCRIPT2["scripts/java-e2e.sh"]
    NL3["Execd eBPF Smoke Test"] -->|"Executes"| SCRIPT3["scripts/execd-ebpf-smoke.sh"]

    SCRIPT1 -->|"Spawns Server"| SRV["server/opensandbox_server/main.py"]
    SCRIPT1 -->|"Builds Execd"| EXECD["components/execd/Dockerfile"]
    SCRIPT2 -->|"Builds SDK"| SDKJAVA["sdks/sandbox/kotlin/gradlew"]
    SCRIPT3 -->|"Loads BPF Program"| BPFSRC["components/execd/pkg/ebpf/audit.go"]
```
Sources: `[scripts/python-e2e.sh:1-96]()`, `[scripts/java-e2e.sh:1-92]()`, `[scripts/execd-ebpf-smoke.sh:1-42]()`, `[components/execd/pkg/ebpf/audit.go:1-46]()`

Title: "CI Workflow Dispatch to Job Entity Mapping"
```mermaid
graph TD
    WF["real-e2e.yml"] --> JOB1["python-e2e"]
    WF --> JOB2["python-execd-init-e2e"]
    JOB1 --> STEP1["scripts/python-e2e.sh"]
    JOB2 --> STEP2["scripts/python-execd-init-e2e.sh"]
    SERVERWF["server-test.yml"] --> JOB3["docker-smoke"]
    JOB3 --> STEP3["server/tests/smoke.sh"]
```
Sources: `[.github/workflows/real-e2e.yml:1-187]()`, `[.github/workflows/server-test.yml:1-128]()`, `[server/tests/smoke.sh:1-50]()`

---

