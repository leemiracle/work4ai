<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 7 Build, CI/CD, and Release · fetched 2026-11-16 -->

# Build, CI/CD, and Release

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
- [docs/testing.md](docs/testing.md)
- [test/e2e/README.md](test/e2e/README.md)

</details>



This page provides a high-level overview of the `agent-sandbox` build system, continuous integration pipelines, release processes, and deployment methods. The project utilizes a combination of a `Makefile` for developer entry points [Makefile:1-187](), Python-based automation scripts for complex logic (`dev/tools/`) [dev/tools/push-images:1-35](), GitHub Actions workflows, Helm charts, and Operator Lifecycle Manager (OLM) packages.

For detailed technical dives, see the child pages:
- [Build and Deployment Tooling](#7.1) — Python build scripts: push-images, create-kind-cluster, deploy-kind, deploy-to-kube, lint-go, resourcectl, latest-published-tag, Dockerfiles, version ldflags.
- [CI Automation and Code Generation](#7.2) — CI presubmit/periodic runners, autogen-up-to-date, codegen.go, generated clientsets/CRDs, go mod management, lint, flake tooling, release pipeline, dependabot, workflows.
- [Helm Chart Deployment](#7.3) — Helm chart structure, values.yaml reference, RBAC/ServiceMonitor templates, install/upgrade, CRD lifecycle caveats, raw k8s/ manifests.
- [OLM / OperatorHub Deployment](#7.4) — OLM packaging: olm/ directory, CSV manifest, bases, sandbox-router overlays, sync-k8s-manifests, bundle build/verify, scorecard tests.

---

## Build and Deployment Overview

The build system handles multi-platform container images, Go binary compilation with version injection, and automated Kubernetes manifest hydration. Developer workflows are primarily driven through the `Makefile` [Makefile:1-187](), which delegates complex orchestration to Python scripts in `dev/tools/`.

*   **Binary Build**: `make build` compiles the core controller into `bin/manager` [Makefile:80-82](), `sandbox-router` into `bin/sandbox-router` [Makefile:84-86](), and `sandboxd` into `bin/sandboxd` [Makefile:88-90](), injecting Git metadata via `LD_FLAGS` [Makefile:73-75](). The `LD_FLAGS` are constructed using `git describe`, `git rev-parse`, and `dev/tools/build-date` to embed version information [Makefile:69-75](), [dev/tools/shared/utils.py:46-60]().
*   **Image Building**: The `push-images` script executes multi-platform container builds using `docker buildx` [dev/tools/push-images:85-123]() or `podman` [dev/tools/push-images:58-83](), supporting direct loading into local `kind` clusters [dev/tools/push-images:124-158](). Version build arguments are injected into the Docker build process [dev/tools/push-images:25-34]().
*   **Deployment**: The `deploy-to-kube` script handles manifest hydration, substituting `ko://` references and image tags before executing a two-stage `kubectl apply` [dev/tools/deploy-to-kube:85-112](). It also supports appending controller flags [dev/tools/deploy-to-kube:116-131](). The script dynamically provisions a Python virtual environment if dependencies like `pyyaml` are missing [dev/tools/deploy-to-kube:28-83]().

### Diagram: Build and Deployment Pipeline
```mermaid
graph TD
    subgraph Local_Development
        M["Makefile"] -- "make deploy-kind" --> CKD["dev/tools/deploy-kind"]
        CKD -- "calls" --> PI["dev/tools/push-images"]
        PI -- "builds & loads" --> LI["kind load image"]
        LI -- "calls" --> DTK["dev/tools/deploy-to-kube"]
    end

    subgraph Logic_Entities
        DTK -- "find_and_replace_images()" --> FR["Image Tagging/Substitution"]
        DTK -- "append_controller_flags()" --> ACF["Controller Flag Injection"]
        DTK -- "kubectl_apply_objects()" --> KAO["kubectl apply"]
    end

    subgraph K8s_Cluster
        KAO -- "applies" --> NS["Namespaces/CRDs"]
        KAO -- "applies" --> DEP["Deployments/Other"]
    end
```
Sources: [Makefile:104-106](), [dev/tools/push-images:58-158](), [dev/tools/deploy-to-kube:85-112](), [dev/tools/create-kind-cluster:1-130]()

For details on Python build scripts, container engines, and `ldflags`, see [Build and Deployment Tooling](#7.1).

---

## Continuous Integration (CI)

CI execution is split between pull-request presubmits and scheduled periodics. Automated test runners handle unit tests, comprehensive E2E suites, and performance benchmarks.

*   **Unit Tests**: `make test-unit` invokes `dev/tools/test-unit` to execute Go and Python unit tests [Makefile:120-122](). The `dev/ci/presubmits/test-unit` script is the entry point for unit tests in CI [dev/ci/presubmits/test-unit:21-26]().
*   **E2E Tests**: `make test-e2e` invokes `dev/ci/presubmits/test-e2e` to run integration suites against a `kind` cluster with optional race detection [Makefile:124-126](). The `E2ETestRunner` class in `dev/ci/presubmits/test-e2e` manages the setup and execution of these tests [dev/ci/presubmits/test-e2e:27-57](). Benchmarks are run via `make test-e2e-benchmarks` [Makefile:133-135]() which calls `run_go_e2e_benchmarks` [dev/tools/test-e2e:54-97]().
*   **Code Generation & Checks**: Automated checks ensure generated clientsets, CRDs, API docs, and `go.mod` files remain up-to-date. This includes `fix-go-generate` [Makefile:4-6](), `generate-api-docs` [Makefile:21-26](), `generate-go-docs` [Makefile:29-47](), `generate-python-docs` [Makefile:50-59](), and `generate-metrics-docs` [Makefile:62-65]().
*   **Linting**: `make lint-go` and `make lint-api` are used for code quality checks [Makefile:140-154]().

### Diagram: CI Automation Entities
```mermaid
graph TD
    subgraph Test_Execution
        M_UNIT["make test-unit"] --> T_UNIT_SCRIPT["dev/ci/presubmits/test-unit"]
        M_E2E["make test-e2e"] --> T_E2E_SCRIPT["dev/ci/presubmits/test-e2e"]
        M_BENCH["make test-e2e-benchmarks"] --> T_E2E_BENCH_SCRIPT["dev/ci/presubmits/test-e2e --suite benchmarks"]
    end

    subgraph Test_Runner_Logic
        T_E2E_SCRIPT -- "uses" --> E2ETR["E2ETestRunner.run_tests()"]
        T_E2E_BENCH_SCRIPT -- "uses" --> E2ETR
        E2ETR -- "calls" --> DTT["dev/tools/test-e2e"]
        DTT -- "run_go_e2e_tests()" --> GOTESTSUM["gotestsum"]
        DTT -- "run_go_e2e_benchmarks()" --> GOBENCH["go test -bench"]
        DTT -- "run_python_e2e_tests()" --> PYTEST["pytest"]
        DTT -- "run_typescript_e2e_tests()" --> VITEST["vitest"]
    end

    subgraph Code_Generation_and_Linting
        M_FIX_GEN["make fix-go-generate"] --> FGG["dev/tools/fix-go-generate"]
        M_GEN_API_DOCS["make generate-api-docs"] --> GAD["crd-ref-docs"]
        M_GEN_GO_DOCS["make generate-go-docs"] --> GGD["gomarkdoc"]
        M_GEN_PY_DOCS["make generate-python-docs"] --> GPD["pydoc-markdown"]
        M_GEN_METRICS_DOCS["make generate-metrics-docs"] --> GMD["cmd/metrics-docs-gen"]
        M_LINT_GO["make lint-go"] --> LG["dev/tools/lint-go"]
        M_LINT_API["make lint-api"] --> LA["dev/tools/lint-api"]
    end
```
Sources: [Makefile:120-134](), [Makefile:4-6](), [Makefile:21-26](), [Makefile:29-47](), [Makefile:50-59](), [Makefile:62-65](), [Makefile:140-154](), [dev/ci/presubmits/test-e2e:27-57](), [dev/tools/test-e2e:26-51](), [dev/tools/test-e2e:54-97](), [dev/tools/test-e2e:182-183]()

For details on CI presubmit runners, code generation checks, and workflow configurations, see [CI Automation and Code Generation](#7.2).

---

## Release Process

Releasing involves tag promotion to production registries, GitHub release generation, and Python SDK publishing.

| Target | Command | Tooling |
| :--- | :--- | :--- |
| **Images** | `make release-promote TAG=vX.Y.Z` | `dev/tools/tag-promote-images` [Makefile:176-179]() |
| **GitHub** | `make release-publish TAG=vX.Y.Z` | `dev/tools/release` [Makefile:183-187]() |

*   **Image Promotion**: The `tag-promote-images` script polls staging image digests and automates pull requests against the Kubernetes `k8s.io` registry repository [Makefile:176-179]().
*   **Release Automation**: GitHub Actions workflows handle scheduled and manual tagging, while release tooling integrates with AI models (e.g., `GEMINI_MODEL`) to draft release notes [Makefile:171-172](), [Makefile:183-187](). The `cloudbuild.yaml` defines steps for building and pushing Docker images to a staging registry using `gcr.io/k8s-staging-test-infra/gcb-docker-gcloud` [cloudbuild.yaml:1-24](). The `push-images` script is used with specific image prefixes and tags [dev/tools/push-images:1-35]().

### Diagram: Release Pipeline Entities
```mermaid
graph TD
    subgraph Release_Targets
        M_PROMOTE["make release-promote"] -- "calls" --> TPI["dev/tools/tag-promote-images"]
        M_PUBLISH["make release-publish"] -- "calls" --> REL["dev/tools/release"]
    end

    subgraph Image_Build_and_Push
        CB["cloudbuild.yaml"] -- "entrypoint: python3 ./dev/tools/push-images" --> PI_CB["push-images (Cloud Build)"]
        PI_CB -- "pushes to" --> GCR["us-central1-docker.pkg.dev/k8s-staging-images/agent-sandbox"]
    end

    subgraph External_Registries
        TPI --> KIO["registry.k8s.io"]
        REL --> GHR["GitHub_Releases"]
    end
```
Sources: [Makefile:176-187](), [cloudbuild.yaml:1-24](), [dev/tools/push-images:1-35]()

For details on the release pipeline and automation configuration, see [CI Automation and Code Generation](#7.2).

---

## Deployment with Helm

Production-grade installations utilize Helm charts located in the chart repository. Helm manages CRD installation, RBAC configuration, ServiceMonitor integration for Prometheus, and controller deployment flags. The `Makefile` includes targets like `verify-chart-version` and `bump-chart-version` for chart management [Makefile:156-162]().

For details on chart structure, `values.yaml` configuration, and installation commands, see [Helm Chart Deployment](#7.3).

---

## OLM and OperatorHub

Operator Lifecycle Manager (OLM) packaging is maintained under `olm/`, providing ClusterServiceVersions (CSV), operator bundle manifests, and scorecard test configurations. The `Makefile` includes verification targets to ensure OLM bundles stay synchronized with core manifests [Makefile:2]().

For details on OLM packaging, bundle building, and OperatorHub publishing, see [OLM / OperatorHub Deployment](#7.4).

Sources: [Makefile:1-187](), [dev/tools/push-images:1-173](), [dev/tools/deploy-to-kube:1-161](), [dev/tools/shared/utils.py:1-175](), [dev/tools/create-kind-cluster:1-130](), [cloudbuild.yaml:1-24](), [dev/ci/presubmits/test-e2e:1-60](), [dev/ci/presubmits/test-unit:1-31](), [dev/tools/test-e2e:1-183]()

---

